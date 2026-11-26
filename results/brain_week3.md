# Virtual brain, week 3: forgetting, sleep and the cortex (no drugs)

Circuits (seeds): [51, 52, 53, 54, 55, 56]. Sleep or awake gap: 10 s. Produced by scripts/brain_week3.py.

Numbers are the share of the 10 first memories whose half-cue brought back the right pattern (best match among all memories learned so far; version 2: later memories share 50% of their input with a first memory).

## Cortex read-out, hippocampus connected

| group | after learning | after the gap | after 10 more | after 20 more |
|---|---|---|---|---|
| sleep | 0.10 | 0.10 | 0.10 | 0.10 |
| awake | 0.10 | 0.10 | 0.10 | 0.10 |
| no_ripple | 0.10 | 0.10 | 0.10 | 0.10 |

## Cortex read-out, hippocampus disconnected

| group | after learning | after the gap | after 10 more | after 20 more |
|---|---|---|---|---|
| sleep | 0.10 | 0.10 | 0.10 | 0.10 |
| awake | 0.10 | 0.10 | 0.10 | 0.10 |
| no_ripple | 0.10 | 0.10 | 0.10 | 0.10 |

## Hippocampus (CA3) read-out

| group | after learning | after the gap | after 10 more | after 20 more |
|---|---|---|---|---|
| sleep | 0.87 | 0.93 | 0.72 | 0.50 |
| awake | 0.87 | 0.85 | 0.73 | 0.57 |
| no_ripple | 0.87 | 0.83 | 0.70 | 0.65 |

## Tests

| test | result | numbers |
|---|---|---|
| C3 memories fade as more are learned | pass | CA3 best-match rate after 0 / 10 / 20 more memories: 0.85 / 0.73 / 0.57 |
| C4, C5 | not run | no cortex in the frozen circuit; both recorded as FAILED in the 2026-11-24 dry runs (spec change log) |

Control (sleep with bursts suppressed): cortex alone after the gap 0.10 (awake group 0.10, sleep group 0.10).
