# Which findings survive being attacked, and which have not been attacked yet

Every claim this project makes, with the tests it has been put through and what happened. A
finding is only as good as the attempt to break it, so the last column is the honest one: three
entries say *withdrawn*, *restated* or *not yet tested*.

Written 2026-12-26. Each row links to the record it comes from.

## The tests used

| test | what it rules out |
|---|---|
| **Fresh circuits** | that the result is a property of the circuits the model was tuned on. 12 unseen circuits per experiment, with the model frozen under a git tag beforehand. |
| **Matched copies** | that something other than the manipulation caused it. Copies share wiring, memories, cues and random input; only the dial differs. |
| **Learning-off arm** | that the measure is reading how the circuit answers a cue rather than what it stored. The same condition is run on a circuit that learned nothing. |
| **Activity band** | that the circuit was in a sane state. CA3 firing below 0.5x or above 2x the healthy copy is flagged. |
| **Across causes** | that the result holds when the damage comes from a different mechanism. |
| **Within one cause** | that the result is not an artefact of pooling several mechanisms together. |
| **Independent recalculation** | that the analysis code is not the finding. A second script sharing no code redoes every verdict. |
| **Alternative architecture** | that the result is not a property of this one wiring scheme. **Not yet run.** |
| **Alternative scoring** | that the result is not a property of this one measure of recall. **Not yet run.** |

## The findings

| finding | tested against | outcome |
|---|---|---|
| **Weak CA3 inhibition damages memories while they are stored, not while they are recalled** (-0.134 at 70% loss; recall-only shows no clear effect) | fresh circuits, matched copies, learning-off arm (built into the measure), 5 strengths, independent recalculation | **Holds.** The strongest result in the project. |
| **Weak CA3 inhibition makes similar memories more confused** (-0.147 at 90%, 12 of 12 circuits) | learning-off arm, activity band, 5 strengths, fresh circuits | **Holds, with two caveats.** The effect is absent in a circuit that stored nothing, so it is about memory. But only the 0.3 level leaves CA3 inside the normal activity band, and the learning-off control is weak here: without learned weights the manipulation is nearly inert, so it passes cheaply. |
| **Weak DG inhibition makes similar memories less confused** (the model disagreeing with people) | learning-off arm | **Withdrawn.** A circuit that stored nothing shows +0.042 of the +0.055 effect. Corrected, 0 of 5 levels survive. The measure was reading a cue-response change as a memory change, and the disagreement with people goes with it. |
| **Blocking drugs reduce learning; at recall they differ** (both at 5 of 5 strengths; ketamine -0.420 at recall) | learning-off arm, activity band, timing split, fresh circuits | **Holds, with the mechanism named.** Ketamine's recall effect is CA3 being switched off (0.07x normal firing), not stored memory being damaged. |
| **Activity is a poor sign of memory damage** (25 of 50 conditions) | a second, stricter definition of "normal" | **Restated.** With a 0.5x-to-2x band, activity misses half the damage; with a band drawn from the spread of healthy circuits, the same measurement misses none. Both are true. The threshold is a choice and it decides the answer; that dependence is now the claim. |
| **Activity readouts reverse meaning between causes** (CA3 variability +0.90 under lost CA3 inhibition, -0.90 under scopolamine; 6 of 8 recall readouts reverse) | 3 causes that damage memory x 5 strengths, 12 fresh circuits, silent-window sensitivity, scoring inside each cause | **Holds, and strengthened.** Scored inside one cause, the best recall readout is at 50%, a coin flip, under lost CA3 inhibition while reaching 87% and 99% on the two drugs. Its pooled 83% is mostly the rule telling causes apart. |
| **Gamma power during sleep is the one readout that survives** (+0.74, +0.87, +0.80) | inversion, coverage across causes, silent-window sensitivity | **Holds.** Spread across the three real causes is 0.14, and dropping the 34 silent ketamine simulations that inflated every other sleep readout moves it only from +0.82 to +0.73. |
| **Every surviving readout shares one blind spot** | checking whether each cause damaged memory at all | **Withdrawn.** Weak DG inhibition damaged memory in 0 of 60 simulations, so it never tested a readout; the blind spot was an empty column counted as a failure. The same empty family has now caused three errors here: this one, a damage rule fitted inside it that was undefined and defaulted to crying damage on 60 intact simulations, and the withdrawn DG separation result it sits beneath. |
| **The mechanism can be named from activity alone** (90% while storing, against 25% for guessing) | leave-one-circuit-out fitting, 4 mechanisms | **Holds, and it pays off.** Reading the memory with a rule chosen by the named cause scores 93%, 94% and 93% across the three windows, against 88%, 87% and 83% for one rule used everywhere; a guessed cause does as well as the true one. The first version of this analysis concluded the opposite, through a bug described in the row below. |
| **Replay can teach a second memory system, but selectively** (+0.232 +/- 0.018; 28% of what repetition gives) | shuffled-replay control, dose response, a follow-up on 12 further circuits | **Holds.** Spreading replay evenly made transfer slightly worse (-0.038 +/- 0.016 at the highest dose), so unevenness is not the limit. |
| **The cortex extension failed for two competing reasons** | re-running all 12 original settings, every logged number reproduced | **Holds as a diagnosis**, not as a working model. |

## What has not been attacked

One of the nine tests above has never been run, and one has now been run on the newest result only. Either could in principle overturn several rows.

- **Alternative architectures.** Every result comes from one wiring scheme. Varying the seed varies the particular wiring, not the design: the mossy-fibre fan-out, the CA3 recurrent density and the DG-to-CA3 expansion ratio are fixed everywhere. Until a finding is reproduced on a deliberately different architecture, it is a property of this circuit as much as of the mechanism. The honest version of several rows above is "holds in this design".
- **Alternative scoring. Closed for the newest result, open for the rest.** The completion map scores all 6,912 of its recalls a second, independent way - the overlap of the sets of cells that fired, ignoring rate - and every one of its findings survives: the two margins agree at 0.87 and both put the rival memory ahead in the hardest cell and under weak CA3 inhibition, on scales differing by about four. Every earlier result is still single-scored, as the correlation between the response and a code recorded from the untrained circuit. A scoring bug has already been found once here, which is the reason to doubt a single measure rather than trust it.

A third gap is narrower but worth naming: the learning-off control is strong where a manipulation acts on the feedforward path, as with DG inhibition, and weak where it needs learned weights to do anything, as with CA3 inhibition. It is not an equally stringent test everywhere it is applied.
