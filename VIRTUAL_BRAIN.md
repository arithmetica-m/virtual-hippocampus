# A virtual hippocampus for testing memory drugs and early Alzheimer's changes

**Live demo:** <https://arithmetica-m.github.io/virtual-hippocampus/demo/> (real recordings from a tested circuit, healthy vs changed)
**Trade-off map:** <https://arithmetica-m.github.io/virtual-hippocampus/tradeoff_map.html> · **Full log of every decision:** [docs/spec_virtual_brain.md](docs/spec_virtual_brain.md)
**What the project is about, written for a reader:** [WRITEUP.md](WRITEUP.md)

## The question

When a drug or an early-Alzheimer's change harms memory, does the damage happen **while memories are stored** or **while they are recalled**? In a person the drug or the disease is present the whole time, so the two cannot be separated. In a simulation they can: copy one circuit, and change only *when* the change is switched on.

## What I built

A spiking model of the hippocampus's memory circuit in Brian2: 200 entorhinal input cells feeding the dentate gyrus (600 cells) and CA3 (800 cells), with 180 inhibitory interneurons. Neurons are adaptive exponential integrate-and-fire cells with AMPA, NMDA, GABA-A and muscarinic acetylcholine receptors. Learning uses an NMDA-calcium rule, so it emerges from spike timing rather than being programmed. The circuit stores a memory from one exposure and recalls it from half the input.

- **Drugs** enter only as receptor changes (scopolamine blocks muscarinic receptors, ketamine blocks NMDA), swept from 10% to 90% of the target, never tuned.
- **Early Alzheimer's** enters as weaker inhibition onto DG or CA3, the change linked to the overactivity seen in people with early disease, also swept.
- **Frozen before testing:** the circuit was tuned on training circuits, then frozen (`git tag freeze-v1`, 26 Nov 2026). Every experiment since runs on new circuits.

## How it was tested

1. **Rules before results.** Each experiment's questions, measures and pass rules are committed before the run; the script refuses uncommitted code and tags every simulation with its code version.
2. **Same brain, different history.** Copies of one circuit share wiring, memories and random input; only the change differs. Copies with learning switched off show whether anything is left over.
3. **12 new circuits per experiment, 264 or more simulations,** and an effect counts only if it holds beyond 2 standard errors at 3 or more of 5 strengths.
4. **Checked twice.** A separate script recomputes every verdict without the analysis code. The demo's recordings come from a rerun whose 35 scores equal the counted run exactly.

## What I found (in this model)

| Finding | Evidence |
|---|---|
| **Weak CA3 inhibition damages memories while they are stored, not while they are recalled - in direction everywhere tested, in size only in some wiring schemes.** | Lost only while storing: −0.134 in what was learned at 70% loss (4 of 5 strengths). Lost only at recall: no clear effect. Lost in both: −0.142, almost all explained by storing ([results/inhibition.md](results/inhibition.md)). Then rebuilt twice with different wiring and re-run on 12 circuits that tuned nothing, each design first brought back to a matched healthy baseline. Halving the mossy-fibre fan-out reproduces it (4 of 5 storing, 4 of 5 recall spared); halving CA3 recurrent density **does not**, reaching only 2 of 5 against the 3 fixed in advance. What fails is the size, not the direction: every recur effect still points the same way and is real at 70% and 90% (−0.054 ± 0.018, −0.148 ± 0.018), but at 50% the damage falls from −0.058 to −0.017 and stops clearing the threshold, and its recall arm is the cleanest of all three at 5 of 5. So the storing-versus-recall split is a property of the mechanism; how much inhibition has to be lost before the damage is detectable is a property of the circuit. Scored a second way afterwards - 0/1 for whether the right memory won, saved all along and never looked at, and worth less than it sounds, since that score is the same correlation compared with its best rival and binarised rather than a new measurement - the damage is the same size or larger but five to eight times noisier, so **the “4 of 5 levels” count is a property of the measure**: it becomes 2 of 5 in three of the four runs, while severe loss still damages storage on both measures everywhere. ([results/architecture.md](results/architecture.md), [results/architecture_rescore.md](results/architecture_rescore.md)) |
| **Similar memories get mixed up, as in people with early Alzheimer's, and it needs a memory to do it.** | Weak CA3 inhibition made similar memories more confused at 4 of 5 strengths, in 12 of 12 circuits at 50 to 90%. This could have failed. A later re-analysis subtracted a copy of the circuit that stored nothing, and the effect was unchanged (-0.147 against -0.147 at 0.9), so it is about the memories and not about how the circuit answers a cue. Two caveats: of the four levels where it holds, only 0.3 leaves CA3 activity inside the normal band (11 of 12 circuits, -0.025 +/- 0.015), and the learning-off control is weak here because weakening CA3 inhibition does almost nothing to a circuit that never learned. ([results/learning_free_check.md](results/learning_free_check.md)) |
| **Blocking drugs reduce learning; at recall they act differently.** | Both drugs during storing: less learned at 5 of 5 strengths (expected from the learning rule). Only at recall: scopolamine impairs older memories a little (−0.070 at 90%); ketamine a lot (−0.420) but by switching the circuit off (CA3 at 0.07× normal). ([results/rested.md](results/rested.md)) |
| **The cortex failed for two competing reasons, not one missing setting.** | Rerunning all 12 old cortex settings (every November number reproduced exactly): replay carried the memory to the cortex (matched in 38-71% of bursts, chance 10%), but cortical cells fired about once per burst, too little to learn. Making the cortex fire more (5-6 spikes) destroyed the match (9-14%, chance). ([results/replay_diagnostic.md](results/replay_diagnostic.md)) |
| **Real replay can teach a second memory system, but selectively.** | A simple stand-in for the cortex, fed only recorded replay from 12 new circuits: recall without the hippocampus rose from 0.16 to 0.39 (+0.23 ± 0.02), more than with shuffled replay (+0.09 ± 0.02), with rules and settings fixed first. It gave 28% of the improvement clean repetition gives. The 2 most-replayed memories took 43% of replay and were rebuilt almost fully; the rest gained little (an association). Spreading replay evenly, tested on 12 more new circuits, made transfer slightly *worse* (−0.04 ± 0.02): neglected memories gained, favoured ones lost more, and the bursts of neglected memories turned out to be weaker copies ([results/even_replay.md](results/even_replay.md)). The original result replicated (+0.23 ± 0.02). ([results/receiver.md](results/receiver.md)) |
| **Which readouts survive depends on when you measure, and one "cause" was never a test at all.** | 11 activity measurements needing no answer key, scored against 4 causes of damage. First, a correction found later: weak DG inhibition damaged memory in **0 of 60** simulations (mean change +0.004), so it could never have tested a readout, and what looked like a shared blind spot was an empty family being counted as a failure. On the 3 causes that do damage memory: during *recall* 6 of 8 readouts reverse sign - CA3 variability is +0.90 under lost CA3 inhibition and -0.90 under scopolamine - and none is both consistent and broad. During storing four are (sync_ca3 -0.85, active_ca3 -0.84), and during sleep gamma power holds at +0.74, +0.87 and +0.80, a spread of 0.14. It also barely moves (+0.82 to +0.73) when 34 silent ketamine simulations that were inflating every other sleep readout are dropped. Ranking by accuracy alone picks an inverting proxy. ([results/readout_bench.md](results/readout_bench.md)) |
| **The mechanism can be named from activity alone, and naming it first makes the readout work.** | Told only the activity measurements, a rule fitted leave-one-circuit-out names which of four mechanisms is acting **90%** of the time while memories are stored, against 25% for guessing. That matters because of the inversion above: a readout chosen to work everywhere is at **50%**, a coin flip, inside lost CA3 inhibition, while a readout chosen for that cause reaches 85%. Choosing the rule by the named cause scores 93%, 94% and 93% across the three windows against 88%, 87% and 83% for one universal rule, and a guessed cause does as well as the true one. The information was always there; insisting on one readout for every cause is what destroys it. ([results/readout_identify.md](results/readout_identify.md)) |
| **Completeness moves the wrong way where memories get confused.** | Sorting 6,912 recalls into correct, wrong, blend and nothing rather than scoring them for completeness: as the two memories go from least to most similar, the share of recalls returning the **wrong** memory rises from 12% to 31%, while mean completeness does not fall but **rises**, 0.357 to 0.416. A response that closely matches a rival also matches its own code reasonably well, so the one score used everywhere else in this project is worse than blind here. The wrong answer was the similar partner 39% of the time against 4% by chance, so the confusion is structured. Worst case, similar memories with a partial cue: **46% wrong**. Storing twelve further memories lowered the margin from +0.088 to +0.033, falling in 12 of 12 circuits. Weak CA3 inhibition at 0.7 collapsed correct recalls from 51% to 19% and pushed the margin negative, meaning the rival wins on average, while its learning-off copies stayed flat at all levels. Measured a different way entirely - which cells fired, rate discarded - every one of these reproduces on a four times smaller scale. It is a different measurement, not an independent replication: the same recalls, scored again. ([results/completion_map.md](results/completion_map.md)) |
| **A new memory takes the old one's place, and the closest rival shields it.** | Re-reading the completion map at no extra cost, using the saved index of whichever rival won each recall: before the second list was stored, **5%** of wrong recalls were captured by a second-list memory; afterwards **44%**, a rise of +33% ± 15% in 11 of 12 circuits. The before figure is a measured baseline, not an assumed one, since every code is recorded in the untrained circuit before anything is learned. It is a substitution rather than general decay: intrusion by new memories rose from 1% to 11% of all recalls while intrusion by old ones **fell**, 18% to 13%, and copies that stored nothing barely moved, 36% to 42%. The obvious prediction fails - the effect is flat across cue size and runs backwards across similarity, smallest (+12%) where the target's own partner is most similar, as though the closest rival takes the wrong answers itself and so shields the target from everything else. Tested directly, using how strongly the old partner competed *before* the second list existed to predict what captures the recall after: where that old rival was weaker than median, 47% of intruders are new; where it was stronger, 28% (220 recalls, rho -0.21, +24% +/- 13% per circuit, right direction in 9 of 12). What this cannot separate: a new memory being retrieved instead, from the old one becoming less accessible and the new one winning by default. A pre-registered follow-up on twenty fresh circuits tried to settle it and did not: new memories made to resemble the memory under test and new memories made to resemble its rival displace it by the same amount within noise (+1.7% +/- 4.4% paired, against a 2 SE rule fixed beforehand). It did settle something the first experiment could not, because it included an arm the first one had no equivalent of: a second list built independently of everything stored never takes an old memory's place (+0.0% +/- 1.9%, against +6.8% +/- 3.1% for one that resembles the target). Overlap is what drives substitution; storing more by itself is not enough. That zero covers substitution only - the old memory gets harder to recall in all three arms, the unrelated one included (-0.029, -0.036, -0.044), so unrelated memories interfere in some other way rather than not at all. ([results/interference.md](results/interference.md), [results/interference_similarity.md](results/interference_similarity.md)) |
| **The same CA3 activity does different amounts of damage depending on how the circuit is wired.** | Re-reading the three architecture runs at no extra cost, against the CA3 rate during the learning window itself rather than the rate at test the report prints. Within one design, activity and damage track each other almost perfectly (rank correlation −0.98, −0.98 and −0.89, every one of 12 circuits in that direction in all three). Across designs it comes apart: of 8 pairs of conditions whose storing rate differs by under 0.10 Hz, **4 differ in damage beyond 2 SE**, the clearest being the frozen and recurrent-thinned designs at 70%, which store at 2.78 and 2.71 Hz and lose −0.142 against −0.054. A caveat the table makes plain: the 4 pairs that agree mostly sit near zero damage, so their agreement is partly a floor. This is evidence against activity level alone explaining the damage, not an isolation of firing rate as a cause, because the designs differ in connectivity as well as rate - that would need a run holding the wiring fixed while moving the rate, which has not been done. Re-scored 0/1, 1 of the 4 pairs still differs rather than 4 of 4, three of them keeping their sign, so this result rests on the finer measure. It also corrects a claim made from ratios: the recurrent-thinned design shows the largest rise against its own baseline (3.80×) and the **lowest absolute rate** (4.80 Hz against 5.83 and 7.19). ([results/architecture_activity.md](results/architecture_activity.md)) |
| **Whether activity betrays memory damage depends entirely on how wide you draw "normal".** | With a lenient band (0.5x to 2x control activity) 25 of 50 conditions lost memory while activity read normal, so activity looked useless. With a population band (mean +/- 2 SD across 12 control circuits) CA3 rate at recall never read normal while memory was damaged - but raised a false alarm 23% of the time. Neither band is more correct; the two results are the same circuit measured against a loose and a strict threshold, and the apparent conclusion flips. The threshold is a choice, and it decides the answer. ([results/tradeoff.md](results/tradeoff.md), [results/readout_bench.md](results/readout_bench.md)) |

## Checking that an experiment could answer its question

Every finding this project withdrew came from an experiment that ran correctly and could not have
tested the claim: a perturbation family that damaged nothing, a control that leaked, a threshold
below what an untrained circuit scores, a rest too short for the cells to recover. So the checks
are now a tool rather than a habit. `ame/validity.py` takes a manifest of what an experiment was
supposed to be and the records of what happened, and reports PASS, WARN or FAIL per check - kept
apart, because a model of memory damage is meant to produce strange numbers and promoting every
oddity to a failure would make it useless.

Its benchmark is this project's own mistakes. Replayed against the real saved runs, it catches or
flags **7 of the 10 documented failures**, and the three it cannot reach are the useful part: a
test that could not fail by construction, a rule amended after a result, and a bug inside a single
simulation. Automation enforces a specification; it cannot notice that the specification was wrong.

It earned its place within hours. Reading every test window rather than the one a report prints, it
caught an error I had committed that same morning - a claim that the 131x CA3 runaway had not
recurred, which compared the storing-only arm against the both-phases figure. The runaway
reproduces in all three designs at 121x to 138x, and the narrowing is withdrawn.

[results/validity_report.md](results/validity_report.md) runs it over the counted runs;
[results/validity_regression.md](results/validity_regression.md) is the error benchmark.

## How hard each finding has been pushed

[results/robustness.md](results/robustness.md) lists every claim above against the tests it has survived. One of the two tests that had never been run has now been run, on the strongest claim only: it was rebuilt in two different wiring schemes and held in one of them, so that claim is now stated as qualitatively robust and quantitatively circuit-dependent. The other gap stands - recall is scored one way throughout, except in the completion map. Rows read *withdrawn*, *restated* or *holds in one wiring scheme* rather than *holds*.

## Where the model breaks

Each of these was found by a check and kept in the record.

| Problem | What happened | What I did |
|---|---|---|
| No cortex | Memories never moved to a model cortex (best +0.10, target +0.20) | Recorded as failed after two searches; model cut to the hippocampus by a rule written in advance. Later diagnosed (too little cortical drive; more drive lost the memory) and tested with a simpler receiver, as a separate experiment |
| Sleep did not help | Sleep minus awake: +0.00 | Recorded as failed |
| A rule changed after a failure | The rule for choosing the cortex setting was amended after round 2 failed | Marked "post hoc" in the commit and the log (`695d703`) |
| A test that could not fail | Donepezil and scopolamine at equal strength cancel exactly by construction (D4) | Reported as a design flaw, not counted |
| Scoring bug | Each cue was recalled once per stored memory instead of once | Found by a timing check; affected tests rerun; both versions kept ([results/old_vs_fixed.md](results/old_vs_fixed.md)) |
| Recall started too soon | Recall began 0.15 s after learning, before cells recovered | Found by a check; all later experiments rest the circuit 15 s first |
| A separation result that was not about memory | Weak DG inhibition appeared to make similar memories *less* mixed up (3 of 5 strengths), the opposite of people | **Withdrawn 2026-12-26.** A circuit that stored nothing shows nearly the whole effect (+0.042 of +0.055 at 0.9); corrected, 0 of 5 levels survive. The measure was reading a change in cue response as a change in memory. The model was not disagreeing with people; it had no memory effect to compare ([results/learning_free_check.md](results/learning_free_check.md)) |
| Sleep readouts leaned on a silent circuit | 34 of 240 sleep windows had no CA3 spikes at all, all at strong ketamine; these alone carried over half of several sleep correlations, and reversed two | Found by an audit after the run; every sleep correlation is now reported with and without them |
| CA3 runaway | 90% loss of CA3 inhibition, with the dial also turned at recall: CA3 fires about 131× normal, a runaway state, seizure-like only as an analogy | **Stands, and an attempt to narrow it was wrong.** On 2026-12-27 I recorded that the runaway had not recurred on fresh circuits, topping out at 3.4×, 2.6× and 3.8×. Those are the storing-only arm measured at normal recall, which is a different quantity; the original run gives 3.51× in that same arm. Measured in the window the 131× came from, the runaway reproduces in every design: 132× original, 133× frozen, 121× mossy, 138× recur. Nothing was narrowed. The mistake was caught the same day by the validity checker built hours later, which reads every test window instead of one ([results/validity_regression.md](results/validity_regression.md)). Every verdict relying on the 90% level stays flagged |
| Levetiracetam could not be represented | A release-reducing stand-in raised activity instead of calming it, because the model's inhibitory cells are driven by the same synapses | Stopped before a counted run; a limit of this model, not proof the drug cannot be modelled ([results/release_check.txt](results/release_check.txt)) |

## Limits

One model design with one inhibitory cell type per area; drugs and inhibition switched on and off instantly; rests of seconds, not days; 12 circuits per experiment. Strengths are model settings, not human doses. Every result describes this model circuit, not people, and nothing here is medical advice.

## What I would do next

Find what makes CA3 replay some memories more faithfully than others (even spreading did not help), and add similar memories to see whether the receiver confuses them. Separately, give the model separate interneuron types with their own inputs, the missing piece that made levetiracetam impossible to represent, then test whether a drug given only while memories are stored can protect them in the weak-CA3 circuit, with the rules written first.

## Reproduce it

Windows 11, Python 3.12.5, 12 cores. Brian2 compiles models with Cython, which needs a C++ compiler (on Windows, the Visual Studio Build Tools with the Windows SDK).

```bash
pip install -r requirements-brain.txt
python -m unittest tests.test_brain_cells tests.test_brain tests.test_brain_measure tests.test_brain_when tests.test_brain_rested tests.test_brain_inhibition tests.test_brain_release tests.test_brain_receiver
python scripts/brain_cell_checks.py            # physiology checks for the building blocks
python scripts/brain_inhibition.py --check     # protocol check on training circuits 21 and 22
python scripts/brain_inhibition.py --run       # the counted experiment: ~4 h awake, resumes if stopped
python scripts/brain_inhibition_recheck.py     # independent recalculation of the verdicts
python scripts/brain_rested.py --run           # the drug experiment (rested protocol)
python scripts/replay_diagnostic.py            # why the old cortex did not learn (~40 min)
python scripts/replay_record.py 21 22 23 161 162 163 164 165 166 167 168 169 170 171 172   # record replay (~16 min)
python scripts/receiver_experiment.py --calibrate 21 22 23 && python scripts/receiver_experiment.py --run
python scripts/replay_record.py 173 174 175 176 177 178 179 180 181 182 183 184 && python scripts/even_replay.py
python scripts/tradeoff_map.py                 # trade-off map from saved results (seconds)
python scripts/demo_data.py                    # demo recordings, checked against the counted run (~5 min)
```

| Experiment | Circuits (seeds) | Rules committed | Result committed | Report |
|---|---|---|---|---|
| Freeze: recall, pattern separation, forgetting | 51-56 | `eacf924` | `f4f89a4` | results/calibration_final.md |
| D1-D6 drugs (corrected rerun) | 61-72 | `500958c` | `178ab79` | results/drugs_healthy_fixed.md |
| Drug timing (learning, recall, both) | 101-112 | `11cd156` | `ab325e2` | results/when.md |
| Drugs in a rested circuit | 121-132 | `b9d2ac9` | `77413c9` | results/rested.md |
| Weak inhibition at learning, recall or both | 141-152 | `0bb3b6c` | `e1f70e3` | results/inhibition.md |
| Levetiracetam stand-in (stopped at the check) | 21 (training) | none (no counted run) | `5174647` | results/release_check.txt |
| Trade-off map (summary of saved results) | 121-152 | none (no new verdicts) | `8a00e65` | results/tradeoff.md |
| Replay diagnostic (old cortex, descriptive) | 24-29 (training) | `73176fa` | `8432445` | results/replay_diagnostic.md |
| Replay receiver | 161-172 (calibration 21-23) | `340b211` | `e368e2e` | results/receiver.md |
| Even replay | 173-184 | `2cfd2cd` | `3ef4afc` | results/even_replay.md |
| Readout validation (11 proxies, 4 causes) | 201-212 (check 21-22) | `1deedcd` | `af9b120` | results/readout_bench.md |
| Learning-free re-analysis (no new runs, post hoc) | 141-152 (saved run) | none (re-analysis) | `4e1f816` | results/learning_free_check.md |
| Mechanism identification (no new runs, post hoc) | 201-212 (saved run) | none (re-analysis) | `09793c6` | results/readout_identify.md |
| Completion map (6,912 recalls, two scorings) | 221-232 (check 21-22) | `7ee442f` | `dad0770` | results/completion_map.md |

Raw data for every counted simulation is in `results/*_progress.jsonl`, one line per simulation, each with its code version.
