# UWT · One more link missing

Internal design fixed before this sweep. Reuse the [stage-two](../incomplete/README.md)
CTTC panel and [input manifest](../uwb/SHA256SUMS) from
[Ana Moragrega, CTTC, 2022, v2](https://doi.org/10.5281/zenodo.5996710),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No new field data.
Reproduce the stage-two scores first, including both MDS controls.

## Exact labelled geometry

For each of four distinct layouts, label four anchors and one tag. Withhold
one of the four tag distances XY. The property under test is **uniqueness of
the missing distance across all Euclidean realisations in three dimensions**.
The tag position itself need not be unique. Test each of the nine remaining
distances as a second deletion on its own. This gives 16 original masks
and 144 paired one-link losses. Count losses by incidence to X or Y and
by disjoint endpoints. Use the workbook's numerical values to 0.0001 m,
rejecting a discrepancy above 1e-12 m. This removes floating representation
noise. Use exact rational squared distances for the uniqueness decisions.
The tolerance does not model physical measurement error.

Pass only the retained distances to the solver. Before additional deletion,
use reflection in the common plane, or rotation around a line for collinear
anchors. After a deletion incident to X or Y, determine extrema by rotating
around the two remaining common anchors. For a disjoint deletion UV,
intersect the two feasible intervals about the axes ZU and ZV, where Z
is the fifth vertex. Prove the construction is sufficient. Report extrema,
uniqueness and midpoint error per mask. For every loss of uniqueness give
two distinct feasible distances. Check endpoints by an independent distance
matrix test on maximal fully specified subsets after filling XY. Require
that every original target remains feasible and ranges never narrow.

Summarise mean and maximum width, unique counts, and mean absolute error
(MAE) of the midpoint by mask type. Compare stage-two projection predictions
within 1e-6 m to account for numerical rank and square root errors. A narrower
interval measures identification. It does not guarantee smaller point error
on each particular target.

## Unlabelled measurements

For each stage-two hidden radio, remove in turn each of the other three
streams. Score all 564 cases. Recovering a radio median is a different task
from proving uniqueness. The six surveyed inter-anchor distances remain
known. The tag coordinates are excluded. Enumerate the 24 assignments of
two observed medians, the target and the omitted stream to four anchors.
Enforce the triangle inequality by minimum Euclidean adjustment of the
two observed medians. Keep assignments with RMS discrepancy within 1e-9 m
of the best. For each retained assignment take the midpoint between the
rotation extrema of the missing range. Take the median of these midpoints.
Compare with the median of the same two observed values without a map.

Average absolute errors within each capture, then within each held-out
scenario, then equally across six scenarios. Report every scenario and the
fraction of masks with tied assignments. The mapped rule must have at least
5% lower macro MAE than the no-map rule to recommend it here. Comparisons
use the same fixed tag and dependent masks. They describe this panel only.
