# UWT stage 12 · buy a fourth anchor reading or repeat one?

Local design fixed before computing predictions. The file layout, anchor
coordinates and one example input row were inspected for parsing.
The earlier CTTC panel is excluded. Use K. Bregar's dataset
[Zenodo 8280736](https://zenodo.org/records/8280736), CC BY 4.0,
data_set.zip (published MD5 030cce5aadeab7b1b3dbd6901a49bfc2).
Use central directory entries with CRC verification and record a SHA-256
for every selected member. Do not redistribute the measurements.

## Cases and budget

* In each of environments 0,1,2,3 take 12 different position folders
  with ch1_A1.csv, in ascending SHA-256 of the UTF-8 position folder name
  (just the x_y_z string). These sites are independent of CTTC. Points
  along a path in one room are dependent. Preserve omissions in the log.
* Use the first 10 rows from ch1_A1 through ch1_A8. Validate coordinates
  within the files and use the tag coordinates in these records (folder
  names can differ by a centimetre) solely to score and for the noiseless
  diagnostic. Keep LOS and NLOS. A missing required block, conflicting
  coordinates, or nonpositive/nonfinite input is a refusal for that pair.
* Hold out distance to A8, using Euclidean surveyed distance in metres.
  Never use its radio readings. From A1–A7 choose the largest area triangle
  by anchor coordinates, then the remaining anchor farthest from its
  plane. Resolve ties by first index. Environment 1 is a coplanar
  negative control. Keep it separate from the three main environments.
* Both arms spend 20 range samples. Start from medians of the first five
  samples at each of the three anchors. Either repeat five at the first
  triangle anchor (pool all ten there) or take five at the fourth anchor.
  Include a simple median of all 20 available readings in each arm.

## Prediction and assessment

Use the stage 2 range_extremes function. Repeat predicts the midpoint of
the two possible target distances. For the extra anchor, use the fourth
range to select the closer of its two projected predictions. Apply the
same reflection to the target if target and fourth anchor are on the same
side of the plane, otherwise reverse it. For a coplanar fourth anchor
or ties within 1e-6 m retain the midpoint. For noisy ranges this is a fit,
not a guarantee. Report MAE by room and equally averaged across the three
noncoplanar environments. Claim improvement only with complete coverage
and at least 5% lower MAE than both the repeat and the new arm's median.
Count per-position wins, ties and losses versus repeat. No fit to outcomes.

For an exact geometry diagnostic only, replace measurements with the
known distances. Count uniqueness of the hidden distance (answers agree
within 1e-6 m or fourth observation excludes one) and verify by reflecting
the tag explicitly. Do not infer measurement reliability from uniqueness.
No tuning or selection of environments after seeing performance.
