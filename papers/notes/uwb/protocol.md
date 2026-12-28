# UWB pilot 1 · fixed design

Internal protocol recorded before computing the score. The source is
[Ana Moragrega, CTTC, Zenodo v2](https://doi.org/10.5281/zenodo.5996710),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The README, table
schema and sample lines from A1 were inspected to define the task.

## Question and split

For a static DWM1001 tag, do low-tail observations recover the multiset of
tag-to-anchor distances more accurately than the per-radio median? Excess
path length could bias observed ranges upward. A low quantile could also
amplify negative noise. This is an empirical comparison of range estimators.

Reserve A1 and A3 (three radios) as development captures. All four-radio
captures in A2, A4, B, C1, C2 and D are held out together. This keeps
identical layouts A2/C1 and A4/C2 on the same side. One lab, fixed FLOOR7
tag position, reused anchors, and overlapping dates limit generalization.
No training, scenario-dependent parameters, supervised calibration, random
row split or use of the built-in position and quality outputs.

## Measurements and scoring

1. Use all 62 RAR files, checked against Zenodo. Within each file group
   finite positive ranges in metres by radio ID. Record rejected samples.
   Report missing or extra radios as failed captures. Do not correct
   outliers by reference to known distances.
2. For each radio predict its tenth percentile (linear interpolation) from
   the complete static recording. Compare the median and mean on exactly
   the same ranges. As a negative control pool the samples and permute
   their assignment to radios while preserving group sizes. Average the
   tenth-percentile loss over 20 permutations with NumPy PCG64 seeded by
   the zero-based capture index in lexicographic filename order.
3. Only the scorer reads the spreadsheet, taking FLOOR7 plus the tripod
   height as tag position. Use Euclidean slant ranges from the walls in
   figures 2–5 of the README. The record does not provide a radio-to-wall
   key. Compare **sorted** estimated and reference multisets, including
   multiplicities. Mean absolute difference in metres is the minimum
   assignment MAE and can underestimate the error on labelled links.
   A within-file permutation of whole IDs would not change this score.
4. Average MAE over files per scenario, then equally across the six held-out
   scenarios. Show development separately, without using it for tuning.
   Require full capture coverage, at least 5% lower held-out macro MAE
   than the median and a lower macro MAE than the shuffled control. Report
   every held-out scenario even on failure. No claim about independent
   replications, the accuracy of a positioning engine, or new physics.
