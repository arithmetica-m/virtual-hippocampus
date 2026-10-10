# Step 6e -- long-held beliefs and belief recovery (simulated lives)

Engine = step-5 learning engine (unified + adaptive). Train seeds 0-29, test 1000-1099.


## Budget 30

Tuning on train lives (overall / past_acc):  tenure 0.0: 0.845 / 0.572, tenure 0.5: 0.847 / 0.635, tenure 1.0: 0.852 / 0.729, tenure 2.0: 0.855 / 0.865, tenure 4.0: 0.853 / 0.983  -> chosen tenure = 4.0


| system | overall | current_acc | past_acc | important_recall | considered_f1 |
|---|---|---|---|---|---|
| before (no tenure, no recovery) | 0.840 | 0.985 | 0.583 | 0.784 | 0.861 |
| tenure 4.0 | 0.851 | 0.985 | 0.982 | 0.696 | 0.985 |
| tenure 4.0 + recovery 0.3 | 0.850 | 0.985 | 0.982 | 0.696 | 0.985 |

Paired differences vs 'before' (100 test lives):

- tenure 4.0, overall: +0.0106 (paired t-test p=8e-09)
- tenure 4.0, past_acc: +0.3982 (paired t-test p=3.1e-41)
- tenure 4.0, considered_f1: +0.1245 (paired t-test p=3.4e-36)
- tenure 4.0 + recovery 0.3, overall: +0.0105 (paired t-test p=9.8e-09)
- tenure 4.0 + recovery 0.3, past_acc: +0.3980 (paired t-test p=2.3e-41)
- tenure 4.0 + recovery 0.3, considered_f1: +0.1243 (paired t-test p=3.2e-36)

## Budget 60

Tuning on train lives (overall / past_acc):  tenure 0.0: 0.954 / 0.975, tenure 0.5: 0.954 / 0.990, tenure 1.0: 0.955 / 0.998, tenure 2.0: 0.955 / 0.998, tenure 4.0: 0.955 / 0.998  -> chosen tenure = 1.0


| system | overall | current_acc | past_acc | important_recall | considered_f1 |
|---|---|---|---|---|---|
| before (no tenure, no recovery) | 0.953 | 0.985 | 0.985 | 0.992 | 0.991 |
| tenure 1.0 | 0.953 | 0.985 | 0.991 | 0.991 | 0.992 |
| tenure 1.0 + recovery 0.3 | 0.953 | 0.985 | 0.991 | 0.991 | 0.993 |

Paired differences vs 'before' (100 test lives):

- tenure 1.0, overall: +0.0001 (paired t-test p=0.7)
- tenure 1.0, past_acc: +0.0061 (paired t-test p=0.016)
- tenure 1.0, considered_f1: +0.0015 (paired t-test p=0.0078)
- tenure 1.0 + recovery 0.3, overall: +0.0001 (paired t-test p=0.7)
- tenure 1.0 + recovery 0.3, past_acc: +0.0061 (paired t-test p=0.016)
- tenure 1.0 + recovery 0.3, considered_f1: +0.0019 (paired t-test p=0.0026)

## Chosen setting: tenure 2.0 (best overall on train lives at budget 30), 100 test lives

| budget | system | overall | current_acc | past_acc | important_recall | considered_f1 |
|---|---|---|---|---|---|---|
| 30 | before | 0.840 | 0.985 | 0.583 | 0.784 | 0.861 |
| 30 | tenure 2.0 | 0.852 | 0.985 | 0.903 | 0.724 | 0.953 |
| 60 | before | 0.953 | 0.985 | 0.985 | 0.992 | 0.991 |
| 60 | tenure 2.0 | 0.953 | 0.985 | 0.991 | 0.991 | 0.992 |

Budget 30, paired vs before: overall +0.012 (p=1e-11), past_acc +0.320, considered_f1 +0.092,
important_recall -0.061 (the trade-off: space moves from one-off events to long-held beliefs).
Budget 60: overall +0.000 (p=0.9) -- room for both. Recovery: no measurable effect on these
lives, as expected (simulated changes never favour returning to an old value).
