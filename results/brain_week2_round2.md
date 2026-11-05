# Virtual brain, week 2: the hippocampus stores and recalls (calibration, no drugs)

Produced by scripts/brain_week2.py; 4 seeds each; ± is the standard error.

## C1 store and recall from half a cue

| | recall (correlation with the stored code) | right memory is best match |
|---|---|---|
| learning on | 0.50 ± 0.01 | 0.75 ± 0.06 |
| learning off (control) | 0.36 ± 0.02 | 0.90 ± 0.07 |

**C1 FAIL**: best-match rate 0.75 (needs ≥ 0.80), gain over control +0.14 (needs ≥ +0.15).

## C2 pattern separation (pairs sharing 80% of input cells)

| | input similarity | DG similarity | CA3 similarity |
|---|---|---|---|
| with DG | 0.78 ± 0.00 | 0.67 ± 0.01 | 0.67 ± 0.02 |
| DG removed (EC→CA3 ×[16, 16, 1, 1]) | 0.78 ± 0.00 | – | 0.29 ± 0.19 |

CA3 activity (share of cells > 10 Hz): with DG 0.11 ± 0.00, DG removed 0.00 ± 0.00.

**C2 FAIL**: DG makes inputs less similar by +0.11 (needs ≥ 0.10); CA3 similarity is -0.37 lower with DG than without (needs > 0).
