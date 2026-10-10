# Step 8 -- repairs as engineering trade-offs (iteration 2)

Iteration 1 (results/step8_repairs_iter1.md) failed the specification; the changes and reasons are logged in docs/damage_repair_plan.md. Verification uses fresh lives.
Specification and predictions P9-P12 fixed beforehand (docs/damage_repair_plan.md).
Interference iota = 0.1. Damage d = 0.75 on day 240. Metrics from the damage day on.
`stale` = answers a once-true older value. Costs: extra stored items (average), self-tests per day.

## A. Each repair alone -- consolidation kappa = 0.0115

| repair | overall | important | current | stale | extra_items | rehearsals_per_day |
|---|---|---|---|---|---|---|
| no repair | 0.847 | 0.778 | 0.899 | 0.101 | 0.0 | 0.0 |
| R1 prioritised replay | 0.841 | 0.819 | 0.898 | 0.101 | 0.0 | 0.0 |
| R2 spaced practice, top 10% | 0.849 | 0.792 | 0.898 | 0.100 | 0.0 | 0.9 |
| R2 spaced practice, top 25% | 0.850 | 0.803 | 0.896 | 0.101 | 0.0 | 1.3 |
| R2 spaced practice, top 50% | 0.849 | 0.803 | 0.892 | 0.103 | 0.0 | 2.1 |
| R2 spaced practice, all | 0.847 | 0.798 | 0.888 | 0.106 | 0.0 | 3.3 |
| R3 schema speed-up x2 | 0.875 | 0.841 | 0.920 | 0.078 | 0.0 | 0.0 |
| R3 schema speed-up x4 | 0.894 | 0.881 | 0.936 | 0.062 | 0.0 | 0.0 |
| R4 notebook, 5 slots | 0.847 | 0.778 | 0.899 | 0.101 | 5.0 | 0.0 |
| R4 notebook, 10 slots | 0.847 | 0.778 | 0.899 | 0.101 | 10.0 | 0.0 |
| R4 notebook, 20 slots | 0.859 | 0.850 | 0.899 | 0.101 | 20.0 | 0.0 |
| R5 2 traces, top 25% | 0.866 | 0.872 | 0.899 | 0.101 | 29.3 | 0.0 |
| R5 3 traces, top 25% | 0.874 | 0.912 | 0.899 | 0.101 | 58.6 | 0.0 |
| R5 2 traces, top 50% | 0.873 | 0.878 | 0.899 | 0.101 | 54.9 | 0.0 |

## A. Each repair alone -- consolidation kappa = 0.1

| repair | overall | important | current | stale | extra_items | rehearsals_per_day |
|---|---|---|---|---|---|---|
| no repair | 0.956 | 0.963 | 0.949 | 0.047 | 0.0 | 0.0 |
| R1 prioritised replay | 0.953 | 0.975 | 0.949 | 0.047 | 0.0 | 0.0 |
| R2 spaced practice, top 10% | 0.956 | 0.963 | 0.949 | 0.047 | 0.0 | 0.9 |
| R2 spaced practice, top 25% | 0.956 | 0.964 | 0.949 | 0.047 | 0.0 | 1.3 |
| R2 spaced practice, top 50% | 0.956 | 0.964 | 0.949 | 0.047 | 0.0 | 2.1 |
| R2 spaced practice, all | 0.957 | 0.964 | 0.948 | 0.047 | 0.0 | 3.3 |
| R3 schema speed-up x2 | 0.965 | 0.976 | 0.963 | 0.032 | 0.0 | 0.0 |
| R3 schema speed-up x4 | 0.968 | 0.985 | 0.970 | 0.024 | 0.0 | 0.0 |
| R4 notebook, 5 slots | 0.956 | 0.963 | 0.949 | 0.047 | 5.0 | 0.0 |
| R4 notebook, 10 slots | 0.956 | 0.963 | 0.949 | 0.047 | 10.0 | 0.0 |
| R4 notebook, 20 slots | 0.958 | 0.976 | 0.949 | 0.047 | 20.0 | 0.0 |
| R5 2 traces, top 25% | 0.959 | 0.981 | 0.949 | 0.047 | 29.3 | 0.0 |
| R5 3 traces, top 25% | 0.960 | 0.987 | 0.949 | 0.047 | 58.7 | 0.0 |
| R5 2 traces, top 50% | 0.961 | 0.981 | 0.949 | 0.047 | 54.9 | 0.0 |

## B. Design search (training lives 0-49, kappa = 0.0115)

Specification: overall >= 0.95, important >= 0.9, stale <= 0.02, extra_items <= 10.0, rehearsals_per_day <= 1.0

0 of 72 combinations meet it on the training lives.
Single repairs (or none) among them: 0.

| combination | overall | important | current | stale | extra_items | rehearsals_per_day | meets spec |
|---|---|---|---|---|---|---|---|
| {'r1': False, 'r2_top': 0.0, 'r3': 0.0, 'r4': 0, 'r5': (1, 0.0)} | 0.843 | 0.790 | 0.888 | 0.110 | 0.0 | 0.0 | no |
| {'r1': False, 'r2_top': 0.0, 'r3': 1.0, 'r4': 0, 'r5': (1, 0.0)} | 0.863 | 0.836 | 0.903 | 0.095 | 0.0 | 0.0 | no |
| {'r1': False, 'r2_top': 0.0, 'r3': 3.0, 'r4': 0, 'r5': (1, 0.0)} | 0.881 | 0.876 | 0.920 | 0.078 | 0.0 | 0.0 | no |
| {'r1': True, 'r2_top': 0.0, 'r3': 0.0, 'r4': 0, 'r5': (1, 0.0)} | 0.835 | 0.818 | 0.888 | 0.110 | 0.0 | 0.0 | no |
| {'r1': True, 'r2_top': 0.0, 'r3': 1.0, 'r4': 0, 'r5': (1, 0.0)} | 0.855 | 0.865 | 0.903 | 0.095 | 0.0 | 0.0 | no |
| {'r1': True, 'r2_top': 0.0, 'r3': 3.0, 'r4': 0, 'r5': (1, 0.0)} | 0.870 | 0.899 | 0.920 | 0.078 | 0.0 | 0.0 | no |
| {'r1': False, 'r2_top': 0.25, 'r3': 1.0, 'r4': 0, 'r5': (1, 0.0)} | 0.867 | 0.853 | 0.903 | 0.095 | 0.0 | 1.2 | no |
| {'r1': True, 'r2_top': 0.25, 'r3': 0.0, 'r4': 0, 'r5': (1, 0.0)} | 0.838 | 0.835 | 0.889 | 0.109 | 0.0 | 1.2 | no |
| {'r1': False, 'r2_top': 0.25, 'r3': 0.0, 'r4': 0, 'r5': (1, 0.0)} | 0.848 | 0.815 | 0.888 | 0.109 | 0.0 | 1.2 | no |
| {'r1': True, 'r2_top': 0.25, 'r3': 1.0, 'r4': 0, 'r5': (1, 0.0)} | 0.858 | 0.881 | 0.903 | 0.095 | 0.0 | 1.2 | no |
| {'r1': False, 'r2_top': 0.25, 'r3': 3.0, 'r4': 0, 'r5': (1, 0.0)} | 0.883 | 0.883 | 0.920 | 0.078 | 0.0 | 1.2 | no |
| {'r1': True, 'r2_top': 0.25, 'r3': 3.0, 'r4': 0, 'r5': (1, 0.0)} | 0.872 | 0.909 | 0.919 | 0.078 | 0.0 | 1.2 | no |

No combination met the specification on the training lives.

**Chosen design: {'r1': False, 'r2_top': 0.25, 'r3': 3.0, 'r4': 0, 'r5': (2, 0.25)}** -- NOTHING met the spec; this is the most accurate combination

## C. Verification on fresh held-out lives (2000-2099), run once

| condition | overall | important | current | stale | extra_items | rehearsals_per_day | meets spec |
|---|---|---|---|---|---|---|---|
| no repair, d=0.75 | 0.842 | 0.781 | 0.895 | 0.103 | 0.0 | 0.0 | no |
| d=0.75 on day 240 | 0.899 | 0.933 | 0.934 | 0.064 | 28.2 | 1.3 | no |
| no repair, progressive | 0.899 | 0.867 | 0.938 | 0.059 | 0.0 | 0.0 | no |
| progressive | 0.932 | 0.969 | 0.959 | 0.037 | 28.2 | 1.3 | no |
