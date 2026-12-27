# Would it have caught them?

Every documented failure in this project, replayed against `ame/validity.py`. Each row's verdict is produced by running the checker, either on the real saved run where the error lives or on a minimal synthetic run with the same shape - none of it is asserted in prose. The script is `scripts/validity_regression.py`.

| the failure | why nothing caught it | the checker now | what it needed |
|---|---|---|---|
| A conclusion drawn inside a family that damaged nothing (weak DG inhibition, 0 of 60 simulations; caused three separate errors) | the pipeline tested whether an effect was significant, never whether the family it sat in had any effect to detect | **catches it** (FAIL): damaged at 0 of 5 levels tested by at least 0.050 and beyond 2 SE, strongest -0.015 ± 0.014 - a family that never damages memory cannot test a claim about damage, and a conclusion drawn inside it is undefined | the manifest must say which families a claim rests on, and what effect size counts as damage |
| A separation result that was not about memory (withdrawn: a circuit that stored nothing showed +0.042 of the +0.055 effect) | the learning-off arm was run but never compared automatically against the learning-on effect | **catches it** (FAIL): at 70% the circuit that stored nothing shows +0.025 of the +0.027 effect (92%) | the window in which the dial is turned at recall; reading the storing-only window gives exact zeros and a vacuous pass, which the first version of this checker did |
| The 131x CA3 runaway, and my own error of reading it in the wrong test window and recording that it had not recurred | the report prints one window's activity; nothing read the others | **flags it** (WARN): worst 203.5x the healthy rate, at ca3@0.9 in the `same` window; 12 of 504 measurements above 10x - a seizure-like circuit can be a real consequence of the manipulation, so this warns rather than fails, but a verdict resting on it must say so | every test window in the record, not the one a report chose to print |
| Recall began 0.15 s after learning, before cells had recovered | no rule connected the rest to the model's own slowest time constant | **catches it** (FAIL): rested 150 ms against 15000 ms needed (10 x the slowest process) | the slowest process in the model, declared in the manifest |
| Adaptation still present when recall began | the residual was recorded in every simulation and never checked | **catches it** (FAIL): largest residual 4.00e-03 | nothing new: the measurement already existed |
| An absolute threshold below what an untrained circuit scores (T_HIT 0.26 against 0.356) | the threshold was chosen as a fraction of the healthy score, without asking what the learning-free baseline reaches | **catches it** (FAIL): T_HIT = 0.260, untrained circuits reach 0.356 - anything above the threshold includes responses from a circuit that learned nothing | the threshold declared in the manifest, with the baseline condition it must beat |
| Silent circuits carrying a correlation (34 of 240 sleep windows with no CA3 spikes) | found by an audit after the run, by hand | **flags it** (WARN): 12 of 84 records have ca3_hz = 0 - legitimate under a switch-off drug, but any correlation resting on them must be reported with and without | nothing new; note it warns rather than fails, since silence under a switch-off drug is a real result |

**7 of 10 failures that actually happened** are caught or flagged. The other three are under "What it cannot catch" below, and they are the interesting ones.

## Failure modes that have not happened here

Kept separate on purpose: a tool scored against failure modes its own author invented is scored against itself. These are covered because the resume logic makes them possible, not because they occurred.

| failure mode | the checker | what it needed |
|---|---|---|
| Records written by two versions of the code | **catches it**: 2 commits: {'bbb222': 12, 'aaa111': 12} | nothing new: the commit is already stamped on every record |
| A comparison across conditions not run on the same circuits | **catches it**: 1 conditions use a different set of circuits, so the comparison is not matched | the circuit list, declared in the manifest |

## What it cannot catch, and why that is the useful part

Three failures in the record are out of reach, and they are not implementation gaps.

**A test that could not fail.** Donepezil and scopolamine at equal strength cancel exactly, by construction. Every check above passes: the controls stored memories, the perturbation moved the activity, the records are complete. Seeing the problem means understanding that the two dials are the same dial with opposite signs, which is a fact about the model, not about the data. No manifest I can write expresses it.

**A rule amended after a failure.** The cortex rule was changed after round 2 failed, and the commit says so. A checker could compare the date of the pre-registration against the date of the first counted record and flag a rule that post-dates its own results; that is worth building and is not built here. But it would catch the bookkeeping, never the judgement - a rule can be honestly revised before any result is seen, and dishonestly revised in advance of writing it down.

**The scoring bug.** Each cue was recalled once per stored memory instead of once. It lived inside a single simulation, so the task list, the records and the measurements were all exactly as declared. Catching it would need the record to carry how many recalls it performed - a cheap change for future runs, and the only one of the three that automation could ever reach.

## The honest summary

The checks that work are the ones that compare a result against a specification someone wrote down. The failures they cannot reach are the ones where the specification itself was wrong, and no amount of automation substitutes for asking whether the experiment could have answered the question. That is the division of labour this tool is built around rather than the limitation it apologises for.

One result is worth more than the rest of the table. The runaway row is not a historical error: it is a mistake I made and committed the same morning this checker was written, and the checker flagged it on its first pass over the real records, hours later. The suite was built to replay old errors and caught a new one before it was finished.
