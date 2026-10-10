# Person-fitted memory model: test results

Design, tests and pass marks were fixed beforehand in docs/spec_person_model.md.
Simulated patients: 100 life memories + 60 events logged during 180 days; 3 showings a day.

## T1 Recovery: does the estimated stage approach the true stage?

| after | average error | 90% range contains the truth | average width of the range |
|---|---|---|---|
| day 30 | 0.076 | 87% | 0.29 |
| day 90 | 0.045 | 93% | 0.18 |
| day 180 | 0.032 | 87% | 0.13 |

Coverage over days 30-180: 90%. Pass marks: error < 0.10 at day 90, < 0.07 at day 180, coverage 80-97%. **✅ pass**

## T2 Calibration: when it says 70%, is it right 70% of the time?

| it said | average prediction | what happened | showings |
|---|---|---|---|
| 0.0-0.2 | 0.13 | 0.13 | 3158 |
| 0.2-0.4 | 0.29 | 0.29 | 2075 |
| 0.4-0.6 | 0.49 | 0.52 | 1021 |
| 0.6-0.8 | 0.72 | 0.74 | 1930 |
| 0.8-1.0 | 0.89 | 0.89 | 24216 |

Expected calibration error: 0.005 (pass mark < 0.05). **✅ pass**

## T3 Better than a simple method?

| | accuracy of probabilities (Brier, lower is better) | ranking (AUC, higher is better) |
|---|---|---|
| the model | 0.1142 | 0.803 |
| remember each memory's past hit rate | 0.1555 | 0.721 |

**✅ pass**

## T4 Forecast: at day 90, predict the stage at day 180

Average error 0.072 (pass mark < 0.10). For comparison, assuming no further change: 0.078. **✅ pass**

## T5 Mismatch: the patient is the neural-network model (12 patients, 120 days)

| | calibration error | Brier | AUC |
|---|---|---|---|
| the model | 0.054 | 0.1122 | 0.506 |
| past hit rate | 0.076 | 0.1030 | 0.489 |

Estimated hippocampal damage vs true share of neurons lost: rank correlation 0.88 (range 0.80 to 0.93).
Pass marks: calibration error < 0.15, AUC > 0.65, correlation > 0.7. **❌ fail**

| it said | average prediction | what happened | showings |
|---|---|---|---|
| 0.2-0.4 | 0.34 | 0.90 | 92 |
| 0.4-0.6 | 0.50 | 0.89 | 258 |
| 0.6-0.8 | 0.70 | 0.91 | 363 |
| 0.8-1.0 | 0.89 | 0.90 | 3607 |

## T6 Planner: important memories still recallable a week after day 180 (40 patients)

| schedule | important memories kept | showings that truly came to mind |
|---|---|---|
| random | 0.765 ± 0.033 | 0.844 |
| rotation | 0.769 ± 0.034 | 0.821 |
| important first | 0.764 ± 0.033 | 0.921 |
| model | 0.758 ± 0.034 | 0.933 |

Model-based minus each other schedule, same patients (mean ± standard error): random: -0.007 ± 0.002; rotation: -0.010 ± 0.003; important first: -0.006 ± 0.004
Pass mark: more kept than every other schedule, with at least as many successful showings. **❌ fail**

## T7 Limits: the estimator is given wrong assumptions (30 patients each; no pass mark)

| what is wrong | stage error, day 90 | stage error, day 180 | 90% range contains truth | calibration error |
|---|---|---|---|---|
| nothing (T1-T2) | 0.045 | 0.032 | 90% | 0.005 |
| signals twice as noisy as assumed (slip, guess = 0.2) | 0.075 | 0.050 | 77% | 0.093 |
| consolidation twice as fast as assumed | 0.058 | 0.063 | 81% | 0.016 |

## Summary and honest reading

| test | result |
|---|---|
| T1 Recovery | ✅ stage error 0.045 at day 90 and 0.032 at day 180; the 90% range contains the truth 90% of the time |
| T2 Calibration | ✅ calibration error 0.005 |
| T3 Better than a simple method | ✅ Brier 0.114 vs 0.156; AUC 0.80 vs 0.72 |
| T4 Forecast | ✅ error 0.072, but only slightly better than assuming no change (0.078) |
| T5 Mismatch (neural patient) | ❌ failed |
| T6 Planner | ❌ failed |
| T7 Limits | documented |

**What T1–T4 show, and do not show.** When the patient follows the same equations the estimator
assumes, the estimator recovers the hidden stage, knows how sure it is, and predicts signals
better than a simple memory of past hits. This is a check that the method is implemented
correctly and that the signals carry enough information. It is **not** evidence about real
people. The forecast adds little: 90 days of data barely pin down the rate of change.

**Why T5 failed.** The neural-network patient hardly forgot anything. It was recognised about 90%
of the time throughout, even with 72% of its CA3 neurons dead, because its cortex had already
learned every memory and each showing taught it again. The estimator correctly tracked the
neuron loss (rank correlation 0.88), but it then **predicted forgetting that did not happen**: it
said 34% when 90% occurred. With almost nothing varying, there was nothing to rank (AUC 0.51,
and the simple method was no better at 0.49). Two lessons:

- when a person's memory works differently from the assumed model, the estimator can be
  confidently wrong;
- this particular neural patient was too robust to be a useful test. A harder mismatch patient
  (less replay, no direct teaching) is needed. It will be a *new* test, not a re-run of this one.

**Why T6 failed.** The model-based planner made showings succeed more often (93% vs 84% for
random), which matters for comfort. But it kept slightly *fewer* important memories (−0.7
points), and all four schedules kept about the same amount (76–77%). In this model, **what is
shown has almost no effect on what is retained**: old memories are safe whatever is shown, and
recent ones are lost once the hippocampus is damaged. So the honest claim for the planner is
"fewer failures", not "memories rescued". This agrees with the modest effects reported for
non-drug support.

**T7.** If the signals are twice as noisy as the estimator assumes, calibration error rises from
0.005 to 0.093 and the 90% range holds the truth only 77% of the time: it becomes
over-confident. A wrong consolidation rate hurts less. The noise level should therefore be
learned per person, not assumed.
