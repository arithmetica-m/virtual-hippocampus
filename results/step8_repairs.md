# Step 8 -- repairs as engineering trade-offs (iteration 2)

Iteration 1 (results/step8_repairs_iter1.md) failed the specification; the changes and reasons are logged in docs/damage_repair_plan.md. Verification uses fresh lives.
Specification and predictions P9-P12 fixed beforehand (docs/damage_repair_plan.md).
Interference iota = 0.1. Damage d = 0.75 on day 240. Metrics from the damage day on.
`stale` = answers a once-true older value. Costs: extra stored items (average), self-tests per day.

## A. Each repair alone -- consolidation kappa = 0.0115

| repair | overall | important | current | stale | extra_items | rehearsals_per_day |
|---|---|---|---|---|---|---|
| no repair | 0.881 | 0.851 | 0.888 | 0.108 | 0.0 | 0.0 |
| R1 prioritised replay | 0.876 | 0.874 | 0.888 | 0.108 | 0.0 | 0.0 |
| R2 spaced practice, top 10% | 0.884 | 0.851 | 0.891 | 0.105 | 0.0 | 0.9 |
| R2 spaced practice, top 25% | 0.884 | 0.853 | 0.891 | 0.105 | 0.0 | 1.3 |
| R2 spaced practice, top 50% | 0.885 | 0.853 | 0.891 | 0.105 | 0.0 | 2.1 |
| R2 spaced practice, all | 0.885 | 0.853 | 0.891 | 0.105 | 0.0 | 3.3 |
| R3 schema speed-up x2 | 0.905 | 0.888 | 0.911 | 0.083 | 0.0 | 0.0 |
| R3 schema speed-up x4 | 0.927 | 0.928 | 0.932 | 0.062 | 0.0 | 0.0 |
| R4 notebook, 5 slots | 0.901 | 0.851 | 0.931 | 0.064 | 5.0 | 0.0 |
| R4 notebook, 10 slots | 0.916 | 0.851 | 0.962 | 0.030 | 10.0 | 0.0 |
| R4 notebook, 20 slots | 0.933 | 0.903 | 0.980 | 0.012 | 20.0 | 0.0 |
| R5 2 traces, top 25% | 0.895 | 0.918 | 0.888 | 0.108 | 29.3 | 0.0 |
| R5 3 traces, top 25% | 0.901 | 0.949 | 0.888 | 0.108 | 58.6 | 0.0 |
| R5 2 traces, top 50% | 0.899 | 0.922 | 0.888 | 0.108 | 54.9 | 0.0 |

## A. Each repair alone -- consolidation kappa = 0.1

| repair | overall | important | current | stale | extra_items | rehearsals_per_day |
|---|---|---|---|---|---|---|
| no repair | 0.973 | 0.980 | 0.965 | 0.029 | 0.0 | 0.0 |
| R1 prioritised replay | 0.972 | 0.983 | 0.965 | 0.029 | 0.0 | 0.0 |
| R2 spaced practice, top 10% | 0.973 | 0.980 | 0.965 | 0.028 | 0.0 | 0.9 |
| R2 spaced practice, top 25% | 0.973 | 0.980 | 0.965 | 0.028 | 0.0 | 1.3 |
| R2 spaced practice, top 50% | 0.973 | 0.980 | 0.965 | 0.028 | 0.0 | 2.1 |
| R2 spaced practice, all | 0.973 | 0.980 | 0.965 | 0.028 | 0.0 | 3.3 |
| R3 schema speed-up x2 | 0.977 | 0.987 | 0.971 | 0.023 | 0.0 | 0.0 |
| R3 schema speed-up x4 | 0.980 | 0.989 | 0.975 | 0.018 | 0.0 | 0.0 |
| R4 notebook, 5 slots | 0.978 | 0.980 | 0.975 | 0.017 | 5.0 | 0.0 |
| R4 notebook, 10 slots | 0.980 | 0.980 | 0.979 | 0.013 | 10.0 | 0.0 |
| R4 notebook, 20 slots | 0.981 | 0.990 | 0.980 | 0.012 | 20.0 | 0.0 |
| R5 2 traces, top 25% | 0.974 | 0.989 | 0.965 | 0.029 | 29.3 | 0.0 |
| R5 3 traces, top 25% | 0.975 | 0.992 | 0.965 | 0.029 | 58.7 | 0.0 |
| R5 2 traces, top 50% | 0.975 | 0.989 | 0.965 | 0.029 | 54.9 | 0.0 |

## B. Design search (training lives 0-49, kappa = 0.0115)

Specification: overall >= 0.95, important >= 0.9, stale <= 0.02, extra_items <= 10.0, rehearsals_per_day <= 1.0

0 of 72 combinations meet it on the training lives.
Single repairs (or none) among them: 0.

| combination | overall | important | current | stale | extra_items | rehearsals_per_day | meets spec |
|---|---|---|---|---|---|---|---|
| {'r1': False, 'r2_top': 0.0, 'r3': 0.0, 'r4': 0, 'r5': (1, 0.0)} | 0.880 | 0.853 | 0.875 | 0.120 | 0.0 | 0.0 | no |
| {'r1': False, 'r2_top': 0.0, 'r3': 1.0, 'r4': 0, 'r5': (1, 0.0)} | 0.899 | 0.887 | 0.896 | 0.101 | 0.0 | 0.0 | no |
| {'r1': False, 'r2_top': 0.0, 'r3': 3.0, 'r4': 0, 'r5': (1, 0.0)} | 0.921 | 0.918 | 0.928 | 0.070 | 0.0 | 0.0 | no |
| {'r1': True, 'r2_top': 0.0, 'r3': 0.0, 'r4': 0, 'r5': (1, 0.0)} | 0.873 | 0.877 | 0.875 | 0.120 | 0.0 | 0.0 | no |
| {'r1': True, 'r2_top': 0.0, 'r3': 1.0, 'r4': 0, 'r5': (1, 0.0)} | 0.891 | 0.911 | 0.896 | 0.101 | 0.0 | 0.0 | no |
| {'r1': True, 'r2_top': 0.0, 'r3': 3.0, 'r4': 0, 'r5': (1, 0.0)} | 0.913 | 0.937 | 0.928 | 0.070 | 0.0 | 0.0 | no |
| {'r1': False, 'r2_top': 0.25, 'r3': 0.0, 'r4': 0, 'r5': (1, 0.0)} | 0.882 | 0.853 | 0.878 | 0.118 | 0.0 | 1.2 | no |
| {'r1': True, 'r2_top': 0.25, 'r3': 0.0, 'r4': 0, 'r5': (1, 0.0)} | 0.875 | 0.878 | 0.878 | 0.118 | 0.0 | 1.2 | no |
| {'r1': False, 'r2_top': 0.25, 'r3': 1.0, 'r4': 0, 'r5': (1, 0.0)} | 0.900 | 0.888 | 0.897 | 0.100 | 0.0 | 1.2 | no |
| {'r1': False, 'r2_top': 0.25, 'r3': 3.0, 'r4': 0, 'r5': (1, 0.0)} | 0.922 | 0.919 | 0.928 | 0.070 | 0.0 | 1.2 | no |
| {'r1': True, 'r2_top': 0.25, 'r3': 1.0, 'r4': 0, 'r5': (1, 0.0)} | 0.891 | 0.911 | 0.897 | 0.100 | 0.0 | 1.2 | no |
| {'r1': True, 'r2_top': 0.25, 'r3': 3.0, 'r4': 0, 'r5': (1, 0.0)} | 0.913 | 0.937 | 0.928 | 0.070 | 0.0 | 1.2 | no |

No combination met the specification on the training lives.

**Chosen design: {'r1': False, 'r2_top': 0.25, 'r3': 3.0, 'r4': 10, 'r5': (2, 0.25)}** -- NOTHING met the spec; this is the most accurate combination

## C. Verification on fresh held-out lives (2000-2099), run once

| condition | overall | important | current | stale | extra_items | rehearsals_per_day | meets spec |
|---|---|---|---|---|---|---|---|
| no repair, d=0.75 | 0.879 | 0.860 | 0.888 | 0.109 | 0.0 | 0.0 | no |
| d=0.75 on day 240 | 0.949 | 0.958 | 0.978 | 0.016 | 38.2 | 1.3 | no |
| no repair, progressive | 0.944 | 0.937 | 0.943 | 0.055 | 0.0 | 0.0 | no |
| progressive | 0.975 | 0.985 | 0.982 | 0.012 | 38.2 | 1.3 | no |

## The cost frontier (training lives 0-49, κ = 0.0115, d = 0.75)

| design | overall | important | stale | extra items | self-tests/day |
|---|---|---|---|---|---|
| no repair | 0.880 | 0.853 | 0.120 | 0 | 0 |
| R3 ×4 | 0.921 | 0.918 | 0.070 | 0 | 0 |
| **R3 ×4 + notebook 10** | **0.944** | **0.918** | **0.018** | **10** | **0** |
| R3 ×4 + notebook 13 | 0.947 | 0.918 | 0.011 | 13 | 0 |
| R3 ×4 + notebook 10 + 2 traces (top 10%) | 0.950 | 0.949 | 0.018 | 24 | 0 |

## Verdicts

- **The specification cannot be met within its cost limit.**
  - The best design within budget (schema speed-up ×4 + a 10-slot notebook) meets every target except overall accuracy: 0.944 against the required 0.95.
  - Reaching 0.95 needs about 24 extra items, compared with the 10 allowed.
  - The design chosen for verification, the most accurate combination at 38 items, also stayed just below on fresh lives: 0.949, with stale 0.016 and important 0.958.

  The honest engineering result is the frontier above: what each extra point of accuracy costs. The target was not quietly moved.
- **P9 partly supported.** Prioritised replay protects important events (+0.02) at no extra cost and cannot fix stale beliefs. However, it slightly *lowers* overall accuracy, because less-needed memories get less replay.
- **P10 not supported as stated.** Spaced practice gave almost no benefit at any intensity, so there were no "diminishing returns" to see. The cause is that practice runs through the damaged hippocampus: at d = 0.75 each session builds very little cortical copy. This fits the view that spaced-retrieval benefits in Alzheimer's rely on other, better-preserved systems, which the engine does not model.
- **P11 failed in iteration 1 because of my notebook design. It holds in iteration 2** (a post-hoc fix, verified on fresh lives): keeping current facts first cut stuck-in-the-past answers from 0.108 to 0.030 with 10 slots and 0.012 with 20. The notebook is the only repair that fixes it this well.
- **P12 partly supported.** No single repair comes close, and the best combination beats each part alone, but no combination meets the full specification within its cost.
- **With faster consolidation** (κ = 0.1), the undamaged-to-damaged gap is small and every repair matters little. Repairs matter most when consolidation is slow, as in the brain.
