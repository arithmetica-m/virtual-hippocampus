# Weakened inhibition during learning, recall or both, in a rested circuit

Seeds [141, 142, 143, 144, 145, 146, 147, 148, 149, 150, 151, 152]; loss of inhibition [0.1, 0.3, 0.5, 0.7, 0.9]; code commit 0bb3b6c; rest 15 s. Rules: spec change log (written before this run). Differences are paired by circuit, mean ± standard error; ↓ / ↑ = beyond 2 standard errors. "No clear effect" does not mean "no effect". Gain from learning = completeness with learning on minus off, against the same codes in every copy.

- **Did the normal circuit learn?** Gain from learning +0.244 ± 0.008 ↑: yes.
- **Same scoring codes in every copy of a circuit:** yes.
- **Experiment valid (both of the above):** yes.
- Similar pairs, normal circuit: own code minus partner's code +0.148 ± 0.008 ↑.
- Slow after-spike adaptation left after the rest (largest share of its value before the rest): none to measure.

## Inhibition onto DG weakened

1. Weak while learning and recalling (as in the disease): **no clear effect** (5/5 levels pass recovery)
2. Weak only while learning, tested normally: **no clear effect**
3. Weak only while recalling, normal learning: **no clear effect**
4. Weak in both, similar pairs (own minus partner's code): **similar memories are less confused**

| loss | recovery: distinct / similar, learning off (limit 0.02) | 1. both | 2. learning only | 3. recall only | 4. similar pairs, both | CA3 activity, both / recall only vs normal |
|---|---|---|---|---|---|---|
| 0.1 | +0.000 ± 0.000 / +0.000 ± 0.000 pass | +0.003 ± 0.010 | +0.008 ± 0.007 | -0.006 ± 0.007 | +0.014 ± 0.009 | 1.01× / 1.02× |
| 0.3 | +0.000 ± 0.000 / +0.000 ± 0.000 pass | +0.003 ± 0.011 | +0.007 ± 0.008 | -0.006 ± 0.008 | +0.010 ± 0.010 | 1.00× / 1.02× |
| 0.5 | +0.000 ± 0.000 / +0.000 ± 0.000 pass | +0.004 ± 0.013 | +0.016 ± 0.010 | -0.008 ± 0.008 | +0.025 ± 0.009 ↑ | 0.98× / 1.06× |
| 0.7 | +0.000 ± 0.000 / +0.000 ± 0.000 pass | -0.016 ± 0.010 | +0.018 ± 0.009 ↑ | -0.028 ± 0.007 ↓ | +0.027 ± 0.007 ↑ | 1.00× / 1.10× |
| 0.9 | +0.000 ± 0.000 / +0.000 ± 0.000 pass | -0.053 ± 0.010 ↓ | -0.015 ± 0.007 ↓ | -0.046 ± 0.008 ↓ | +0.055 ± 0.009 ↑ | 0.81× / 1.18× |

Reported, not scored (learning on, vs the normal copy):

| loss | completeness, distinct / similar (both) | right memory, similar (both) | similar pairs: learning only / recall only | strengthening / weakening | activity while learning, DG / CA3 | DG in recall only |
|---|---|---|---|---|---|---|
| 0.1 | +0.019 ± 0.019 / +0.002 ± 0.010 | +0.031 ± 0.035 | +0.013 ± 0.008 / -0.003 ± 0.005 | 1.00× / 1.00× | 1.02× / 1.00× | 1.01× |
| 0.3 | +0.012 ± 0.013 / +0.014 ± 0.009 | +0.042 ± 0.044 | +0.008 ± 0.009 / +0.007 ± 0.006 | 0.97× / 1.00× | 1.06× / 0.98× | 1.04× |
| 0.5 | +0.026 ± 0.013 / +0.022 ± 0.013 | +0.062 ± 0.064 | +0.024 ± 0.010 ↑ / +0.010 ± 0.006 | 0.94× / 0.99× | 1.13× / 0.96× | 1.09× |
| 0.7 | +0.025 ± 0.014 / +0.020 ± 0.010 | +0.052 ± 0.032 | +0.033 ± 0.011 ↑ / +0.008 ± 0.004 | 0.90× / 0.98× | 1.25× / 0.92× | 1.17× |
| 0.9 | +0.001 ± 0.015 / +0.009 ± 0.009 | +0.135 ± 0.039 ↑ | +0.044 ± 0.010 ↑ / +0.010 ± 0.007 | 0.63× / 0.91× | 1.78× / 0.72× | 1.39× |

## Inhibition onto CA3 weakened

1. Weak while learning and recalling (as in the disease): **the gain from learning is reduced** (5/5 levels pass recovery)
2. Weak only while learning, tested normally: **the gain from learning is reduced**
3. Weak only while recalling, normal learning: **no clear effect**
4. Weak in both, similar pairs (own minus partner's code): **similar memories are more confused**

| loss | recovery: distinct / similar, learning off (limit 0.02) | 1. both | 2. learning only | 3. recall only | 4. similar pairs, both | CA3 activity, both / recall only vs normal |
|---|---|---|---|---|---|---|
| 0.1 | +0.000 ± 0.000 / +0.000 ± 0.000 pass | +0.003 ± 0.005 | +0.003 ± 0.005 | -0.002 ± 0.001 ↓ | -0.003 ± 0.004 | 1.13× / 1.03× |
| 0.3 | +0.000 ± 0.000 / +0.000 ± 0.000 pass | -0.012 ± 0.007 | -0.011 ± 0.005 ↓ | -0.003 ± 0.002 | -0.025 ± 0.008 ↓ | 1.53× / 1.08× |
| 0.5 | +0.000 ± 0.000 / +0.000 ± 0.000 pass | -0.057 ± 0.005 ↓ | -0.047 ± 0.005 ↓ | -0.004 ± 0.003 | -0.058 ± 0.005 ↓ | 2.11× HIGH / 1.15× |
| 0.7 | +0.000 ± 0.000 / +0.000 ± 0.000 pass | -0.142 ± 0.008 ↓ | -0.134 ± 0.009 ↓ | +0.000 ± 0.003 | -0.102 ± 0.005 ↓ | 3.06× HIGH / 1.30× |
| 0.9 | +0.000 ± 0.000 / +0.000 ± 0.000 pass | -0.256 ± 0.010 ↓ | -0.232 ± 0.009 ↓ | -0.027 ± 0.008 ↓ | -0.147 ± 0.008 ↓ | 131.13× HIGH / 1.69× |

Reported, not scored (learning on, vs the normal copy):

| loss | completeness, distinct / similar (both) | right memory, similar (both) | similar pairs: learning only / recall only | strengthening / weakening | activity while learning, DG / CA3 | DG in recall only |
|---|---|---|---|---|---|---|
| 0.1 | +0.009 ± 0.009 / -0.000 ± 0.004 | +0.031 ± 0.031 | -0.003 ± 0.004 / -0.001 ± 0.001 | 1.06× / 1.03× | 1.00× / 1.03× | 1.00× |
| 0.3 | -0.019 ± 0.009 ↓ / -0.007 ± 0.008 | +0.042 ± 0.018 ↑ | -0.023 ± 0.006 ↓ / -0.003 ± 0.003 | 1.22× / 1.11× | 1.00× / 1.11× | 1.00× |
| 0.5 | -0.070 ± 0.011 ↓ / -0.050 ± 0.007 ↓ | -0.042 ± 0.044 | -0.047 ± 0.004 ↓ / -0.005 ± 0.004 | 1.52× / 1.22× | 1.00× / 1.24× | 1.00× |
| 0.7 | -0.173 ± 0.012 ↓ / -0.127 ± 0.010 ↓ | -0.281 ± 0.069 ↓ | -0.101 ± 0.007 ↓ / -0.006 ± 0.004 | 2.23× / 1.37× | 1.00× / 1.48× | 1.00× |
| 0.9 | -0.265 ± 0.016 ↓ / -0.251 ± 0.011 ↓ | -0.594 ± 0.054 ↓ | -0.134 ± 0.007 ↓ / -0.021 ± 0.004 ↓ | 5.70× / 2.15× | 1.00× / 2.19× | 1.00× |

---

**Correction, 2026-12-26 (post hoc re-analysis, no new simulations; results/learning_free_check.md).**
The completeness verdicts above subtract the learning-off copy of each condition. The *confusion*
verdicts (column 4, "similar pairs") do not, so they cannot tell a change in the stored memories
from a change in how the circuit answers a cue. With the same subtraction applied:

- **Inhibition onto DG, verdict 4 is withdrawn.** A circuit that stored nothing reproduces nearly
  the whole effect (+0.042 of +0.055 at 0.9). Corrected, 0 of 5 levels clear 2 SE. "Similar
  memories are less confused" was a cue-response change, not a memory change.
- **Inhibition onto CA3, verdict 4 stands unchanged.** The learning-off effect is 0.000 at every
  level. New caveat: of the four levels where it holds, only 0.3 (-0.025 +/- 0.015, 11 of 12
  circuits) leaves CA3 activity inside the normal band; 0.5, 0.7 and 0.9 are flagged over-active.
