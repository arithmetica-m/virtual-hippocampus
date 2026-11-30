# Drug tests in healthy volunteers (D1-D6), frozen circuit

Seeds [61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72]; sweep levels [0.1, 0.3, 0.5, 0.7, 0.9] (share of the target engaged). Differences are drug minus placebo, paired by circuit, mean ± standard error. A difference counts if it is larger than 2 standard errors.

Placebo: list 1 0.75, list 2 0.90 (share of half-cues finding the right memory).

## D1 scopolamine

| level | list 2 (learned on drug) | list 1 (learned before) |
|---|---|---|
| 0.1 | -0.03 ± 0.03 | +0.07 ± 0.03 better |
| 0.3 | -0.18 ± 0.04 impaired | +0.11 ± 0.05 better |
| 0.5 | -0.30 ± 0.04 impaired | +0.09 ± 0.06 |
| 0.7 | -0.32 ± 0.05 impaired | +0.06 ± 0.06 |
| 0.9 | -0.43 ± 0.05 impaired | +0.02 ± 0.04 |

**D1 PASS**: list 2 impaired with list 1 spared at 4/5 levels (needs ≥ 3).

## D2 lorazepam

| level | list 2 (learned on drug) | list 1 (learned before) |
|---|---|---|
| 0.1 | +0.02 ± 0.03 | +0.04 ± 0.03 |
| 0.3 | -0.02 ± 0.03 | +0.07 ± 0.03 better |
| 0.5 | -0.01 ± 0.04 | +0.08 ± 0.02 better |
| 0.7 | -0.09 ± 0.04 impaired | +0.13 ± 0.05 better |
| 0.9 | -0.12 ± 0.04 impaired | +0.13 ± 0.05 better |

**D2 FAIL**: list 2 impaired with list 1 spared at 2/5 levels (needs ≥ 3); list 1 better than placebo at 2/5 (retrograde facilitation).

## D3 ketamine

| level | list 2 (learned on drug) | list 1 (learned before) |
|---|---|---|
| 0.1 | -0.08 ± 0.04 impaired | +0.12 ± 0.04 better |
| 0.3 | -0.32 ± 0.06 impaired | +0.16 ± 0.05 better |
| 0.5 | -0.49 ± 0.06 impaired | +0.14 ± 0.06 better |
| 0.7 | -0.68 ± 0.05 impaired | -0.05 ± 0.08 |
| 0.9 | -0.86 ± 0.03 impaired | -0.46 ± 0.06 worse |

**D3 PASS**: list 2 impaired with list 1 spared at 4/5 levels (needs ≥ 3).

## D4 donepezil reverses scopolamine

| level | scopolamine alone, list 2 | + donepezil, list 2 | improvement |
|---|---|---|---|
| 0.1 | -0.03 | +0.00 | +0.03 ± 0.03 |
| 0.3 | -0.18 | +0.00 | +0.18 ± 0.04 reversed |
| 0.5 | -0.30 | +0.00 | +0.30 ± 0.04 reversed |
| 0.7 | -0.32 | +0.00 | +0.32 ± 0.05 reversed |
| 0.9 | -0.43 | +0.00 | +0.43 ± 0.05 reversed |

**D4 PASS**: donepezil improves list 2 over scopolamine alone at 4/5 levels (needs ≥ 3).

## D5 placebo

The simulation is deterministic: the placebo condition gives exactly the drug-free numbers, so D5 checks only that the drug pipeline adds nothing by itself. The noise floor for all tests is the spread across the 12 circuits (the ± values).

**D5 PASS** (by construction; not evidence).

## D6 physostigmine during sleep (proxy: hippocampal replay)

Placebo sleep: 179.2 replay bursts, replay strength 36.17; recall after sleep 0.91, after awake gap 0.93.

| level | replay strength in sleep | recall after sleep | recall after awake gap |
|---|---|---|---|
| 0.1 | -0.67 ± 0.93 | +0.03 ± 0.01 | +0.00 ± 0.00 |
| 0.3 | -0.43 ± 1.22 | +0.02 ± 0.04 | +0.00 ± 0.00 |
| 0.5 | -1.81 ± 1.23 | -0.15 ± 0.04 | +0.00 ± 0.00 |
| 0.7 | -3.31 ± 3.75 | -0.61 ± 0.06 | +0.00 ± 0.00 |
| 0.9 | +2.30 ± 5.70 | -0.72 ± 0.04 | +0.00 ± 0.00 |

**D6 FAIL** (proxy; at most partial): drug in sleep reduces replay with the awake drug harmless at 0/5 levels (needs ≥ 3).

## Summary

| test | result |
|---|---|
| D1 | pass |
| D2 | fail |
| D3 | pass |
| D4 | pass |
| D5 | pass (pipeline check) |
| D6 | fail |

Honesty note (D1): acetylcholine gates hippocampal learning in this model (`ach_ltp`, Huerta & Lisman 1993; Hasselmo 1999), which gives scopolamine a direct route to weaker learning.