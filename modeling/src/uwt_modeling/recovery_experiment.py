"""Reproduce protocol 1, including controls and held-out local clock readings."""

from __future__ import annotations

import argparse
import json
import math
import platform
import socket
import struct
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from importlib.metadata import version
from multiprocessing import get_context
from pathlib import Path
from statistics import median

import numpy as np

from .reconstruction import classical_mds, hops, midranks, score, signed_root

DENSITIES = (10, 20, 35, 50, 100)
METHODS = ("proximity", "permuted", "random")
BLOCKS = 10
EVENTS = 64


def _rng(*seed):
    return np.random.Generator(np.random.PCG64(seed))


def _controls(truth, percentile, key):
    n = len(truth)
    pairs = np.triu_indices(n, 1)
    threshold = float(np.percentile(truth[pairs], percentile))
    graph = truth <= threshold
    np.fill_diagonal(graph, False)
    count = int(graph[pairs].sum())
    perm = _rng(*key, percentile, 0).permutation(n)
    edges = _rng(*key, percentile, 1).choice(len(pairs[0]), count, replace=False)
    null = np.zeros_like(graph)
    null[pairs[0][edges], pairs[1][edges]] = True
    return threshold, count, (graph, graph[np.ix_(perm, perm)], null | null.T)


def trial(seed: int, dim: int, size: int) -> dict:
    key = (seed, dim, size)
    p = _rng(*key).random((size, dim))
    # Independent reference path for all information levels.
    truth = np.hypot.reduce(p[:, None, :] - p[None, :, :], axis=-1)
    result = {
        "seed": seed, "dimension": dim, "size": size,
        "signed": score(truth, signed_root(p[1:] - p[0]), fit_scale=False),
        "absolute": score(truth, classical_mds(truth, dim), fit_scale=False),
        "ordinal": score(truth, classical_mds(midranks(truth), dim), fit_scale=True),
        "graphs": {},
    }
    for level in DENSITIES:
        threshold, count, graphs = _controls(truth, level, key)
        row = {"radius": threshold, "edge_count": count}
        for label, graph in zip(METHODS, graphs, strict=True):
            path = hops(graph)
            row[label] = (
                {"connected": False, "loss": 1.0, "scale": None} if path is None
                else {"connected": True, **score(truth, classical_mds(path, dim), fit_scale=True)}
            )
        result["graphs"][str(level)] = row
    return result


def summarize(trials: list[dict]) -> dict:
    maxima = {name: max(row[name]["loss"] for row in trials) for name in ("signed", "absolute")}
    groups = []
    for dim, n in sorted({(row["dimension"], row["size"]) for row in trials}):
        subset = [r for r in trials if (r["dimension"], r["size"]) == (dim, n)]
        levels = {}
        for level in DENSITIES:
            records = [r["graphs"][str(level)] for r in subset]
            stats = {}
            for method in METHODS:
                sample = [r[method] for r in records]
                connected = [r["loss"] for r in sample if r["connected"]]
                stats[method] = {
                    "connection_rate": len(connected) / len(sample),
                    "median": median(r["loss"] for r in sample),
                    "conditional_median": median(connected) if connected else None,
                }
                if method != "proximity":
                    stats[method]["paired_gain"] = median(
                        r[method]["loss"] - r["proximity"]["loss"] for r in records
                    )
            levels[str(level)] = stats
        losses = [r["proximity"]["median"] for r in levels.values()]
        groups.append({
            "dimension": dim, "size": n, "trials": len(subset),
            "ordinal_median": median(r["ordinal"]["loss"] for r in subset),
            "signal_35": all(levels["35"][m]["paired_gain"] > 0 for m in METHODS[1:]),
            "monotone": all(a >= b for a, b in zip(losses, losses[1:])),
            "levels": levels,
        })
    return {"maximum_errors": maxima, "numerical_pass": max(maxima.values()) < 1e-10,
            "groups": groups}


def _clock() -> int:
    return time.clock_gettime_ns(time.CLOCK_MONOTONIC_RAW)


def _receive(sock, length):
    data = sock.recv(length, socket.MSG_WAITALL)
    if len(data) != length:
        raise RuntimeError("truncated timing exchange")
    return data


def _respond(endpoint, count):
    with endpoint:
        endpoint.settimeout(10)
        endpoint.sendall(b"!")
        for _ in range(count):
            request = _receive(endpoint, 1)
            received = _clock()
            if request != b"?":
                raise RuntimeError("invalid timing request")
            endpoint.sendall(struct.pack("!Q", received))


def acquire(blocks=BLOCKS, events=EVENTS) -> list:
    """A distinct process registers the event inside the sender's bracket."""
    sender, responder = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    with sender, responder, ProcessPoolExecutor(1, mp_context=get_context("spawn")) as pool:
        task = pool.submit(_respond, responder, blocks * events)
        sender.settimeout(10)
        if _receive(sender, 1) != b"!":
            raise RuntimeError("invalid timing handshake")
        responder.close()
        origin = _clock()
        raw = []
        for _ in range(blocks):
            block = []
            for _ in range(events):
                start = _clock()
                sender.sendall(b"?")
                payload = _receive(sender, 8)
                stop = _clock()
                received, = struct.unpack("!Q", payload)
                block.append([start - origin, received - origin, stop - origin])
            raw.append(block)
        task.result(timeout=10)
    return raw


def replay(raw: list, *, blocks=BLOCKS, events=EVENTS) -> dict:
    if not isinstance(raw, list) or len(raw) != blocks:
        raise ValueError("unexpected block count")
    rows, rtts = [], []
    last = 0
    for index, block in enumerate(raw):
        if not isinstance(block, list) or len(block) != events:
            raise ValueError("unexpected event count")
        observations, truth, radii = [], [], []
        for start, t, stop in block:
            if any(type(v) is not int for v in (start, t, stop)) or not last <= start <= t <= stop:
                raise ValueError("invalid timestamp bracket or event order")
            observations.append((start + stop) // 2)
            radii.append((stop - start + 1) // 2)
            truth.append(t)
            rtts.append(stop - start)
            last = stop
        edges = [b - a for a, b in zip(observations, observations[1:])]
        recovered = [0]
        for delta in edges:
            recovered.append(recovered[-1] + delta)
        control = _rng(index).permutation(truth).tolist()
        squared = control_sq = total = largest = violations = 0
        for i in range(events):
            for j in range(i):
                target = abs(truth[i] - truth[j])
                estimate = abs(recovered[i] - recovered[j])
                error = abs(target - estimate)
                violations += int(error > radii[i] + radii[j])
                largest = max(largest, error)
                total += target * target
                squared += error * error
                control_sq += (abs(control[i] - control[j]) - estimate) ** 2
        if total == 0:
            raise ValueError("all receiver timestamps coincide")
        rows.append({"block": index, "loss": math.sqrt(squared / total),
                     "permuted_loss": math.sqrt(control_sq / total),
                     "max_error_ns": largest, "violations": violations})
    med = median(r["loss"] for r in rows)
    null = median(r["permuted_loss"] for r in rows)
    violations = sum(r["violations"] for r in rows)
    return {"per_block": rows, "median_loss": med, "permuted_median": null,
            "pairs": blocks * events * (events - 1) // 2, "violations": violations,
            "max_error_ns": max(r["max_error_ns"] for r in rows),
            "rtt_ns_p50_p95_p99": np.percentile(rtts, [50, 95, 99]).tolist(),
            "timing_pass": not violations and med < null}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("geometry", "timing", "replay"))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--input", type=Path)
    args = parser.parse_args()
    if (args.input is None) != (args.action != "replay"):
        parser.error("--input is required only for replay")
    result = {"protocol": 1, "python": sys.version.split()[0], "system": platform.system(),
              "machine": platform.machine(), "numpy": np.__version__,
              "balansis": version("balansis"), "action": args.action}
    if args.action == "geometry":
        runs = [trial(seed, d, n) for seed in range(20) for d in (1, 2, 3) for n in (32, 64)]
        result.update(trials=runs, summary=summarize(runs))
    elif args.action == "timing":
        raw = acquire()
        result.update(raw=raw, summary=replay(raw))
    else:
        data = json.loads(args.input.read_text())
        if data.get("protocol") != 1 or data.get("action") != "timing":
            parser.error("expected protocol 1 timing data")
        summary = replay(data["raw"])
        if summary != data["summary"]:
            raise ValueError("reported metrics disagree with raw data")
        result.update(summary=summary)
    args.out.write_text(json.dumps(result, allow_nan=False, sort_keys=True, indent=2) + "\n")
    if not result["summary"].get("numerical_pass", True) or not result["summary"].get("timing_pass", True):
        raise SystemExit("protocol check failed, inspect the saved measurements")


if __name__ == "__main__":
    main()
