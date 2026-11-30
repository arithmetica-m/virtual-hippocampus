# Drug tests in healthy volunteers (D1-D6), frozen circuit

Seeds [61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72]; sweep levels [0.1, 0.3, 0.5, 0.7, 0.9] (share of the target engaged). Differences are drug minus placebo, paired by circuit, mean ± standard error. A difference counts if it is larger than 2 standard errors.

Placebo: list 1 0.83, list 2 0.75 (share of half-cues finding the right memory).

## D1 scopolamine

| level | list 2 (learned on drug) | list 1 (learned before) |
|---|---|---|
| 0.1 | -0.06 ± 0.03 | -0.02 ± 0.05 |
| 0.3 | -0.17 ± 0.04 impaired | -0.03 ± 0.06 |
| 0.5 | -0.27 ± 0.04 impaired | -0.17 ± 0.08 worse |
| 0.7 | -0.38 ± 0.04 impaired | -0.20 ± 0.07 worse |
| 0.9 | -0.44 ± 0.05 impaired | -0.25 ± 0.05 worse |

**D1 PARTIAL**: list 2 impaired with list 1 spared at 1/5 levels (needs ≥ 3).

## D2 lorazepam

| level | list 2 (learned on drug) | list 1 (learned before) |
|---|---|---|
| 0.1 | -0.02 ± 0.02 | +0.01 ± 0.04 |
| 0.3 | -0.02 ± 0.05 | +0.04 ± 0.05 |
| 0.5 | -0.04 ± 0.04 | +0.03 ± 0.05 |
| 0.7 | -0.07 ± 0.03 impaired | +0.08 ± 0.04 |
| 0.9 | -0.13 ± 0.06 impaired | +0.06 ± 0.05 |

**D2 FAIL**: list 2 impaired with list 1 spared at 2/5 levels (needs ≥ 3); list 1 better than placebo at 0/5 (retrograde facilitation).

## D3 ketamine

| level | list 2 (learned on drug) | list 1 (learned before) |
|---|---|---|
| 0.1 | -0.04 ± 0.07 | +0.06 ± 0.04 |
| 0.3 | -0.12 ± 0.05 impaired | +0.02 ± 0.04 |
| 0.5 | -0.17 ± 0.03 impaired | +0.05 ± 0.05 |
| 0.7 | -0.29 ± 0.03 impaired | -0.14 ± 0.07 worse |
| 0.9 | -0.47 ± 0.05 impaired | -0.43 ± 0.04 worse |

**D3 PARTIAL**: list 2 impaired with list 1 spared at 2/5 levels (needs ≥ 3).

## D4 donepezil reverses scopolamine

| level | scopolamine alone, list 2 | + donepezil, list 2 | improvement |
|---|---|---|---|
| 0.1 | -0.06 | +0.00 | +0.06 ± 0.03 |
| 0.3 | -0.17 | +0.00 | +0.17 ± 0.04 reversed |
| 0.5 | -0.27 | +0.00 | +0.27 ± 0.04 reversed |
| 0.7 | -0.38 | +0.00 | +0.38 ± 0.04 reversed |
| 0.9 | -0.44 | +0.00 | +0.44 ± 0.05 reversed |

**D4 PASS**: donepezil improves list 2 over scopolamine alone at 4/5 levels (needs ≥ 3).

## D5 placebo

The simulation is deterministic: the placebo condition gives exactly the drug-free numbers, so D5 checks only that the drug pipeline adds nothing by itself. The noise floor for all tests is the spread across the 12 circuits (the ± values).

**D5 PASS** (by construction; not evidence).

## D6 physostigmine during sleep (proxy: hippocampal replay)

Placebo sleep: 179.2 replay bursts, replay strength 36.17; recall after sleep 0.89, after awake gap 0.92.

| level | replay strength in sleep | recall after sleep | recall after awake gap |
|---|---|---|---|
| 0.1 | -0.67 ± 0.93 | -0.02 ± 0.02 | +0.00 ± 0.00 |
| 0.3 | -0.43 ± 1.22 | -0.07 ± 0.03 | +0.00 ± 0.00 |
| 0.5 | -1.81 ± 1.23 | -0.28 ± 0.06 | +0.00 ± 0.00 |
| 0.7 | -3.31 ± 3.75 | -0.72 ± 0.04 | +0.00 ± 0.00 |
| 0.9 | +2.30 ± 5.70 | -0.72 ± 0.02 | +0.00 ± 0.00 |

**D6 FAIL** (proxy; at most partial): drug in sleep reduces replay with the awake drug harmless at 0/5 levels (needs ≥ 3).

## Summary

| test | result |
|---|---|
| D1 | partial |
| D2 | fail |
| D3 | partial |
| D4 | pass |
| D5 | pass (pipeline check) |
| D6 | fail |

Honesty note (D1): acetylcholine gates hippocampal learning in this model (`ach_ltp`, Huerta & Lisman 1993; Hasselmo 1999), which gives scopolamine a direct route to weaker learning.

**Correction, 2026-11-30:** scores and numbers above are unchanged, but read the 2026-11-30 corrections in the change log of `docs/spec_virtual_brain.md` before interpreting them. D6's awake result is built in (the drug could not act awake), and D1-D4 have no learning-off control.

**SUPERSEDED, 2026-11-30:** the recall scores above come from a scoring bug (each stored memory was compared with a different recall), so verdicts based on them are not valid. See the change log in `docs/spec_virtual_brain.md`. The original numbers are kept as a record.
