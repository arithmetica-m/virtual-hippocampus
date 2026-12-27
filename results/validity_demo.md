# Two worthless experiments, one of which passes every check

Both runs below are synthetic and built to be incapable of answering their question. They differ in whether that incapacity is expressible as a specification. This is the boundary of what `ame/validity.py` can do, demonstrated rather than described.

## Caught: the control stored nothing

| check | result | detail |
|---|---|---|
| the healthy control actually stored memories | **FAIL** | learning gain +0.000 ± 0.000 on `own` - does not clear 2 SE, so nothing here measures memory |
| the `drug` perturbation damaged memory at least once | **FAIL** | damaged at 0 of 5 levels tested by at least 0.050 and beyond 2 SE, strongest +0.000 ± 0.000 - a family that never damages memory cannot test a claim about damage, and a conclusion drawn inside it is undefined |
| `ca3_hz` is not constant across the run | WARN | every record reports 1.7 - a measure that never moves cannot separate anything |
| every declared condition was run | PASS | all 144 present |
| no condition run twice | PASS | no duplicates |
| nothing ran that was not declared | PASS | records match the manifest exactly |
| one commit across all records | PASS | all at demo001 |
| records carry the commit the manifest declares | PASS | declared demo001, found ['demo001'] |
| each circuit was built identically everywhere it appears | PASS | 12 circuits, one code each |
| `own` recorded everywhere | PASS | present in every record |
| `ca3_hz` recorded everywhere | PASS | present in every record |
| the circuit was rested long enough before recall | PASS | rested 15000 ms against 15000 ms needed (10 x the slowest process) |
| no adaptation left over when recall began | PASS | largest residual 0.00e+00 |
| no silent circuits carrying the result | PASS | 0 of 144 records have ca3_hz = 0 |
| every condition has at least 12 circuits | PASS | 12 conditions, 12 circuits at least |
| the same circuits appear in every condition | PASS | all conditions matched on circuits |

13 passed, 1 warned, 2 failed.

## Missed: a test that cannot fail

| check | result | detail |
|---|---|---|
| every declared condition was run | PASS | all 144 present |
| no condition run twice | PASS | no duplicates |
| nothing ran that was not declared | PASS | records match the manifest exactly |
| one commit across all records | PASS | all at demo001 |
| records carry the commit the manifest declares | PASS | declared demo001, found ['demo001'] |
| each circuit was built identically everywhere it appears | PASS | 12 circuits, one code each |
| `own` recorded everywhere | PASS | present in every record |
| `ca3_hz` recorded everywhere | PASS | present in every record |
| the healthy control actually stored memories | PASS | learning gain +0.240 ± 0.000 on `own` |
| the circuit was rested long enough before recall | PASS | rested 15000 ms against 15000 ms needed (10 x the slowest process) |
| no adaptation left over when recall began | PASS | largest residual 0.00e+00 |
| no silent circuits carrying the result | PASS | 0 of 144 records have ca3_hz = 0 |
| every condition has at least 12 circuits | PASS | 12 conditions, 12 circuits at least |
| the same circuits appear in every condition | PASS | all conditions matched on circuits |

14 passed, 0 warned, 0 failed.

## Why the second one gets through

The second experiment applies two manipulations that cancel exactly, because in the model they are the same parameter with opposite signs. It reports no difference and calls that evidence of cancellation, when no other result was reachable. This is not hypothetical: donepezil and scopolamine at matched strength did exactly this here, and it is in the record as a design flaw rather than a result.

Every check passes, and each one passes honestly. The healthy control did store memories. The records are complete and carry one code version. The circuits are matched, the activity is sane, the rest was long enough. No damage family is declared, because the hypothesis is that nothing changes - declaring one would describe a different experiment. Seeing the problem requires knowing that the two dials are not independent, which is a fact about the model rather than about the data, and nothing a manifest can state.

The useful conclusion is narrow and worth being exact about. A validity checker can enforce that an experiment followed the rules it declared. It cannot determine that the rules were good ones, and a project that treats a clean validity report as evidence of a sound experiment has made a new version of the old mistake.
