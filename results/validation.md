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
| V6 spacing sweet spot | calibration (seen before round 4) | ❌ | an optimal gap exists, near 10-30% of the 10-day delay | gap 0.001 d: 1.00; gap 0.5 d: 1.00; gap 1 d: 1.00; gap 2 d: 1.00; gap 3 d: 1.00; gap 5 d: 1.00; gap 8 d: 1.00 |
| V7 quiet rest after learning | calibration (fixed) | ❌ | rest > busy, more so when memory is impaired | healthy, quiet rest: 1.00; healthy, busy (learns other items): 1.00; memory-impaired, quiet rest: 0.38; memory-impaired, busy (learns other items): 0.38 |
| V8 equal vs expanding practice | validation (new, round 4) | ❌ | 2 days: equal > expanding (10 min: expanding >= equal) | expanding, 10 min: 1.00; equal, 10 min: 1.00; expanding, 2 days: 1.00; equal, 2 days: 1.00 |
| V9 priming survives amnesia | weak check (round 4) | ✅ | recall impaired, word completion normal | healthy, word completion: 0.00; healthy, cued recall: 1.00; memory-impaired, word completion: 0.00; memory-impaired, cued recall: 0.23 |

## Brain mode

| test | set | passes? | expected | measured |
|---|---|---|---|---|
| C1 forgetting curve | calibration | ✅ | falls with delay, fast then slower (power-like) | 5 min: 1.00; 1 day: 0.66; 2 days: 0.53; 7 days: 0.35; 30 days: 0.18 |
| C2 spacing effect | calibration | ✅ | spaced > massed, 7 days after the last session | massed (3 in a row): 0.45; spaced (3 days): 0.65 |
| C3 testing effect | calibration | ❌ | 7 days: test > restudy; 5 min: restudy >= test | restudy, 5 min: 0.97; test, 5 min: 1.00; restudy, 7 days: 0.47; test, 7 days: 0.59 |
| V1 sleep after learning | calibration (fixed) | ✅ | sleep > wake over the same 12 hours | sleep (learn 21:00, test 9:00): 0.89; wake (learn 9:00, test 21:00): 0.76 |
| V2 Ribot gradient | validation | ✅ | older memories survive damage better (relative to healthy) | learned 10 days before damage (damaged / healthy): 0.43; learned 30 days before damage (damaged / healthy): 0.69; learned 60 days before damage (damaged / healthy): 0.80; learned 120 days before damage (damaged / healthy): 0.89; learned 170 days before damage (damaged / healthy): 0.92 |
| V3 spaced retrieval with damage | calibration (seen failing) | ❌ | with damage 0.6: expanding > none and > massed, after 7 days | no practice: 0.17; massed retrieval (4 in a row): 0.19; expanding retrieval (15 min, 45 min, 2.4 h, 7 h): 0.24 |
| V4 errorless learning | calibration (fixed) | ❌ | errorless helps the memory-impaired more than the healthy | healthy, errorless: correct: 0.80; healthy, errorless: repeats the error: 0.00; healthy, errorful: correct: 0.89; healthy, errorful: repeats the error: 0.07; memory-impaired, errorless: correct: 0.25; memory-impaired, errorless: repeats the error: 0.00; memory-impaired, errorful: correct: 0.32; memory-impaired, errorful: repeats the error: 0.19; errorless advantage: impaired minus healthy: 0.03 |
| V5 emotion grows with delay | calibration (fixed) | ✅ | emotional advantage grows with delay | emotional, 5 min: 1.00; neutral, 5 min: 0.99; emotional, 7 days: 0.60; neutral, 7 days: 0.34 |
| V6 spacing sweet spot | calibration (seen before round 4) | ✅ | an optimal gap exists, near 10-30% of the 10-day delay | gap 0.001 d: 0.35; gap 0.5 d: 0.44; gap 1 d: 0.47; gap 2 d: 0.45; gap 3 d: 0.42; gap 5 d: 0.40; gap 8 d: 0.40 |
| V7 quiet rest after learning | calibration (fixed) | ❌ | rest > busy, more so when memory is impaired | healthy, quiet rest: 0.34; healthy, busy (learns other items): 0.23; memory-impaired, quiet rest: 0.14; memory-impaired, busy (learns other items): 0.05 |
| V8 equal vs expanding practice | validation (new, round 4) | ❌ | 2 days: equal > expanding (10 min: expanding >= equal) | expanding, 10 min: 1.00; equal, 10 min: 1.00; expanding, 2 days: 0.72; equal, 2 days: 0.72 |
| V9 priming survives amnesia | weak check (round 4) | ✅ | recall impaired, word completion normal | healthy, word completion: 1.00; healthy, cued recall: 0.98; memory-impaired, word completion: 1.00; memory-impaired, cued recall: 0.23 |

