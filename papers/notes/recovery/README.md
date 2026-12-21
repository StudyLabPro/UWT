# Recovering intervals from relations

Internal pilot, 2026-12-21. [Protocol](../reconstruction_protocol.md) fixed in
`d52f4ab9661c2259a51b26b694fbd8f71ab3e595` before execution. The modelling
package and formal results are local research candidates.

## What follows from the assumptions

[Order collapse](../lean/UWTOrderCollapse.lean) proves that with a group,
left monotonicity and N1, N2, N5 the value order reduces to equality. This
corrects the monograph's remark «Содержательность теории» about strict
composition. The group itself may be nontrivial.

[Recovery](../lean/UWTRecovery.lean) strengthens this result. Even if N5 is
removed, left multiplication of `R(j,k) ≤ R(j,i)·R(i,k)` by `R(i,j)`
gives the reverse bound whenever the first edge cancels its return. This
forces equality on reversible triples. A reversible star suffices for
reconstruction from a root. No norm is involved.

The alternative model uses two nonnegative directional counts and swaps them
on reversal. Its sum is a metric in integer ticks. A detour through 2 on the
way from 0 to 1 gives strict composition. This is a product of known directed
distances. The pilot does not establish mathematical novelty. The theorem
`interval_certificate` bounds the error of a pair of estimated intervals by
the sum of the ceiling half-widths of the two observed brackets. It assumes a
common ordered clock. Lean checks these statements, not the Python runtime.

## Measured results

120 point clouds, 20 seeds per cell. Reported errors are median relative L2
losses, including loss 1 on disconnected draws. Scoring fits a global scale
for ordinal and binary observations. Reported gains are paired median
control loss minus proximity loss at 35% density.

| Dimension | N | Ranks | 10% | 20% | 35% | 50% | 100% | Label gain | Random gain |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 32 | .1335 | 1 | 1 | .1127 | .1259 | .7769 | .6274 | .6406 |
| 1 | 64 | .1452 | 1 | .0714 | .0707 | .0899 | .9009 | .6664 | .6754 |
| 2 | 32 | .0638 | 1 | .3386 | .1531 | .1464 | .6595 | .4308 | .4358 |
| 2 | 64 | .0739 | 1 | .1190 | .1011 | .1179 | .7460 | .4774 | .4817 |
| 3 | 32 | .0586 | 1 | .2626 | .1582 | .1559 | .5933 | .3298 | .3197 |
| 3 | 64 | .0493 | .2968 | .1407 | .1175 | .1220 | .6193 | .3627 | .3621 |

Maximum errors for signed offsets and full distances were 8.52e-17 and
1.23e-15 or less. All six cells beat both nulls at 35%. **None** showed
monotone improvement. Complete proximity erases all differences in hop count.
For instance the lines (0,1,3) and (0,1,4) have identical full connectivity
at radius 4 and the same distance ranking but different shapes. Eigenvectors
in a degenerate eigenspace can vary across LAPACK builds.

640 real local socket exchanges produced 20,160 within-block pairs. Median
relative error was 0.004068 across ten blocks against 0.807127 under label
permutation. The worst block reached 0.05902. The largest absolute error was
138,289 ns. All pair errors satisfied their bounds. These pairs share endpoints
and are not independent replications. This measures timing on one virtualized
Linux host, with a receiver-side check on the same clock. Spatial ranging and
inter-device synchronization have not been tested. No physical parameter or
distinguishing physical prediction follows from these observations.

## Reproduction

From the repository root with Python 3.12.14, NumPy 1.26.4, and the sibling
Balansis checkout at `051c84bb0a206d5358d7e4de706ed6aecd4690fe`
(local, including the native package), use a fresh virtual environment.
Timing acquisition requires Linux and CLOCK_MONOTONIC_RAW. Use a fresh output
directory, never overwrite the evidence.

```sh
python -m pip install ../Balansis ../Balansis/native 'numpy==1.26.4' -e './modeling[test]'
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
(cd papers/notes/recovery && sha256sum -c SHA256SUMS)
lean +leanprover/lean4:v4.28.0 papers/notes/lean/UWTOrderCollapse.lean
lean +leanprover/lean4:v4.28.0 papers/notes/lean/UWTRecovery.lean
python -m pytest -q modeling
out=$(mktemp -d)
python -m uwt_modeling.recovery_experiment replay --input papers/notes/recovery/timing.json --out "$out/replay.json"
python -m uwt_modeling.recovery_experiment geometry --out "$out/geometry.json"
python -m uwt_modeling.recovery_experiment timing --out "$out/timing.json"
```

The replay command rejects bracket errors and mismatches with recorded
statistics. Fresh timing data vary with scheduling. The initial baseline
passed 94 tests and the added recovery suite passed 11 tests independently.
