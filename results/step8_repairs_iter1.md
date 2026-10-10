# Step 8 -- repairs as engineering trade-offs

Specification and predictions P9-P12 fixed beforehand (docs/damage_repair_plan.md).
Interference iota = 0.1. Damage d = 0.75 on day 240. Metrics from the damage day on.
`stale` = answers a once-true older value. Costs: extra stored items (average), self-tests per day.

## A. Each repair alone -- consolidation kappa = 0.0115

| repair | overall | important | current | stale | extra_items | rehearsals_per_day |
|---|---|---|---|---|---|---|
| no repair | 0.881 | 0.851 | 0.888 | 0.108 | 0.0 | 0.0 |
| R1 prioritised replay | 0.876 | 0.874 | 0.888 | 0.108 | 0.0 | 0.0 |
| R2 spaced practice, top 10% | 0.886 | 0.851 | 0.895 | 0.101 | 0.0 | 3.0 |
| R2 spaced practice, top 25% | 0.886 | 0.853 | 0.895 | 0.101 | 0.0 | 3.4 |
| R2 spaced practice, top 50% | 0.887 | 0.853 | 0.895 | 0.101 | 0.0 | 4.3 |
| R2 spaced practice, all | 0.888 | 0.853 | 0.895 | 0.101 | 0.0 | 5.4 |
| R3 schema speed-up x2 | 0.905 | 0.888 | 0.911 | 0.083 | 0.0 | 0.0 |
| R3 schema speed-up x4 | 0.927 | 0.928 | 0.932 | 0.062 | 0.0 | 0.0 |
| R4 notebook, 5 slots | 0.887 | 0.888 | 0.888 | 0.107 | 5.0 | 0.0 |
| R4 notebook, 10 slots | 0.895 | 0.924 | 0.890 | 0.106 | 10.0 | 0.0 |
| R4 notebook, 20 slots | 0.908 | 0.969 | 0.899 | 0.097 | 20.0 | 0.0 |
| R5 2 traces, top 25% | 0.895 | 0.918 | 0.888 | 0.108 | 29.3 | 0.0 |
| R5 3 traces, top 25% | 0.901 | 0.949 | 0.888 | 0.108 | 58.6 | 0.0 |
| R5 2 traces, top 50% | 0.899 | 0.922 | 0.888 | 0.108 | 54.9 | 0.0 |

## A. Each repair alone -- consolidation kappa = 0.1

| repair | overall | important | current | stale | extra_items | rehearsals_per_day |
|---|---|---|---|---|---|---|
| no repair | 0.973 | 0.980 | 0.965 | 0.029 | 0.0 | 0.0 |
| R1 prioritised replay | 0.972 | 0.983 | 0.965 | 0.029 | 0.0 | 0.0 |
| R2 spaced practice, top 10% | 0.973 | 0.980 | 0.965 | 0.028 | 0.0 | 3.0 |
| R2 spaced practice, top 25% | 0.973 | 0.980 | 0.965 | 0.028 | 0.0 | 3.5 |
| R2 spaced practice, top 50% | 0.973 | 0.980 | 0.965 | 0.028 | 0.0 | 4.3 |
| R2 spaced practice, all | 0.973 | 0.980 | 0.965 | 0.028 | 0.0 | 5.4 |
| R3 schema speed-up x2 | 0.977 | 0.987 | 0.971 | 0.023 | 0.0 | 0.0 |
| R3 schema speed-up x4 | 0.980 | 0.989 | 0.975 | 0.018 | 0.0 | 0.0 |
| R4 notebook, 5 slots | 0.974 | 0.986 | 0.965 | 0.029 | 5.0 | 0.0 |
| R4 notebook, 10 slots | 0.975 | 0.996 | 0.965 | 0.028 | 10.0 | 0.0 |
| R4 notebook, 20 slots | 0.977 | 0.997 | 0.967 | 0.027 | 20.0 | 0.0 |
| R5 2 traces, top 25% | 0.974 | 0.989 | 0.965 | 0.029 | 29.3 | 0.0 |
| R5 3 traces, top 25% | 0.975 | 0.992 | 0.965 | 0.029 | 58.7 | 0.0 |
| R5 2 traces, top 50% | 0.975 | 0.989 | 0.965 | 0.029 | 54.9 | 0.0 |

## B. Design search (training lives 0-49, kappa = 0.0115)

Specification: overall >= 0.95, important >= 0.9, stale <= 0.02, extra_items <= 10.0, rehearsals_per_day <= 1.0

0 of 36 combinations meet it on the training lives.
Single repairs (or none) among them: 0.

| combination | overall | important | current | stale | extra_items | rehearsals_per_day | meets spec |
|---|---|---|---|---|---|---|---|
| {'r1': False, 'r2_top': 0.0, 'r4': 0, 'r5': (1, 0.0)} | 0.880 | 0.853 | 0.875 | 0.120 | 0.0 | 0.0 | no |
| {'r1': True, 'r2_top': 0.0, 'r4': 0, 'r5': (1, 0.0)} | 0.873 | 0.877 | 0.875 | 0.120 | 0.0 | 0.0 | no |
| {'r1': False, 'r2_top': 0.1, 'r4': 0, 'r5': (1, 0.0)} | 0.883 | 0.853 | 0.881 | 0.116 | 0.0 | 3.0 | no |
| {'r1': True, 'r2_top': 0.1, 'r4': 0, 'r5': (1, 0.0)} | 0.876 | 0.877 | 0.881 | 0.116 | 0.0 | 3.0 | no |
| {'r1': False, 'r2_top': 0.25, 'r4': 0, 'r5': (1, 0.0)} | 0.884 | 0.853 | 0.881 | 0.116 | 0.0 | 3.4 | no |
| {'r1': True, 'r2_top': 0.25, 'r4': 0, 'r5': (1, 0.0)} | 0.876 | 0.878 | 0.881 | 0.116 | 0.0 | 3.4 | no |
| {'r1': False, 'r2_top': 0.0, 'r4': 5, 'r5': (1, 0.0)} | 0.885 | 0.879 | 0.876 | 0.119 | 5.0 | 0.0 | no |
| {'r1': True, 'r2_top': 0.0, 'r4': 5, 'r5': (1, 0.0)} | 0.876 | 0.894 | 0.876 | 0.119 | 5.0 | 0.0 | no |
| {'r1': False, 'r2_top': 0.1, 'r4': 5, 'r5': (1, 0.0)} | 0.888 | 0.879 | 0.882 | 0.115 | 5.0 | 3.0 | no |
| {'r1': True, 'r2_top': 0.1, 'r4': 5, 'r5': (1, 0.0)} | 0.880 | 0.894 | 0.882 | 0.115 | 5.0 | 3.0 | no |
| {'r1': False, 'r2_top': 0.25, 'r4': 5, 'r5': (1, 0.0)} | 0.889 | 0.880 | 0.882 | 0.115 | 5.0 | 3.4 | no |
| {'r1': True, 'r2_top': 0.25, 'r4': 5, 'r5': (1, 0.0)} | 0.880 | 0.896 | 0.882 | 0.115 | 5.0 | 3.4 | no |

No combination met the specification on the training lives.

**Chosen design (cheapest that meets the spec on training lives): {'r1': False, 'r2_top': 0.25, 'r4': 10, 'r5': (2, 0.25)}**

## C. Verification on held-out lives (1000-1099), run once

| condition | overall | important | current | stale | extra_items | rehearsals_per_day | meets spec |
|---|---|---|---|---|---|---|---|
| no repair, d=0.75 | 0.881 | 0.851 | 0.888 | 0.108 | 0.0 | 0.0 | no |
| d=0.75 on day 240 | 0.907 | 0.960 | 0.897 | 0.099 | 39.3 | 3.5 | no |
| no repair, progressive | 0.944 | 0.945 | 0.938 | 0.057 | 0.0 | 0.0 | no |
| progressive | 0.954 | 0.987 | 0.943 | 0.053 | 39.3 | 3.5 | no |
