# Virtual brain, week 2: the hippocampus stores and recalls (calibration, no drugs)

Produced by scripts/brain_week2.py; seeds [51, 52, 53, 54, 55, 56]; ± is the standard error.

## C1 store and recall from half a cue

| | recall (correlation with the stored code) | right memory is best match |
|---|---|---|
| learning on | 0.58 ± 0.02 | 0.85 ± 0.06 |
| learning off (control) | 0.23 ± 0.01 | 0.90 ± 0.03 |

**C1 PASS**: best-match rate 0.85 (needs ≥ 0.80), gain over control +0.35 (needs ≥ +0.15).

## C2 pattern separation (pairs sharing 80% of input cells)

| | input similarity | DG similarity | CA3 similarity |
|---|---|---|---|
| with DG | 0.78 ± 0.00 | 0.62 ± 0.02 | 0.64 ± 0.02 |
| DG bypassed (EC→CA3 mossy-like ×[0.5, 0.5, 0.5, 0.25, 0.25, 0.25]) | 0.78 ± 0.00 | – | 0.79 ± 0.01 |

CA3 activity (share of cells > 10 Hz): with DG 0.05 ± 0.00, DG removed 0.05 ± 0.01.

**C2 PASS**: DG makes inputs less similar by +0.16 (needs ≥ 0.10); CA3 similarity is +0.15 lower with DG than without (needs > 0).
