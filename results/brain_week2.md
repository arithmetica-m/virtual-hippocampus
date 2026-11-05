# Virtual brain, week 2: the hippocampus stores and recalls (calibration, no drugs)

Produced by scripts/brain_week2.py; 4 seeds each; ± is the standard error.

## C1 store and recall from half a cue

| | recall (correlation with the stored code) | right memory is best match |
|---|---|---|
| learning on | 0.52 ± 0.02 | 0.90 ± 0.04 |
| learning off (control) | 0.40 ± 0.02 | 0.92 ± 0.02 |

**C1 FAIL**: best-match rate 0.90 (needs ≥ 0.80), gain over control +0.12 (needs ≥ +0.15).

## C2 pattern separation (pairs sharing 80% of input cells)

| | input similarity | DG similarity | CA3 similarity |
|---|---|---|---|
| with DG | 0.78 ± 0.00 | 0.67 ± 0.01 | 0.71 ± 0.01 |
| DG removed (EC→CA3 ×[16, 16, 16, 16]) | 0.78 ± 0.00 | – | 0.95 ± 0.00 |

CA3 activity (share of cells > 10 Hz): with DG 0.15 ± 0.00, DG removed 0.04 ± 0.00.

**C2 PASS**: DG makes inputs less similar by +0.11 (needs ≥ 0.10); CA3 similarity is +0.24 lower with DG than without (needs > 0).
