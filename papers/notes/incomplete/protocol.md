# UWT · One missing range in a 3D map

Internal design fixed before running these masks. The source and the outcome
of an earlier [UWB pilot](../uwb/README.md) are already known. No claim of a
new blind data collection or independent registration.

## Question

Given all six distances between four anchors and three distances from a
tag to the anchors, can a relation-based estimate improve on classical
multidimensional scaling (MDS) for the missing fourth distance?
The methods know the dimension 3 and work in metres. No fitted parameters,
coordinate features, global rescaling or correction using the answer.

## Two different targets

Use [Ana Moragrega, CTTC, 2022, v2](https://doi.org/10.5281/zenodo.5996710)
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with all
files checked against the [frozen manifest](../uwb/SHA256SUMS). Use the four
anchor layouts from A2, A4, B, C1, C2 and D in the earlier protocol. A1
and A3 have just three anchors and cannot supply this task.

1. Primary geometry check. Use the reference wall and tag positions to
   generate a labelled distance graph, then remove one tag edge before
   inference. Score each of the four edges once per distinct layout, for
   16 masks. A2/C1 and A4/C2 each share a layout. Average absolute error
   across edges, then equally across layouts. A strict reduction of at
   least 5% over **both** MDS controls with full coverage is the criterion
   for improvement on the surveyed geometry.
2. Measurement check. In each of the 47 four-radio static recordings, hide
   each entire radio in turn. Supply only the medians in metres of the
   three remaining radio streams and the inter-anchor distance graph.
   The target is the missing **radio median**, including its measurement
   errors. Compute it separately for scoring. No radio-to-wall key is
   documented. Enumerate all 24 assignments of the three visible radios
   to distinct wall anchors. For both methods keep the assignments with
   minimum RMS range residual on the three visible radios under the
   projection below (ties within 1e-9 m). Take each method's median
   prediction across these same ties. Also report the median of the
   visible radio medians, without a map. Average absolute error equally
   across masks per recording, recordings per scenario, then six scenarios.
   Require all 188 masks and at least 5% reduction over both MDS controls
   and over the no-map median for a claim on this measurement task.

## Fixed estimators

Use the three visible anchors as landmarks. Centre their squared distance
matrix to obtain its positive Gram eigenspace. Discard eigenvalues below
1e-12 of the largest. Project each of the tag and fourth anchor into
that span by differencing squared ranges. Recover each squared orthogonal
height by subtracting the squared projected norm and the mean squared
landmark norm from the mean squared range. Clip negative heights to zero
and count infeasible visible fits above 1e-8 m RMS. The two extremes pair
the unobserved components on the same or opposite sides. Predict the
midpoint of the two distances. It minimises worst absolute error between
the extremes. With exact data require the geometric truth to lie between
them within 1e-7 m. Report also the number of distinct extremes (>1e-7 m).

Classical MDS needs a complete matrix. Fill just the missing symmetric
pair, first with the shortest visible path, separately with the midpoint
between that upper bound and the maximum absolute difference over the
three shared landmarks. Apply the repository's classical MDS in 3D and
read off the missing entry. Also score the triangle midpoint itself.
Keep all cases even if noisy inputs violate triangle inequalities.

## Ambiguity and limitations

Save explicit 3D examples with identical observations but different hidden
ranges. Show that observing an extra off-plane landmark can distinguish
them. Reuse neither target to choose an assignment, estimator nor setting.
These are descriptive paired checks in one lab with a fixed tag. Repeated
recordings, masks and layouts share information. No statistical independence,
external generalisation or physical prediction is assumed. A favorable
measurement result would still need labelled validation at new positions.
