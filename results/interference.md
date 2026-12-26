When a memory is reconstructed wrongly after twelve further memories have been stored, is the
intruder one of the new ones?

# Does a newly stored memory take the old one's place?

Circuits 221-232, 6912 recalls, no new simulations. Memories 0-11 are the first list, 12-23 the second. Of the 23 rivals to any target, 12 are from the second list, so picking at random would make **52%** of intruders new.

## The intruder's identity

Of the 1421 wrong recalls in the whole run, these rows use only the healthy ones with learning on: normal inhibition, nothing perturbed, one pass before the second list and one after. That is 110 recalls before and 138 after, and every other wrong recall in the run belongs to a perturbed or learning-off copy, counted elsewhere on this page. The *before* row is the measured baseline: at that point the second list had not been learned, so any second-list code that wins is winning on structure alone.

| when | wrong recalls | intruder is from the second list |
|---|---|---|
| before the second list was stored | 110 | **5% ± 6%** |
| after the second list was stored | 138 | **44% ± 14%** |

Two ways to state the change, which differ and should not be confused:

- **Pooled**, every wrong recall weighted equally: 44.2% minus 5.5% = **+0.4 points**.
- **Per circuit**, every circuit weighted equally: **+33% ± 15%** (2 SE over 12 circuits), rising in 11 of 12.

Neither is corrected against the learning-off arm; that control is reported separately below. The gap between them is weighting alone. Circuits contribute between 5 and 24 wrong recalls after the second list, so the pooled figure leans on the circuits that make the most mistakes. The per-circuit figure is the conservative one and is the one quoted elsewhere.

## Or is it just more learning of any kind?

If storing more memories raised intrusion generally, intrusion from the *old* list would rise too. Counts are per recall, over all healthy recalls rather than wrong ones only, so the denominators match.

| when | correct | new memory intrudes | old memory intrudes | blend | nothing |
|---|---|---|---|---|---|
| before | 51% | **1%** | 18% | 21% | 9% |
| after | 41% | **11%** | 13% | 27% | 7% |

## The similarity confound, which runs the other way

Memories were made similar only inside their own list, so a target's deliberately similar partner is always an **old** memory, while no new memory was built to resemble it. The single most confusable rival is therefore old by construction, and it accounts for 22% of wrong recalls after the second list. That biases the headline downwards: new memories intrude despite never having been built to resemble the target. Setting the partner aside:

| when | intruder is from the second list, partner excluded |
|---|---|
| before | 9% (67 recalls) |
| after | 56% (108 recalls) |

## Does an incomplete cue make it worse?

| cue given | before | after | change |
|---|---|---|---|
| 0.2 | 17% (36) | 52% (42) | +36% |
| 0.4 | 0% (40) | 38% (45) | +38% |
| 0.6 | 0% (21) | 41% (29) | +41% |
| 0.8 | 0% (13) | 45% (22) | +45% |

And by how similar the target's own pair was:

| overlap | before | after | change |
|---|---|---|---|
| 0.1 | 0% (12) | 55% (20) | +55% |
| 0.25 | 7% (15) | 63% (19) | +56% |
| 0.4 | 6% (17) | 65% (31) | +59% |
| 0.55 | 5% (19) | 26% (19) | +21% |
| 0.7 | 18% (17) | 42% (24) | +24% |
| 0.85 | 0% (30) | 12% (25) | +12% |

## The specific prediction, which does not hold

The obvious hypothesis is that a new memory should displace an old one most easily when the old one already has a similar competitor and the cue is thin. Neither breakdown supports it. Across cue sizes the change is flat, +36% to +45%, with no trend. Across similarity it runs *backwards*: the rise is largest where the target's pair is least similar and smallest, +12%, where it is most similar. The reading that fits is that at high overlap the target's own partner is already such a strong competitor that it takes the wrong answers itself, leaving nothing for a new memory to capture. Confusion appears to be won by the single closest rival rather than shared out, so making one competitor stronger shields the target from the others.

These two breakdowns split 138 wrong recalls across four and six cells, so a cell holds 12 to 45 recalls and its 2 SE is roughly 15 to 25 points. The flat cue result and the reversed similarity trend are each consistent with their own cells, but neither is resolved well enough to stand alone; the headline, which uses all 138, is.

## Testing the strongest-competitor idea directly

The similarity tables above use the overlap the memories were *built* with. This uses how strongly the target's old partner actually competed, measured in the before pass, to predict what happens after. That is the right direction: a property established before the second list existed, predicting which memory captures the recall afterwards. The idea says a target with a strong old competitor should be shielded, so fewer of its intruders should be new.

All 220 after-pass recalls where any rival outscored the target, split at the median of that pre-interference competitor strength:

| old partner's strength before | recalls | intruder is from the second list |
|---|---|---|
| weaker than median | 110 | 47% |
| stronger than median | 110 | 28% |

Correlation between the old partner's established strength and the intruder being new: **-0.21**. The hypothesis predicts a negative number.


Circuit by circuit, so the split is not one circuit's doing: mean difference **+24% ± 13%** (2 SE over 12 circuits), in the predicted direction in **9 of 12**. The three that go the other way go only slightly (-2% to -7%), while the ones that agree reach +56% and +58%.


This is one test on one run and the split is at a median, not a pre-registered threshold, so treat it as the hypothesis surviving a first look rather than as established. Deciding it properly needs new memories built to resemble the target, or its existing rival, on purpose; this run built the second list without reference to the first.

## The control: circuits that stored nothing

The same two passes in copies where learning was off throughout. Nothing was stored, so any before-to-after change here is the measurement reacting to the passage of the protocol rather than to a memory.

| when | wrong recalls | intruder is from the second list |
|---|---|---|
| before | 72 | 36% |
| after | 74 | 42% |

## Circuit by circuit

| circuit | before | after | change |
|---|---|---|---|
| 221 | 13% | 12% | -1% |
| 222 | 0% | 67% | +67% |
| 223 | 0% | 92% | +92% |
| 224 | 20% | 57% | +37% |
| 225 | 0% | 29% | +29% |
| 226 | 0% | 14% | +14% |
| 227 | 0% | 18% | +18% |
| 228 | 0% | 50% | +50% |
| 229 | 10% | 38% | +28% |
| 230 | 33% | 40% | +7% |
| 231 | 0% | 33% | +33% |
| 232 | 0% | 25% | +25% |

## Without the wrong/blend threshold

The rows above use the *wrong* class, which needs a margin of 0.05. Taking instead every recall where any rival simply outscored the target, so no threshold is involved:

| when | recalls where a rival won | intruder is from the second list |
|---|---|---|
| before | 169 | 7% |
| after | 220 | 38% |

## Reconciling the control with the headline

A circuit that stored nothing already has 36% of its intruders coming from the second list, barely moving to 42%, which is roughly the 52% expected when the winner is arbitrary. So the learned *after* figure of 44% is not far from the no-information level, and a fair sceptic would ask whether the circuit has simply become undiscriminating rather than specifically captured by new memories. The confusion matrix answers that: intrusion from new memories rose from 1% to 11% of all recalls while intrusion from old ones *fell*, 18% to 13%. A circuit going arbitrary would raise both. One class of memory replaced another.


## What this does and does not show

It shows which memory takes the target's place, and whether learning twelve more changes that, against a measured baseline rather than an assumed one. It does not separate a new memory being retrieved instead of the target from the target becoming less accessible and the new memory winning by default. Telling those apart needs a condition this run does not contain: the second list stored but never cued, or cued with its own cues, so the two memories' accessibility can be compared directly.
