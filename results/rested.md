# Drug effects on learning and recall, tested in a rested circuit

Seeds [121, 122, 123, 124, 125, 126, 127, 128, 129, 130, 131, 132]; levels [0.1, 0.3, 0.5, 0.7, 0.9]; code commit b9d2ac9; rest 15 s. Rules: spec change log (written before this run). Completeness differences are paired by circuit, mean ± standard error; ↓ / ↑ = beyond 2 standard errors. "No clear effect" does not mean "no effect". Model levels are not human doses.

- **Did placebo learn list 2?** Gain from learning +0.168 ± 0.012 ↑: yes.
- **Same scoring codes in every copy of a circuit:** yes.
- **Experiment valid (both of the above):** yes.
- Slow after-spike adaptation left after the rest (largest share of its value before the rest, where there was any): 0.005%.

## scopolamine

1. Drug during learning, then removed and rested: **less is learned** (5/5 levels pass recovery)
2. List 2 learned less and list 1 spared (drop, including 2 SE, at most 0.05): **pattern holds**
3. Drug only during recall, rested placebo circuit: **recall of older memories is impaired**

**Drug during learning only** (tested drug-free after the rest)

| level | recovery: list 1 / list 2, learning off (limit 0.02, including 2 SE) | change in gain, list 2 | list 1 | list 1 spared? | connection strengthening vs placebo | CA3 while learning vs placebo |
|---|---|---|---|---|---|---|
| 0.1 | +0.000 ± 0.000 / +0.000 ± 0.000 pass | -0.025 ± 0.004 ↓ | +0.026 ± 0.007 ↑ | yes | 0.88× | 1.03× |
| 0.3 | +0.001 ± 0.001 / +0.000 ± 0.000 pass | -0.072 ± 0.007 ↓ | +0.060 ± 0.007 ↑ | yes | 0.64× | 1.07× |
| 0.5 | +0.001 ± 0.001 / -0.000 ± 0.000 pass | -0.117 ± 0.010 ↓ | +0.079 ± 0.011 ↑ | yes | 0.44× | 1.10× |
| 0.7 | +0.000 ± 0.000 / +0.000 ± 0.000 pass | -0.148 ± 0.011 ↓ | +0.094 ± 0.010 ↑ | yes | 0.26× | 1.13× |
| 0.9 | +0.001 ± 0.000 / -0.000 ± 0.000 pass | -0.163 ± 0.012 ↓ | +0.123 ± 0.012 ↑ | yes | 0.09× | 1.16× |

**Drug during recall only** (same rested placebo circuit and connections; only recall differs)

| level | list 1 completeness | list 1 right memory | list 2 completeness | list 2, learning off | CA3 in recall vs placebo |
|---|---|---|---|---|---|
| 0.1 | -0.009 ± 0.003 ↓ | -0.042 ± 0.029 | -0.006 ± 0.004 | -0.005 ± 0.004 | 1.05× |
| 0.3 | -0.032 ± 0.006 ↓ | -0.108 ± 0.029 ↓ | -0.029 ± 0.006 ↓ | -0.016 ± 0.006 ↓ | 1.13× |
| 0.5 | -0.037 ± 0.005 ↓ | -0.117 ± 0.047 ↓ | -0.035 ± 0.006 ↓ | -0.023 ± 0.006 ↓ | 1.21× |
| 0.7 | -0.058 ± 0.005 ↓ | -0.200 ± 0.051 ↓ | -0.045 ± 0.007 ↓ | -0.027 ± 0.006 ↓ | 1.27× |
| 0.9 | -0.070 ± 0.006 ↓ | -0.183 ± 0.051 ↓ | -0.056 ± 0.006 ↓ | -0.034 ± 0.007 ↓ | 1.33× |

Reported, not scored: list 2 after the drug during learning, as completeness against the common codes, then against the codes each copy formed while learning (which can change with the drug):

- 0.1: -0.025 ± 0.004 ↓; -0.023 ± 0.005 ↓
- 0.3: -0.072 ± 0.007 ↓; -0.050 ± 0.008 ↓
- 0.5: -0.117 ± 0.010 ↓; -0.052 ± 0.014 ↓
- 0.7: -0.148 ± 0.011 ↓; -0.050 ± 0.018 ↓
- 0.9: -0.164 ± 0.012 ↓; -0.050 ± 0.019 ↓

## ketamine

1. Drug during learning, then removed and rested: **less is learned** (5/5 levels pass recovery)
2. List 2 learned less and list 1 spared (drop, including 2 SE, at most 0.05): **pattern holds**
3. Drug only during recall, rested placebo circuit: **recall of older memories is impaired**

**Drug during learning only** (tested drug-free after the rest)

| level | recovery: list 1 / list 2, learning off (limit 0.02, including 2 SE) | change in gain, list 2 | list 1 | list 1 spared? | connection strengthening vs placebo | CA3 while learning vs placebo |
|---|---|---|---|---|---|---|
| 0.1 | +0.000 ± 0.000 / +0.000 ± 0.000 pass | -0.021 ± 0.006 ↓ | +0.043 ± 0.007 ↑ | yes | 0.88× | 1.08× |
| 0.3 | +0.000 ± 0.000 / +0.000 ± 0.000 pass | -0.079 ± 0.008 ↓ | +0.095 ± 0.011 ↑ | yes | 0.59× | 1.20× |
| 0.5 | +0.000 ± 0.000 / +0.000 ± 0.000 pass | -0.151 ± 0.010 ↓ | +0.100 ± 0.012 ↑ | yes | 0.29× | 1.27× |
| 0.7 | +0.000 ± 0.000 / +0.000 ± 0.000 pass | -0.197 ± 0.013 ↓ | +0.114 ± 0.013 ↑ | yes | 0.04× | 1.24× |
| 0.9 | +0.000 ± 0.000 / +0.000 ± 0.000 pass | -0.189 ± 0.012 ↓ | +0.139 ± 0.012 ↑ | yes | 0.00× | 1.11× |

**Drug during recall only** (same rested placebo circuit and connections; only recall differs)

| level | list 1 completeness | list 1 right memory | list 2 completeness | list 2, learning off | CA3 in recall vs placebo |
|---|---|---|---|---|---|
| 0.1 | -0.003 ± 0.006 | -0.008 ± 0.047 | +0.001 ± 0.007 | -0.013 ± 0.009 | 0.97× |
| 0.3 | -0.025 ± 0.015 | +0.000 ± 0.043 | -0.015 ± 0.008 | -0.038 ± 0.011 ↓ | 0.83× |
| 0.5 | -0.105 ± 0.016 ↓ | -0.083 ± 0.046 | -0.075 ± 0.013 ↓ | -0.106 ± 0.015 ↓ | 0.55× |
| 0.7 | -0.278 ± 0.020 ↓ | -0.317 ± 0.044 ↓ | -0.198 ± 0.020 ↓ | -0.183 ± 0.016 ↓ | 0.23× QUIET |
| 0.9 | -0.420 ± 0.014 ↓ | -0.625 ± 0.039 ↓ | -0.337 ± 0.013 ↓ | -0.242 ± 0.017 ↓ | 0.07× QUIET |

Reported, not scored: list 2 after the drug during learning, as completeness against the common codes, then against the codes each copy formed while learning (which can change with the drug):

- 0.1: -0.021 ± 0.006 ↓; -0.035 ± 0.008 ↓
- 0.3: -0.079 ± 0.008 ↓; -0.138 ± 0.010 ↓
- 0.5: -0.151 ± 0.010 ↓; -0.226 ± 0.012 ↓
- 0.7: -0.197 ± 0.013 ↓; -0.277 ± 0.016 ↓
- 0.9: -0.189 ± 0.012 ↓; -0.264 ± 0.013 ↓
