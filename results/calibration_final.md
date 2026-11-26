# Calibration, final result (freeze-v1, 2026-11-26)

The circuit is frozen at `results/frozen_setting.json`: a spiking hippocampus (EC → DG → CA3,
inhibition, NMDA-calcium learning, acetylcholine-gated learning, deep sleep with replay). No
cortex (rescope, spec change log 2026-11-24). Nothing below was tuned on the seeds it was
tested on: each test ran **once** on fresh seeds 51–56, with pass rules written beforehand.

## Building blocks

18 of 18 physiology checks pass (results/brain_cells.md), including the burst checks: one spike
does not strengthen a synapse (−0.10), a 3-spike burst does (+0.79), and burst learning still
needs both cells, NMDA and the right order. 7 of 7 unit tests pass.

## Tests on fresh seeds 51–56

| test | result | numbers | needed |
|---|---|---|---|
| C1 recall from half a cue | **pass** | right memory 85%; recall 0.58 vs 0.23 without learning (+0.35) | ≥ 80%, ≥ +0.15 |
| C2 similar memories kept apart | **pass** | DG lowers similarity 0.78 → 0.62 (+0.16); CA3 0.64 with DG vs 0.79 with DG bypassed | ≥ +0.10; lower with DG |
| C3 forgetting by interference | **pass** | first memories after 0 / 10 / 20 similar ones: 0.85 / 0.73 / 0.57 | drop ≥ 0.15, no rise |
| C4 sleep protects memories | **failed** (dry run 2026-11-24) | sleep − awake +0.00 | ≥ +0.10 |
| C5 cortex takes over | **failed** (two searches) | cortex alone after sleep +0.05 at best | ≥ +0.20 |

Sources: results/brain_week2.md (C1, C2), results/brain_week3.md (C3), logs freeze_c1c2.log and
freeze_c3.log.

## Notes, stated plainly

- **C1:** without learning, the half cue already picks the right memory 90% of the time (it
  shares input cells with it). What learning adds is completeness: recall of the whole stored
  pattern rises from 0.23 to 0.58. This was also seen in week 2.
- **C2:** the new "DG bypassed" control drove CA3 exactly as hard as DG did (5% of cells active
  in both), so the comparison is fair this time.
- **C3:** forgetting comes from similar memories competing, as in human word-list studies. Time
  alone forgets nothing in this model.
- **Sleep:** CA3 recall right after sleep was 0.93 vs 0.85 after the same time awake, but this
  advantage was gone after more learning (C4's failure). The "cortex" lines in brain_week3.md
  are 0.10 (chance) because the frozen circuit has no cortex; they carry no information.
- **C4/C5 failed**, most likely because one 10-second simulated sleep is far shorter than human
  consolidation (weeks of nights). The drug test that depends on sleep (D6) is therefore scored
  on hippocampal replay, "partial" at most.
