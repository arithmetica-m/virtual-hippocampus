# Was each experiment able to answer its question?

Every counted inhibition run checked against a manifest of what it was supposed to be. The checks are in `ame/validity.py`; what each one caught historically is in [validity_regression.md](validity_regression.md).

**PASS**, **WARN** and **FAIL** mean different things and are not collapsed. A WARN is unusual but possibly legitimate - a model of memory damage is supposed to produce strange numbers, and promoting every oddity to a failure would make the checker useless. A FAIL means the condition cannot support the comparison asked of it.

Three things this report does not run together. An experiment **passing its structural checks** means only that it ran the way it said it would. Being **able to answer its question** needs more: a design that could in principle separate the answers. And a **conclusion being supported** needs more again: the answer coming out one way rather than the other. The similarity-displacement run below passes every check here and its conclusion is still unsupported, because the result was null. Nothing on this page is evidence for a finding.

One limitation, stated plainly: these manifests were written **after** the runs. A manifest written beforehand is a pre-registration and can catch what the author did not think to look for; one written afterwards can only catch what they did. Future experiments commit the manifest with the rules, before the first counted simulation.

## original inhibition run (141-152)

| check | result | detail |
|---|---|---|
| the `dg` perturbation damaged memory at least once | **FAIL** | damaged at 0 of 5 levels tested by at least 0.050 and beyond 2 SE, strongest -0.015 ± 0.014 - a family that never damages memory cannot test a claim about damage, and a conclusion drawn inside it is undefined |
| the `dg` effect is not mostly present without learning | **FAIL** | at 70% the circuit that stored nothing shows +0.025 of the +0.027 effect (92%) |
| no circuit in a pathological state | WARN | worst 157.6x the healthy rate, at ca3@0.9 in the `same` window; 12 of 744 measurements above 10x - a seizure-like circuit can be a real consequence of the manipulation, so this warns rather than fails, but a verdict resting on it must say so |
| every declared condition was run | PASS | all 264 present |
| no condition run twice | PASS | no duplicates |
| nothing ran that was not declared | PASS | records match the manifest exactly |
| one commit across all records | PASS | all at 0bb3b6c |
| records carry the commit the manifest declares | PASS | declared 0bb3b6c, found ['0bb3b6c'] |
| each circuit was built identically everywhere it appears | PASS | 12 circuits, one code each |
| `own` recorded everywhere | PASS | present in every record |
| `pair_margin` recorded everywhere | PASS | present in every record |
| `right_d` recorded everywhere | PASS | present in every record |
| `right_s` recorded everywhere | PASS | present in every record |
| `ca3_hz` recorded everywhere | PASS | present in every record |
| `learn_ca3_hz` recorded everywhere | PASS | present in every record |
| the healthy control actually stored memories | PASS | learning gain +0.244 ± 0.015 on `own` |
| the `ca3` perturbation damaged memory at least once | PASS | damaged at 2 of 5 levels tested by at least 0.050 and beyond 2 SE, strongest -0.232 ± 0.018 |
| the circuit was rested long enough before recall | PASS | rested 15000 ms against 15000 ms needed (10 x the slowest process) |
| no adaptation left over when recall began | PASS | largest residual 0.00e+00 |
| no silent circuits carrying the result | PASS | 0 of 264 records have ca3_hz = 0 |
| every condition has at least 12 circuits | PASS | 22 conditions, 12 circuits at least |
| the same circuits appear in every condition | PASS | all conditions matched on circuits |

19 passed, 1 warned, 2 failed.

## architecture / frozen

| check | result | detail |
|---|---|---|
| no circuit in a pathological state | WARN | worst 203.5x the healthy rate, at ca3@0.9 in the `same` window; 12 of 504 measurements above 10x - a seizure-like circuit can be a real consequence of the manipulation, so this warns rather than fails, but a verdict resting on it must say so |
| every declared condition was run | PASS | all 144 present |
| no condition run twice | PASS | no duplicates |
| nothing ran that was not declared | PASS | records match the manifest exactly |
| one commit across all records | PASS | all at 258dc50 |
| records carry the commit the manifest declares | PASS | declared 258dc50, found ['258dc50'] |
| each circuit was built identically everywhere it appears | PASS | 12 circuits, one code each |
| `own` recorded everywhere | PASS | present in every record |
| `pair_margin` recorded everywhere | PASS | present in every record |
| `right_d` recorded everywhere | PASS | present in every record |
| `right_s` recorded everywhere | PASS | present in every record |
| `ca3_hz` recorded everywhere | PASS | present in every record |
| `learn_ca3_hz` recorded everywhere | PASS | present in every record |
| the healthy control actually stored memories | PASS | learning gain +0.229 ± 0.025 on `own` |
| the `ca3` perturbation damaged memory at least once | PASS | damaged at 3 of 5 levels tested by at least 0.050 and beyond 2 SE, strongest -0.224 ± 0.020 |
| the `ca3` effect is not mostly present without learning | PASS | at 50% the circuit that stored nothing shows +0.000 of the -0.064 effect (-0%) |
| the circuit was rested long enough before recall | PASS | rested 15000 ms against 15000 ms needed (10 x the slowest process) |
| no adaptation left over when recall began | PASS | largest residual 0.00e+00 |
| no silent circuits carrying the result | PASS | 0 of 144 records have ca3_hz = 0 |
| every condition has at least 12 circuits | PASS | 12 conditions, 12 circuits at least |
| the same circuits appear in every condition | PASS | all conditions matched on circuits |

20 passed, 1 warned, 0 failed.

## architecture / mossy

| check | result | detail |
|---|---|---|
| no circuit in a pathological state | WARN | worst 148.1x the healthy rate, at ca3@0.9 in the `same` window; 12 of 504 measurements above 10x - a seizure-like circuit can be a real consequence of the manipulation, so this warns rather than fails, but a verdict resting on it must say so |
| every declared condition was run | PASS | all 144 present |
| no condition run twice | PASS | no duplicates |
| nothing ran that was not declared | PASS | records match the manifest exactly |
| one commit across all records | PASS | all at 258dc50 |
| records carry the commit the manifest declares | PASS | declared 258dc50, found ['258dc50'] |
| each circuit was built identically everywhere it appears | PASS | 12 circuits, one code each |
| `own` recorded everywhere | PASS | present in every record |
| `pair_margin` recorded everywhere | PASS | present in every record |
| `right_d` recorded everywhere | PASS | present in every record |
| `right_s` recorded everywhere | PASS | present in every record |
| `ca3_hz` recorded everywhere | PASS | present in every record |
| `learn_ca3_hz` recorded everywhere | PASS | present in every record |
| the healthy control actually stored memories | PASS | learning gain +0.177 ± 0.014 on `own` |
| the `ca3` perturbation damaged memory at least once | PASS | damaged at 2 of 5 levels tested by at least 0.050 and beyond 2 SE, strongest -0.239 ± 0.017 |
| the `ca3` effect is not mostly present without learning | PASS | at 50% the circuit that stored nothing shows +0.000 of the -0.049 effect (-0%) |
| the circuit was rested long enough before recall | PASS | rested 15000 ms against 15000 ms needed (10 x the slowest process) |
| no adaptation left over when recall began | PASS | largest residual 0.00e+00 |
| no silent circuits carrying the result | PASS | 0 of 144 records have ca3_hz = 0 |
| every condition has at least 12 circuits | PASS | 12 conditions, 12 circuits at least |
| the same circuits appear in every condition | PASS | all conditions matched on circuits |

20 passed, 1 warned, 0 failed.

## architecture / recur

| check | result | detail |
|---|---|---|
| no circuit in a pathological state | WARN | worst 167.0x the healthy rate, at ca3@0.9 in the `same` window; 12 of 504 measurements above 10x - a seizure-like circuit can be a real consequence of the manipulation, so this warns rather than fails, but a verdict resting on it must say so |
| every declared condition was run | PASS | all 144 present |
| no condition run twice | PASS | no duplicates |
| nothing ran that was not declared | PASS | records match the manifest exactly |
| one commit across all records | PASS | all at 258dc50 |
| records carry the commit the manifest declares | PASS | declared 258dc50, found ['258dc50'] |
| each circuit was built identically everywhere it appears | PASS | 12 circuits, one code each |
| `own` recorded everywhere | PASS | present in every record |
| `pair_margin` recorded everywhere | PASS | present in every record |
| `right_d` recorded everywhere | PASS | present in every record |
| `right_s` recorded everywhere | PASS | present in every record |
| `ca3_hz` recorded everywhere | PASS | present in every record |
| `learn_ca3_hz` recorded everywhere | PASS | present in every record |
| the healthy control actually stored memories | PASS | learning gain +0.182 ± 0.011 on `own` |
| the `ca3` perturbation damaged memory at least once | PASS | damaged at 2 of 5 levels tested by at least 0.050 and beyond 2 SE, strongest -0.148 ± 0.018 |
| the `ca3` effect is not mostly present without learning | PASS | at 90% the circuit that stored nothing shows +0.001 of the -0.199 effect (-1%) |
| the circuit was rested long enough before recall | PASS | rested 15000 ms against 15000 ms needed (10 x the slowest process) |
| no adaptation left over when recall began | PASS | largest residual 0.00e+00 |
| no silent circuits carrying the result | PASS | 0 of 144 records have ca3_hz = 0 |
| every condition has at least 12 circuits | PASS | 12 conditions, 12 circuits at least |
| the same circuits appear in every condition | PASS | all conditions matched on circuits |

20 passed, 1 warned, 0 failed.

## similarity displacement (protocol check)

| check | result | detail |
|---|---|---|
| every declared condition was run | PASS | all 12 present |
| no condition run twice | PASS | no duplicates |
| nothing ran that was not declared | PASS | records match the manifest exactly |
| one commit across all records | PASS | all at 910d21c |
| each circuit built the same memories in every condition of its arm | PASS | 6 circuit/arm pairs, one code each |
| the circuit was rested long enough before recall | PASS | rested 15000 ms against 15000 ms needed (10 x the slowest process) |
| every condition has at least 2 circuits | PASS | 6 conditions, 2 circuits at least |
| the same circuits appear in every condition | PASS | all conditions matched on circuits |

8 passed, 0 warned, 0 failed.

## similarity displacement

| check | result | detail |
|---|---|---|
| every declared condition was run | PASS | all 120 present |
| no condition run twice | PASS | no duplicates |
| nothing ran that was not declared | PASS | records match the manifest exactly |
| one commit across all records | PASS | all at 910d21c |
| each circuit built the same memories in every condition of its arm | PASS | 60 circuit/arm pairs, one code each |
| the circuit was rested long enough before recall | PASS | rested 15000 ms against 15000 ms needed (10 x the slowest process) |
| every condition has at least 20 circuits | PASS | 6 conditions, 20 circuits at least |
| the same circuits appear in every condition | PASS | all conditions matched on circuits |

8 passed, 0 warned, 0 failed.
