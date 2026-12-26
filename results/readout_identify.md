# Can you name the cause from activity, and does it help?

A re-analysis of the 252 saved simulations (circuits 201-212). **No new simulations, and post hoc:** written 2026-12-26. Everything is fitted leave-one-circuit-out, so no circuit helps build the rule that judges it.

**Correction, same day.** The first version of this analysis reported that naming the cause does *not* help, and that even being told the true cause scored worse than one global rule. That was a bug of exactly the kind this project has now hit three times. Weak DG inhibition damages memory in no simulation, so a damage rule fitted inside that cause is undefined; the fallback made it call half of those 60 intact simulations damaged, which dragged the pooled score down and reversed the conclusion. A cause that never damages memory now gets the only correct rule, "intact", and the numbers below are the corrected ones.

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
- a rule per cause, chosen by the guess above: **93%**
- a rule per cause, told the true cause: **93%** (an upper bound, not achievable without knowing the answer)

Each per-cause rule is fitted on a third as many circuits-worth of data as the single global rule, so the mechanism-aware lines are if anything handicapped. The guessed-cause line nearly matches the told-the-truth line because naming the cause is accurate enough that the occasional mistake costs little.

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
- a rule per cause, chosen by the guess above: **94%**
- a rule per cause, told the true cause: **94%** (an upper bound, not achievable without knowing the answer)

Each per-cause rule is fitted on a third as many circuits-worth of data as the single global rule, so the mechanism-aware lines are if anything handicapped. The guessed-cause line nearly matches the told-the-truth line because naming the cause is accurate enough that the occasional mistake costs little.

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
- a rule per cause, chosen by the guess above: **93%**
- a rule per cause, told the true cause: **91%** (an upper bound, not achievable without knowing the answer)

Each per-cause rule is fitted on a third as many circuits-worth of data as the single global rule, so the mechanism-aware lines are if anything handicapped. The guessed-cause line nearly matches the told-the-truth line because naming the cause is accurate enough that the occasional mistake costs little.

The same single global rule, scored separately inside each cause: ca3_inh 50%; dg_inh n/a (no damage); scopolamine 87%; ketamine 99%. Judging damaged against intact *within* one cause is the harder question, and the one a clinic faces. Where these are far below the pooled number, the pooled number is largely the rule telling causes apart rather than tracking memory.

## Is the hard case fixable with a second measurement?

Inside one cause, judging damaged against intact with the best single measurement, and then with the best pair. Both are chosen and fitted leave-one-circuit-out. A pair is scored by nearest centroid on the two measurements together, so it can use a combination no single threshold could.

| window | cause | best single | best pair | pair uses |
|---|---|---|---|---|
| learn | ca3_inh | 85% (rate_ca3) | 85% | rate_dg + rate_ca3 |
| learn | scopolamine | 94% (active_ca3) | 94% | active_ca3 + sparse_ca3 |
| learn | ketamine | 93% (active_ca3) | 99% | rate_dg + rate_dg_i |
| sleep | ca3_inh | 82% (active_ca3) | 87% | rate_ca3_i + active_ca3 |
| sleep | scopolamine | 91% (rate_ca3_i) | 92% | rate_ca3_i + sync_ca3 |
| sleep | ketamine | 99% (rate_ca3) | 99% | rate_ca3 + rate_ca3_i |
| recall | ca3_inh | 85% (active_ca3) | 85% | rate_dg + active_ca3 |
| recall | scopolamine | 92% (rate_ca3_i) | 93% | active_ca3 + cv_ca3 |
| recall | ketamine | 99% (rate_ca3) | 99% | rate_dg + rate_ca3_i |

Picking the best of many pairs on held-out circuits still flatters the pair, since the choice itself is made with the labels in view; read these as an optimistic ceiling, not an achievable score.
