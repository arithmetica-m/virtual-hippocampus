# Virtual brain, week 3: forgetting, sleep and the cortex (no drugs)

Circuits (seeds): [24, 25, 26]. Sleep or awake gap: 10 s. Produced by scripts/brain_week3.py.

Numbers are the share of the 10 first memories whose half-cue brought back the right pattern (best match; chance 0.10).

## Cortex read-out, hippocampus connected

| group | after learning | after the gap | after 10 more | after 20 more |
|---|---|---|---|---|
| sleep | 0.67 | 0.80 | 0.60 | 0.43 |
| awake | 0.67 | 0.77 | 0.63 | 0.50 |
| no_ripple | 0.67 | 0.77 | 0.60 | 0.53 |

## Cortex read-out, hippocampus disconnected

| group | after learning | after the gap | after 10 more | after 20 more |
|---|---|---|---|---|
| sleep | 0.53 | 0.43 | 0.60 | 0.40 |
| awake | 0.53 | 0.53 | 0.70 | 0.43 |
| no_ripple | 0.53 | 0.50 | 0.67 | 0.40 |

## Hippocampus (CA3) read-out

| group | after learning | after the gap | after 10 more | after 20 more |
|---|---|---|---|---|
| sleep | 0.97 | 1.00 | 0.93 | 0.97 |
| awake | 0.97 | 1.00 | 0.97 | 1.00 |
| no_ripple | 0.97 | 0.93 | 1.00 | 1.00 |

## Tests

| test | result | numbers |
|---|---|---|
| C3 memories fade as more are learned | FAIL | CA3 best-match rate after 0 / 10 / 20 more memories: 1.00 / 0.97 / 1.00 |
| C4 sleep protects against later interference | FAIL | sleep minus awake: -0.03, higher in 1 of 3 circuits |
| C5 cortex holds the memory without the hippocampus | FAIL | cortex alone: before sleep 0.53, after sleep 0.43, after awake gap 0.53 |

Control (sleep with bursts suppressed): cortex alone after the gap 0.50 (awake group 0.53, sleep group 0.43).
