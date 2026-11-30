# Early Alzheimer's disease in the frozen hippocampus (AD1, AD2)

Seeds [81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92]; levels [0.1, 0.3, 0.5, 0.7, 0.9]. Differences are paired by circuit, mean ± standard error; a difference counts if it is larger than 2 standard errors. Pre-registered in the spec change log 2026-11-28.

Healthy: distinct memories 0.89, similar memories 0.77 (share of half-cues finding the right memory); DG cells active 0.044, CA3 0.045.

## AD1a: EC cell loss

| level | similar memories | distinct memories | DG active | CA3 active |
|---|---|---|---|---|
| 0.1 | -0.03 ± 0.06 | -0.08 ± 0.04 | 0.044 | 0.044 |
| 0.3 | -0.11 ± 0.04 impaired | -0.21 ± 0.05 impaired | 0.042 | 0.041 |
| 0.5 | -0.22 ± 0.08 impaired | -0.42 ± 0.06 impaired | 0.038 | 0.035 |
| 0.7 | -0.54 ± 0.06 impaired | -0.57 ± 0.04 impaired | 0.022 | 0.021 |
| 0.9 | -0.77 ± 0.04 impaired | -0.79 ± 0.02 impaired | 0.001 | 0.001 |

**AD1a PARTIAL**: similar memories impaired with distinct ones not, at 0/5 levels (needs ≥ 2); similar impaired at 4/5.

## AD1b: loss of inhibition in DG/CA3

| level | similar memories | distinct memories | DG active | CA3 active |
|---|---|---|---|---|
| 0.1 | +0.00 ± 0.05 | -0.08 ± 0.04 impaired | 0.046 | 0.047 |
| 0.3 | -0.07 ± 0.04 impaired | -0.15 ± 0.05 impaired | 0.049 | 0.054 |
| 0.5 | -0.17 ± 0.07 impaired | -0.28 ± 0.05 impaired | 0.054 | 0.063 |
| 0.7 | -0.28 ± 0.07 impaired | -0.50 ± 0.06 impaired | 0.064 | 0.083 |
| 0.9 | -0.74 ± 0.05 impaired | -0.83 ± 0.02 impaired | 0.097 | 0.238 |

**AD1b PARTIAL**: similar memories impaired with distinct ones not, at 0/5 levels (needs ≥ 2); similar impaired at 4/5.

## AD2: levetiracetam on the overactive circuit (inhibition loss 0.5)

Disease vs healthy, similar memories: -0.17 ± 0.07.

| level | diseased: similar | diseased: distinct | healthy: similar | healthy: distinct | DG active (diseased) |
|---|---|---|---|---|---|
| 0.1 | +0.08 ± 0.05 | +0.12 ± 0.06 | +0.07 ± 0.05 | +0.02 ± 0.04 | 0.060 |
| 0.3 | -0.11 ± 0.07 | -0.01 ± 0.06 | -0.24 ± 0.06 | -0.21 ± 0.06 | 0.069 |
| 0.5 | -0.61 ± 0.06 | -0.52 ± 0.04 | -0.77 ± 0.04 | -0.79 ± 0.02 | 0.069 |

**AD2 FAIL**: similar memories better than untreated disease at 0/3 of the lowest levels (needs ≥ 2). Healthy-circuit columns are reported, not scored; levels 0.7–0.9 were not run.

## Summary

| test | result |
|---|---|
| AD1a | partial |
| AD1b | partial |
| AD2 | fail |

Note: the hyperactivity in AD1b/AD2 is put in by weakening inhibition, so higher DG/CA3 activity there is a check of the mechanism, not a result.

**Correction, 2026-11-30:** scores and numbers above are unchanged, but read the 2026-11-30 corrections in the change log of `docs/spec_virtual_brain.md` before interpreting them. Which memory set fails first is not established, and AD1-AD2 have no learning-off control.

**SUPERSEDED, 2026-11-30:** the recall scores above come from a scoring bug (each stored memory was compared with a different recall), so verdicts based on them are not valid. See the change log in `docs/spec_virtual_brain.md`. The original numbers are kept as a record.
