# Validation suite -- does the engine behave like human memory?

Plan and pass rule fixed beforehand: docs/validation_plan.md.

## AI mode (the engine from steps 1-8)

| test | set | passes? | expected | measured |
|---|---|---|---|---|
| C1 forgetting curve | calibration | ❌ | falls with delay, fast then slower (power-like) | 5 min: 1.00; 1 day: 1.00; 2 days: 1.00; 7 days: 1.00; 30 days: 1.00 |
| C2 spacing effect | calibration | ❌ | spaced > massed, 7 days after the last session | massed (3 in a row): 1.00; spaced (3 days): 1.00 |
| C3 testing effect | calibration | ❌ | 7 days: test > restudy; 5 min: restudy >= test | restudy, 5 min: 1.00; test, 5 min: 1.00; restudy, 7 days: 1.00; test, 7 days: 1.00 |
| V1 sleep after learning | calibration (fixed) | ❌ | sleep > wake over the same 12 hours | sleep (learn 21:00, test 9:00): 1.00; wake (learn 9:00, test 21:00): 1.00 |
| V2 Ribot gradient | validation | ✅ | older memories survive damage better (relative to healthy) | learned 10 days before damage (damaged / healthy): 0.38; learned 30 days before damage (damaged / healthy): 0.57; learned 60 days before damage (damaged / healthy): 0.80; learned 120 days before damage (damaged / healthy): 1.00; learned 170 days before damage (damaged / healthy): 1.00 |
| V3 spaced retrieval with damage | calibration (seen failing) | ❌ | with damage 0.6: expanding > none and > massed, after 7 days | no practice: 0.41; massed retrieval (4 in a row): 0.41; expanding retrieval (15 min, 45 min, 2.4 h, 7 h): 0.41 |
| V4 errorless learning | calibration (fixed) | ❌ | errorless helps the memory-impaired more than the healthy | healthy, errorless: correct: 1.00; healthy, errorless: repeats the error: 0.00; healthy, errorful: correct: 1.00; healthy, errorful: repeats the error: 0.00; memory-impaired, errorless: correct: 0.25; memory-impaired, errorless: repeats the error: 0.00; memory-impaired, errorful: correct: 0.52; memory-impaired, errorful: repeats the error: 0.19; errorless advantage: impaired minus healthy: -0.27 |
| V5 emotion grows with delay | calibration (fixed) | ❌ | emotional advantage grows with delay | emotional, 5 min: 1.00; neutral, 5 min: 1.00; emotional, 7 days: 1.00; neutral, 7 days: 1.00 |
| V6 spacing sweet spot | validation (new) | ❌ | an optimal gap exists, near 10-30% of the 10-day delay | gap 0.001 d: 1.00; gap 0.5 d: 1.00; gap 1 d: 1.00; gap 2 d: 1.00; gap 3 d: 1.00; gap 5 d: 1.00; gap 8 d: 1.00 |
| V7 quiet rest after learning | validation (new) | ❌ | rest > busy, more so when memory is impaired | healthy, quiet rest: 1.00; healthy, busy (learns other items): 1.00; memory-impaired, quiet rest: 0.38; memory-impaired, busy (learns other items): 0.38 |

## Brain mode

| test | set | passes? | expected | measured |
|---|---|---|---|---|
| C1 forgetting curve | calibration | ✅ | falls with delay, fast then slower (power-like) | 5 min: 1.00; 1 day: 0.66; 2 days: 0.53; 7 days: 0.35; 30 days: 0.18 |
| C2 spacing effect | calibration | ✅ | spaced > massed, 7 days after the last session | massed (3 in a row): 0.66; spaced (3 days): 0.83 |
| C3 testing effect | calibration | ✅ | 7 days: test > restudy; 5 min: restudy >= test | restudy, 5 min: 1.00; test, 5 min: 1.00; restudy, 7 days: 0.70; test, 7 days: 0.96 |
| V1 sleep after learning | calibration (fixed) | ✅ | sleep > wake over the same 12 hours | sleep (learn 21:00, test 9:00): 0.89; wake (learn 9:00, test 21:00): 0.76 |
| V2 Ribot gradient | validation | ✅ | older memories survive damage better (relative to healthy) | learned 10 days before damage (damaged / healthy): 0.43; learned 30 days before damage (damaged / healthy): 0.69; learned 60 days before damage (damaged / healthy): 0.80; learned 120 days before damage (damaged / healthy): 0.89; learned 170 days before damage (damaged / healthy): 0.92 |
| V3 spaced retrieval with damage | calibration (seen failing) | ❌ | with damage 0.6: expanding > none and > massed, after 7 days | no practice: 0.17; massed retrieval (4 in a row): 0.33; expanding retrieval (15 min, 45 min, 2.4 h, 7 h): 0.39 |
| V4 errorless learning | calibration (fixed) | ❌ | errorless helps the memory-impaired more than the healthy | healthy, errorless: correct: 0.99; healthy, errorless: repeats the error: 0.00; healthy, errorful: correct: 1.00; healthy, errorful: repeats the error: 0.00; memory-impaired, errorless: correct: 0.30; memory-impaired, errorless: repeats the error: 0.00; memory-impaired, errorful: correct: 0.48; memory-impaired, errorful: repeats the error: 0.18; errorless advantage: impaired minus healthy: -0.17 |
| V5 emotion grows with delay | calibration (fixed) | ✅ | emotional advantage grows with delay | emotional, 5 min: 1.00; neutral, 5 min: 0.99; emotional, 7 days: 0.60; neutral, 7 days: 0.34 |
| V6 spacing sweet spot | validation (new) | ❌ | an optimal gap exists, near 10-30% of the 10-day delay | gap 0.001 d: 0.50; gap 0.5 d: 0.58; gap 1 d: 0.58; gap 2 d: 0.55; gap 3 d: 0.50; gap 5 d: 0.48; gap 8 d: 0.47 |
| V7 quiet rest after learning | validation (new) | ❌ | rest > busy, more so when memory is impaired | healthy, quiet rest: 0.34; healthy, busy (learns other items): 0.23; memory-impaired, quiet rest: 0.14; memory-impaired, busy (learns other items): 0.05 |


## Summary (brain mode, after two rounds of fixes)

| | result | counts as |
|---|---|---|
| C1 forgetting curve | ✅ | calibration |
| C2 spacing effect | ✅ (spaced 0.83 vs massed 0.66) | calibration |
| C3 testing effect | ✅ (7 days: test 0.96 vs restudy 0.70; equal at 5 min) | calibration |
| V1 sleep | ✅ (0.89 vs 0.76) | calibration: fixed after failing |
| **V2 Ribot gradient** | ✅ **untouched prediction**, passed on the first run | **validation** |
| V3 spaced retrieval with damage | ✅ on the declared replication (2,000 new items: expanding 0.35 > massed 0.21 > none 0.14); right direction but under 2 SE at 400 items | calibration: seen failing |
| V4 errorless learning | ❌ **opposite**: with damage, errorful learning scores higher (0.48 vs 0.30) and repeats the error 18% of the time | calibration, failing |
| V5 emotion grows with delay | ✅ (difference 0.01 at 5 min → 0.26 at 7 days) | calibration: fixed after failing |
| V6 spacing sweet spot | ⚠️ the shape is right (an optimum exists; too short and too long are both worse), but the best gap is 0.5–1 day (5–10% of the delay) vs ~2 days (~20%) in people | seen before the last fix |
| V7 quiet rest | ⚠️ rest beats busy in both groups (healthy 0.34 vs 0.23; impaired 0.14 vs 0.05); the impaired group loses more *relatively* (−64% vs −32%) but not in absolute points | calibration: fixed, with an assumed factor |

**What this means.**

- Only **one result is a clean, untouched prediction (V2)**. Most of the brain-mode
  mechanisms were added *because* a test failed, each from published theory. That is how
  computational models are normally built, but it means the suite shows **consistency with
  the findings, not independent proof**.
- New predictions are needed to test the model properly. The intervention experiments that
  come next will provide them.

**The one clear disagreement is a useful one.** The model says that, for a memory-impaired
learner, the testing benefit of attempting an answer can outweigh the cost of the errors. The
classic result (Baddeley & Wilson 1994) is the opposite, but later studies are mixed, and
errorful learning helps some patients. In the model, this depends on how often the impaired
learner's attempts are *right*: if attempts are mostly wrong, errors get strengthened; if
they are often right, retrieval practice wins. That is a specific, testable prediction about
**when** errorless learning should be preferred. It is recorded here as a disagreement, not
claimed as a finding.
