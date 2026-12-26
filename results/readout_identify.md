# Can you name the cause from activity, and does it help?

A re-analysis of the 252 saved simulations (circuits 201-212). **No new simulations, and post hoc:** written 2026-12-26. Everything is fitted leave-one-circuit-out, so no circuit helps build the rule that judges it.

## Measured while memories are stored

**Naming the cause from activity alone: 90%** correct over 240 simulations, against 25% for guessing.

| actually | called ca3_inh | called dg_inh | called scopolamine | called ketamine |
|---|---|---|---|---|
| ca3_inh | 55 | 5 | 0 | 0 |
| dg_inh | 1 | 59 | 0 | 0 |
| scopolamine | 2 | 1 | 57 | 0 |
| ketamine | 9 | 0 | 5 | 46 |

- best single measurement: **rate_dg** at 69%
- best pair: **rate_dg + cv_ca3** at 78%
- all 8 together: 90%

Reading the memory, balanced accuracy over the same simulations:

- one rule for every cause: **88%**
- a rule per cause, chosen by the guess above: **65%**
- a rule per cause, told the true cause: **68%** (an upper bound, not achievable without knowing the answer)

Read the two mechanism-aware lines cautiously: each per-cause rule is fitted on a third as many circuits-worth of data as the single global rule, so part of their shortfall is overfitting rather than a fact about mechanisms. The breakdown below does not share that problem, because it scores one rule, fitted once, inside each cause.

The same single global rule, scored separately inside each cause: ca3_inh 84%; dg_inh n/a (no damage); scopolamine 75%; ketamine 87%. Judging damaged against intact *within* one cause is the harder question, and the one a clinic faces. Where these are far below the pooled number, the pooled number is largely the rule telling causes apart rather than tracking memory.

## Measured while asleep, off task

**Naming the cause from activity alone: 76%** correct over 240 simulations, against 25% for guessing.

| actually | called ca3_inh | called dg_inh | called scopolamine | called ketamine |
|---|---|---|---|---|
| ca3_inh | 26 | 34 | 0 | 0 |
| dg_inh | 0 | 60 | 0 | 0 |
| scopolamine | 0 | 12 | 48 | 0 |
| ketamine | 0 | 12 | 0 | 48 |

- best single measurement: **sparse_ca3** at 68%
- best pair: **active_ca3 + cv_ca3** at 83%
- all 6 together: 76%

Reading the memory, balanced accuracy over the same simulations:

- one rule for every cause: **87%**
- a rule per cause, chosen by the guess above: **81%**
- a rule per cause, told the true cause: **90%** (an upper bound, not achievable without knowing the answer)

Read the two mechanism-aware lines cautiously: each per-cause rule is fitted on a third as many circuits-worth of data as the single global rule, so part of their shortfall is overfitting rather than a fact about mechanisms. The breakdown below does not share that problem, because it scores one rule, fitted once, inside each cause.

The same single global rule, scored separately inside each cause: ca3_inh 66%; dg_inh n/a (no damage); scopolamine 86%; ketamine 98%. Judging damaged against intact *within* one cause is the harder question, and the one a clinic faces. Where these are far below the pooled number, the pooled number is largely the rule telling causes apart rather than tracking memory.

## Measured while recalling

**Naming the cause from activity alone: 78%** correct over 240 simulations, against 25% for guessing.

| actually | called ca3_inh | called dg_inh | called scopolamine | called ketamine |
|---|---|---|---|---|
| ca3_inh | 35 | 25 | 0 | 0 |
| dg_inh | 0 | 59 | 1 | 0 |
| scopolamine | 0 | 9 | 51 | 0 |
| ketamine | 0 | 1 | 16 | 43 |

- best single measurement: **rate_dg_i** at 74%
- best pair: **rate_dg_i + active_ca3** at 82%
- all 8 together: 78%

Reading the memory, balanced accuracy over the same simulations:

- one rule for every cause: **83%**
- a rule per cause, chosen by the guess above: **58%**
- a rule per cause, told the true cause: **67%** (an upper bound, not achievable without knowing the answer)

Read the two mechanism-aware lines cautiously: each per-cause rule is fitted on a third as many circuits-worth of data as the single global rule, so part of their shortfall is overfitting rather than a fact about mechanisms. The breakdown below does not share that problem, because it scores one rule, fitted once, inside each cause.

The same single global rule, scored separately inside each cause: ca3_inh 50%; dg_inh n/a (no damage); scopolamine 87%; ketamine 99%. Judging damaged against intact *within* one cause is the harder question, and the one a clinic faces. Where these are far below the pooled number, the pooled number is largely the rule telling causes apart rather than tracking memory.
