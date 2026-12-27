# Does resolving the reflection improve a noisy range estimate?

**In the exact diagnostic an out-of-plane observation resolved the
missing distance at all 36 main positions, up from 0 with a repeat.
With measured UWB data it did not reduce average error.** At 20 samples
per arm the extra anchor gave 64.85 cm mean absolute error. Repeating
five measurements at one original anchor gave 64.67 cm. The simple
median in the extra arm gave 261.69 cm. The prespecified 5% improvement
against both controls was missed. The small average difference is not
evidence of superiority for either geometry-based policy.

## Paired test

[Protocol](protocol.md) committed as 4abaf23 before scoring. The code
at 6df8181 includes handling for both CSV header variants documented
in [Klemen Bregar, Zenodo 8280736](https://zenodo.org/records/8280736)
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). This is
a new source for UWT with known radio-to-anchor correspondence.
We selected twelve locations per environment by hashing folder names.
The held-out reference was calculated from the measured tag and A8
coordinates. A8 radio measurements never entered the computation.

The same three sets of five samples were used in both arms. The last
five samples either refine one range or choose a reflection. The extra
measurement does not refit the entire position. Points on a path share
a room and hardware. Do not treat them as independent campaigns.

| Room | Positions | Extra MAE cm | Repeat MAE cm | Extra-arm median MAE cm | Extra wins / ties / losses |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | 12 | 25.45 | 25.81 | 147.98 | 5 / 3 / 4 |
| 2 | 12 | 68.90 | 68.56 | 351.28 | 6 / 1 / 5 |
| 3 | 12 | 100.21 | 99.63 | 285.80 | 4 / 0 / 8 |
| Main | 36 | 64.85 | 64.67 | 261.69 | 15 / 4 / 17 |
| 1, coplanar control | 12 | 39.76 | 39.45 | 162.58 | 3 / 4 / 5 |

No positions were excluded. In the coplanar room the target distance
is invariant under reflection, giving 12 unique answers in both exact
arms. The other rooms did need the fourth range to choose between
reflections. This exact geometry result does not guarantee low radio
error. A useful next comparison would fit all four ranges jointly
under the same 20-sample budget, with the present rule as control.

## Reproduction

Use the environment of the [previous study](../link-removal/README.md)
with NumPy 1.26.4 and the public data_set.zip. In the laboratory we read
the central directory and the 384 selected members by HTTP byte range,
verified every CRC against that directory and saved member SHA-256 values
in [report.json](report.json). We did not download the whole archive
or verify its whole-file MD5. To reproduce from the complete archive,
set ARCHIVE to its path and run from the repository root.

```sh
set -eu
work=$(mktemp -d)
export PYTHONPATH="$PWD/modeling/src" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -m pytest -q modeling
python -m uwt_modeling.anchor_budget "$work/data" --archive "$ARCHIVE" --out "$work/report.json"
cmp "$work/report.json" papers/notes/anchor-budget/report.json
```

The report contains errors in metres and exact-geometry indicators.
The independent coordinate reflection check runs for every position.
Floating-point results can differ in the last digits across LAPACK builds.
The 169 modeling tests passed. No raw radio files are included.
