# Virtual brain, week 3: forgetting, sleep and the cortex (no drugs)

Circuits (seeds): [24, 25, 26]. Sleep or awake gap: 10 s. Produced by scripts/brain_week3.py.

Numbers are the share of the 10 first memories whose half-cue brought back the right pattern (best match among all memories learned so far; version 2: later memories share 50% of their input with a first memory).

## Cortex read-out, hippocampus connected

| group | after learning | after the gap | after 10 more | after 20 more |
|---|---|---|---|---|
| sleep | 0.67 | 0.90 | 0.00 | 0.00 |
| awake | 0.67 | 0.80 | 0.00 | 0.00 |
| no_ripple | 0.67 | 0.80 | 0.00 | 0.00 |

## Cortex read-out, hippocampus disconnected

| group | after learning | after the gap | after 10 more | after 20 more |
|---|---|---|---|---|
| sleep | 0.57 | 0.40 | 0.30 | 0.50 |
| awake | 0.57 | 0.43 | 0.40 | 0.50 |
| no_ripple | 0.57 | 0.47 | 0.40 | 0.47 |

## Hippocampus (CA3) read-out

| group | after learning | after the gap | after 10 more | after 20 more |
|---|---|---|---|---|
| sleep | 0.97 | 0.90 | 0.83 | 0.70 |
| awake | 0.97 | 0.97 | 0.80 | 0.80 |
| no_ripple | 0.97 | 0.93 | 0.90 | 0.73 |

## Tests

| test | result | numbers |
|---|---|---|
| C3 memories fade as more are learned | pass | CA3 best-match rate after 0 / 10 / 20 more memories: 0.97 / 0.80 / 0.80 |
| C4 sleep protects against later interference | FAIL | sleep minus awake: +0.00, higher in 0 of 3 circuits |
| C5 cortex holds the memory without the hippocampus | FAIL | cortex alone: before sleep 0.57, after sleep 0.40, after awake gap 0.43 |

Control (sleep with bursts suppressed): cortex alone after the gap 0.47 (awake group 0.43, sleep group 0.40).
