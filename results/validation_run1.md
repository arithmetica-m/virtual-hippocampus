# Validation suite -- does the engine behave like human memory?

Plan and pass rule fixed beforehand: docs/validation_plan.md.

## AI mode (the engine from steps 1-8)

| test | set | passes? | expected | measured |
|---|---|---|---|---|
| C1 forgetting curve | calibration | ❌ | falls with delay, fast then slower (power-like) | 5 min: 1.00; 1 day: 1.00; 2 days: 1.00; 7 days: 1.00; 30 days: 1.00 |
| C2 spacing effect | calibration | ❌ | spaced > massed, 7 days after the last session | massed (3 in a row): 1.00; spaced (3 days): 1.00 |
| C3 testing effect | calibration | ❌ | 7 days: test > restudy; 5 min: restudy >= test | restudy, 5 min: 1.00; test, 5 min: 1.00; restudy, 7 days: 1.00; test, 7 days: 1.00 |
| V1 sleep after learning | validation | ❌ | sleep > wake over the same 12 hours | sleep (learn 21:00, test 9:00): 1.00; wake (learn 9:00, test 21:00): 1.00 |
| V2 Ribot gradient | validation | ❌ | older memories survive damage better (relative to healthy) | learned 10 days before damage (damaged / healthy): 0.38; learned 30 days before damage (damaged / healthy): 0.57; learned 60 days before damage (damaged / healthy): 0.80; learned 120 days before damage (damaged / healthy): 1.00; learned 170 days before damage (damaged / healthy): 1.00 |
| V3 spaced retrieval with damage | validation | ❌ | with damage 0.6: expanding > none and > massed, after 7 days | no practice: 0.41; massed retrieval (4 in a row): 0.41; expanding retrieval (15 min, 45 min, 2.4 h, 7 h): 0.41 |
| V4 errorless learning | validation | ❌ | errorless helps the memory-impaired more than the healthy | healthy, errorless: correct: 1.00; healthy, errorless: repeats the error: 0.00; healthy, errorful: correct: 1.00; healthy, errorful: repeats the error: 0.00; memory-impaired, errorless: correct: 0.23; memory-impaired, errorless: repeats the error: 0.00; memory-impaired, errorful: correct: 0.27; memory-impaired, errorful: repeats the error: 0.17; errorless advantage: impaired minus healthy: -0.04 |
| V5 emotion grows with delay | validation | ❌ | emotional advantage grows with delay | emotional, 5 min: 1.00; neutral, 5 min: 1.00; emotional, 7 days: 1.00; neutral, 7 days: 1.00 |

## Brain mode

| test | set | passes? | expected | measured |
|---|---|---|---|---|
| C1 forgetting curve | calibration | ✅ | falls with delay, fast then slower (power-like) | 5 min: 1.00; 1 day: 0.54; 2 days: 0.41; 7 days: 0.22; 30 days: 0.12 |
| C2 spacing effect | calibration | ✅ | spaced > massed, 7 days after the last session | massed (3 in a row): 0.26; spaced (3 days): 0.35 |
| C3 testing effect | calibration | ❌ | 7 days: test > restudy; 5 min: restudy >= test | restudy, 5 min: 1.00; test, 5 min: 1.00; restudy, 7 days: 0.27; test, 7 days: 0.28 |
| V1 sleep after learning | validation | ❌ | sleep > wake over the same 12 hours | sleep (learn 21:00, test 9:00): 0.72; wake (learn 9:00, test 21:00): 0.72 |
| V2 Ribot gradient | validation | ✅ | older memories survive damage better (relative to healthy) | learned 10 days before damage (damaged / healthy): 0.49; learned 30 days before damage (damaged / healthy): 0.76; learned 60 days before damage (damaged / healthy): 0.85; learned 120 days before damage (damaged / healthy): 0.93; learned 170 days before damage (damaged / healthy): 0.94 |
| V3 spaced retrieval with damage | validation | ❌ | with damage 0.6: expanding > none and > massed, after 7 days | no practice: 0.13; massed retrieval (4 in a row): 0.14; expanding retrieval (15 min, 45 min, 2.4 h, 7 h): 0.12 |
| V4 errorless learning | validation | ❌ | errorless helps the memory-impaired more than the healthy | healthy, errorless: correct: 0.56; healthy, errorless: repeats the error: 0.00; healthy, errorful: correct: 0.59; healthy, errorful: repeats the error: 0.23; memory-impaired, errorless: correct: 0.14; memory-impaired, errorless: repeats the error: 0.00; memory-impaired, errorful: correct: 0.17; memory-impaired, errorful: repeats the error: 0.12; errorless advantage: impaired minus healthy: -0.00 |
| V5 emotion grows with delay | validation | ❌ | emotional advantage grows with delay | emotional, 5 min: 0.99; neutral, 5 min: 0.99; emotional, 7 days: 0.28; neutral, 7 days: 0.27 |

