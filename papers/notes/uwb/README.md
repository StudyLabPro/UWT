# Indoor UWB range recovery · held-out result

**The tenth-percentile estimator failed its prespecified comparison.**
With equal weight per held-out scenario, the mean absolute error of the
estimated range multiset was 7.70 cm, against 6.17 cm for the per-radio
median. The required improvement was 5%. The observed change was a 24.79%
increase in error. Five of the six held-out scenarios favored the median.

The [internal protocol](protocol.md) was committed at
`4fd416432f119d6f8487a3f834abe0cee859ee1d` before scoring. It is a local
design record without independent registration. No parameters were fitted.
The data source is [A. Moragrega, CTTC, 2022, v2, Zenodo](https://doi.org/10.5281/zenodo.5996710),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We converted
centimetres to metres, grouped the recorded DWM1001 ranges by radio within
each static capture, and computed the following summaries. No source
measurements or surveyed coordinates are bundled.

| Scenario | Split | Files | 10th percentile | Median | Mean | Shuffled |
|---|---|---:|---:|---:|---:|---:|
| A1 | Development | 10 | 27.97 | 32.44 | 32.30 | 59.04 |
| A3 | Development | 5 | 34.42 | 39.42 | 39.40 | 41.14 |
| A2 | Held out | 7 | 16.39 | 16.96 | 16.97 | 68.27 |
| A4 | Held out | 4 | 4.76 | 3.38 | 3.32 | 63.31 |
| B | Held out | 12 | 8.34 | 5.07 | 5.17 | 65.11 |
| C1 | Held out | 8 | 4.04 | 2.51 | 2.64 | 63.05 |
| C2 | Held out | 7 | 4.30 | 2.61 | 2.60 | 65.12 |
| D | Held out | 9 | 8.35 | 6.48 | 6.50 | 64.07 |
| Held-out macro MAE (cm) | | 47 | **7.70** | **6.17** | **6.20** | **64.82** |

All 62 files were covered. The 361,248 range samples include 294,051 held
out. No samples failed the finite-positive rule. The shuffled control
destroys sample-to-radio associations within a capture before aggregation.
Its high error shows that the grouping carries signal. It provides no
evidence of a benefit over the median.

## Interpretation limits

The estimator receives only per-radio range series. All predictions are
fixed before opening the coordinate workbook. The scorer derives reference
ranges from total-station coordinates, tripod height and the wall layouts
in the source README. Because there is no explicit mapping from radio IDs to
wall labels, matching sorted lists gives the smallest possible absolute
error across assignments. It can hide misidentified links. The reported
error applies to a **multiset of distances**, without tag position recovery
or testing an online tracker.

The source has a single lab, one fixed tag position, shared hardware, repeated
layouts and correlated samples. A2 and C1 share a layout, as do A4 and C2.
A1 and A3 have three anchors, all held-out scenarios have four. Generalization
to another device, layout or moving tag is unknown. The result evaluates
a range estimator. It does not distinguish a physical theory. A subsequent
independent localization test needs a verified radio-to-anchor table and
multiple unseen, surveyed tag positions.

## Reproduce locally

Linux with libarchive and RAR5 support is required. We used libarchive
3.8.5 and Python 3.12.14. Run from the UWT repository root. No GPU or
external compute service is needed. The script reads only the files in
[SHA256SUMS](SHA256SUMS). Downloads are optional and any checksum mismatch
stops evaluation. The standalone script needs no Balansis checkout.

```sh
work=$(mktemp -d)
python3.12 -m venv "$work/venv"
. "$work/venv/bin/activate"
python -m pip install numpy==1.26.4 libarchive-c==5.3 openpyxl==3.1.5
export OPENBLAS_NUM_THREADS=1
python modeling/src/uwt_modeling/uwb.py "$work/data" --download --out "$work/report.json"
python modeling/src/uwt_modeling/uwb.py "$work/data" --out "$work/replay.json"
cmp "$work/report.json" "$work/replay.json"
sha256sum "$work/report.json"
```

The two local runs gave byte-identical reports with SHA-256
`373d8d7efa2f9512db1fef2c90ddf5145f6ff1695dd1b9d54258d75f57f528f1`.
The [input manifest](SHA256SUMS) has SHA-256
`f47308539c6d0ae9434defdebdf99232131e735789e6ab0fa52d89fd21fecee5`.
The report includes per-file error summaries in metres. The process can
succeed while the hypothesis fails. Check `summary.passed`.

With the [modelling development environment](../recovery/README.md)
installed, run `python -m pytest -q modeling/tests/test_uwb.py`. These
checks cover the split, exclusion of tag coordinates and quality scores,
invalid ranges, multiplicity, averaging order, missing radios, shuffled
replicates, macro weighting and file integrity.
