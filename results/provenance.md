# Where each claim comes from

Every claim traced to the simulations, scripts, reports, pre-registration and validity checks behind it. The trail in `results/claims.json` is written by hand, so this script verifies it against the repository instead of trusting it: files must exist, record files must hold simulations, and each validity verdict is produced by running the checker now rather than quoting an earlier run.

Withdrawn claims carry the same trail as supported ones. Tracing a claim to its supporting evidence is ordinary; tracing one to the control that withdrew it is what this record is for.

This does not decide whether a claim is true, and it cannot tell whether the rules a claim was tested against were good ones. It checks that the stated evidence exists, is reachable, and passed the checks it claims to have passed.

| claim | status |
|---|---|
| [Weak CA3 inhibition damages memories while they are stored, not while they are recalled.](#ca3-storing) | qualified |
| [Weak DG inhibition makes similar memories less confusable, the model disagreeing with people.](#dg-separation) | **withdrawn** |
| [Every surviving activity readout shares one blind spot.](#readout-blind-spot) | **withdrawn** |
| [Completeness rises where recalls are increasingly wrong.](#completeness-wrong-way) | supported |
| [A new memory takes an old one's place rather than wearing it away.](#new-memory-substitution) | supported |
| [CA3 activity level alone does not explain the memory damage.](#activity-not-enough) | supported |
| [The 131x CA3 runaway did not recur on fresh circuits.](#runaway-narrowing) | **withdrawn** |

<a id="ca3-storing"></a>
## Weak CA3 inhibition damages memories while they are stored, not while they are recalled.

**Status:** qualified. Direction and the storing-versus-recall split hold in all three wiring designs. The size does not: halving CA3 recurrent density reaches 2 of 5 levels against the 3 fixed in advance. The level count is also a property of the measure, falling to 2 of 5 in three of four runs when recalls are scored 0/1.

**Effect:** -0.134 at 70% loss while storing; no clear effect at recall

**Simulations:** `results/inhibition_progress.jsonl` (264 simulations); `results/architecture_progress_frozen.jsonl` (144 simulations); `results/architecture_progress_mossy.jsonl` (144 simulations); `results/architecture_progress_recur.jsonl` (144 simulations)

**Code:** `scripts/brain_inhibition.py`, `scripts/architecture_run.py`, `scripts/architecture_rescore.py`, `scripts/brain_inhibition_recheck.py`

**Reports:** [inhibition.md](inhibition.md), [architecture.md](architecture.md), [architecture_rescore.md](architecture_rescore.md)

**Rules fixed in:** docs/spec_virtual_brain.md, entries of 2026-12-26 and 2026-12-27

**Controls:** learning-off arm subtracted throughout; matched copies; 12 fresh circuits per design; independent recalculation

**Validity of those runs, checked now:**

- original inhibition run (141-152): 19 passed, 1 warned, 2 failed (the `dg` perturbation damaged memory at least once: damaged at 0 of 5 levels tested by at least 0.050 and beyond 2 SE, strongest -0.015 ± 0.014 - a family that never damages memory cannot test a claim about damage, and a conclusion drawn inside it is undefined; the `dg` effect is not mostly present without learning: at 70% the circuit that stored nothing shows +0.025 of the +0.027 effect (92%))
- architecture / frozen: 20 passed, 1 warned, 0 failed
- architecture / mossy: 20 passed, 1 warned, 0 failed
- architecture / recur: 20 passed, 1 warned, 0 failed

<a id="dg-separation"></a>
## Weak DG inhibition makes similar memories less confusable, the model disagreeing with people.

**Status:** **withdrawn**. Withdrawn 2026-12-26. A circuit that stored nothing shows +0.042 of the +0.055 effect, so the measure was reading a change in how the circuit answers a cue, not a change in memory. Corrected, 0 of 5 levels survive. The validity checker now fails this automatically on the original records.

**Effect:** withdrawn; was +0.055 at 90% loss

**Simulations:** `results/inhibition_progress.jsonl` (264 simulations)

**Code:** `scripts/learning_free_check.py`, `ame/validity.py`

**Reports:** [learning_free_check.md](learning_free_check.md), [validity_regression.md](validity_regression.md)

**Rules fixed in:** docs/spec_virtual_brain.md, entry of 2026-12-26

**Controls:** learning-off arm, which is what withdrew it

**Validity of those runs, checked now:**

- original inhibition run (141-152): 19 passed, 1 warned, 2 failed (the `dg` perturbation damaged memory at least once: damaged at 0 of 5 levels tested by at least 0.050 and beyond 2 SE, strongest -0.015 ± 0.014 - a family that never damages memory cannot test a claim about damage, and a conclusion drawn inside it is undefined; the `dg` effect is not mostly present without learning: at 70% the circuit that stored nothing shows +0.025 of the +0.027 effect (92%))

<a id="readout-blind-spot"></a>
## Every surviving activity readout shares one blind spot.

**Status:** **withdrawn**. Withdrawn. Weak DG inhibition damaged memory in 0 of 60 simulations, so it never tested a readout; the blind spot was an empty column counted as a failure. The same empty family caused three errors here.

**Effect:** withdrawn

**Simulations:** `results/readout_progress.jsonl` (252 simulations); `results/inhibition_progress.jsonl` (264 simulations)

**Code:** `scripts/readout_bench.py`, `scripts/readout_identify.py`, `ame/validity.py`

**Reports:** [readout_bench.md](readout_bench.md), [readout_identify.md](readout_identify.md)

**Rules fixed in:** docs/spec_virtual_brain.md, readout entries

**Controls:** checking whether each cause damaged memory at all, which is the check that withdrew it

**Validity of those runs, checked now:**

- original inhibition run (141-152): 19 passed, 1 warned, 2 failed (the `dg` perturbation damaged memory at least once: damaged at 0 of 5 levels tested by at least 0.050 and beyond 2 SE, strongest -0.015 ± 0.014 - a family that never damages memory cannot test a claim about damage, and a conclusion drawn inside it is undefined; the `dg` effect is not mostly present without learning: at 70% the circuit that stored nothing shows +0.025 of the +0.027 effect (92%))

<a id="completeness-wrong-way"></a>
## Completeness rises where recalls are increasingly wrong.

**Status:** supported. Reproduced by a second measurement function (which cells fired, rate discarded) on the same recalls, which is a different measure and not an independent replication.

**Effect:** wrong-memory rate 12% to 31% across similarity while completeness rises 0.357 to 0.416

**Simulations:** `results/completion_progress.jsonl` (72 simulations)

**Code:** `scripts/completion_map.py`, `scripts/completion_report.py`

**Reports:** [completion_map.md](completion_map.md)

**Rules fixed in:** docs/spec_virtual_brain.md, completion-map entries including the threshold change made after the protocol check

**Controls:** learning-off arm at every level; second scoring; protocol check that invalidated the first threshold

<a id="new-memory-substitution"></a>
## A new memory takes an old one's place rather than wearing it away.

**Status:** supported. Cannot separate a new memory being retrieved instead from the old one becoming less accessible and the new one winning by default. The pre-registered experiment on circuits 261-280 has now run and did not settle which resemblance drives the displacement: resembling the memory under test and resembling its rival are the same size within noise (+1.7% +/- 4.4% paired, against a 2 SE rule). It did establish that resemblance is necessary: a second list built independently of everything stored displaces nothing.

**Effect:** new-memory capture of wrong recalls 5% to 44%; intrusions by older memories fell 18% to 13%; on fresh circuits, new-memory intrusions rise +6.8% +/- 3.1% when the new memories resemble the target and +0.0% +/- 1.9% when they resemble nothing

**Simulations:** `results/completion_progress.jsonl` (72 simulations); `results/interference_similarity_progress.jsonl` (120 simulations)

**Code:** `scripts/interference_report.py`, `scripts/interference_similarity.py`, `scripts/interference_similarity_report.py`

**Reports:** [interference.md](interference.md), [interference_similarity.md](interference_similarity.md)

**Rules fixed in:** docs/spec_virtual_brain.md, interference entries; the similarity test was pre-registered with its prediction in both directions and its primary measure replaced before the counted run, both logged there

**Controls:** measured before-baseline rather than an assumed one; learning-off copies; per-circuit consistency

**Validity of those runs, checked now:**

- similarity displacement: 8 passed, 0 warned, 0 failed

<a id="activity-not-enough"></a>
## CA3 activity level alone does not explain the memory damage.

**Status:** supported. Post-hoc, not pre-registered. Evidence against a rate-only account, not an isolation of rate as a cause: the designs differ in connectivity as well as rate. Under the coarser 0/1 scoring only 1 of the 4 matched pairs still differs.

**Effect:** within a design rho -0.98, -0.98, -0.89; across designs 4 of 8 matched-activity pairs differ beyond 2 SE

**Simulations:** `results/architecture_progress_frozen.jsonl` (144 simulations); `results/architecture_progress_mossy.jsonl` (144 simulations); `results/architecture_progress_recur.jsonl` (144 simulations)

**Code:** `scripts/architecture_activity.py`, `scripts/architecture_rescore.py`

**Reports:** [architecture_activity.md](architecture_activity.md)

**Rules fixed in:** declared post-hoc in docs/spec_virtual_brain.md, 2026-12-27

**Controls:** same 12 circuits in every design, so comparisons are paired; learning-off subtracted

**Validity of those runs, checked now:**

- architecture / frozen: 20 passed, 1 warned, 0 failed
- architecture / mossy: 20 passed, 1 warned, 0 failed
- architecture / recur: 20 passed, 1 warned, 0 failed

<a id="runaway-narrowing"></a>
## The 131x CA3 runaway did not recur on fresh circuits.

**Status:** **withdrawn**. Withdrawn the same day it was written, 2026-12-27. It compared the storing-only arm measured at normal recall (3.4x) against the both-phases figure (131x). Measured in the window the 131x came from, the runaway reproduces in every design at 121x to 138x. Caught by the validity checker hours after the claim was committed.

**Effect:** withdrawn

**Simulations:** `results/architecture_progress_frozen.jsonl` (144 simulations); `results/architecture_progress_mossy.jsonl` (144 simulations); `results/architecture_progress_recur.jsonl` (144 simulations)

**Code:** `ame/validity.py`, `scripts/validity_report.py`

**Reports:** [validity_report.md](validity_report.md), [validity_regression.md](validity_regression.md)

**Rules fixed in:** not applicable: an error in a write-up, not an experiment

**Controls:** the checker reads every test window rather than the one a report prints

**Validity of those runs, checked now:**

- architecture / frozen: 20 passed, 1 warned, 0 failed
- architecture / mossy: 20 passed, 1 warned, 0 failed
- architecture / recur: 20 passed, 1 warned, 0 failed

## Summary

7 claims: 3 supported, 1 qualified, 3 withdrawn. 0 with provenance that does not check out.
