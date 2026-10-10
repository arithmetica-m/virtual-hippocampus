# Step 4: brain-inspired memory vs the best baseline

All settings tuned on 30 training lives (seeds 0-29), separately per budget. Every number below is from 100 separate test lives (seeds 1000-1099). `context_recall` is reported separately and is never part of `overall`.

## Budget: unlimited

- **act_r(d=0.7,tau=-4)** tuned: d=0.7, τ=-4
- **v2** tuned: ε=0.05, prior changes=0.5/yr
- **v3** tuned: ε=0.05, prior changes=0.5/yr, β=2, triage=0, history=0
- **v4** tuned: ε=0.05, prior changes=0.5/yr, β=2, triage=0, history=0, retro gain=0.5, anchor≥0.6

| system | overall | current_acc | stale_rate | misled_rate | past_acc | important_recall | trivial_recall | abstain_rate | context_recall | mean_size |
|---|---|---|---|---|---|---|---|---|---|---|
| act_r(d=0.7,tau=-4) | 0.970 ± 0.003 | 0.961 ± 0.005 | 0.098 ± 0.019 | 0.015 ± 0.003 | 0.950 ± 0.008 | 0.985 ± 0.004 | 0.986 ± 0.004 | 1.000 ± 0.000 | 0.868 ± 0.019 | 111.5 ± 1.6 |
| v1_two_systems | 0.959 ± 0.004 | 0.932 ± 0.007 | 0.015 ± 0.006 | 0.064 ± 0.007 | 0.944 ± 0.011 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.881 ± 0.019 | 128.2 ± 1.9 |
| v2_change_detection | 0.992 ± 0.002 | 0.987 ± 0.003 | 0.044 ± 0.011 | 0.003 ± 0.002 | 0.991 ± 0.004 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.881 ± 0.019 | 104.6 ± 1.7 |
| v3_emotional_tagging | 0.992 ± 0.002 | 0.987 ± 0.003 | 0.044 ± 0.011 | 0.003 ± 0.002 | 0.991 ± 0.004 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.881 ± 0.019 | 104.6 ± 1.7 |
| v4_emotional_anchors | 0.992 ± 0.002 | 0.987 ± 0.003 | 0.044 ± 0.011 | 0.003 ± 0.002 | 0.991 ± 0.004 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.928 ± 0.012 | 104.6 ± 1.7 |

Paired tests against ACT-R (same 100 lives; difference, p-value):

| metric | v2 − ACT-R | v3 − ACT-R | v4 − ACT-R |
|---|---|---|---|
| overall | +0.023 (p=5.7e-25) | +0.023 (p=5.7e-25) | +0.023 (p=5.7e-25) |
| current_acc | +0.026 (p=9.5e-17) | +0.026 (p=9.5e-17) | +0.026 (p=9.5e-17) |
| stale_rate | -0.054 (p=7.2e-11) | -0.054 (p=7.2e-11) | -0.054 (p=7.2e-11) |
| misled_rate | -0.012 (p=3.9e-14) | -0.012 (p=3.9e-14) | -0.012 (p=3.9e-14) |
| past_acc | +0.042 (p=1.9e-17) | +0.042 (p=1.9e-17) | +0.042 (p=1.9e-17) |
| important_recall | +0.015 (p=1.2e-12) | +0.015 (p=1.2e-12) | +0.015 (p=1.2e-12) |
| context_recall | +0.014 (p=1.5e-10) | +0.014 (p=1.5e-10) | +0.061 (p=6e-16) |

## Budget: 60 items

- **act_r(d=0.7,tau=-4)** tuned: d=0.7, τ=-4
- **v2** tuned: ε=0.1, prior changes=1/yr
- **v3** tuned: ε=0.1, prior changes=1/yr, β=10, triage=0, history=5
- **v4** tuned: ε=0.1, prior changes=1/yr, β=10, triage=0, history=5, retro gain=0.25, anchor≥0.6

| system | overall | current_acc | stale_rate | misled_rate | past_acc | important_recall | trivial_recall | abstain_rate | context_recall | mean_size |
|---|---|---|---|---|---|---|---|---|---|---|
| act_r(d=0.7,tau=-4) | 0.824 ± 0.008 | 0.961 ± 0.006 | 0.099 ± 0.019 | 0.015 ± 0.003 | 0.950 ± 0.009 | 0.544 ± 0.019 | 0.559 ± 0.020 | 1.000 ± 0.000 | 0.507 ± 0.022 | 56.9 ± 0.2 |
| v1_two_systems | 0.765 ± 0.008 | 0.932 ± 0.007 | 0.015 ± 0.006 | 0.064 ± 0.007 | 0.396 ± 0.026 | 0.557 ± 0.019 | 0.565 ± 0.020 | 1.000 ± 0.000 | 0.528 ± 0.022 | 57.2 ± 0.2 |
| v2_change_detection | 0.826 ± 0.008 | 0.985 ± 0.003 | 0.051 ± 0.012 | 0.002 ± 0.002 | 0.529 ± 0.029 | 0.619 ± 0.020 | 0.628 ± 0.019 | 1.000 ± 0.000 | 0.583 ± 0.023 | 56.4 ± 0.2 |
| v3_emotional_tagging | 0.956 ± 0.003 | 0.986 ± 0.003 | 0.051 ± 0.011 | 0.002 ± 0.002 | 0.989 ± 0.005 | 1.000 ± 0.000 | 0.539 ± 0.020 | 1.000 ± 0.000 | 0.336 ± 0.023 | 56.4 ± 0.2 |
| v4_emotional_anchors | 0.949 ± 0.003 | 0.986 ± 0.003 | 0.051 ± 0.011 | 0.002 ± 0.002 | 0.922 ± 0.018 | 0.995 ± 0.003 | 0.532 ± 0.019 | 1.000 ± 0.000 | 0.649 ± 0.024 | 56.4 ± 0.2 |

Paired tests against ACT-R (same 100 lives; difference, p-value):

| metric | v2 − ACT-R | v3 − ACT-R | v4 − ACT-R |
|---|---|---|---|
| overall | +0.002 (p=0.46) | +0.133 (p=1.9e-58) | +0.125 (p=9.7e-57) |
| current_acc | +0.025 (p=9.2e-16) | +0.025 (p=2.1e-16) | +0.025 (p=2.1e-16) |
| stale_rate | -0.048 (p=1.7e-09) | -0.049 (p=9.8e-10) | -0.049 (p=9.8e-10) |
| misled_rate | -0.012 (p=4.2e-14) | -0.013 (p=4.8e-15) | -0.013 (p=4.8e-15) |
| past_acc | -0.421 (p=4.6e-47) | +0.040 (p=5.6e-14) | -0.027 (p=0.0057) |
| important_recall | +0.075 (p=1.2e-26) | +0.455 (p=1e-69) | +0.450 (p=1.8e-69) |
| context_recall | +0.077 (p=1.2e-33) | -0.171 (p=1.3e-23) | +0.142 (p=6.1e-20) |

## Budget: 30 items

- **act_r(d=0.7,tau=-4)** tuned: d=0.7, τ=-4
- **v2** tuned: ε=0.2, prior changes=2/yr
- **v3** tuned: ε=0.2, prior changes=2/yr, β=6, triage=0, history=5
- **v4** tuned: ε=0.2, prior changes=2/yr, β=6, triage=0, history=5, retro gain=0.1, anchor≥0.6

| system | overall | current_acc | stale_rate | misled_rate | past_acc | important_recall | trivial_recall | abstain_rate | context_recall | mean_size |
|---|---|---|---|---|---|---|---|---|---|---|
| act_r(d=0.7,tau=-4) | 0.711 ± 0.008 | 0.948 ± 0.007 | 0.100 ± 0.019 | 0.015 ± 0.003 | 0.921 ± 0.012 | 0.232 ± 0.016 | 0.247 ± 0.017 | 1.000 ± 0.000 | 0.199 ± 0.016 | 29.8 ± 0.0 |
| v1_two_systems | 0.658 ± 0.009 | 0.932 ± 0.007 | 0.015 ± 0.006 | 0.064 ± 0.007 | 0.284 ± 0.021 | 0.265 ± 0.016 | 0.269 ± 0.017 | 1.000 ± 0.000 | 0.255 ± 0.016 | 29.8 ± 0.0 |
| v2_change_detection | 0.708 ± 0.008 | 0.982 ± 0.003 | 0.068 ± 0.014 | 0.002 ± 0.002 | 0.443 ± 0.021 | 0.291 ± 0.017 | 0.300 ± 0.017 | 1.000 ± 0.000 | 0.281 ± 0.017 | 29.8 ± 0.0 |
| v3_emotional_tagging | 0.857 ± 0.006 | 0.982 ± 0.003 | 0.067 ± 0.014 | 0.002 ± 0.002 | 0.837 ± 0.018 | 0.775 ± 0.017 | 0.171 ± 0.014 | 1.000 ± 0.000 | 0.039 ± 0.007 | 29.8 ± 0.0 |
| v4_emotional_anchors | 0.855 ± 0.006 | 0.982 ± 0.003 | 0.067 ± 0.014 | 0.002 ± 0.002 | 0.812 ± 0.021 | 0.777 ± 0.018 | 0.171 ± 0.015 | 1.000 ± 0.000 | 0.068 ± 0.010 | 29.8 ± 0.0 |

Paired tests against ACT-R (same 100 lives; difference, p-value):

| metric | v2 − ACT-R | v3 − ACT-R | v4 − ACT-R |
|---|---|---|---|
| overall | -0.003 (p=0.18) | +0.145 (p=1.7e-60) | +0.144 (p=9.9e-59) |
| current_acc | +0.034 (p=1.8e-19) | +0.034 (p=1.3e-19) | +0.034 (p=1.3e-19) |
| stale_rate | -0.032 (p=4.7e-05) | -0.033 (p=3e-05) | -0.033 (p=3e-05) |
| misled_rate | -0.013 (p=2.9e-18) | -0.013 (p=1.6e-18) | -0.013 (p=1.6e-18) |
| past_acc | -0.478 (p=4.3e-61) | -0.084 (p=8e-13) | -0.109 (p=2.2e-15) |
| important_recall | +0.059 (p=3.2e-28) | +0.544 (p=9.9e-77) | +0.545 (p=1.1e-75) |
| context_recall | +0.082 (p=1.7e-28) | -0.161 (p=1.7e-36) | -0.132 (p=1.1e-30) |

## The v4 trade-off: buying context recall

Retroactive tagging lends strength to ordinary moments around emotional ones. More lending means more context recalled, but less space for everything else.


### Budget 60

| setting | overall | important recall | context recall | size |
|---|---|---|---|---|
| v3 (no lending) | 0.956 | 1.000 | 0.336 | 56.4 |
| gain 0.1 | 0.955 | 0.999 | 0.501 | 56.4 |
| gain 0.25 | 0.949 | 0.995 | 0.649 | 56.4 |
| gain 0.5 | 0.930 | 0.967 | 0.723 | 56.4 |
| gain 0.75 | 0.913 | 0.919 | 0.715 | 56.4 |
| gain 1 | 0.904 | 0.885 | 0.686 | 56.4 |

### Budget 30

| setting | overall | important recall | context recall | size |
|---|---|---|---|---|
| v3 (no lending) | 0.857 | 0.775 | 0.039 | 29.8 |
| gain 0.1 | 0.855 | 0.777 | 0.068 | 29.8 |
| gain 0.25 | 0.842 | 0.743 | 0.176 | 29.8 |
| gain 0.5 | 0.798 | 0.610 | 0.293 | 29.8 |
| gain 0.75 | 0.776 | 0.542 | 0.279 | 29.8 |
| gain 1 | 0.763 | 0.496 | 0.252 | 29.8 |

## Ablations: switch off one mechanism at a time

Starting from v4 with its tuned settings; Δ is paired against the full system.


### Budget 60

| variant | overall | Δ overall (p) | stale | misled | past | important | trivial | context | size |
|---|---|---|---|---|---|---|---|---|---|
| v4 (all on) | 0.949 | — | 0.051 | 0.002 | 0.922 | 0.995 | 0.532 | 0.649 | 56.4 |
| − change detection | 0.888 | -0.060 (1.5e-41) | 0.015 | 0.064 | 0.699 | 0.990 | 0.390 | 0.509 | 57.2 |
| − reconsolidation | 0.948 | -0.001 (0.059) | 0.048 | 0.003 | 0.916 | 0.995 | 0.531 | 0.646 | 56.4 |
| − emotional tagging | 0.826 | -0.123 (2.3e-56) | 0.051 | 0.002 | 0.529 | 0.619 | 0.628 | 0.620 | 56.4 |
| − sleep triage | 0.949 | +0.000 (1) | 0.051 | 0.002 | 0.922 | 0.995 | 0.532 | 0.649 | 56.4 |
| − retroactive tagging | 0.956 | +0.008 (2.3e-12) | 0.051 | 0.002 | 0.989 | 1.000 | 0.539 | 0.336 | 56.4 |

### Budget 30

| variant | overall | Δ overall (p) | stale | misled | past | important | trivial | context | size |
|---|---|---|---|---|---|---|---|---|---|
| v4 (all on) | 0.855 | — | 0.067 | 0.002 | 0.812 | 0.777 | 0.171 | 0.068 | 29.8 |
| − change detection | 0.756 | -0.099 (4e-47) | 0.015 | 0.064 | 0.536 | 0.607 | 0.108 | 0.032 | 29.8 |
| − reconsolidation | 0.854 | -0.001 (0.0065) | 0.065 | 0.002 | 0.807 | 0.773 | 0.170 | 0.067 | 29.8 |
| − emotional tagging | 0.708 | -0.147 (1.2e-63) | 0.068 | 0.002 | 0.443 | 0.291 | 0.300 | 0.298 | 29.8 |
| − sleep triage | 0.855 | +0.000 (1) | 0.067 | 0.002 | 0.812 | 0.777 | 0.171 | 0.068 | 29.8 |
| − retroactive tagging | 0.857 | +0.002 (0.13) | 0.067 | 0.002 | 0.837 | 0.775 | 0.171 | 0.039 | 29.8 |

## Robustness: a noisier emotion signal (budget 60)

The simulation ties emotion to importance, which could flatter emotional tagging. Here the emotion cue is made much noisier, with every setting left as tuned above.

| emotion noise (sd) | ACT-R overall | v4 overall | v4 important recall | v4 trivial recall |
|---|---|---|---|---|
| 0.15 | 0.824 | 0.949 | 0.995 | 0.532 |
| 0.3 | 0.824 | 0.932 | 0.953 | 0.543 |
| 0.5 | 0.824 | 0.909 | 0.886 | 0.574 |
