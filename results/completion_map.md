# Where completing a memory turns into completing the wrong one

Circuits 221-232 (12 circuits), 6912 recalls. Rules and thresholds fixed before the run (spec change log, 2026-12-26). Each recall is sorted into one of four outcomes rather than scored only for completeness: **correct** (its own code wins clearly), **wrong** (another memory's code wins clearly), **blend** (neither wins by that much) and **nothing** (the response matches no code at all). A code wins by 0.05; below 0.05 the response matches no code at all. The outcome turns on which code wins rather than on an absolute bar, because the codes are recorded from the untrained circuit, so an untrained circuit matches its own code well by construction.

Completeness, the single score used everywhere else in this project, is in the last column of every table so the two can be compared directly.

## What this found

Between the least similar memories and the most, the share of recalls returning the **wrong** memory rises from 12% to 31%. Over the same range mean completeness does not fall - it **rises**, from 0.357 to 0.416. The one score this project uses everywhere else is therefore not merely blind to a circuit confidently returning the wrong memory; across similarity it moves the wrong way, because a response that matches a rival closely also matches its own code reasonably well. A readout that cannot separate those two is the whole problem.

When the circuit did return the wrong memory it was the deliberately similar partner 39% of the time, against 4% if it were picking among the 23 rivals at random, so the confusion is structured rather than noise.

## Healthy, before any interference

### By how much of the cue is given

| cue given | correct | blend | wrong | nothing | completeness |
|---|---|---|---|---|---|
| 0.2 | 17% | 23% | 25% | 35% | 0.140 |
| 0.4 | 51% | 21% | 28% | 0% | 0.372 |
| 0.6 | 64% | 22% | 15% | 0% | 0.464 |
| 0.8 | 71% | 20% | 9% | 0% | 0.500 |

### By how similar the two memories are

| overlap | correct | blend | wrong | nothing | completeness |
|---|---|---|---|---|---|
| 0.1 | 64% | 11% | 12% | 12% | 0.357 |
| 0.25 | 67% | 10% | 16% | 7% | 0.368 |
| 0.4 | 57% | 15% | 18% | 10% | 0.337 |
| 0.55 | 47% | 23% | 20% | 10% | 0.341 |
| 0.7 | 41% | 38% | 18% | 4% | 0.395 |
| 0.85 | 29% | 31% | 31% | 8% | 0.416 |

### The boundary itself

Share of recalls that returned **the wrong memory**, by overlap and cue. This is the cell the experiment exists to find.

| overlap \\ cue | 0.2 | 0.4 | 0.6 | 0.8 |
|---|---|---|---|---|
| 0.1 | 17% | 21% | 8% | 4% |
| 0.25 | 21% | 25% | 8% | 8% |
| 0.4 | 29% | 25% | 12% | 4% |
| 0.55 | 29% | 29% | 17% | 4% |
| 0.7 | 29% | 21% | 17% | 4% |
| 0.85 | 25% | 46% | 25% | 29% |

Worst cell: overlap 0.85, cue 0.4 — **46% ± 19%** wrong (2 SE over circuits), with completeness 0.43 and 0% returning nothing.


And the same cells scored the usual way, as mean completeness:

| overlap \\ cue | 0.2 | 0.4 | 0.6 | 0.8 |
|---|---|---|---|---|
| 0.1 | 0.11 | 0.37 | 0.43 | 0.51 |
| 0.25 | 0.13 | 0.37 | 0.47 | 0.51 |
| 0.4 | 0.10 | 0.32 | 0.45 | 0.48 |
| 0.55 | 0.13 | 0.35 | 0.42 | 0.46 |
| 0.7 | 0.20 | 0.39 | 0.48 | 0.50 |
| 0.85 | 0.16 | 0.43 | 0.53 | 0.55 |

When the circuit returned the wrong memory, it was the similar partner **39%** of the time (1 of 23 rivals, so 4% if it were picking at random).

## Does storing more memories bury the old ones?

The same 12 memories, recalled before and after 12 further memories were stored.

- **before the second list:** correct 51%, blend 21%, wrong 19%, nothing 9%; completeness 0.369
- **after the second list:** correct 41%, blend 27%, wrong 24%, nothing 7%; completeness 0.312

Change in completeness: **-0.057 ± 0.014** (2 SE over 12 circuits), falling in 12 of 12.

## Scored a second way

Every recall above is scored by the correlation between the response and the code. Scored instead by which cells fired, ignoring how fast, the two land on the same outcome for only **48%** of all 6912 recalls, which looks alarming until you see why. The two margins agree on the underlying quantity at **0.87**. What differs is their scale: the spread of the second measure is 0.048 against 0.177, so the fixed 0.05 margin is wider than the whole spread of the second measure and drops nearly everything into *blend*. That is a badly scaled threshold, not a disagreement about the circuit.

| scoring | correct | blend | wrong | nothing |
|---|---|---|---|---|
| correlation (used) | 51% | 21% | 19% | 9% |
| which cells fired | 26% | 54% | 4% | 17% |

So the fair comparison drops the threshold and reads the margin itself. Every finding above survives the change of measure, on a scale about four times smaller:

| finding | correlation | which cells fired |
|---|---|---|
| margin at overlap 0.1 | +0.153 | +0.041 |
| margin at overlap 0.85 | -0.003 | +0.002 |
| margin in the worst cell (overlap 0.85, cue 0.4) | -0.030 | -0.004 |
| margin before the second list | +0.088 | +0.024 |
| margin after the second list | +0.033 | +0.011 |
| margin with CA3 inhibition -0.7 | -0.015 | -0.011 |

Both measures put the margin at or below zero in the hardest cell and with CA3 inhibition at 0.7, meaning the rival memory wins on average. Two measures that count different things, one rate-based and one identity-based, agree on that.

## With CA3 inhibition weakened

Learning-off copies are listed beside each condition, because a 2026-12-26 re-analysis showed an uncorrected measure can report a cue-response change as a memory change (results/learning_free_check.md). An outcome shift that also appears with learning off is not about the memories.

| condition | learning | correct | blend | wrong | nothing | completeness |
|---|---|---|---|---|---|---|
| normal | on | 51% | 21% | 19% | 9% | 0.369 |
| normal | off | 49% | 22% | 12% | 16% | 0.191 |
| CA3 inhibition -0.3 | on | 46% | 23% | 23% | 9% | 0.360 |
| CA3 inhibition -0.3 | off | 49% | 22% | 12% | 16% | 0.191 |
| CA3 inhibition -0.7 | on | 19% | 42% | 31% | 8% | 0.265 |
| CA3 inhibition -0.7 | off | 49% | 23% | 12% | 16% | 0.192 |
