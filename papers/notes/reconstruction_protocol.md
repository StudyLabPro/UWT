# Distance from relations · protocol 1

Frozen before numerical runs. This is an internal design record, without external registration. The target is recovery of *labelled pair distances*, with no coordinate alignment required. There is no claim of priority for distance geometry, classical multidimensional scaling (MDS), or localization by hop count.

## Geometry experiment

Use NumPy PCG64, independently seeded by [seed, dimension, size], seeds 0 through 19, dimensions 1, 2, 3 and sizes 32 and 64. Draw uniform independent coordinates in a unit cube. Labelled Euclidean distances are held by the scorer. Test four information levels on each draw.

1. Signed displacements from one root to all vertices. Take lengths after reconstructing positions in the root frame.
2. All distances, passed through classical MDS in the true dimension.
3. Only the global ordering of pair distances. Use MDS on normalized midranks as a simple ordinal baseline. Independent scale is unavailable.
4. Binary proximity at each of the 10th, 20th, 35th, 50th and 100th percentiles of off-diagonal distances, inclusive. Use hop-count shortest paths and classical MDS. Compare a uniformly permuted labelling of this graph and a uniformly sampled simple graph of the **same edge count**. Generate controls independently by [seed, dimension, size, percentile, control index]. For the complete graph all pairs have identical observations and the leading eigenspace is degenerate.

Score upper triangles by relative L2 error. Use physical scale for levels 1 and 2. For levels 3 and 4 also return the oracle scale factor minimizing squared distance error, and use the resulting shape error as the primary measure. This gives uncertain-scale methods a favorable evaluation. Disconnected graphs fail full recovery and receive loss 1 in the unconditional summaries. Also report connection rates and conditional medians. Never discard a draw to improve the comparison.

Numerical acceptance requires maximum relative error below 1e-10 in both full-information controls. For each dimension and size compare the 35% graph with both controls using median paired loss improvements. Positive medians for both are evidence of a usable signal. Separately report whether median losses are nonincreasing over the entire density grid. Failure of monotonicity is a result to examine, especially at saturation. No post hoc choice of an optimal density, no inference to all point clouds. Per-draw records, fixed seeds and summary statistics are required.

## Direct timing experiment

One Linux host, two processes, Unix-domain socket pair, shared CLOCK_MONOTONIC_RAW. For 10 blocks of 64 exchanges, timestamp immediately before request and after reply at the sender. The receiver timestamps the request before replying. Record integer nanoseconds after a common offset. Use no simulated delays. There is no time-server traffic. A timeout, framing error or a receiver timestamp outside the sender bracket invalidates the run.

Estimate each event by the integer midpoint of its enclosing bracket. Feed signed differences of successive midpoints to the reconstruction. Keep receiver stamps out of estimation. Compare all reconstructed time intervals with receiver intervals and a randomly relabelled receiver control (PCG64 seed = block index). Report per-block relative L2 errors, round-trip quantiles, maximum absolute error and count of violations of the sum of the two endpoint radii, with radius the ceiling of half the round trip. Acceptance requires zero violations and lower median error than the control. Replay must recompute all metrics directly from the raw records.

This tests uncertainty propagation on actual interprocess exchanges under a shared clock. It cannot establish synchronization across instruments, spatial ranging, the emergence of time or an alternative to standard physics. Machine load, virtualization and scheduling can affect the numerical result. No absolute speed threshold is specified.
