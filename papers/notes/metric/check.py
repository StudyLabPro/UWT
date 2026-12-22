"""Export the frozen reading packet or check the formal reconstruction locally."""
import argparse
import hashlib
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVISION = "b71ca6ff8ee4b405b373246f18305e02d6659060"
SOURCE = "theory/unified_whole_theory_full.tex"
DIGEST = "eb7780c692990b786b57e81f7c9ec0d8d20c699a75e0c5bba9153d4b0adf6695"
RANGES = ((47, 61), (390, 445), (451, 569), (611, 648))
PROOF = HERE.parent / "lean" / "UWTMetric.lean"


def source_lines():
    data = subprocess.check_output(
        ["git", "--no-replace-objects", "show", f"{REVISION}:{SOURCE}"], cwd=HERE
    )
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Published source differs from the frozen revision")
    return data.decode("utf-8").splitlines()


def packet(lines):
    print((HERE / "protocol.md").read_text(encoding="utf-8"))
    for first, last in RANGES:
        print(f"## Строки {first}–{last}\n\n```tex")
        for i in range(first, last + 1):
            print(f"{i:4}  {lines[i - 1]}")
        print("```\n")
    print("## Разбор\n")
    for title in ("Неотрицательность", "Тождество неразличимых", "Симметрия", "Треугольник"):
        print(f"### {title}\n")
        print("| Строка | Посылки | Строки-основания | Правило | Вывод | Статус |")
        print("|---|---|---|---|---|---|\n| | | | | | |\n")
    print("### Контроль на трёх точках и открытые вопросы")


def check():
    # The printed dependency audit is checked separately from elaboration.
    result = subprocess.check_output(
        ["lean", "+leanprover/lean4:v4.28.0", "-DwarningAsError=true", str(PROOF)],
        cwd=HERE, text=True, stderr=subprocess.STDOUT,
    )
    print(result, end="")
    lines = set(result.splitlines())
    for name in ("nonnegative", "separation", "symmetry", "triangle"):
        if f"'UWTMetric.{name}' does not depend on any axioms" not in lines:
            raise ValueError(f"Missing or unverified generic theorem {name}")
    for name in ("metric", "shift", "control"):
        prefix = f"'UWTMetric.Line.{name}' "
        entry, = (line for line in lines if line.startswith(prefix))
        audit = entry.removeprefix(prefix)
        if audit == "does not depend on any axioms":
            continue
        if not audit.startswith("depends on axioms: [") or not audit.endswith("]"):
            raise ValueError(entry)
        axioms = set(audit.split("[", 1)[1][:-1].split(", "))
        if axioms - {"propext", "Classical.choice", "Quot.sound"}:
            raise ValueError(entry)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packet", action="store_true", help="emit review text without the formal solution")
    args = parser.parse_args()
    source = source_lines()
    if args.packet:
        packet(source)
    else:
        try:
            check()
        except subprocess.CalledProcessError as error:
            raise SystemExit(error.output) from error
