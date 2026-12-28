# UWT · Meeting in space · Preliminary protocol

Internal design frozen before running either panel. The first-stage external
reviews remain outstanding. This is an engineering and numerical check under
explicit Euclidean assumptions. It is not a safety assessment or flight trial.

## A · Closest approach

Take two rigid spheres with nonnegative fixed radii and independent linear
centre trajectories in metres over eight seconds. Minimise simultaneous
centre distance on the closed time window. Report both positions, their
midpoint, time and signed clearance (distance minus the sum of radii).
Negative clearance means overlap. For constant relative displacement report
the first time and flag that all times minimise distance. Separately minimise
distance after orthographic projection onto XY. A projected overlap or touch
with strictly positive minimum 3D clearance is only an apparent encounter.

Use NumPy PCG64 seed 2026122203 and dyadic input on a 1/16 m grid. Generate
256 pairs per group, for 1,024 pairs. Use radii from 1/16 to 8/16 m.

- Arbitrary pairs with independent endpoints in the cube [−8, 8] m.
- Paths meeting on screen midway but separated by a fixed 2 m along Z.
- Paths with centres coinciding midway in all three dimensions.
- Parallel motion with constant relative position along X. Half touch
  exactly and the others clear by 1/2 m.

Compute the 2D and 3D minima separately. Compare with a rational control
fitting a quadratic through squared distances at the start, midpoint and
end. Use the rational squared distance for contact decisions. Repeat in a
frame with time offset 1024 s, spatial offset (8192, −16384, 32768) m,
shared velocity (1/2, −1, 1/4) m/s and a quarter turn around Z. Transform
the event back before comparing place and time. Require agreement on all
contact and non-uniqueness flags plus absolute errors below 1e−8 m or s
on all scalar metrics and position components. Include an explicit
projected crossing separated in space and a one-body displacement control.

## B · Choosing one additional labelled observation

Use the ten surveyed wall positions and the fixed tag from
[Ana Moragrega, CTTC, 2022, v2](https://doi.org/10.5281/zenodo.5996710)
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Verify the workbook against the [earlier manifest](../uwb/SHA256SUMS).
The wall names label the simulated ranges. No undocumented radio mapping
or measured mobile trajectories are assumed.

Enumerate all triples of walls. Omit collinear triples (cross-product norm
below 1e−8 m²), count them and report the restricted scope. For every other
triple hide each remaining wall in turn. Use exact labelled ranges to
the initial three anchors to reconstruct two possible positions by
trilateration. From the six remaining walls choose one additional reading.
The directed policy selects the greatest absolute distance from the
triple's plane, breaking ties by sorted wall ID. Compute the expectation
of uniform random choice by averaging the six single-reading outcomes.
Neither policy uses the hidden range or tag position to select the wall.

Use bounded errors of 0, 2 and 10 cm on the additional reading only.
At nonzero bounds use the five equiprobable error fractions −1, −1/2, 0,
1/2 and 1, identical for both policies. Keep each candidate whose predicted
reading agrees within the error bound plus 1e−8 m. Fail on empty sets or
loss of the true position. Report the midpoint of the remaining hidden
ranges and the fraction of cases with two distinct surviving positions
(separation over 1e−7 m). Average absolute errors over noise values,
candidate walls for the random control and all triple/hidden-wall masks,
equally weighted within each level. Record the no-query control.

Primary comparison at 2 cm. Require strictly lower mean absolute error on
the hidden range and strictly fewer ambiguous cases than uniform choice.
Report the other bounds separately even if the decision fails. The masks
reuse one static geometry. They are dependent and do not establish
performance for unlabelled radios, moving sensors or uncertain initial
ranges. Do not infer a safety guarantee or transfer the simulated bounds
to live measurements.
