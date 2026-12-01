# When does the drug act: learning, recall or both?

Seeds [101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112]; levels [0.1, 0.3, 0.5, 0.7, 0.9]; code commit 11cd156. Rules: spec change log (written before this run). Differences are paired by circuit, mean ± standard error; ↓ / ↑ = beyond 2 standard errors. "Not clear" does not mean "no effect".

Placebo gain from learning list 2 (completeness, learning on minus off): +0.27 ± 0.01 ↑. List 1 completeness when list 2 is not learned (no interference) minus normal: +0.08 ± 0.01 ↑.

## scopolamine

**Re-test of D1 on new circuits: PASS** (drug in both phases, right-memory score, the same rule as before).

| level | list 2 | list 1 |
|---|---|---|
| 0.1 | -0.05 ± 0.03 | +0.07 ± 0.04 |
| 0.3 | -0.20 ± 0.04 ↓ | +0.08 ± 0.04 ↑ |
| 0.5 | -0.26 ± 0.06 ↓ | +0.01 ± 0.06 |
| 0.7 | -0.26 ± 0.05 ↓ | +0.02 ± 0.06 |
| 0.9 | -0.31 ± 0.06 ↓ | -0.01 ± 0.05 |

**Which step?** Change in the gain from learning list 2, compared with placebo:

| level | drug in learning only | drug in recall only | both (not used for the answer) |
|---|---|---|---|
| 0.1 | -0.05 ± 0.01 ↓ | +0.01 ± 0.01 | -0.04 ± 0.01 ↓ |
| 0.3 | -0.12 ± 0.01 ↓ | +0.01 ± 0.01 | -0.12 ± 0.01 ↓ |
| 0.5 | -0.18 ± 0.01 ↓ | +0.01 ± 0.00 ↑ | -0.18 ± 0.01 ↓ |
| 0.7 | -0.21 ± 0.01 ↓ | +0.01 ± 0.01 | -0.21 ± 0.01 ↓ |
| 0.9 | -0.25 ± 0.01 ↓ | +0.01 ± 0.01 | -0.24 ± 0.01 ↓ |

- Drug in **learning** only: **reduces the gain from learning**
- Drug in **recall** only: **no clear effect**

Reported, not scored (completeness differences from placebo; strengthening is relative to placebo):

| level | when | list 2, learning on | list 2, learning off | list 1, learning on | connection strengthening | CA3 Hz in recall |
|---|---|---|---|---|---|---|
| 0.1 | learn | -0.03 ± 0.01 ↓ | +0.02 ± 0.01 ↑ | +0.03 ± 0.00 ↑ | 0.88× | 2.28 |
| 0.1 | recall | +0.00 ± 0.00 | -0.01 ± 0.00 | -0.00 ± 0.00 | 1.00× | 2.46 |
| 0.1 | both | -0.03 ± 0.00 ↓ | +0.01 ± 0.00 ↑ | +0.03 ± 0.01 ↑ | 0.88× | 2.34 |
| 0.3 | learn | -0.06 ± 0.01 ↓ | +0.06 ± 0.01 ↑ | +0.05 ± 0.01 ↑ | 0.65× | 2.09 |
| 0.3 | recall | -0.01 ± 0.00 ↓ | -0.02 ± 0.01 ↓ | -0.01 ± 0.01 | 1.00× | 2.58 |
| 0.3 | both | -0.07 ± 0.01 ↓ | +0.05 ± 0.01 ↑ | +0.06 ± 0.01 ↑ | 0.65× | 2.18 |
| 0.5 | learn | -0.09 ± 0.01 ↓ | +0.10 ± 0.01 ↑ | +0.08 ± 0.01 ↑ | 0.45× | 1.94 |
| 0.5 | recall | -0.01 ± 0.00 | -0.02 ± 0.00 ↓ | -0.02 ± 0.01 ↓ | 1.00× | 2.64 |
| 0.5 | both | -0.10 ± 0.02 ↓ | +0.09 ± 0.01 ↑ | +0.07 ± 0.01 ↑ | 0.45× | 2.10 |
| 0.7 | learn | -0.09 ± 0.02 ↓ | +0.12 ± 0.01 ↑ | +0.09 ± 0.01 ↑ | 0.26× | 1.85 |
| 0.7 | recall | -0.01 ± 0.00 ↓ | -0.03 ± 0.00 ↓ | -0.03 ± 0.01 ↓ | 1.00× | 2.72 |
| 0.7 | both | -0.09 ± 0.01 ↓ | +0.13 ± 0.01 ↑ | +0.09 ± 0.01 ↑ | 0.26× | 2.04 |
| 0.9 | learn | -0.10 ± 0.02 ↓ | +0.15 ± 0.01 ↑ | +0.10 ± 0.01 ↑ | 0.09× | 1.72 |
| 0.9 | recall | -0.02 ± 0.00 ↓ | -0.03 ± 0.01 ↓ | -0.03 ± 0.01 ↓ | 1.00× | 2.79 |
| 0.9 | both | -0.08 ± 0.02 ↓ | +0.16 ± 0.01 ↑ | +0.10 ± 0.01 ↑ | 0.09× | 1.95 |

## ketamine

**Re-test of D3 on new circuits: PASS** (drug in both phases, right-memory score, the same rule as before).

| level | list 2 | list 1 |
|---|---|---|
| 0.1 | -0.08 ± 0.04 | +0.11 ± 0.03 ↑ |
| 0.3 | -0.25 ± 0.04 ↓ | +0.13 ± 0.03 ↑ |
| 0.5 | -0.42 ± 0.03 ↓ | +0.09 ± 0.04 ↑ |
| 0.7 | -0.72 ± 0.05 ↓ | -0.07 ± 0.05 |
| 0.9 | -0.83 ± 0.04 ↓ | -0.39 ± 0.03 ↓ |

**Which step?** Change in the gain from learning list 2, compared with placebo:

| level | drug in learning only | drug in recall only | both (not used for the answer) |
|---|---|---|---|
| 0.1 | -0.05 ± 0.01 ↓ | +0.00 ± 0.01 | -0.05 ± 0.01 ↓ |
| 0.3 | -0.16 ± 0.01 ↓ | -0.00 ± 0.01 | -0.17 ± 0.01 ↓ |
| 0.5 | -0.24 ± 0.01 ↓ | -0.01 ± 0.01 | -0.24 ± 0.01 ↓ |
| 0.7 | -0.29 ± 0.01 ↓ | -0.12 ± 0.02 ↓ | -0.28 ± 0.01 ↓ |
| 0.9 | -0.28 ± 0.01 ↓ | -0.22 ± 0.01 ↓ | -0.27 ± 0.01 ↓ |

- Drug in **learning** only: **reduces the gain from learning**
- Drug in **recall** only: **no clear effect**

Reported, not scored (completeness differences from placebo; strengthening is relative to placebo):

| level | when | list 2, learning on | list 2, learning off | list 1, learning on | connection strengthening | CA3 Hz in recall |
|---|---|---|---|---|---|---|
| 0.1 | learn | -0.05 ± 0.01 ↓ | +0.00 ± 0.01 | +0.02 ± 0.01 ↑ | 0.88× | 2.17 |
| 0.1 | recall | -0.01 ± 0.01 | -0.01 ± 0.01 ↓ | -0.00 ± 0.00 | 1.00× | 2.40 |
| 0.1 | both | -0.06 ± 0.01 ↓ | -0.00 ± 0.00 | +0.03 ± 0.00 ↑ | 0.88× | 2.16 |
| 0.3 | learn | -0.16 ± 0.01 ↓ | +0.00 ± 0.00 | +0.06 ± 0.01 ↑ | 0.58× | 1.77 |
| 0.3 | recall | -0.04 ± 0.01 ↓ | -0.04 ± 0.01 ↓ | -0.02 ± 0.01 ↓ | 1.00× | 2.11 |
| 0.3 | both | -0.19 ± 0.01 ↓ | -0.02 ± 0.01 ↓ | +0.04 ± 0.01 ↑ | 0.58× | 1.40 |
| 0.5 | learn | -0.22 ± 0.01 ↓ | +0.01 ± 0.01 ↑ | +0.06 ± 0.01 ↑ | 0.28× | 1.52 |
| 0.5 | recall | -0.10 ± 0.01 ↓ | -0.09 ± 0.01 ↓ | -0.06 ± 0.01 ↓ | 1.00× | 1.55 |
| 0.5 | both | -0.32 ± 0.01 ↓ | -0.08 ± 0.01 ↓ | -0.01 ± 0.01 | 0.28× | 0.71 |
| 0.7 | learn | -0.28 ± 0.01 ↓ | +0.02 ± 0.00 ↑ | +0.07 ± 0.01 ↑ | 0.04× | 1.45 |
| 0.7 | recall | -0.32 ± 0.02 ↓ | -0.20 ± 0.01 ↓ | -0.20 ± 0.02 ↓ | 1.00× | 0.75 |
| 0.7 | both | -0.47 ± 0.01 ↓ | -0.19 ± 0.01 ↓ | -0.17 ± 0.02 ↓ | 0.04× | 0.25 |
| 0.9 | learn | -0.27 ± 0.01 ↓ | +0.02 ± 0.00 ↑ | +0.09 ± 0.01 ↑ | 0.00× | 1.72 |
| 0.9 | recall | -0.48 ± 0.01 ↓ | -0.26 ± 0.01 ↓ | -0.38 ± 0.01 ↓ | 1.00× | 0.24 |
| 0.9 | both | -0.53 ± 0.01 ↓ | -0.26 ± 0.01 ↓ | -0.35 ± 0.01 ↓ | 0.00× | 0.09 |
