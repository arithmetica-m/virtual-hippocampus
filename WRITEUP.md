# What I learned building a virtual hippocampus, and why the measurements became the project

I set out to build a spiking model of the hippocampus that could test memory drugs and early
Alzheimer's changes by separating damage that happens while a memory is being **stored** from
damage that happens while it is being **recalled**. When a drug is present throughout a human memory
task it is hard to isolate which of the two it affected, and task design and timing can only go so
far. A simulation can do something a person cannot: copy the circuit and switch the change on in one
phase only, with everything else identical.

The model works, and that separation is its main scientific result. But the thing I actually learned
is different, and it is what I would want a reader to take away. Since October the greatest
threat to my findings has never been the simulated damage. It was the possibility of drawing a confident
conclusion from an experiment that could not have answered the question. Three findings were
withdrawn and two restated, every one of them because of a control or a measure rather than a bug,
and the project ended by producing a tool that checks for exactly that failure.

---

The principle I would take from it, stated plainly because the rest of this document only
demonstrates it: **it is not enough to build a system that produces results; it has to be possible
to say why those results should or should not be trusted.** The model tests claims about memory.
The checker tests the integrity of the experiments used to evaluate those claims. The second turned
out to be the part that changed what I believed.

## 1. The question, and why a model can answer it

A drug that harms memory could be interfering with laying memories down, with getting them back, or
with both. Telling those apart matters, because they imply different treatments at different times.
Human studies can approach the question through when a drug is given and how a task is built, but
the drug is in the body during both phases, so the separation is never clean.

This model can. Every experiment runs matched copies of one circuit, sharing wiring, memories, cues
and random input, differing only in when the manipulation is applied. A copy with learning switched
off runs alongside, which turns out to be the single most important control in the project.

## 2. What I built

A spiking circuit in Brian2: 200 entorhinal input cells feeding a dentate gyrus of 600 cells and a
CA3 of 800, with 180 inhibitory interneurons. The cells are adaptive exponential integrate-and-fire
neurons with AMPA, NMDA, GABA-A and muscarinic receptors. Learning is an NMDA-calcium rule, so it
emerges from spike timing rather than being written in. The circuit stores a memory from one
exposure and rebuilds it from half the input.

Drugs enter only as receptor changes — scopolamine blocks muscarinic receptors, ketamine blocks
NMDA — swept from 10% to 90% and never tuned to produce a result. Early Alzheimer's enters as
weakened inhibition onto DG or CA3, the change associated with the overactivity seen early in the
disease. The circuit was tuned on training circuits and then frozen under a git tag on 26 November
2026; every experiment since has run on circuits it had never seen.

Each experiment's primary questions, measures and pass rules are committed before its counted run.
The scripts refuse to start on uncommitted code and stamp every simulation with the code version
that produced it, and verdicts are recomputed by a second script that shares no code with the first.
Analyses that came *after* a result are labelled post-hoc where they appear — the activity-against-
wiring comparison in section 4 is one — and are not presented as pre-registered findings.

## 3. What the model found

The central result held up and then became more interesting under pressure.

**Weak CA3 inhibition damages memories while they are stored, not while they are recalled.** At 70%
of CA3 inhibition lost during storage, completeness falls by 0.134; the same loss applied only
during recall shows no clear effect. Both arms have their learning-off copy subtracted.

**The same manipulation makes similar memories confusable**, which is the pattern seen in people
early in the disease — with the caveat that only the mildest level leaves CA3 activity inside its
normal band. Throughout this project that band is defined operationally as 0.5 to 2× the matched
control circuit's CA3 firing rate: a model-relative classification chosen for these comparisons,
not a clinical or physiological reference range. Section 4 shows that the choice of threshold
decides the answer.

**Drugs reduce learning, and differ at recall.** Ketamine's large recall effect (−0.420) turned out
to be the circuit switching off rather than stored memory being lost, which the activity record
showed directly.

**Replay can teach a second memory system, but selectively.** Recorded replay fed to a simple
cortical stand-in raised recall without the hippocampus from 0.16 to 0.39, against +0.09 for
shuffled replay. The two most-replayed memories took 43% of the replay and were rebuilt almost
fully; spreading replay evenly made transfer slightly *worse*.

**A new memory can take an old one's place in a recall.** Among the recalls that return the wrong
memory, the share captured by a recently learned one rose from a measured 5% to 44%, while
intrusions by *older* memories fell, 18% to 13%. That supports substitution as **one** form of
interference; it is not an account of every way recall is lost, and section 7 gives the evidence
that other forms are also at work.

## 4. Where measurement became the subject

Four results changed what I think the project is about.

**A score that moves the wrong way.** Sorting 6,912 recalls into correct, wrong, blended and nothing
rather than scoring completeness: as two memories become more similar, the share of recalls returning
the **wrong** memory rises from 12% to 31% — while mean completeness does not fall but **rises**,
0.357 to 0.416. A response that closely matches a rival also matches its own code reasonably well. In
the region where memory is failing most interestingly, the score used everywhere else in this project
is worse than useless: it moves against the thing it is supposed to track.

**A control that was never a test.** I concluded that naming the damage mechanism did not help a
readout. The conclusion came from a rule fitted inside weak DG inhibition — a manipulation that
damaged memory in **0 of 60 simulations**. There was nothing there to detect, so the rule was
undefined and defaulted to reporting damage on 60 intact simulations. The same empty family caused
three separate errors before I understood that was what it was. The corrected result is the opposite
of the original: choosing the readout by the named mechanism scores 93%, 94% and 93% against 88%,
87% and 83% for one universal rule.

**A finding that holds in direction and not in size.** I rebuilt the circuit twice with deliberately
different wiring, each re-tuned to a matched healthy baseline and frozen before any counted run, then
repeated the CA3 experiment on twelve fresh circuits per design. Halving the mossy-fibre fan-out
reproduces the result at 4 of 5 levels. Halving CA3 recurrent density does **not**, reaching 2 of 5
against the 3 fixed in advance — not because the effect reverses, but because at moderate inhibition
loss the damage shrinks from −0.058 to −0.017 and stops clearing the threshold. Severe loss still
damages memory in every design. So the mechanism generalises and the detection threshold does not.

That failure then paid for itself. Putting all three designs on one set of axes against the CA3 rate
*during storage*, activity and damage track each other almost perfectly within a design (ρ = −0.98,
−0.98, −0.89) and come apart across designs: of eight cross-design pairs storing at within 0.10 Hz of
each other, four differ in damage beyond 2 SE. The clearest pair stores at 2.78 and 2.71 Hz and loses
−0.142 against −0.054. Activity level alone does not explain the damage. It is evidence against a
rate-only account rather than an isolation of rate as a cause, because the designs differ in wiring
too.

**A verdict that depends on the measure's precision.** Every run had saved a second score and I had
never looked at it: `right`, whether a memory's own code beat every rival, against `own`, the
correlation itself. Re-scored, the effect sizes barely move (frozen at 50%: −0.058 against −0.062)
and `right` is the *larger* effect at severe loss. But its error bars are five to eight times wider,
so "damaged at 4 of 5 levels" becomes 2 of 5 in three of four runs. Severe loss still clears
everywhere. What does not survive is the *count* — and "holds at N of 5 levels" is phrasing used
throughout this project. A rule fixed in advance does not escape this, because it was fixed in
advance for one measure.

Two honest notes on that last one. Neither re-scoring is an independent replication: both re-score
the same recalls. And `own` and `right` come from a single vector of correlations, `right` being that
vector compared with its best rival and binarised, so it tests how a score is thresholded rather than
whether a different measurement would agree.

## 5. What I built in response

Every withdrawn finding here came from an experiment that executed correctly and could not have
tested its claim: a perturbation family that damaged nothing, a control that leaked, a threshold
below what an untrained circuit scores, a rest too short for the cells to recover. So the checks
became a tool. `ame/validity.py` takes two inputs — a manifest of what an experiment was supposed to
be, and the records of what happened — and reports, check by check, whether the
experiment could have answered its question.

Its verdicts are **PASS**, **WARN**, **FAIL** and **SKIP**, kept strictly apart. A model of memory
damage is *supposed* to produce strange numbers, so promoting every oddity to a failure would make
the tool useless. SKIP exists because the first version taught me why: a key mismatch made every
lookup miss and the tool announced "this perturbation damaged nothing" — a scientific verdict drawn
from a data problem, which is the one way a checker is worse than none.

Its benchmark is this project's own mistakes rather than invented ones. Replayed against the real
saved runs, it catches or flags **7 of the 10 documented failures**, including both DG errors on the
original run. Two failure modes that have never occurred here are counted separately, because a tool
scored against its author's inventions is scored against itself.

**The three it cannot catch are the useful part.** A test that could not fail by construction, where
every check passes because the data is fine and the *design* is wrong. A rule amended after a result,
where comparing dates would catch the bookkeeping and never the judgement. And a bug inside a single
simulation, where the task list, records and measurements were all exactly as declared. Automation
enforces a specification; it cannot notice that the specification was the wrong one.

### Two worthless experiments, one of which passes every check

Describing a limitation is weaker than showing it, so there is a demonstration of exactly where the
boundary falls ([results/validity_demo.md](results/validity_demo.md)). Two synthetic experiments,
both incapable of answering their question. The first has a control that never stored anything: the
checker fails it twice and names the reason. The second applies two manipulations that cancel
exactly, because in the model they are the same parameter with opposite signs — it reports no
difference and calls that evidence of cancellation, when no other result was reachable. That is not
hypothetical; donepezil and scopolamine did exactly this here and are in the record as a design flaw
rather than a result.

The second experiment passes **14 checks out of 14**, and every one passes honestly. The control did
store memories. The records are complete, carry one code version, and use matched circuits. The
activity is sane and the rest was long enough. Seeing the problem requires knowing that the two
dials are not independent, which is a fact about the model rather than about the data, and nothing a
manifest can state. A clean validity report is evidence that an experiment followed its declared
rules — not that the rules were good ones. Treating it as the latter would be a new version of the
old mistake.

### The checker was wrong once too

On 28 December it failed an experiment that was correctly designed. The rule it broke was that
every condition must build its memories identically — true of every experiment I had run until
then, where conditions differ in one dial and nothing else. The similarity experiment differs in
*what is stored*, by design, so the mismatch it reported was the design working as intended. I
narrowed the rule to require identity within each arm rather than across them, and checked on a
synthetic case that it still catches a genuine mismatch inside an arm, which it does.

This is not one of the ten failures in the benchmark above, and I have not quietly folded it in
to make the count larger: those ten are experiments of mine that could not answer their questions,
while this is a defect in the tool that judges them. The general lesson is worth more than the fix
either way — a validator written against one shape of experiment encodes that shape as an
assumption, and mine had generalised from a sample of one. The change is
in the decision log with its date, because a rule altered after watching it fail is exactly the
kind of thing that should be visible rather than quietly corrected. Building it found two defects
in my first draft the same way, by running it rather than reasoning about it: the leak check read
the wrong test window and returned a vacuous pass on the very finding this project withdrew, and
the family check counted a −0.015 ± 0.014 wobble as damage.

### Tracing a claim, including the ones that died

[results/provenance.md](results/provenance.md) traces every claim to the simulations, code,
pre-registration and validity verdicts behind it, with the verdicts fetched by running the checker
rather than quoted. Withdrawn claims carry the same trail as supported ones, which is the part I
think is unusual: tracing a claim to its supporting evidence is ordinary, while tracing one to the
control that withdrew it — the learning-off arm that took +0.042 of a +0.055 effect — is what this
record exists for. The trail itself is written by hand, so the script verifies it against the
repository instead of trusting it, and reports a claim whose paperwork does not check out.

### What this tool is not

It has only ever run on this project's own record format, against manifests I wrote, for errors I
already knew about. The defensible claim is a pattern with a worked example on real failures, not a
tool another researcher can pick up and run. Saying otherwise would be the exact failure this
project is about.

It also helps to keep three things apart that are easy to collapse into one. An experiment can
**pass its declared structural checks**, which only says it ran the way it said it would. It can be
**able to answer its question**, which additionally requires that the question was worth asking and
the design could in principle separate the answers. And a **conclusion can be supported**, which
requires that the result came out one way rather than the other. The similarity experiment passed
every structural check and was, I think, able to answer its question — and its conclusion is still
unsupported, because the answer was null. A green checker is the first of those three, never the
third.

### It earned its place within hours

That same morning I had recorded that the 131× CA3 runaway "did not recur" in the new runs, topping
out at 3.4×. The checker reads every test window rather than the one a report happens to print, and
flagged up to 203×. I had compared the storing-only arm against the both-phases figure — two
different quantities with the same label. The runaway reproduces in all three designs at 121× to
138×, and the original and frozen runs agree in *both* windows to two decimals. The narrowing is
withdrawn.

The suite was built to replay old errors and caught a new one before it was finished. I cannot think
of better evidence that it was worth building.

## 6. What this is not

Everything here describes this model circuit, not people, and none of it is medical advice. The
strengths are model settings, not doses. The model has one inhibitory cell type per area, which is
why levetiracetam could not be represented at all — a release-reducing stand-in *raised* activity,
because the inhibitory cells are driven by the same synapses. Drugs switch on instantly and rests last
seconds rather than days. The integrated circuit has **no working cortical population**: two
attempts to build one failed and were recorded as failures rather than tuned until they worked, so
inside the model a memory never moves to a second system. The replay-transfer result in section 3
is a separate, simpler experiment — recorded hippocampal replay played into a stand-in cortex that
was never wired into the circuit — and it does not mean the cortical-integration problem was
solved.

It cannot establish anything about Alzheimer's diagnosis. The resemblance between the model's
confusable memories and the clinical picture is a resemblance, and I have tried to keep every claim
inside the sentence "in this model".

## 7. Where it stands

Thirteen claims, ten tests, three withdrawals, two restatements, one null result, and every one of
them in the record with its reason. [results/robustness.md](results/robustness.md) lists each
claim against the tests it has survived and names what has never been attacked.
[results/validity_regression.md](results/validity_regression.md) is the error benchmark.
[docs/spec_virtual_brain.md](docs/spec_virtual_brain.md) is the full decision log, including the
rules that were changed and the one that was changed *after* a failure and marked post-hoc.

The last experiment I ran is the clearest illustration of why the record is built this way. It was a
pre-registered test of whether a new memory displaces an old one because it resembles the target or
because it resembles the target's rival, with the prediction written down in both directions so that
neither answer could be rewritten afterwards. Its protocol check broke the primary measure before it
could produce a verdict — a ratio over too few recalls, returning infinite error bars — which is
exactly what a protocol check is for, and the replacement was logged before the counted run.

Then the counted run came back **null**. Across twenty fresh circuits the two accounts are the same
size within noise: +1.7% ± 4.4% paired, against the two-standard-error rule fixed in advance. Because
the prediction was recorded in both directions there was nothing to salvage by reinterpretation, and
because the rule was fixed there was no threshold left to move. The honest report is that the
experiment did not answer its question.

What saves the run is a control arm that was in the design as a floor rather than as the comparison
of interest. New memories built independently of everything already stored never take an old
memory's place — +0.0% ± 1.9%, flat zero rather than merely small — while new memories built to
resemble an existing one do, +6.8% ± 3.1%. So overlap between representations is what drives
substitution in this circuit, and storing more by itself is not enough: a real finding out of a
failed experiment, and one I can only claim because the floor was in the design before the result
was known.

Two limits on that, both of which matter more than the finding. It says nothing about *which*
overlap, since resembling the memory under test and resembling its rival are the same size within
noise, so the shielding account from the earlier experiment is neither confirmed nor refuted. And
"displaces nothing" is a statement about one form of interference only — taking the old memory's
place in a recall. The old memory becomes measurably harder to recall in all three arms, the
unrelated one included (−0.029, −0.036, −0.044), so unrelated memories are not inert; they just do
not substitute. Reading the zero as "no interference" would be the same mistake as reading a
passing checker as a supported claim.

## 8. Where the biology came from

These are the sources that shaped the model and the predictions tested against it, rather than a
survey of the field. Where each one is applied, and what I did and did not take from it, is in
[docs/spec_virtual_brain.md](docs/spec_virtual_brain.md) and
[docs/neuroscience.md](docs/neuroscience.md). Everything downstream of them — the circuit's
behaviour, the damage, the null result — is the model's, not theirs.

**The circuit and how it learns**
- McClelland, McNaughton & O'Reilly (1995) — fast hippocampal learning against slow cortical
  learning; the reason the cortex extension was attempted at all.
- Teyler & DiScenna (1986) — the hippocampal index: a pointer back to the cortical pattern a
  memory occurred with.
- Turrigiano (2008) — homeostatic scaling of total input, used in a tuning round.
- Schiller et al. (2000); Major, Larkum & Schiller (2013) — NMDA spikes and dendritic plateaus,
  the basis of the second cortex attempt, which failed.

**Acetylcholine and the two modes**
- Hasselmo (1999, 2006) — high acetylcholine for storing, low for recall and replay; the
  structure of the sleep mode.
- Huerta & Lisman (1993) — cholinergic gating of hippocampal learning.

**Pattern separation and early Alzheimer's**
- Yassa & Stark (2011) — pattern separation, and what a DG lesion question is actually about.
- Yassa et al. (2010); Stark et al. (2013) — telling similar memories apart fails early in the
  disease; the human pattern the model was asked to reproduce.
- Bakker et al. (2012), *Neuron* — calming an overactive hippocampus improves memory in early
  disease; the prediction behind the levetiracetam test, which this model could not represent.

**Sleep and replay**
- Sirota et al. (2003); Staresina et al. (2015) — hippocampo-cortical coupling during sleep.
- Tononi & Cirelli (2014) — synaptic downscaling in sleep.
- Squire et al. (2015) — consolidation over weeks, which is why a ten-second simulated nap is
  about four orders of magnitude short and the sleep result was recorded as a failure.

**Drug targets**
- IUPHAR/BPS *Guide to Pharmacology* — each drug entered the model as its receptor target and
  kind of action, taken from the database rather than chosen to produce an effect.

## 9. Reproducing it

Windows 11, Python 3.12.5, 12 cores; Brian2 compiles with Cython, so a C++ compiler is needed.

```bash
pip install -r requirements-brain.txt
python -m unittest discover -s tests        # 138 tests
python scripts/validity_report.py           # were the counted runs able to answer their questions
python scripts/validity_regression.py       # would the checker have caught the old mistakes
```

Each experiment script takes `--check` to run its protocol check on training circuits and `--run`
for the counted run; all of them resume if stopped and refuse to mix code versions.
