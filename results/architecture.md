# Does the CA3 storing result depend on this one wiring design?

Circuits 241-252, none of them used to tune anything. Commit `258dc50`. The experiment, the memories, the cues and the scoring are the same code as the original run; only the wiring differs. Each variant was brought to a matched healthy baseline first (results/architecture_tune.md) and frozen before this run.

The rule, fixed before any of this: the finding reproduces in a design if, at 3 of the 5 levels, weakening CA3 inhibition **while memories are stored** damages them beyond 2 SE, and weakening it **while they are recalled** does not. Every effect below already has its learning-off copy subtracted, which is the correction that withdrew an earlier result in this project.

## frozen - the design every result so far was produced on

Matched at x1: healthy completeness 0.399, pair margin 0.148.

| inhibition lost | weakened while storing | weakened while recalling | CA3 rate vs healthy |
|---|---|---|---|
| 10% | +0.002 ± 0.008 | +0.001 ± 0.003 | 1.13x |
| 30% | -0.016 ± 0.012 | -0.002 ± 0.006 | 1.45x |
| 50% | -0.058 ± 0.017 | +0.001 ± 0.007 | 1.92x |
| 70% | -0.142 ± 0.017 | +0.001 ± 0.008 | 2.65x HIGH |
| 90% | -0.224 ± 0.020 | -0.019 ± 0.016 | 3.42x HIGH |

Storing damaged beyond 2 SE at **4 of 5** levels; recall not damaged at **4 of 5**. **Reproduces** under the pre-registered rule.

## mossy - mossy-fibre fan-out halved: each CA3 cell hears half as many DG cells

Matched at x2.2: healthy completeness 0.446, pair margin 0.168.

| inhibition lost | weakened while storing | weakened while recalling | CA3 rate vs healthy |
|---|---|---|---|
| 10% | -0.005 ± 0.009 | -0.000 ± 0.003 | 1.07x |
| 30% | -0.018 ± 0.012 | +0.001 ± 0.006 | 1.25x |
| 50% | -0.046 ± 0.013 | -0.001 ± 0.009 | 1.47x |
| 70% | -0.106 ± 0.017 | -0.010 ± 0.011 | 1.72x |
| 90% | -0.239 ± 0.017 | -0.069 ± 0.036 | 2.63x HIGH |

Storing damaged beyond 2 SE at **4 of 5** levels; recall not damaged at **4 of 5**. **Reproduces** under the pre-registered rule.

## recur - CA3 recurrent density halved: half as many links for the loop to run on

Matched at x1.4: healthy completeness 0.386, pair margin 0.166.

| inhibition lost | weakened while storing | weakened while recalling | CA3 rate vs healthy |
|---|---|---|---|
| 10% | -0.003 ± 0.010 | +0.001 ± 0.003 | 1.08x |
| 30% | -0.002 ± 0.016 | -0.002 ± 0.008 | 1.30x |
| 50% | -0.017 ± 0.018 | -0.001 ± 0.008 | 1.75x |
| 70% | -0.054 ± 0.018 | -0.005 ± 0.009 | 2.55x HIGH |
| 90% | -0.148 ± 0.018 | -0.003 ± 0.010 | 3.80x HIGH |

Storing damaged beyond 2 SE at **2 of 5** levels; recall not damaged at **5 of 5**. **Does not reproduce** under the pre-registered rule.

## What this means

A finding that holds in every design is a property of the mechanism and may be described as one. A finding that fails in any design is a property of this circuit as much as of the mechanism, and every claim resting on it is restated as holding in one wiring scheme. Which assumption made the difference is then the result worth reporting, not a disappointment.
