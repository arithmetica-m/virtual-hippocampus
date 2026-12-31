# Virtual Brain for Testing Memory Drugs — Spec (DRAFT, for review)

Status: **draft, nothing built yet.** Once agreed, this file is committed *before* any code is
written, so the tests below count as real predictions. Any later change goes in the change log
at the bottom, with the date and the reason.

---

## 1. The idea in one paragraph

Drugs that affect memory are tested on people, which takes years, costs a lot and can be risky:
more than 99% of Alzheimer's drugs tested between 2002 and 2012 failed, and some made memory
*worse*. This project builds a **virtual brain circuit**: a network of spiking neurons with real
receptor types, organised like the hippocampus and cortex. It forms memories, replays them during
sleep and forgets. A drug is "given" only by describing **what it does to receptors**, the same
information a chemist has before any human trial. Nobody tells the model what the drug should
do to memory. The effect on memory must **emerge on its own** from the way the circuit works, as
it does in a real brain. The aim is a circuit that works enough like the real one that any drug
acting on its parts has the same consequences there as in a person. Known drugs are the check:
if the effects that emerge match what happened in real people, the circuit is working like the
brain. That check is the first step toward testing new treatments on a computer before they
reach people.

**The key rule:** the model is only given a drug's *mechanism* (which receptors, how strongly),
never its *outcome* (what it did to people's memory).

## 2. Why this is useful

- **Drug development:** a model that correctly predicts the memory side effects or benefits of
  known drugs could flag likely failures early, before costly and risky human trials.
- **Science:** the project produces an open **benchmark**: a list of drugs, each with its real
  human memory effect from published studies, written so that *any* brain model can be scored
  against it. As far as we know, no such benchmark exists for memory.
- **Regulators are moving this way:** the FDA (2025) plans to reduce animal testing for some drugs
  in favour of computer models, and has issued draft guidance on AI in drug development.

## 3. How it connects to my earlier work

```
VR memory room  →  brain-inspired AI memory engine  →  person-fitted dementia model + panel app
       (re-experiencing memories)   (replay, forgetting)        (tested on simulated patients)
                                          ↓
                       Virtual brain for testing memory drugs  (this project)
```

- The replay, sleep and forgetting ideas come from the memory engine.
- The neural patient (`ame/person/neural_patient.py`) is a simple first version of the circuit.
- Later (not in this project), the panel's daily answers could fit a virtual brain to one person.

## 4. What exists already (honest)

| Already done by others | What this project adds |
|---|---|
| Eisai-style models: drug → amyloid → tau → one test score (Cao et al. 2024; npj Syst Biol 2026) | Memory *itself* is simulated: which memories form, survive, or are lost |
| Single-drug hippocampus models, e.g. acetylcholine (Hasselmo 1999, 2006) | **Many drugs in one frozen model**, scored like a benchmark |
| Whole-brain models (The Virtual Brain) for epilepsy | Focus on memory and drugs, with spiking neurons and receptors |

Before building, we re-check the literature for anything that already does this (see Week 1).

## 5. The virtual brain (what gets built)

### 5.1 Parts, simply

| Part | Real brain role | In the model |
|---|---|---|
| Entorhinal cortex (EC) | The doorway: sends experiences into the hippocampus | Input neurons |
| Dentate gyrus (DG) | Makes similar experiences look different (pattern separation) | Sparse layer |
| CA3 | Stores memories through connections between its own neurons | Recurrent network |
| CA1 | Compares and passes memories on | Output layer |
| Neocortex | Slowly learns memories for the long term | Slow-learning layer |
| Inhibitory interneurons | Keep activity under control | GABA neurons in each area |

About **2,000–5,000 neurons** in total. It is a model of one memory circuit, not a whole brain.

### 5.2 How it works

- **Neurons:** each neuron has a voltage that builds up and fires a spike (an *adaptive
  integrate-and-fire* neuron, a standard research model).
- **Synapses, with real receptor types:**
  - **AMPA:** fast excitation;
  - **NMDA:** slow excitation, needed for learning (it lets calcium in);
  - **GABA-A:** inhibition;
  - **Acetylcholine (muscarinic):** a "learning mode" signal.
- **Learning:** synapses strengthen when the neurons on both sides fire together, and only
  through NMDA (NMDA-dependent plasticity). That is the real mechanism of long-term potentiation.
- **Two brain modes** (Hasselmo 1999, 2006):
  - **Awake (high acetylcholine):** new input is learned strongly, and CA3's internal connections
    are turned down so old memories don't interfere.
  - **Deep sleep (low acetylcholine):** CA3's internal connections turn back up, memories are
    replayed in bursts (sharp-wave ripples), and the replay teaches the cortex.
- **Simulator:** Brian2 (Python), a standard tool in computational neuroscience.

### 5.3 The memory tasks (what we measure)

- **Learning:** the circuit is shown a list of "experiences" (input patterns, like word pairs).
- **Cued recall:** half of a pattern is given; does the circuit complete the rest?
- **Timing:** tested right away, after a delay, and after a night of sleep.
- **Before / during / after the drug:** items learned *before* the drug, *while on* it, and
  *after* it wears off are scored separately. This is how real drug studies are analysed.

### 5.4 Disease (Phase 2)

- **Synapse and neuron loss,** starting in EC and CA1 and then spreading (the Braak order).
- **Early hyperactivity in DG/CA3,** which is seen in people with early memory problems
  (Bakker et al. 2012).
- **Amyloid** is not simulated molecule by molecule. Its effect, how fast synapses are lost, is
  taken from published trial curves.

## 6. How a drug enters the model

### 6.1 Automatic drug input (no human judgment)

A drug is entered as its **receptor profile**: which receptors it binds and how strongly. That
information comes from public pharmacology databases (the IUPHAR/BPS *Guide to Pharmacology*,
ChEMBL, and the PDSP Ki database), measured in the lab, not in memory trials. A small program
converts the profile into receptor changes in the circuit. It uses a standard binding formula:
the share of receptors occupied = concentration ÷ (concentration + binding constant), with the
usual brain concentration at a typical dose. Once this program is written and frozen, **adding a
new drug needs no decisions by me**. The memory effect is whatever the circuit does.

### 6.2 The drugs, and what the database step should produce

The table below is the expected result of the automatic step. It is written here before any
drug is run.

| Drug | Real action | Change in the model |
|---|---|---|
| Scopolamine | Blocks muscarinic acetylcholine receptors | Acetylcholine effect reduced |
| Lorazepam | Strengthens GABA-A inhibition | GABA-A strength increased |
| Ketamine | Blocks NMDA receptors | NMDA strength reduced |
| Memantine | Blocks NMDA mainly when over-active | NMDA reduced, mostly at high activity |
| Donepezil | Slows the breakdown of acetylcholine | Acetylcholine increased |
| Physostigmine | Same as donepezil, short-acting | Acetylcholine increased (during sleep, in test D6) |
| Levetiracetam (low dose) | Calms over-active neurons | Excitability in DG/CA3 reduced |
| Anti-amyloid (lecanemab/donanemab) | Removes amyloid | Synapse-loss rate slowed, following trial amyloid curves |
| Verubecestat (BACE inhibitor) | Lowers amyloid production; BACE also acts at healthy synapses | Synapse-loss rate slowed **and** plasticity slightly reduced |
| Placebo | Nothing | No change (control) |

**No dose tuning.** We don't know exactly how strongly each dose acts on the receptors. So every
drug is run across a **full range of strengths**, and a test passes only if the predicted
pattern holds across most of that range, not at one hand-picked value.

## 7. The tests (pre-registered)

### 7.1 Step 1: calibration, no drugs (the circuit must behave like memory)

These are used to build and tune the circuit. They are **not** evidence for the drug tests.

| Test | What should happen | Source |
|---|---|---|
| C1 | It stores and recalls patterns from half-cues | Standard CA3 autoassociation |
| C2 | Similar patterns interfere; DG reduces this | Pattern separation (Yassa & Stark 2011) |
| C3 | Memories fade over time | Forgetting curve |
| C4 | A night of sleep with replay keeps more than the same time awake | Sleep and consolidation (e.g. Rasch & Born 2013) |
| C5 | After enough replay, recall still works with the hippocampus removed (cortex holds it) | Systems consolidation |

**After calibration, the circuit is frozen.** No setting is changed for the drug tests.

### 7.2 Step 2: drug tests in healthy volunteers (fast, clear effects)

| Test | Prediction (from human studies) | Source |
|---|---|---|
| D1 Scopolamine | Learning *new* items is impaired; items learned *before* the drug are recalled normally | Ghoneim & Mewaldt 1975; Atri et al. 2004 |
| D2 Lorazepam | Items learned *on* the drug are poorly remembered; items learned just *before* it are remembered as well or **better** (retrograde facilitation) | Hinrichs, Ghoneim & Mewaldt 1984 (diazepam, same drug class); lorazepam: File and colleagues; Wixted 2004 (review) |
| D3 Ketamine | Learning new items is impaired; earlier items are recalled almost normally | Malhotra et al. 1996; Morgan & Curran 2006 |
| D4 Donepezil + scopolamine | Donepezil partly reverses scopolamine's deficit (a standard drug-screening test) | Snyder et al. 2005; Lenz et al. 2012 |
| D5 Placebo | No change | Control |
| D6 Physostigmine during deep sleep | Raising acetylcholine *during sleep* blocks the overnight gain for word-pair memories, but the same drug given *while awake* does not harm consolidation | Gais & Born 2004, *PNAS* |

D2 and D6 are the strongest tests, because the effects are surprising: a drug makes earlier
memories *better*, or a "memory drug" makes sleep consolidation *worse*. A model only gets
these right if its mechanism is right.

### 7.3 Step 3: drug tests with disease (Phase 2)

| Test | Prediction | Source |
|---|---|---|
| A1 Donepezil | Small improvement that does not change the rate of decline; when stopped, the treated group returns to the untreated path | Rogers et al. 1998; Birks & Harvey 2018 (Cochrane) |
| A2 Memantine | Small benefit at moderate–severe stages, little benefit early | Reisberg et al. 2003; McShane et al. 2019 (Cochrane) |
| A3 Levetiracetam (low dose) | In early-stage hyperactivity, calming DG/CA3 *improves* memory | Bakker et al. 2012, *Neuron* |
| A4 Anti-amyloid | Decline slows by roughly a quarter to a third over 18 months, with a larger benefit when started earlier (less tau) | van Dyck et al. 2023; Sims et al. 2023 |
| A5 Verubecestat | **Fails**: no slowing of decline; memory slightly worse early (by about week 13), then not progressing faster | Egan et al. 2019, *NEJM* |

### 7.4 How tests are scored

- **Pass:** the predicted direction *and* pattern (e.g. "new items hit, old items spared") hold
  across most of the dose range, with the difference larger than its uncertainty
  (about 2 standard errors over repeated runs with different random seeds).
- **Partial:** the direction is right, but the pattern or size is off.
- **Fail:** the direction is wrong or there is no effect.
- **Every** result is reported, including failures, with a reason where one can be found.

### 7.5 Honesty notes

- **"Any drug" means any drug that acts on parts the circuit has.** A drug that acts on
  something the model doesn't contain, such as dopamine, the liver, blood flow or alertness,
  will show no effect, even if it has one in people. The list of parts in section 5 is
  therefore also the list of drugs the model *can* test. Adding parts, such as dopamine or
  serotonin systems, widens it. That is the path for later versions.

- These drug outcomes are published, and the people building the model know them. To limit bias,
  the circuit is frozen after the no-drug calibration, the drug mappings are written here first,
  and doses are swept rather than chosen.
- Matching published *patterns* is a retrospective check, not proof that the model can predict
  brand-new drugs.
- **Prospective predictions:** at the end, the model will make predictions about things not
  yet tested in people, such as the best time of day to take a drug relative to sleep. These are
  written down so that future studies could check them.

## 8. The demo (what people see)

- A live view of the circuit: neurons as dots that flash when they spike, grouped by area.
- A memory panel: a set of "memories" shown as tiles that stay bright when recalled and fade
  when lost.
- A drug picker and a dose slider: choose scopolamine, watch new memories fail to form, compare
  with no drug.
- Fast-forward for disease: years of decline, with and without treatment, side by side.
- Optional: the tiles use the memories from my VR room.

## 9. Plan (8 weeks)

| Week | Work | Done when |
|---|---|---|
| 1 | Final literature check; neuron and synapse models; each receptor checked on its own | Single-neuron and single-synapse checks pass |
| 2 | Hippocampus circuit: store and recall (C1, C2) | Half-cues recall full patterns |
| 3 | Sleep replay and cortex (C3–C5); freeze the circuit | All calibration tests pass; frozen version committed |
| 4 | Drug layer; healthy-volunteer tests D1–D6 | D results reported |
| 5 | Disease layer; A1–A3 | Results reported |
| 6 | Disease-modifying drugs A4–A5; prospective predictions | Benchmark table complete |
| 7 | Visual demo | Demo runs on a laptop |
| 8 | Write-up (mini paper), video, buffer for problems | Portfolio-ready |

## 10. Risks and backups

| Risk | Backup |
|---|---|
| The spiking circuit fails to store memories well | Fall back to a simpler rate-based network with the same receptor terms |
| Too slow to run | Fewer neurons, shorter tasks, parallel runs |
| Some drugs can't be mapped cleanly (e.g. BACE's synaptic effects are uncertain) | Report them as "mapping uncertain", separately from the main score |
| Disease phase runs out of time | Healthy-volunteer drug tests (D1–D6) are a complete project on their own |

## 11. What this does NOT claim

- It is a model of one memory circuit, not a whole human brain.
- It does not replace human trials or give medical advice.
- Passing known drugs does not prove it will predict new ones. It is the first step.

## 12. Deliverables

1. Code: the circuit, the drug layer and the tests (open source).
2. **The benchmark:** drugs, their published human memory effects, and a scoring script any
   model can use.
3. Results: the full pass/partial/fail table, with failures explained.
4. A demo and a 2-minute video.
5. A short technical write-up, written like a paper.

---

## Change log

- **2026-11-04, week 1 literature check (before any code).** Closest prior work found:
  - **Geerts, Spiros, Roberts (In Silico Biosciences):** a conductance-based *prefrontal
    cortex* network of 80 excitatory and 40 inhibitory neurons, with drug receptor effects and
    Alzheimer's pathology, predicting ADAS-Cog scores (Roberts et al. 2012; Geerts et al. 2013,
    2020). This is the same broad idea as this project. Two differences matter:
    1. their link from receptor effects to clinical score is **calibrated on the clinical
       results of drugs** (Geerts et al. 2013), while here the circuit is frozen before any
       drug is run;
    2. they model working memory in prefrontal cortex, while here it is hippocampal long-term
       memory with sleep consolidation.
  - **Hasselmo & Wyble 1997:** a hippocampus network (not spiking) that reproduced
    scopolamine's selective memory effects. It covers one drug, D1.
  - **Neymotin et al. 2011:** ketamine in a spiking CA3 model, measuring network rhythms and
    information flow, not memory tasks.
  - No shared multi-drug memory benchmark was found.

  Section 4's claims stand, now with this precedent named.
- **2026-11-04, citation check (before any drug is run).** Four corrections:
  1. Hinrichs et al. 1984 studied **diazepam**, not lorazepam (same drug class). The lorazepam
     evidence for retrograde facilitation is from File and colleagues and a 2006 study in
     older adults, and it appears mainly with related word lists.
  2. "Liem-Moolenaar et al. 2010" could not be verified and is replaced by Lenz et al. 2012.
  3. A5: the claim that verubecestat's harm reverses after stopping could not be verified and
     is removed. Kept: worse early (about week 13), then not progressing further.
  4. D6 gains a second part from the same paper: the drug given while awake does not harm
     consolidation.
  These change the wording of the predictions to match the sources; none was changed to suit
  a result, since no drug has been run.
- **2026-11-04, week 2, before running C1/C2.** Pass rules made exact (scripts/brain_week2.py):
  - **C1:** 10 memories, each shown once, then cued with half of their input cells. The right
    memory must be the best match for ≥ 80% of cues, and recall must beat the same circuit with
    learning off by ≥ 0.15 (correlation).
  - **C2:** 5 pairs sharing 80% of input cells. DG must lower their similarity by ≥ 0.10, and
    CA3 codes must be less similar with DG than with DG removed.

  Activity levels are calibrated first, to the sparse firing recorded in rodent DG and CA3
  (scripts/brain_calibrate_activity.py). Two engineering changes, both without drugs:
  1. learning is computed only at spikes (exact between them, checked against the continuous
     version in brain_cell_checks P5);
  2. DG gets feedforward inhibition from EC, which exists in the real circuit.
- **2026-11-05, week 2, first C1/C2 run (seeds 11–14) and what changed.**
  - **Results:** C1 failed (learning added only +0.01 over the no-learning control: recall came
    from the feedforward path alone). C2's first part passed (DG cut similarity 0.78 → 0.48). Its
    second part was **invalid**: with DG removed, CA3 was silent, so there was nothing to compare.
  - **Causes found:** CA3 cells fired only ~2 spikes per experience, so their links barely
    changed. Each recurrent synapse was also too weak for a small network.
  - **Changes**, each from the real circuit:
    - facilitating mossy fibres (Salin et al. 1996);
    - experiences lasting 1 s instead of 0.2 s;
    - recurrent strength scaled for the small network (standard practice; real CA3 cells have
      thousands of recurrent inputs, here about 40);
    - optional mossy → interneuron feedforward inhibition (Acsády et al. 1998).
  - **Engineering:** all cells in one population and five connection tables (11× faster, same
    equations), plus compiled code.
  - **Tuning protocol from here:** C1/C2 are calibration tests, so an automated search tunes the
    synaptic strengths on **training seeds 21–22**. The final C1/C2 result is reported on **fresh
    seeds 31–34**, never used in tuning. Seeds 11–14 are now "seen" and are not used for the
    final report.
  - **C2 control redesigned:** "DG removed" now means mossy fibres off **with EC → CA3 strength
    raised until CA3 is as active as with DG**, so the comparison is about *how* CA3 is driven,
    not *whether* it fires. The rule is otherwise unchanged.
- **2026-11-05, week 2 final result on fresh seeds 31–34** (results/brain_week2.md):
  - **C1 FAIL (partial):** the right memory was the best match for 90% of cues (needs ≥ 80% ✓),
    but learning raised recall by only +0.12 over the control (needs ≥ +0.15 ✗). So learning
    makes recall more *complete* (0.40 → 0.52), while *which* memory is found is already decided
    by the half cue through the feedforward path.
  - **C2 PASS, with a caveat:** DG lowered similarity by +0.11, and CA3 codes were much less
    similar with DG (0.71) than without (0.95). But the matched-activity control did not reach
    the planned match: with DG removed, CA3 was still less active (4% vs 15% of cells > 10 Hz)
    even at ×16 EC strength. The comparison is fairer than before but not equal.
  - DG separation is weaker than in the first run (0.67 vs 0.48), a side effect of the memory
    calibration.
  - Nothing was tuned on seeds 31–34.
- **2026-11-05, C1 improvement round (training seeds 21–22 only).** Single changes tried, gain
  from learning (needs ≥ +0.15):

  | change | gain |
  |---|---|
  | none | +0.14 |
  | low acetylcholine at recall | +0.14 |
  | longer recall | +0.13 |
  | weaker direct path | +0.11 |
  | theta-rhythm input (8 Hz) | +0.13 to +0.15 |
  | CA3 ×2, not re-tuned | +0.08 / +0.13 |

  None works alone; the settings interact. **Round 2:** the automated search is rerun with theta
  depth, CA3 size and recurrent connectivity added to the search, on training seeds only. The
  result is then tested once on **new fresh seeds 41–44**. If C1 still misses +0.15, it is
  recorded as a partial pass and the project moves to step 3. No further tuning after that.
- **2026-11-05, round 2 final result on fresh seeds 41–44** (results/brain_week2_round2.md):
  - On training seeds the round-2 setting looked better (gain +0.17, best match 95%). On fresh
    seeds it was **worse**: C1 gain +0.14, best match **75%**, so C1 failed on both parts.
  - C2: DG separation +0.11 again, but the "DG removed" control was again near-silent (0% of
    CA3 cells > 10 Hz), so the CA3 comparison is invalid and counts as a fail.
  - **Lesson:** tuning on only two training seeds overfits them. Later calibrations must use at
    least 6 training seeds.
  - **Decision, by the rule set beforehand:** no more tuning of C1. **C1 is recorded as a partial
    pass:** learning makes recall about 30% more complete (0.40 → 0.52, round 1), the right
    memory is found 90% of the time, and the gain is below the +0.15 target in both rounds.
  - **Kept setting: round 1** (results/brain_calibration_memory.json), because it held up
    better on its fresh seeds (C1 best match 90%, C2 pass). Choosing between two settings by
    their fresh-seed results is itself a selection, so it is stated here. Seeds 31–34 and 41–44
    are now both "seen".
  - The C2 "DG removed" control needs a better design (CA3 driven without DG cannot be made
    comparably active by EC strength alone). That is recorded as an open issue, not fixed by
    tuning.
- **2026-11-13, week 3 start: sleep replay, and three structural findings** (training seeds 21–22
  only; exploration, not a test result).
  - **Sleep mode built:** acetylcholine low, EC near-silent, diffuse background excitation onto
    CA3 (ripples start inside CA3; Buzsáki 2015).
  - **Finding 1, hub cells.** Unrelated inputs (similarity 0.01) gave CA3 codes with similarity
    0.19. Cause: random wiring gives some cells more input, so they fire in every memory. Fix:
    every cell receives the same number of inputs, chosen at random (homeostatic regulation of
    total input; Turrigiano 2008). Code similarity fell to 0.02.
  - **Finding 2, learning speed.** One experience raised within-memory links only from 0.2 to
    about 0.3. The learning speed had never been calibrated. With faster one-shot learning
    (and finding 1), C1 on training seeds went from gain +0.14 / best match 80% to +0.23 / 95%.
  - **Finding 3, sparsity.** Sleep bursts contained every memory at once (about half of CA3
    firing within 10 ms). Cause: each memory used ~13% of CA3 cells, so 10 memories must share
    cells and ignite each other. With 800 CA3 cells and stronger recruitment of interneurons,
    codes used ~4% of cells and bursts began to favour one memory (0.55 of its cells vs 0.26
    for a typical other memory).
  - **A wrong interim claim, corrected:** an early "selective replay" reading was leftover
    activity from the last learned memory, not replay.
  - **Consequence for C1/C2:** these changes alter the whole circuit, so the earlier C1/C2
    numbers no longer describe it. The earlier "no more tuning of C1" rule applied to tuning
    *for* C1; these changes were made for sleep replay and are structural. C1 and C2 will be
    re-run **once, at the freeze**, on fresh seeds 51–56, and reported as they come out.
  - **Recalibration protocol** (scripts/brain_calibrate_sleep.py): random search scored on
    recall (best-match rate, gain) plus sleep replay (how much the winning memory beats the
    runner-up in each burst, and how many different memories win). Stage 1: 48 settings on
    seeds 21–23. Stage 2: the best 6 are re-scored on six other training seeds, 24–29, and the
    stage-2 winner is kept. No fresh test seed is used.
- **2026-11-13, recalibration round 1 result and three more mechanisms** (training seeds only).
  - **Search result:** recall held up on the six stage-2 seeds (best match 95%, gain +0.26; the
    same as on the search seeds, so no overfitting this time). Sleep selectivity did not: in
    every one of 48 settings the winning memory beat the runner-up by only ~+0.06 per burst.
    A number that no setting moves points to a missing mechanism.
  - **Signal delays** (CA3→CA3 2–6 ms, interneuron loop 0.5–1 ms) were tried and did not help
    (selectivity +0.05, recall gain down). They are left in the code, switched off (0 ms).
  - **Finding 4, stray spikes get wired in.** Measured directly: a cell received as much total
    recurrent strength from cells that fired only a stray spike or two during an experience
    (12.6) as from its own memory's cells (11.9). Cause: in the learning rule a single
    postsynaptic spike was enough to potentiate. Fix: less calcium per postsynaptic spike, so
    one spike gives depression and only a burst gives potentiation. Real CA3/CA1 synapses
    behave this way (Pike et al. 1999; Wittenberg & Wang 2006). Selectivity rose from +0.05 to
    about +0.15–0.20 (winner 0.64 of its cells vs 0.13 for a typical other memory).
    **This changes building-block check P1/P4** (single pre→post pairs at 5 Hz now depress);
    the checks are updated to the burst protocol and re-run before the freeze.
  - **Finding 5, one memory hogs replay.** Only 2–4 of 10 memories ever won a burst. Fix: a slow
    afterhyperpolarisation (1.5 s; Lancaster & Adams 1986) that muscarinic activation abolishes
    (Cole & Nicoll 1984), so it acts in sleep and not when awake. With it, 8–9.5 of 10 memories
    are replayed, with selectivity kept (+0.14) and recall unchanged (95%, +0.26).
  - **Round 2 of the recalibration:** a refinement search around this setting (every searched
    strength multiplied by a random factor, sd 0.3), with the same two stages and seeds.
- **2026-11-13, cortex layer design and how C3–C5 will be scored** (written before any cortex
  result was seen).
  - **Design (standard systems-consolidation theory, kept minimal).** A cortex population
    (400 cells + 60 interneurons, same neuron model). Three pathways: (1) EC → cortex, fixed: the
    cortex sees every experience directly and forms its own pattern for it; (2) CA3 → cortex
    "index" links that learn fast, so the hippocampal code can re-activate the cortical pattern
    it occurred with (Teyler & DiScenna 1986); (3) cortex → cortex recurrent links that learn
    slowly (McClelland, McNaughton & O'Reilly 1995). All three use the same NMDA-calcium rule as
    the hippocampus; only the learning speed differs. Nothing tells the cortex which memory is
    being replayed: it only receives CA3's spikes during sleep bursts.
  - **Left out on purpose:** CA1/subiculum (CA3 stands in for hippocampal output), feedback from
    cortex to hippocampus, sleep spindles and slow oscillations, and separate cortical areas.
  - **Forgetting is by interference only.** Time alone changes nothing in the model; memories
    weaken because later learning overwrites shared synapses (Wixted 2004). Stated as a limit.
  - **C3 (forgetting):** learn 10 memories, then 0, 10 or 20 more; cue the first 10 with half
    cues. Pass: best-match rate after 20 more is at least 0.15 lower than after 0, and the curve
    never rises by more than 0.05.
  - **C4 (sleep helps):** learn 10 memories; then either sleep (replay, learning on) or stay
    quietly awake for the same time (learning on, no replay); then learn 10 more (interference);
    then test the first 10 at the cortex with half cues, hippocampus connected. Pass: the sleep
    group's best-match rate is at least 0.10 higher on average and higher in at least 5 of 6
    circuits (sleep protects memories from later interference; Ellenbogen et al. 2006).
  - **C5 (cortex takes over):** same two groups, tested with the hippocampus disconnected from
    the cortex. Pass: cortex-alone best-match rate after sleep is at least 0.20 above both
    (a) before sleep and (b) the awake group. Chance is 0.10.
  - **Control for C4/C5:** sleep with CA3's sleep bursts suppressed (spontaneous drive off),
    the model version of ripple-disruption experiments (Girardeau et al. 2009). It should look
    like the awake group.
  - Cortex strengths are tuned on training seeds 21–29 like everything else; C3–C5 are then run
    once on fresh seeds 51–56 together with the C1/C2 re-run.
- **2026-11-23, cortex first results and two added mechanisms** (training seeds 21–22 only).
  - **Cortex silent in sleep:** with no outside input the hippocampal links could not wake the
    cortex (0.05 spikes/cell/s). Stronger links made cortical codes copy the hippocampus
    (similarity 0.03 → 0.3–0.9), so that route was dropped. Added instead: a **cortical up-state
    in sleep** (background excitation onto cortex during sleep only; Sirota et al. 2003;
    Staresina et al. 2015), `g_spont_ctx`.
  - **Sleep damaged the hippocampus:** with hippocampal links plastic in sleep, replay wired
    memories together (links between unrelated cells 0.08 → 0.13–0.19; CA3 recall 100% → 40%).
    With hippocampal learning off in sleep, CA3 recall stayed at 100%. Added: **acetylcholine
    gates hippocampal learning** (`ach_ltp`; Huerta & Lisman 1993; Hasselmo 1999). Gate 0.8 still
    damaged recall (40%); gate 1.0 protected it (100%). Cortical links are not gated.
    Caveat for the drug tests: this gives muscarinic blockers (scopolamine) a direct route to
    weaker hippocampal learning. That is real physiology but it will be stated in the D1 write-up.
  - **Cortex hears replay but does not learn:** the cortex reactivated the same memory as CA3 in
    ~65% of bursts, but with ~1 spike per cell, cortical links barely changed (0.31 → 0.34) and
    cortex-alone recall stayed at 0.1–0.4. A single-spike cortical rule (`k_post_ctx` 2.5, the
    week-1 default) did not change this at the strengths tried.
  - **Next:** a two-stage search over cortical strengths and the up-state only
    (scripts/brain_calibrate_cortex.py; seeds 21–23 then 24–29). The hippocampus setting is not
    touched. If no setting gives cortex-alone recall at least 0.20 above before-sleep on the
    stage-2 seeds, C5 is recorded as **failed** with those numbers and the project moves to the
    drug layer (most D/A tests read the hippocampus).
- **2026-11-24, cortex search round 1: failed the target.** 48 settings, seeds 21–23, best 6
  re-scored on 24–29 (results/brain_calibrate_cortex.log, brain_calibration_cortex.json).
  - Stage 1 looked promising (cortex-alone 0.33 → 0.53 and 0.40 → 0.67), but on stage-2 seeds
    the same settings gave +0.01 to +0.10 at best (e.g. 0.35 → 0.38, 0.62 → 0.72); one fell
    (0.60 → 0.48). **No setting reached +0.20.** The stage-1 gains were mostly noise (10 memories ×
    3 seeds); the two-stage design caught it.
  - Two positives that held on stage 2: sleep left CA3 recall untouched (0.95 → 0.95 in all 6),
    and the *connected* cortex improved after sleep (e.g. 0.72 → 0.88, 0.73 → 0.90).
  - Stage-2 cortex already recalled ~half the memories alone before sleep (0.35–0.62), above the
    0.3 the score allows.
  - **Round 2 (the single retry the project's working rules allow, pre-registered here before running):**
    cortical NMDA plateaus. Neocortical pyramidal dendrites turn clustered input into NMDA
    spikes/plateaus (Schiller et al. 2000; Major, Larkum & Schiller 2013), which should give more
    spikes per cell per ripple and so more calcium-driven learning. New setting `nmda_ctx` (NMDA
    share of cortex→cortex synapses; elsewhere 0.3), searched over 0.3–1.5, with g_ec_ctx capped
    at 6.5 (was 8) so the cortex knows less before sleep. Same score, same seeds, same 48 trials,
    same pass rule (stage-2 cortex-alone ≥ +0.20 over before-sleep). If it fails, **C5 is recorded
    as failed** and D6 uses replay quality as its pre-registered proxy (score at most "partial").
- **2026-11-24, what happens if round 2 also fails: a rescope, not a round 3** (written before
  round 2 was run; round 2 was paused and will be run on 2026-11-25).
  - **Why stop, not dig.** Three different fixes (stronger links, up-state, single-spike rule) and
    one search did not move cortex-alone recall on held-out seeds. In people, a memory becoming
    independent of the hippocampus takes weeks to years of nights (Frankland & Bontempi 2005;
    Squire et al. 2015), with thousands of replays; one 10-second simulated nap is about four orders
    of magnitude too short. C5 asked for something the time scale of this model cannot give, so a
    failure there is a limit of scope, not a sign that a setting is missing.
  - **C5:** recorded as **failed** with the numbers from both rounds, and the reason above stated
    in the write-up. No round 3.
  - **The cortex stays, with a narrower job:** it is the read-out for recall *with the
    hippocampus connected*. This is also what the human studies measure (word-pair recall the
    next morning in healthy people), so it is the better match for D6 anyway.
  - **Which cortex setting** (coded in `scripts/brain_week3.py:pick_cortex`): use round 2 if run,
    else round 1; if any stage-2 setting reached the C5 target take the best by score; otherwise
    take the largest connected-cortex gain after sleep among settings where CA3 recall did not
    drop (ties: lower cortex-alone rate before sleep). Round 1 alone gives the setting with
    connected 0.73 → 0.90.
  - **C4 becomes the key consolidation test** (unchanged pass rule: sleep beats awake by ≥ 0.10,
    in ≥ 5 of 6 circuits). Dry run on seeds 24–29; one bug-fix pass only, no tuning.
  - **If C4 also fails in the dry run:** the project is rescoped to the hippocampus. The
    claim becomes "a hippocampal circuit with sleep replay": C4 and C5 recorded as failed; the
    cortex is removed from the frozen circuit (`n_ctx = 0`, faster drug runs); D6 is scored on
    hippocampal replay quality during sleep (replay selectivity × bursts, from
    `brain_calibrate_sleep.py`), drug vs placebo, at most "partial". D1–D5 and A1–A5 do not
    need the cortex and are unaffected.
  - **Either way the decision is made by 30 Nov** and the drug layer starts on 1 Dec.
  - **Not done now, possible later extension (only if time is left after the disease tests, not
    scored):** a two-time-scale cortex that accumulates replay from many simulated nights with a
    simplified learning rule, the standard approach in consolidation models (McClelland et al.
    1995). This would be labelled exploratory.
- **2026-11-24, cortex search round 2 (cortical NMDA plateaus): failed. C5 recorded as FAILED.**
  (results/brain_calibrate_cortex_r2.log, brain_calibration_cortex_r2.json)
  - Stage 1 best was already short (cortex alone 0.33 → 0.47). Stage 2 (seeds 24–29): best
    cortex-alone change +0.05 (0.07 → 0.12, chance 0.10); 3 of 6 settings got worse after sleep.
  - Stronger cortical NMDA mostly broke the cortex: in 4 of 6 settings even connected recall was
    near chance (0.10–0.32). Likely reason: the slow NMDA current smears activity across
    memories, so cortical patterns stop being distinct. CA3 was again untouched (0.95 → 0.95).
  - **C5: FAILED** (round 1 best +0.10, round 2 best +0.05; target +0.20). Per the entry above,
    no round 3; the reason (one 10-s nap vs weeks of human consolidation) goes in the write-up.
  - **Amendment to the cortex-picking rule, made after seeing round 2 (stated as such):** the
    rule written this morning took round 2 alone and the largest connected gain, which would
    have picked a near-chance cortex (0.13 → 0.32). Changed to: pool both rounds' stage-2 rows
    (same seeds 24–29) and require connected recall ≥ 0.5 after sleep before comparing gains.
    This picks the round-1 setting with connected 0.73 → 0.90 (nmda_ctx not used). This is a
    choice among training-seed settings only; C4's pass rule and its fresh seeds are unchanged.
  - Next: dry run of C3–C5 on seeds 24–29 (scripts/brain_week3.py), bug fixes only.
- **2026-11-24, C3–C5 dry run, version 1** (training seeds 24–26; results/brain_week3.md at
  commit 02c4f52). C3 FAIL: CA3 recall of the first 10 memories after 0/10/20 more:
  1.00 / 0.97 / 1.00, no forgetting at all. C4 FAIL: sleep − awake −0.03 (1 of 3). C5 FAIL
  (cortex alone 0.53 → 0.43 after sleep). Sleep with bursts suppressed matched normal sleep.
  - **Diagnosis:** 30 unrelated memories are far below what this CA3 can hold, so nothing
    interferes. Without forgetting there is nothing for sleep to protect, so C4 could not pass
    either. (The connected cortex read-out did fade, 0.80 → 0.60 → 0.43, but C3 was defined on
    CA3, so it is **not** re-scored on the cortex.)
  - **Cause judged to be the test, not the hippocampus:** human list forgetting comes mainly
    from similar items competing (retroactive interference; Barnes & Underwood 1959), not from
    the hippocampus filling up; a real CA3 is far larger than ours. Making CA3 worse on purpose
    has no biological basis.
- **2026-11-24, C3–C5 protocol version 2 (written before running it; changed after a failure,
  stated as such).** Same groups, gap and pass rules. Two changes: (1) the interfering memories
  B_k and C_k each share 50% of their input cells with A_k (A–B / A–C paired-associate design);
  (2) a recall is right only if A_k is the best match among *all* memories learned so far, so
  recalling B_k or C_k (an intrusion) counts as an error. Checked on training seeds 24–26, then
  run once at the freeze on 51–56.
  - The rule above says C4 failing in the dry run triggers the hippocampus-only rescope.
    **Exception, stated:** the version-1 C4 was uninformative (no interference to protect
    against), so C4 is judged on version 2. If version 2 C4 fails too, the rescope applies with
    no further tries.
  - **If version 2 still shows no CA3 forgetting:** the next and last step is one mechanism,
    sleep synaptic downscaling (Tononi & Cirelli 2014), pre-registered before running. If C3
    still fails by 30 Nov it is recorded as failed, and D2 (which relies on interference) is
    predicted in advance to fail.
- **2026-11-24, C3–C5 version 2 dry run** (training seeds 24–26, results/brain_week3.md).
  - **C3 pass:** CA3 recall of the first memories after 0/10/20 overlapping memories:
    0.97 / 0.80 / 0.80 (drop 0.17, needs ≥ 0.15; no rise). Forgetting now comes from similar
    memories competing, as in people. To be confirmed once on fresh seeds at the freeze.
  - **C4 FAIL:** sleep − awake +0.00 (0 of 3). The connected cortex read-out fell to 0.00 in
    every group once the overlapping memories were learned: it always recalled the newest
    similar memory (an intrusion), so sleep had nothing it could change.
  - **C5 FAIL** (cortex alone 0.57 → 0.40 after sleep, 0.43 after the awake gap).
  - **Decision, by the rule written before this run:** C4 failed on version 2, so the
    **hippocampus-only rescope applies, with no further tries.** C4 and C5 are recorded as
    failed. The frozen circuit has no cortex (`n_ctx = 0`). D6 is scored on hippocampal replay
    during sleep, drug vs placebo, at most "partial" (exact measure pre-registered before any
    drug run). Sleep downscaling is not needed (C3 passes) and is not added.
  - Good news for D2: forgetting by interference now exists, which D2 needs.
- **2026-11-26, the freeze (written before the fresh-seed run).**
  - **Frozen setting:** results/frozen_setting.json = the round-2 hippocampus setting
    (brain_calibration_sleep.json) + `ach_ltp = 1` + `n_ctx = 0` (no cortex). No setting is
    changed after this; drug and disease work may not touch it.
  - **Run once, fresh seeds 51–56, pass rules unchanged:** C1 (best match ≥ 80% and learning
    gain ≥ +0.15; scripts/brain_week2.py), C2 (DG lowers input similarity by ≥ 0.10 and CA3
    codes less similar with DG than with the DG bypass), C3 version 2 (drop ≥ 0.15 after 20
    overlapping memories, no rise > 0.05; scripts/brain_week3.py 51 … 56). C4/C5 are not run
    (recorded failed). Before that: all building-block checks (scripts/brain_cell_checks.py)
    and unit tests must pass.
  - Results go to results/calibration_final.md whatever they are; then `git tag freeze-v1`.
    A failure on fresh seeds is recorded as a failure, not re-tuned.
- **2026-11-26, freeze result (fresh seeds 51–56, run once; results/calibration_final.md).**
  18/18 building-block checks and 7/7 unit tests pass. **C1 pass** (85% right memory, +0.35
  over no learning), **C2 pass** (DG +0.16; CA3 0.64 vs 0.79 with the bypass, CA3 equally active
  in both), **C3 pass** (0.85 / 0.73 / 0.57). C4 and C5 failed earlier and stay failed. The
  circuit is frozen: git tag `freeze-v1`.
- **2026-11-26, Step B pre-registration: drug layer and D1–D6 protocols (written before any
  drug was run on any seed).**
  - **Bug fix after the freeze:** drugs that raise acetylcholine could not reach the circuit
    (the brain-state level overwrote it). Added `Receptors.ach_gain` (multiplier on the
    state's acetylcholine level), 1.0 without a drug. With 1.0 the arithmetic is unchanged
    (x × 1.0 = x exactly), so the freeze results stand without a re-run; no setting changed.
  - **Change to 6.1 (stated):** drug strength is not computed from brain concentrations.
    Each drug is entered as its target and kind of action (data/drugs.json, sources given),
    and every drug runs across the same sweep of **levels 0.1, 0.3, 0.5, 0.7, 0.9** = share of
    the target engaged (receptor occupancy, or enzyme inhibition). Reason: brain concentrations
    are uncertain, and a fixed sweep from light to near-complete covers the clinical range
    without anyone choosing a dose. Rules (ame/brain/drugs.py): antagonist × (1 − level);
    positive modulator × (1 + level); cholinesterase inhibitor: acetylcholine × 1/(1 − level)
    (steady state = production / clearance). Memantine = plain NMDA antagonist (stated
    simplification; A2 only). The resulting changes reproduce table 6.2.
  - **Protocols (scripts/brain_drugs.py), frozen circuit, seeds 61–72, 12 circuits:**
    - D1–D3: learn list 1 (10 memories) drug-free → drug on → learn list 2 (each list-2 memory
      shares 50% of its input with a list-1 memory, as in C3) → test both lists with the drug on.
      Read-out: share of half-cues whose best match among all 20 memories is right.
      At each level, drug − placebo paired by circuit; "impaired" = below −2 SE, "worse"/"better"
      likewise. **Pass:** list 2 impaired and list 1 not worse at ≥ 3 of 5 levels.
      **Partial:** list 2 impaired at ≥ 3 levels but list 1 also worse. Else **fail.**
      D2 additionally reports at how many levels list 1 is *better* (retrograde facilitation).
    - D4: scopolamine at each level, with vs without donepezil at the same level. **Pass:**
      donepezil improves list 2 over scopolamine alone (> 2 SE) at ≥ 3 of 5 levels.
    - D5: placebo. The simulation is deterministic, so this is a pipeline check only, reported
      as such; the noise floor is the spread across circuits.
    - D6 (no cortex, proxy, at most **partial**): learn list 1 drug-free → 10-s gap asleep or
      awake, physostigmine or placebo during the gap only → test drug-free. Replay strength =
      summed selectivity of sleep bursts (definition of brain_calibrate_sleep.py). **Partial:**
      drug in sleep lowers replay strength (< −2 SE) while the drug awake does not lower later
      recall, at ≥ 3 of 5 levels. Else **fail.** Recall after the gap is reported too.
  - Honesty note for D1 stays (acetylcholine gates learning, `ach_ltp`).
- **2026-11-24, C2 control redesigned (before any C2 re-run).** The old "DG removed" control
  (mossy fibres off, EC → CA3 raised) left CA3 near-silent even at ×16, so the CA3 half of C2
  could not be judged. New control, **"DG bypassed"**: mossy fibres off and replaced by
  mossy-like input straight from EC: the same number of inputs per CA3 cell (30), the same
  facilitation, strength = mossy strength × {0.25, 0.5, 1, 2}, keeping the one whose CA3
  activity is closest to the DG circuit's. It has its own random stream, so all other wiring is
  identical. This removes DG's re-coding step but keeps a strong, sparse drive to CA3, which is
  what the DG lesion question is about (Yassa & Stark 2011). It is a control-only option
  (`dg_bypass`, off by default) and changes nothing in the circuit used for drugs.
  Smoke test (seed 21, 3 patterns, not a result): CA3 cells > 10 Hz: with DG 5.2%, bypass ×1
  7.3%, ×3 10.2% (old control: ~0%). **Pass rule unchanged:** DG lowers input similarity by
  ≥ 0.10, and CA3 codes are less similar with DG than with the bypass. Run once at the freeze on
  seeds 51–56 with C1.
- **2026-11-28, Step B result: D1–D6 on the frozen circuit (seeds 61–72, run once;
  results/drugs_healthy.md, raw data in drugs_healthy_raw.json).** Scored by the pre-registered
  rules above, nothing changed after seeing results:
  - **D1 scopolamine: PARTIAL.** List 2 impaired at 4/5 levels (−0.17 to −0.44 vs placebo 0.75),
    but list 1 also worse at levels ≥ 0.5 (−0.17 to −0.25). In humans list 1 is mostly spared.
    Likely reason: list 1 is tested with the drug on, and low acetylcholine also weakens recall here.
  - **D2 lorazepam: FAIL.** Effects are small: list 2 impaired only at 0.7 and 0.9 (−0.07, −0.13);
    list 1 slightly up (+0.03 to +0.08) but never > 2 SE, so no retrograde facilitation shown.
    Lorazepam works through GABA-A only, ×(1 + level) ≤ 1.9, which this circuit tolerates.
  - **D3 ketamine: PARTIAL.** List 2 impaired at 4/5 levels (−0.12 to −0.47); list 1 spared at
    0.3 and 0.5 but worse at 0.7 and 0.9 (−0.14, −0.43).
  - **D4 donepezil reverses scopolamine: PASS, but by construction, not evidence.** At the same
    level, donepezil sets ach_gain = 1/(1 − x) and scopolamine sets muscarinic × (1 − x); the
    muscarinic drive is ach × gain × muscarinic, so the two cancel exactly (scopolamine +
    donepezil = placebo, +0.00 at every level). The pre-registered design ("same level for both")
    could not fail. Reported as a design flaw. A real test would need donepezil levels independent
    of scopolamine; not run, because choosing them now would be after seeing results.
  - **D5: PASS** (pipeline check only, as pre-registered).
  - **D6 physostigmine in sleep: FAIL** on the pre-registered proxy: replay strength not reduced
    at any level (−0.43 to −3.31, all within 2 SE). Not counted, reported: recall after sleep with
    the drug falls (0.89 placebo → −0.28 at 0.5, −0.72 at 0.7 and 0.9) while the drug in the awake
    gap changes nothing (+0.00 at all levels), which is the human Gais & Born (2004) pattern. The
    mechanism differs from the hypothesis: the drug makes sleep busier (up to +49 bursts) and the
    bursts scramble memories instead of replaying fewer of them. Not used as a pass, since the
    measure was chosen before the run.
  - **Tally: no test passed on evidence. D4 and D5 pass only by construction,
    D1 and D3 partial, D2 and D6 fail.** Step C goes ahead as planned; these results stand as is.
- **2026-11-28, Step C rescope and pre-registration: disease tests in the hippocampus (written
  before any disease run; only a mechanism check on training seed 21 was run: 50% EC loss cut
  29,551 synapses and lowered DG activity 5.0% → 3.3% of cells; 50% inhibition loss raised it
  5.0% → 6.2%).**
  - **Rescope (decided with the user after D1–D6).** The drug tests failed mainly where the human
    effect needs a cortex (old memories stored outside the hippocampus). Step C therefore tests
    what the model has: the hippocampal changes of early Alzheimer's. Dropped as tests, with
    reasons: **A1 donepezil** (restoring a lowered acetylcholine dial would pass almost by
    construction, as D4 did; the "same decline rate / back to untreated path" parts are built in);
    **A2 memantine** (its benefit depends on use-dependent block, which the mapping does not
    model; a plain NMDA blocker hurts learning, as D3 showed); **A4 anti-amyloid and A5
    verubecestat** (they would act by changing the rate of loss, which we would write in by
    hand, so the test could not fail). These may appear in the demo as labelled what-ifs only.
  - **Disease layer** (`ame/brain/disease.py`, applied to a built frozen circuit, per-synapse,
    no shared dial, so no drug can cancel it exactly): `ec_loss` = share of EC layer II cells
    dead (all their synapses cut; Gómez-Isla 1996); `inh_loss` = share of inhibitory strength
    onto DG/CA3 lost (hyperactivity; Yassa 2010, Bakker 2012; interneuron failure, Palop & Mucke
    2016). Each swept over LEVELS (0.1–0.9) separately. Hyperactivity is put in, not a result.
  - **Memory set** per circuit: 10 distinct memories + 5 pairs of similar memories (each pair
    shares 50% of its EC input), learned in a shuffled order; half-cues; best match among all 20
    (as C1/C3). "Distinct accuracy" and "similar accuracy" = share of right best matches in each set.
  - **AD1 (Yassa et al. 2010; Stark et al. 2013): telling similar memories apart fails before
    plain recall.** Run separately for each dial (AD1a EC loss, AD1b inhibition loss), disease
    minus healthy, paired by circuit, "impaired" = below −2 SE. **Pass:** similar accuracy
    impaired while distinct accuracy is not, at ≥ 2 of 5 levels. **Partial:** similar impaired at
    ≥ 2 levels but distinct always impaired with it. **Fail:** otherwise.
  - **AD2 levetiracetam, low dose (Bakker et al. 2012): calming the overactive hippocampus
    improves telling similar memories apart.** Mapping (new, stated simplification): levetiracetam
    binds SV2A and lowers transmitter release (IUPHAR; Lynch et al. 2004) → excitatory
    transmission (AMPA and NMDA) × (1 − level), drug on during learning and testing. Circuit: the
    middle of the AD1b sweep, `inh_loss` = 0.5 (fixed now), placebo = AD1b at 0.5 (same circuits).
    **Pass:** similar accuracy improves (> 2 SE) at ≥ 2 of the 3 lowest levels (0.1, 0.3, 0.5).
    **Partial:** at exactly 1. **Fail:** at none. If AD1b at 0.5 shows no similar-memory
    impairment, AD2 is reported "not testable". Also reported, not scored: the same drug on
    healthy circuits, and levels 0.7–0.9.
  - **Checked for "pass by construction":** AD1 can fail if the disease hurts both sets alike;
    AD2 can fail if lowering excitation hurts learning (as NMDA block did in D3); no drug dial
    touches the per-synapse disease changes.
  - Fresh seeds 81–92, run once. Activity (share of DG/CA3 cells > 10 Hz) reported for every
    condition. Results → `results/disease.md`.
- **2026-11-28, AD2 trimmed to save time (before any counted disease run; only the training-seed
  smoke test exists).** Levetiracetam levels 0.7 and 0.9 are not run, on diseased or healthy
  circuits (they were reported only, never scored). Scored parts unchanged: AD1 all levels, AD2
  levels 0.1–0.5, 12 seeds. 204 simulations instead of 252.
- **2026-11-29, Step C result: AD1 and AD2 (seeds 81–92, run once; results/disease.md, raw data
  in disease_raw.json).** Scored by the pre-registered rules, nothing changed after seeing results.
  Healthy: distinct memories 0.89, similar 0.77.
  - **AD1a EC cell loss: PARTIAL.** Memory falls steadily with loss (similar −0.11 → −0.77,
    distinct −0.21 → −0.79 from 30% to 90%), but distinct memories fall *more* than similar ones
    at every level, the opposite of the patient pattern (similar confused first).
  - **AD1b weakened DG/CA3 inhibition: PARTIAL.** Same: graded loss, distinct hit first
    (−0.08 at 10% while similar unchanged). Reported, not scored: the overactivity we put in
    (CA3 active 4.5% → 6.3% at 50%) makes memory worse in a dose-dependent way; the model could
    have shown the opposite, so "hyperactivity hurts memory" is a genuine model output, in line with
    Bakker et al. 2012 / Yassa et al. 2010.
  - **AD2 levetiracetam: FAIL.** At 0.1 both sets improve a little (similar +0.08 ± 0.05,
    distinct +0.12 ± 0.06), neither beyond 2 SE; at 0.3 and 0.5 memory collapses (similar −0.11,
    −0.61). **Why:** the mapping lowers *all* excitatory transmission, including the drive onto
    the inhibitory cells, so the drug raised DG/CA3 activity (DG 5.4% → 6.0% → 6.9%) instead of
    calming it. The test therefore did not test "calming helps"; the mapping was wrong for this
    question. Recorded as a fail; a fix (e.g. a drug acting only on excitatory cells) would be a
    new, separately pre-registered test, not a re-score.
  - **Why AD1 is reversed (possible reasons, not tested):** the patient task is recognising a
    similar "lure" as new; our task is recalling from a half-cue. Distinct memories here depend on
    every input cell they have, so losing input or adding noise hurts them first; similar pairs
    already share half their input, so their errors are partly baked in at baseline (0.77).
- **2026-11-30, corrections to how the Step B and Step C results were described.** No score or
  raw number changes. The entries of 2026-11-28 and 2026-11-29 stay as written; where they differ
  from this entry, this entry is right.
  - **D6 does not reproduce Gais & Born (2004).** Muscarinic drive is clipped at 1 and is already 1
    when awake (`ach_learn` = 1.0), so physostigmine could not act in the awake gap: all 12 circuits
    equal placebo exactly at every level. That half was built in, the same kind of flaw as D4, and
    the D6 rule's "awake drug harmless" part could not fail. Placebo sleep also gave no benefit over
    the awake gap (recall -0.025 +/- 0.022), so there was no sleep benefit to block. What is left:
    raising acetylcholine during simulated sleep lowers later recall.
  - **AD1: "distinct memories fail first / opposite to patients" is not established.** The paired
    difference between the two drops exceeds 2 SE at 2 of 10 settings (EC loss 0.5: -0.200 +/- 0.099;
    inhibition loss 0.7: -0.225 +/- 0.077). This comparison was made after seeing the results. The
    two sets also start from different baselines (0.89 and 0.77). Supported: both sets decline.
  - **Causes given for failures are untested hypotheses:** the missing cortex (D1, D3, D6), weaker
    drive to interneurons (AD2) and the task difference (AD1). For D1/D3 a drug effect on recall,
    or a mismatch between reference codes recorded drug-free and recall on the drug, would also
    lower list 1. For AD2 only the rise in DG/CA3 activity was measured.
  - **AD1b:** weakening inhibition raised activity and lowered accuracy. That does not show that
    activity caused the loss, or that the model matches patients.
  - **The main score does not isolate learning.** In C1 the right memory was picked 90% of the time
    without learning and 85% with it; learning showed in completeness (0.58 vs 0.23). D1-D4, AD1 and
    AD2 were scored on "right memory" with no learning-off control, so a drop there is not by itself
    evidence of impaired learning or storage. New experiments report completeness and run a
    learning-off control in every condition.
- **2026-11-30, scoring bug found: D1-D4, D6's recall numbers, AD1 and AD2 are not valid as run.**
  In `lists_run` and `gap_run` (scripts/brain_drugs.py) and `run` (scripts/brain_disease.py),
  `h.recall(cue)` was inside the loop over stored codes. Each cue was therefore recalled 20 times
  (10 in D6), and each stored code was compared with a *different* recall, one after another. The
  rules call for one recall compared with all the codes. Found when a new script that recalls once
  per cue ran far faster than expected (12 jobs in 2.4 min); confirmed by counting calls: 400
  recalls for 20 cues, and 100 for 10 cues.
  - **Affected:** every recall score in D1-D4, D6, AD1 and AD2, so all verdicts based on them and
    everything said about them, including the recall and accuracy numbers in the corrections
    entry above. The size and direction of the error are unknown until the rerun.
  - **Not affected by this bug:** C1, C3 and the calibration searches (one recall per cue); C2
    (scored on codes, not recall); D6 replay strength (measured before recall), so D6 still fails
    its replay rule; activity measured during learning (AD1, AD2); the saturated awake drive in D6.
    The freeze is unchanged.
  - **Fix and rerun plan (written before any rerun):** one recall per cue. The circuit, drug and
    disease rules, seeds, levels and pass rules all stay the same. This is a bug-fix rerun on seeds
    that have been used before, so it is not independent confirmation. Corrected output goes to
    new `*_fixed*` files, the original files are kept, and both versions are reported whichever
    way the results move. The limits already listed (D4 and the D6 awake half are built in; no
    learning-off control) still apply to the rerun.
  - The inhibition check (training seeds 21-22) used one recall per cue. It is not a result.
- **2026-11-30, corrected rerun of D1-D6, AD1 and AD2** (the plan in the entry above; run once on
  the same seeds; results/drugs_healthy_fixed.md, disease_fixed.md and old_vs_fixed.md). Only the
  scoring bug changed. D6 replay and activity during learning match the original runs exactly.
  - **Verdicts, original -> corrected:** D1 partial -> **pass**; D2 fail -> fail; D3 partial ->
    **pass**; D4 pass -> pass (still by construction, not evidence); D5 pipeline check; D6 fail ->
    fail; AD1a and AD1b partial -> partial; AD2 fail -> **partial** (better at 0.1 only).
  - **Withdrawn:** "distinct memories fail first" (a difference beyond 2 SE at 1 of 10 settings, in
    the other direction) and "D1/D3 failed because there is no cortex" (both now pass, so there is
    no failure to explain).
  - **Limits:** the seeds were already used, so this is not independent confirmation. There is no
    learning-off control, and learning and recall are not separated. AD2's benefit is not shown to
    be specific to disease (+0.083 +/- 0.084 vs healthy), and activity rose, so calming does not
    explain it. The extra checks are in old_vs_fixed.md; they were made after seeing the results
    and are not scored.
  - **Next:** test scopolamine and ketamine with the drug on at learning, recall, both or neither,
    with learning on and off, on new seeds. The "both" condition also checks D1 and D3 on new
    circuits. Its rules come first, in a separate entry.
- **2026-11-30, pre-registration: when does a drug act, during learning, recall or both?**
  (scripts/brain_when.py; written before any run on seeds 101-112. Only the protocol check on
  training seed 21 has been run, and it is not a result.)
  - **Idea: use the model's limits as tools.** A simulation is deterministic, so it cannot show
    random placebo effects. It can do something a study in people cannot: take the same circuit,
    memories and cues, and change only when the drug is on. Any difference within a circuit comes
    from that change. A small circuit also lets us run every combination and measure each
    connection change directly. With no cortex, the question is limited to what this hippocampal
    circuit can do; nothing here is a claim about people.
  - **Protocol:** the two-list design of D1/D3 (list 1 drug-free, list 2 overlapping it by 50%, then
    test both). The drug is on at one of four times: none, learn (list 2 learning only), recall
    (all recall tests only) or both (the D1/D3 protocol). Scopolamine and ketamine, all 5 levels.
    Every condition runs with list 2 learning on and off (the list is still shown; list 1 is always
    learned). 62 conditions x 12 new circuits = 744 simulations.
  - **Protocol check (seed 21), all passed:** placebo and "both" (both drugs, level 0.5) give
    exactly the scores of the D1/D3 code; "learn" and "both" make identical connection changes;
    "recall" learns exactly like placebo; learning off changes no connection. The analysis code
    gives the right answer on made-up data with known effects (tests/test_brain_when.py).
  - **Question 1: do D1 and D3 hold up on new circuits?** "Both" vs "none" with learning on, scored
    by "right memory" with the original rule: list 2 impaired (below -2 SE) and list 1 not worse at
    3 or more of 5 levels = **pass = replicated**. Partial or fail = **did not replicate**, and is
    reported that way next to the corrected result.
  - **Question 2: at which step?** Outcome: the *gain from learning* = list 2 completeness with
    learning on minus off, same circuit and condition. For "learn" and "recall" separately, the
    change in gain from placebo, paired by circuit, beyond 2 SE in the same direction at 3 or more
    of 5 levels: below = the drug at that step **reduces** the gain, above = **increases** it. If
    each direction falls short of 3 levels = **no clear effect**, which is not evidence of no effect.
    A drop that is equal with learning on and off is therefore not called an effect on learning.
    "Both" is not used to answer this question. No drug or level is dropped or re-scored.
  - **Built in by the model's rules, so expected, and not a discovery:**
    - Scopolamine scales the learning rate directly (the gate is 1 - level when awake), and
      ketamine scales the NMDA calcium signal that learning uses. Harm in "learn" is expected.
    - Scopolamine during recall makes CA3 recurrent transmission stronger (0.742 at placebo, 0.768
      to 0.974 across the levels), and also increases adaptation, which can act the other way.
      D1's spared list 1 may come partly from this rule. "Recall" shows whether it matters.
    - Ketamine also reduces NMDA current at recall, so an effect there is possible.
    - What the rules do not settle: the size and level-dependence of each effect, whether the gain
      survives at recall, whether list 1 is spared, and whether D1 and D3 replicate.
  - **Reported, not scored:** completeness for both lists, list 2 with learning off, total connection
    strengthening during list 2, CA3 firing at recall, and list 1 when list 2 is not learned (an
    estimate of interference).
  - **Limits:** reference codes are recorded in the state each list was learned in, so "learn" and
    "recall" are tested in a different drug state from learning. Learning off controls for part
    of this, not all of it (its codes are also formed without learning). "Learn" may act through
    weaker learning, changed activity or both. The five levels share circuits, so they are not
    independent tests. Connection change is the raw plastic weight, before the clip applied when a
    synapse is used.
  - Run once. The script refuses to start with uncommitted code and records the commit. Finished
    simulations are saved one by one; restarting after an interruption only runs the missing ones.
    Results -> results/when.md.
- **2026-12-01, drug timing result** (seeds 101-112, commit 11cd156; results/when.md). All 744
  simulations finished (paused once and resumed with the same code). In every circuit, "learn" and
  "both" made identical connection changes, "recall" learned exactly like placebo, and learning off
  changed no connection.
  - **Question 1 (scored): D1 replicated (4/5 levels) and D3 replicated (3/5, the minimum)** on new
    circuits, by the original rule. D3 misses at 0.1 (list 2 not clearly impaired) and 0.9 (list 1
    impaired, -0.39).
  - **Question 2 (scored): learning only, both drugs: "reduces the gain from learning" (5/5 levels).
    Recall only, both drugs: "no clear effect".** For ketamine, recall only does reduce the gain at
    2 of 5 levels (0.7: -0.12, 0.9: -0.22), so this is not evidence of no effect. Read the learning
    verdicts with the carry-over problem below.
  - **Carry-over problem, found after seeing the results (a design flaw, not scored).** Recall
    starts 150 ms after list 2, before the cells have recovered. Switching the drug off does not
    reset that state, so "learn" is not free of the drug phase at recall. Sign of it: with no
    list 2 learning and no drug at recall, list 1 completeness was still higher after earlier
    scopolamine (+0.016 to +0.024) and, less, after ketamine (+0.004 to +0.010).
    Diagnostic (scripts/brain_carryover.py; training seed 21, 3 memories per list, scopolamine 0.9,
    first cue only): connection weights were identical, but recall gave 337 spikes after placebo and
    203 after scopolamine. With 10 s of rest first: 119 and 122. Several cell states differ, and slow
    after-spike adaptation (tau 1.5 s; about 90% left after 150 ms) is the main suspect, but which
    state causes it was not tested. This is one circuit and one cue, so the size is not a general
    estimate. The placebo response also changes with rest (337 to 119), so recall soon after
    learning depends on recent activity even without a drug. D1-D3, AD1 and AD2 use the same
    short gap, so their recall scores may depend on it too. This was not tested.
  - **What carry-over cannot explain:** connection strengthening, measured before recall, falls with
    level when the drug is on during list 2 (scopolamine 0.88x to 0.09x of placebo; ketamine 0.88x to
    0.00x). It is expected from the model's rules. "Recall" and placebo are identical until the
    drug is switched on for recall, with the same connections and cell states, so differences
    between them come from the drug at recall.
  - **Extra checks, made after seeing the results (not scored):**
    - The suspicion that scopolamine's stronger recall connections spared list 1 in D1 is **not
      supported**: recall only never improved list 1 (completeness 0.00 to -0.03; right memory
      -0.02 to -0.12).
    - Ketamine in recall only, with exactly the same connections as placebo: at 0.9, list 1
      completeness -0.38, right memory -0.575, and CA3 firing 0.24 Hz (placebo 2.43). In this model,
      high ketamine stops stored memories from being expressed, without changing the connections.
      That the connections are unchanged is by design; the size of the effect is the result. List 2
      also falls with learning off (-0.26), so this is a general loss of response, not a specific
      loss of learned memory.
    - Less interference from list 2 may help list 1. List 1 completeness is +0.08 higher when list 2
      is not learned, and +0.02 to +0.10 higher when either drug is on only during list 2. Part of
      the scopolamine benefit remains when list 2 is not learned (above), so carry-over is mixed in
      and the cause is not established.
    - For scopolamine, much of the drop in gain in "learn" comes from a higher learning-off score
      (at 0.9: -0.10 with learning on, +0.15 with it off). For ketamine the learning-off score
      barely changes (at most +0.02). The gain alone therefore overstates the fall in scopolamine's
      list 2 score.
  - **No result is re-scored.** Next: a separate experiment with a rest before recall, limited to
    what carry-over affects. Its rules come first, on new seeds.
- **2026-12-01, pre-registration: drug effects in a rested circuit** (scripts/brain_rested.py;
  written before any run on seeds 121-132. Only the protocol check on training seeds 21 and 22 has
  been run. It is not a result, and the limits below were not changed after seeing it.)
  - **Why, and where the 150 ms gap came from:** `rest_ms` was set on 2026-11-05. The 1.5 s
    after-spike adaptation was added on 2026-11-13, and the gap was never re-checked. Acetylcholine
    switches that adaptation off while learning and scopolamine brings it back, so it is the main
    suspect for the carry-over (entry above), but it was not isolated. This experiment removes
    carry-over whatever its cause; it does not identify the cause.
  - **Protocol.** List 1 (10 memories) is learned drug-free. List 2 (10, each sharing 50% of its
    input with one list-1 memory) is learned with the drug or placebo, or shown with learning off.
    The drug is removed, the circuit rests for 15 s (10 x tau_ahp, the longest time constant found
    in the model; chosen from the model, not from results), and the rested state is saved. Every
    cue starts from that saved state with its own fixed random input, so cues cannot affect each
    other. Copies of one circuit share wiring, memories, cues and random input at each step.
    Removing a drug instantly is a simplification.
  - **Scoring target:** list 1's codes as learned (drug-free, the same in every copy), and list-2
    "common" codes: after list 1, each item is shown drug-free with learning off, and the circuit
    is then restored. Every copy is scored against the same 20 codes. The old target, the code each
    copy formed while learning, is reported too but not scored: it depends on the drug.
  - **Conditions:** placebo, and scopolamine or ketamine at 5 levels during list 2, each with list
    2 learning on and off: 22 conditions x 12 circuits = 264 simulations. Each placebo copy is also
    tested with each drug and level on only during recall, from the same saved state.
  - **The experiment is valid only if** placebo learns list 2 (gain from learning, on minus off,
    above 2 SE) **and** all copies of a circuit share the same scoring codes. If not, every
    question is "not testable".
  - **Recovery check, for each drug and level:** with learning off no connection changes, so after
    the drug is removed the copy should match placebo. A level is clean only if, for both lists,
    |mean difference in completeness| + 2 SE is at most 0.02. The limit is about 7% of the earlier
    placebo gain (0.27); it was set before the check. Levels that fail cannot count towards questions
    1 and 2, and fewer than 3 clean levels makes those two "not testable". Limit: this can only be
    done with learning off, so it cannot rule out leftovers that appear only with learning on.
  - **Scored, separately for each drug (nothing is re-scored or dropped afterwards):**
    1. **Is less learned?** Change from placebo in the gain from learning list 2 (completeness
       against the common codes, tested drug-free after the rest): beyond 2 SE in the same
       direction at 3 or more of 5 levels (clean levels only). Otherwise "no clear effect", which
       is not evidence of no effect.
    2. **Does the pattern hold?** At 3 or more levels, all of: clean, gain reduced beyond 2 SE, and
       list 1 spared, meaning the list 1 change from placebo (learning on) minus 2 SE is at or
       above -0.05. A missing significant drop does not count as "spared".
    3. **Does the drug at recall impair older memories?** In the rested placebo circuit (learning
       on), list 1 completeness with the drug only at recall minus drug-free, beyond 2 SE in the
       same direction at 3 or more of 5 levels. The recovery check does not apply: no drug was
       given before.
  - **Built in or expected, so not a discovery:** scopolamine lowers the learning rate and ketamine
    lowers the NMDA signal that learning needs, so question 1 is expected. In question 2, once the
    circuit has recovered, the drug's main route to list 1 is the connection changes made during
    list 2. A drug that blocks those also reduces interference with list 1, so "spared" is expected
    and is weak evidence. It is not guaranteed: a drug could increase weakening of connections.
    In the rested state, placebo copies with learning on have the same connections whatever drug is
    given at recall, by design. For ketamine, question 3 repeats an extra finding of the drug timing
    run (recall only) on new circuits. What is measured is the size, the levels and whether
    it holds up. Scopolamine was not expected to help recall of older memories (that run).
  - **Safeguards modelled on human studies (not medical advice; levels are not human doses, and
    nothing here can guide treating a person):** an identical placebo copy for every treated copy,
    a drug-free rest before testing, a recovery check, and monitoring. CA3 activity during list 2
    (treated copy vs placebo) and during recall-only tests is reported and flagged QUIET below 50% of
    placebo. The cut-off is arbitrary, was chosen in advance, and is not a safety threshold. Flags
    never remove a level or change a score. The D3 result stays as it is.
  - **Protocol check, seeds 21 and 22, drugs at level 0.9 (all checks pass):** repeated cues give
    identical responses; testing changes no connection; learning off changes no connection;
    placebo learning changes connections; all copies of a circuit share the same scoring codes;
    the rest leaves under 0.1% of the slow adaptation. For information only: leftover effects
    with learning off were at most 0.0081 in completeness, and placebo gains were +0.203 and
    +0.180. The list-1 advantage with no list-2 learning (0.13 to 0.15 here) is the reason for
    the note on question 2. Two circuits are too few to show that the recovery check will pass.
    tests/test_brain_rested.py checks the analysis on made-up data, including cases where each
    safeguard must withhold a verdict.
  - **False alarms (checked before the run):** all 5 levels are compared with the same placebo
    copies, so they are not independent. If there is no real effect and the paired differences
    are normally distributed (12 circuits), simulations give a wrong "worse" at 3 or more of 5
    levels in 0.03% (unrelated levels) to 3.6% (identical levels) of cases. For the full 5 levels
    the limit is 5.9%, however the levels are related (Markov: 5 x 3.54% / 3), or 11.8% for
    either direction. These limits are per question and drug; with three questions and two
    drugs, the chance of at least one false alarm is higher, so size and consistency matter more
    than a bare verdict. In the D1 and D3 re-tests, list 2 was 4.6 to 14.7 SE below placebo at
    every level that counted.
  - **Test fixed:** the made-up data in tests/test_brain_when.py was seeded with Python's `hash()`,
    which changes on every run, so its no-effect test could pass or fail by luck (it failed on
    2026-12-01, before this commit). It is now repeatable. Both analysis tests also check the
    false-alarm rate on 300 no-effect datasets. No experiment code or result was affected.
  - **Run:** once, about 5 hours (an estimate from the check). The script refuses to start with
    uncommitted code, saves each simulation with its code version, won't mix versions, and
    reruns only missing or cut-off ones. Results -> results/rested.md.
- **2026-12-01, result: drug effects in a rested circuit** (results/rested.md; seeds 121-132; all 264
  planned simulations, no duplicates, all from code b9d2ac9; scored by the rules above, unchanged).
  - **Valid:** placebo learned list 2 (gain +0.168 +/- 0.012) and all copies of a circuit share the
    same scoring codes. Learning off changed no connection (132 copies). **All 5 levels pass the
    recovery check for both drugs** (differences at most 0.001). Standby paused the run several
    times; the worker processes continued where they were.
  - **Verdicts (both drugs):** (1) less is learned (5/5 levels); (2) the pattern holds (5/5);
    (3) the drug only at recall impairs list 1: scopolamine 5/5, ketamine 3/5 (0.5, 0.7 and 0.9;
    3 is the minimum). scripts/brain_rested_recheck.py, which does not use the experiment's
    analysis code, gives the same level counts (results/rested_recheck.txt).
  - **What this adds:** reduced learning remains after a 15 s rest, with no measurable leftover when
    learning was off. So the carry-over found in when.md is not needed to explain it. Leftovers that
    appear only with learning on cannot be ruled out. when.md is not re-scored.
  - **Expected, not discoveries:** question 1 (the drugs act on the learning rule) and question 2
    (less list-2 learning also means less interference). Question 2 is weak evidence.
  - **Question 3:** copies share connections by design, so this is a recall effect. At 0.9, list 1
    completeness changes by -0.070 (scopolamine) and -0.420 (ketamine), from 0.505 with placebo.
    Scopolamine's effect is small but appears in 11 or 12 of 12 circuits at every level, with more
    CA3 activity (1.05x to 1.33x). Ketamine at 0.7 and 0.9 is flagged QUIET (CA3 0.23x and 0.07x),
    and list 2 falls even with learning off, so it is a general loss of response, not loss of a
    specific memory. It repeats the drug timing finding on new circuits. Why scopolamine impairs
    recall was not tested, and neither recall effect has been compared with human data yet.
  - **Extra checks, not scored (chosen after seeing the result):** at ketamine 0.7 and 0.9 the gain
    itself is slightly negative (-0.030 +/- 0.006 and -0.022 +/- 0.003): list 2 is recalled slightly
    less completely than if it had never been learned. Strengthening is 0.04x and 0.00x of placebo,
    but weakening is 2.52x and 0.64x, so learning shifts towards weakening. That is consistent with
    the calcium rule (a smaller signal can weaken a connection), but the cause was not isolated. It
    is a property of this model, not a claim about people. List 1 is 0.639 if list 2 is never
    learned and 0.505 after placebo learning. With a drug during learning it moves back towards
    0.639, which fits less interference and is not evidence that a drug improves memory.
  - **Limits:** one model design, 12 circuits, instant drug removal, a 15 s rest (not hours or days),
    and levels that are not human doses. Three questions and two drugs also raise the chance of a
    false alarm (see the rules), and ketamine's question 3 has only the minimum number of levels.
    The earlier D1-D6 and AD verdicts do not change.
  - **For later scripts:** h.recall also simulates a 150 ms rest after each cue. With a restore
    before every cue it is thrown away: wasted time, with no effect on these scores. Remove it in
    the next experiment only, then rerun the protocol check.
- **2026-12-03, pre-registration: weakened inhibition during learning, recall or both**
  (scripts/brain_inhibition.py, rewritten; the old version only had a check. Written before any run
  on seeds 141-152. Only the protocol check on training seeds 21 and 22 has been run; it is not a
  result, and the limits below were set in the script before it ran.)
  - **Why:** early Alzheimer's makes DG and CA3 overactive (Yassa 2010; Bakker 2012), linked to
    failing inhibition (Palop & Mucke 2016), and these people confuse similar memories more. AD1b
    weakened inhibition everywhere and could not say how memory failed. In a person inhibition is
    weak all the time; in the model it is a reversible dial, so identical copies can have it weak
    only while storing, only while recalling, or both. People cannot be tested this way.
  - **What the model can and cannot represent:** one kind of interneuron per area with fixed
    connections; the dial scales every inhibitory synapse onto DG or CA3 principal cells
    (feedforward and feedback together). Not modelled: interneuron types (PV, SST), plaques,
    tangles, cell death, a cortex, or years of decline. Weakening and restoring inhibition
    instantly is a simplification; the disease does not switch off. Results are about this circuit.
  - **Protocol:** 12 memories per circuit, 4 distinct and 4 similar pairs (50% shared input),
    learned once in a shuffled order. Scoring codes: each memory shown to the untrained circuit,
    normal inhibition, learning off, then undone (the same codes in every copy). Inhibition is
    weakened by 10, 30, 50, 70 or 90% onto DG or onto CA3 (separately) while the 12 are learned,
    with learning on or off; then it is restored, the circuit rests for 15 s, and the rested state
    is saved. Every cue starts from that state with its own fixed random input. 22 conditions x 12
    circuits = 264 simulations. Normal copies are also tested with each site and level weakened
    only at recall; weakened copies are also tested with the same weakening at recall ("both").
  - **Faster recall, same answers:** the circuit's recall also simulates a 150 ms rest after each cue,
    which the next restore throws away. `recall_quick` (ame/brain/measure.py) leaves it out. A unit
    test (normal and weakened inhibition) and the protocol check show identical responses.
  - **Valid only if** the normal circuit learns (gain from learning, on minus off, above 2 SE) and
    all copies of a circuit share the same scoring codes; otherwise every question is "not testable".
  - **Recovery check, per site and level:** with learning off, a copy weakened while learning and
    tested normally must match the normal copy: |mean| + 2 SE at most 0.02 in completeness, for
    distinct and similar memories. Only clean levels count for questions 1, 2 and 4, and fewer than 3
    clean levels makes them "not testable". It cannot rule out leftovers that need learning on.
  - **Scored, separately for DG and CA3 (beyond 2 SE in the same direction at 3 or more of 5 levels;
    otherwise "no clear effect", which is not evidence of no effect):**
    1. **Weak in both phases (as in the disease):** change in the gain from learning vs normal.
    2. **Weak only while learning, tested normally:** the same measure.
    3. **Weak only while recalling, after normal learning:** the same measure (both normal copies
       are tested with the same weakening, so a general change in activity is subtracted).
    4. **Similar memories confused (weak in both, learning on):** change in completeness against the
       memory's own code minus against its pair's code, vs normal. A drop = more confused.
  - **Built in or expected, so not a discovery:** weaker inhibition makes the weakened area more
    active; activity is reported and flagged QUIET (< 0.5x) or HIGH (> 2x normal), arbitrary
    cut-offs that never change a score. The direction of questions 1 to 3 is not predicted: more
    active cells can make recall MORE complete (the earlier check hinted at this for CA3), which is
    why question 4 asks about confusion. Question 4 is the model's version of the human finding;
    it can fail. The gain subtraction does not remove every activity effect, so a change in
    question 3 may partly reflect activity, not memory.
  - **Runaway activity (rule added after the check, before the counted run; no limit changed):** in
    the check, 90% loss onto CA3 in both phases drove CA3 to about 230 Hz in recall (normal about 2 Hz),
    a seizure-like state; recall-only at 90% did not (3 to 5 Hz). Scores in such a state reflect a
    circuit out of control, not the loss of particular memories. So for every verdict the report
    states how many of the levels it counts are flagged HIGH, and a verdict carried by HIGH levels is
    described that way. Levels are never dropped and scores are not changed. The script is unchanged,
    so the check stays tied to the committed code. (People with Alzheimer's have more seizure-like
    activity than others, Vossel 2013; that link is not tested here.)
  - **False alarms:** 8 verdicts (4 questions x 2 sites). Each has at most an 11.8% chance of a
    false alarm in either direction when there is no effect (limit from 2026-12-01; the 300
    no-effect datasets in tests/test_brain_inhibition.py stay under it), so at least one false
    alarm across all 8 is likely enough that size and consistency matter more than a bare verdict.
  - **Protocol check (seeds 21 and 22, 90% loss; for information only):**
    All 8 checks pass: repeated cues give identical responses; testing changes no connection; quick
    recall gives the same response as recall (normal and 90% loss); learning off changes no connection;
    normal learning changes connections; all copies share the same scoring codes; the rest leaves under
    0.1% of the slow adaptation; normal copies include all 11 test sets. Leftover effect with learning
    off was 0.0000 at 90% loss for both sites. Normal gains were +0.074 and +0.240 (large differences
    between circuits) and similar-pair margins +0.056 and +0.258. CA3 in recall at 90% loss: DG weak in
    both phases 1.66 and 1.44 Hz, DG recall only 2.75 and 2.06 Hz; CA3 weak in both phases 233.9 and
    223.1 Hz (runaway), CA3 recall only 5.32 and 2.92 Hz (normal 2.61 and 1.78 Hz). Job times (4 to 12 at
    once): normal copies about 23-25 min, weakened copies about 6 min.
  - **Run:** once, plugged in; the script refuses uncommitted code, saves each simulation with its
    code version, won't mix versions, and reruns only missing or cut-off ones. Results ->
    results/inhibition.md. If it validates, the next step tests a drug (levetiracetam, AD2) in this
    circuit, given at learning or at recall, rules first.
- **2026-12-04, result: weakened inhibition during learning, recall or both** (results/inhibition.md;
  seeds 141-152; all 264 planned simulations, no duplicates, all from code 0bb3b6c; scored by the
  rules of 2026-12-03, unchanged). scripts/brain_inhibition_recheck.py, which does not use the
  experiment's analysis code, gives the same 8 verdicts (results/inhibition_recheck.txt).
  - **Valid:** the normal circuit learned (gain +0.244 +/- 0.008), all copies of a circuit share the
    same codes, learning off changed no connection (132 copies), and **all 10 site x level
    combinations pass the recovery check** (differences 0.000). Standby paused the run for about
    2.4 h; the workers continued where they were.
  - **CA3 (inhibition onto CA3 weakened):**
    1. Weak in both phases: **the gain from learning is reduced** (0.5, 0.7, 0.9; 3/5, the minimum;
       -0.057, -0.142, -0.256). **All 3 counted levels are HIGH** (CA3 in recall 2.11x, 3.06x and
       131x normal; 131x is the runaway seen in the check), so by the runaway rule this verdict is
       carried by over-active states.
    2. Weak only while learning, tested normally: **reduced** (0.3 to 0.9; 4/5; -0.011, -0.047,
       -0.134, -0.232). Recall here is normal; CA3 activity while learning is 1.11x to 1.48x at
       0.3 to 0.7 and HIGH (2.19x) only at 0.9, so 1 of 4 counted levels is HIGH.
    3. Weak only while recalling: **no clear effect** (0.1 and 0.9 only; at most -0.027).
    4. Similar memories: **more confused** (0.3 to 0.9; 4/5; -0.025, -0.058, -0.102, -0.147; lower in
       11, 12, 12 and 12 of 12 circuits). 3 of the 4 counted levels are HIGH; at 0.3 (CA3 1.53x, not
       HIGH) the effect is small. This is the model's version of the human finding, and it could
       have failed.
  - **DG (inhibition onto DG weakened):** questions 1 to 3 **no clear effect** (1, 2 with mixed
    directions, and 2 levels). Question 4: **similar memories are LESS confused** (0.5, 0.7, 0.9; 3/5,
    the minimum; +0.025, +0.027, +0.055), the opposite of the human finding. No counted level is
    HIGH (CA3 0.81x to 1.00x).
  - **Extra checks, not scored (chosen after seeing the result):**
    - CA3: the learning-only effect is nearly as large as the both-phase effect at every level
      (-0.047 vs -0.057, -0.134 vs -0.142, -0.232 vs -0.256), and recall-only is close to zero. So in
      this model most of the damage happens while memories are stored, not while they are recalled.
      Weakening CA3 at recall in an untrained circuit does not change the similar-pair measure
      (0.000), so the extra confusion needs learning. Strengthening while learning rises (1.22x to
      5.70x of normal) while recall gets worse: more change, less specific. The cause was not isolated.
    - DG: with learning off, weakening DG at recall alone also raises the similar-pair measure
      (+0.012, +0.025, +0.042 at 0.5 to 0.9), about half to all of the learning-on effect. So DG's
      "less confused" is partly a change in how the untrained circuit responds, not only memory.
  - **What this adds:** the protocol can separate storage from recall, which cannot be done in people.
    In this model weak CA3 inhibition harms storage and makes similar memories more confused, and
    restoring it only at recall does little for memories stored while it was weak. Weak DG
    inhibition does not reproduce the human pattern (DG overactivity is part of the human finding;
    here it is not harmful), which goes on the "what the model got wrong" list.
  - **Limits:** one model design with one interneuron type per area; instant on/off inhibition; a
    15 s rest; 12 circuits; levels are not amounts of disease. Most CA3 effects at the larger
    losses come with HIGH activity. 8 verdicts at up to 11.8% false-alarm risk each: the 3 CA3
    verdicts are large and consistent across circuits; DG question 4 has only the minimum 3 levels.
    No claim about people; earlier verdicts do not change.
  - **Next (rules first):** levetiracetam (AD2) in the circuit with weak CA3 inhibition, given while
    learning or while recalling. The prediction from this result is that it helps more at learning;
    it is not assumed. Note the CA3 runaway at 0.9: the drug test should use levels below runaway.
- **2026-12-04, where the model breaks: a levetiracetam stand-in, stopped at the check** (code 1daf84b:
  ame/brain/release.py, tests/test_brain_release.py, scripts/brain_release_check.py ->
  results/release_check.txt; one training circuit, seed 21; no rules were written and no counted
  run was made, so this is a documented check, not a result).
  - **Motivation:** levetiracetam is being tried in early Alzheimer's to calm DG/CA3 overactivity
    (Bakker 2012). The plan was to test it in the weak-CA3 circuit (70% loss, below runaway),
    given while learning, while recalling or both, and to count a rescue only if memory improved
    without the circuit going quiet or running away.
  - **Why a new mechanism:** levetiracetam is not a receptor blocker. It binds SV2A on synaptic
    vesicles and, in hippocampal slices, deepens short-term depression in a frequency-dependent way
    (PMC3174821). AD2 had modelled it as a fixed cut to AMPA and NMDA, which it is not. The stand-in:
    each spike of an excitatory cell uses up a share (the level) of its available release, which
    recovers over 1 s (the circuit's own short-term time scale, not fitted). Busier cells keep less.
    It adds its own objects to the built circuit; with the drug off the circuit is exactly the
    frozen one (unit test). The level is per-spike depletion, not a human dose.
  - **What the check showed (mean firing while learning; healthy CA3 about 1.8 Hz, weak-CA3
    untreated 2.6 Hz):**
    - acting on the input (EC) synapses too: the circuit goes silent (CA3 0.37 Hz at level 0.1,
      0 at 0.3): input cells fire fast and run out of release first;
    - excitatory synapses only, input held fixed: activity RISES at every level (CA3 3.8, 6.9,
      9.2 Hz; DG 2.6, 4.6, 7.6 Hz at 0.1, 0.3, 0.5) while CA3 interneurons slow (24.8 -> 21.3,
      16.4, 11.6 Hz);
    - inhibitory terminals too (SV2A is on those vesicles as well): close to runaway (CA3 29 to
      60 Hz at 0.1 to 0.3).
    No variant moved activity towards the healthy level, so there was no rescue window to test.
  - **Why (by inspection, not tested further):** in this model the interneurons are driven only
    by local excitatory synapses, so a drug that lowers release also lowers the drive to the
    brakes; with inhibition recruited this way, less release means less inhibition and more net
    activity. This probably also explains AD2's "activity went up, not down".
  - **Conclusion:** the current model and this simplified release mechanism cannot reproduce the
    expected net effect of levetiracetam. That does not show levetiracetam cannot be modelled;
    it points to what is missing: separate interneuron types and inputs, how SV2A and the drug's
    effect differ between terminals, slow drug loading, and selectivity for abnormal bursts. It was
    stopped rather than run, because a counted run would test a drug that does the opposite of
    levetiracetam's main (anti-seizure) effect. No therapeutic conclusion is drawn. (Reported
    elsewhere, not checked here: levetiracetam also reduces inhibitory currents in a
    frequency-dependent way.)
  - **Next:** no new long run. (1) An intervention trade-off map from the saved rested-protocol
    results (rested.md, inhibition.md): memory change against CA3 activity, with quiet,
    over-active and runaway states marked; the older experiments have the leftover-activity
    confound and are left out. (2) The demo, with a "Where the model breaks" section (this entry,
    the DG mismatch, the timing confound, the CA3 runaway). (3) A reproducibility report and the
    write-up. A GABA-A inhibition-rescue test only if time allows, labelled as a mechanism test, not
    a levetiracetam substitute or a treatment.
- **2026-12-04, intervention trade-off map** (scripts/tradeoff_map.py -> results/tradeoff.json,
  results/tradeoff.md, docs/tradeoff_map.html; page template scripts/tradeoff_page.html). A summary
  view of results already scored by their own rules, from saved data only (rested.md, code b9d2ac9;
  inhibition.md, code 0bb3b6c); no new simulations and no new verdicts. Older experiments are left
  out (leftover-activity confound).
  - **Each point:** one intervention, phase (learning only, recall only, both) and level, 12 circuits.
    Memory = the pre-registered completeness measure for that phase vs its control; activity = CA3
    firing vs control in the phase the change was present. Classes use the existing cut-offs (2 SE;
    QUIET < 0.5x, HIGH > 2x).
  - **Counts (50 points):** memory worse with activity in the normal range 25; no clear change 18;
    worse with CA3 over-active 4 (all weak CA3 inhibition at 50-90%); worse with the circuit switched
    off 2 (ketamine at recall, 0.7 and 0.9); better 1 (weak DG inhibition while learning at 0.7, a
    single level; that question's verdict was "no clear effect").
  - **Reading:** in this model abnormal CA3 activity is a poor marker of memory damage: half of all
    points lose memory with activity in range. So a rescue must be judged on memory and activity
    together, and bringing activity back into range would not by itself show memory is restored.
    This framing was chosen after the results were known.
- **2026-12-10, demo and portfolio documents** (no new experiment, no new verdicts).
  - **Demo** (docs/demo/, https://arithmetica-m.github.io/virtual-hippocampus/demo/): replays real spikes from counted circuit 141 of the inhibition
    experiment, healthy against changed, for 7 conditions and all 12 memories. scripts/demo_data.py
    reruns that circuit with spike recording and refuses to write unless every score equals the
    counted run; all 35 did. Recordings denser than 6,000 spikes (only the runaway) keep every k-th
    spike for display, and the page says so; rates and scores use all spikes.
  - **VIRTUAL_BRAIN.md:** the one-page story, findings, the 9 problems found by our own checks (with
    the post hoc cortex rule of 695d703 included), limits, and a ledger of experiments with their
    rules and result commits. requirements-brain.txt lists the versions installed now; the
    November runs' versions were not recorded. docs/video_script.md: a 2-minute script over the demo.
- **2026-12-11, plan: why did the cortex not learn from replay? A replay diagnostic** (written
  before it is run; scripts/replay_diagnostic.py). Descriptive, no verdicts; it changes no result.
  C4 and C5 stay failed, and the frozen circuit is not touched.
  - **Why:** round 2 raised cortical NMDA without first separating three possible causes:
    (a) too little replay reaches the cortex; (b) replay reaches it but no longer carries the
    memory; (c) the memory arrives but the learning rule cannot use it.
  - **What is rerun:** the 12 cortex settings of rounds 1 and 2 (stage 2), on their seeds 24-29,
    step for step as in scripts/brain_calibrate_cortex.py, with read-only measurements added.
    The runs are deterministic, so the mean recall numbers must equal the logged ones; if any
    differs, the run is a failed reproduction and nothing is read from it.
  - **Per replay burst** (the D6 burst definition: 10 ms CA3 bins after 300 ms with more than 24
    CA3 spikes): which memory CA3 replays (most of its strong cells active) and by how much; how
    many cortical cells fire in the 20 ms from the burst start, and how many spikes each; and
    whether the cortex's pattern is closest to the cortical code of the same memory (chance 0.10).
  - **Weight change:** cortical recurrent and hippocampus-to-cortex links, between cells that both
    belong to the same memory's code ("within") and all others ("between"), over the whole sleep,
    compared with the change one awake exposure makes to the same memory's links. A memory's
    code = cells firing above 10 Hz while it was learned, as in D6.
  - **Reading rule (fixed now):** cortex active cells per burst below 20% of a code's size, as a
    median across bursts: (a) too little replay. Otherwise, if the cortex matches CA3's memory in
    30% of bursts or fewer: (b) the information is lost. Otherwise, if sleep's within-minus-between
    change is less than 25% of one awake exposure's: (c) the learning step fails, read as too
    little drive if active cortical cells fire under 1.5 spikes per burst on average, and as a rule
    mismatch if they fire more. If none applies, the cause is not among the three.
    Each setting is classified; the summary reports how many fall in each class.
- **2026-12-11, replay diagnostic result** (results/replay_diagnostic.md; 72 simulations, all
  logged recall numbers reproduced exactly). Classes by the rule above: (c) learning step fails,
  too little drive: 5 (4 of them round 1); (b) memory lost on the way: 4 (all round 2); none of the
  three: 3. Round 1: replay carried the memory (cortex matched CA3's memory in 38-71% of bursts,
  chance 10%) but cortical cells fired ~1 spike per burst. Round 2's stronger NMDA raised firing
  to 5-6.5 spikes but the match fell to 9-14%. Where sleep matched one awake exposure's link change
  (r1-5, r2-6), recall alone still moved little: one 10 s sleep is worth about one exposure.
  Conclusion: not a missing setting; the cortex needed both faithful replay and far more of it
  than a 10 s sleep gives. This motivates the receiver test below.
- **2026-12-11, pre-registration: can a simple second memory system learn from hippocampal replay
  alone?** (ame/brain/receiver.py, scripts/replay_record.py, receiver_experiment.py,
  receiver_report.py; written before any counted circuit is recorded.) A new, separately labelled
  experiment; C4 and C5 stay failed and the frozen circuit is unchanged.
  - **Receiver (a computational stand-in for the cortex, not cortical neurons):** 1,000 units, 5%
    active (top-k). It sees each experience once through a fixed random projection of the EC
    pattern, forms its own code, and links that code one-shot to the memory's CA3 code (index
    links). Its own links start as random background; each event (the awake exposure, or one
    replay burst) strengthens the links among its active units by `rate`. In sleep it receives
    only CA3 bursts, never labels: a burst drives it through the index links, the top-k units
    become active, and their links strengthen. Test, hippocampus disconnected: a half cue drives
    it through the direct path; 5 completion steps mix that input with its own links (`gain`).
  - **Design checks already made on toy data (not results):** without background links one
    exposure already gave the same link pattern as any amount of replay, so replay could not
    matter; and noise at test destroyed information no learning could restore. Both were
    changed before any real replay was used.
  - **Replay:** frozen circuit, 10 distinct memories (as C1/D6), 0.5 s rest, 60 s sleep with
    hippocampal learning off; bursts by the D6 definition, in time order. Recorded once per circuit.
  - **Conditions at doses 0, 25, 50, 100, 200, 400, 800 events:** none (dose 0), genuine (the first
    N bursts), shuffled (each burst's cells replaced by as many random CA3 cells), perfect (N
    events of the true CA3 codes, memories in shuffled order; the upper bound). A circuit with
    fewer than 800 bursts uses all it has at the higher doses, stated in the report.
  - **Main measure:** completeness = share of a memory's receiver code rebuilt from its half cue
    (0-1), mean over the 10 memories. Best-match rate is kept but not scored (it is already near
    1 without replay on toy data).
  - **Calibration (training circuits 21-23 only, never genuine or shuffled):** rate in {0.01, 0.03,
    0.1} x gain in {1, 3}; keep settings with none <= 0.40 and perfect at 800 >= 0.80; take the lowest
    none (ties: smaller rate, then gain). If none qualifies: stop, no counted run.
  - **Counted circuits 161-172, run once, scored by scripts/receiver_report.py:**
    Q1 real replay builds recall alone: genuine(800) - none >= +0.10 and beyond 2 SE = "yes";
    beyond 2 SE but smaller = "small"; else "no clear effect". Q2 content not activity:
    genuine(800) - shuffled(800) > 0 beyond 2 SE = "yes", else "not shown". Q3 dose: doses
    beyond 2 SE above none; "turns down" if 800 is below the best dose beyond 2 SE, "plateau" if
    800 vs 400 is within 2 SE, else "still rising". Q4 share of the upper bound at 800, reported.
    Descriptive: correlation between how often a memory is replayed and its gain.
  - **Limits stated in advance:** a stand-in, not cortex; event counts are not nights; one 60 s
    sleep, not repeated nights; hippocampal learning off in sleep; distinct memories only (no
    interference test).
- **2026-12-11, receiver result** (results/receiver.md, receiver_raw.json; circuits 161-172, run
  once; calibration on 21-23 chose rate 0.01, gain 3, committed before the run). **Q1 yes:** real
  replay built recall without the hippocampus, +0.232 +/- 0.018 at 800 events (none 0.162).
  **Q2 yes:** more than shuffled replay, +0.086 +/- 0.022 (shuffled kept up until 200 events).
  **Q3 turns down:** best at 400 events (+0.252); 800 vs 400 -0.021 +/- 0.007, lower in 9 of 12 (small; not
  evidence that more replay damages memory). **Q4:** 28% of the upper
  bound (clean repetition reaches 0.987). Descriptive: memories replayed more gained more (r =
  +0.82). After the result (not scored): the 2 most-replayed memories took 43% of bursts and were
  rebuilt almost fully; rarely replayed memories gained ~0; in circuit 167 the others lost a little.
  Reading: replay transfers memories selectively; memories replayed more gained more. That uneven
  replay *causes* the 28% is not shown (association only); tested next.
- **2026-12-12, pre-registration: does spreading replay evenly across memories transfer more of
  them?** (scripts/even_replay.py; written before circuits 173-184 are recorded.) Follows from
  the receiver result, where memories replayed more gained more (an association only).
  - **Same receiver and setting** (results/receiver_setting.json, rate 0.01, gain 3; not changed).
    Replay recorded from the frozen circuit as before (scripts/replay_record.py, 60 s sleep).
  - **Conditions at 400 and 800 events:** none; natural (first N bursts, as before); even (N real
    bursts, N/10 per memory: each burst is labelled with the memory whose strong CA3 cells it
    activates most, bursts touching no code are not used; a memory's own bursts are used in time
    order and reused if it has fewer than N/10 in the recording; a memory with none gets none and
    the others share its events); perfect (upper bound). The receiver adds up link changes, so
    event order cannot matter; only which bursts and how many.
  - **Q0 replication:** natural(800) - none >= +0.10 beyond 2 SE = "yes" (beyond 2 SE but smaller:
    "small"; else "no"). **Q1:** even(800) - natural(800) beyond 2 SE positive = "yes", negative =
    "worse", else "no clear effect" (400 reported, not scored). **Q2:** even - natural at 800 for
    each circuit's 5 least-replayed memories (by labelled bursts among the first 800) and its 5
    most-replayed, each "gain"/"lose"/"no clear effect" by 2 SE. **Q3:** share of the improvement
    clean repetition gives, natural vs even, reported.
  - **Disclosed:** before writing this entry the script was run once as a pipeline check on
    training circuits 21-23 (results/even_replay_check.md): even - natural +0.020 +/- 0.033 at 800;
    least-replayed +0.125, most-replayed -0.085. Not a result; nothing was changed after it.
  - **Limits:** reused bursts for rarely replayed memories (repeating the same burst is not new
    replay); labels come from overlap with the codes, so they are imperfect; a stand-in, not cortex.
- **2026-12-12, even-replay result** (results/even_replay.md, even_replay_raw.json; circuits 173-184,
  run once). **Q0 yes:** the receiver result replicated on new circuits (+0.228 +/- 0.015, was
  +0.232). **Q1 worse:** even replay transferred less than natural replay at 800 events (-0.038 +/-
  0.016; at 400 -0.017 +/- 0.013, not scored). **Q2:** the 5 least-replayed memories gained
  (+0.085 +/- 0.017) and the 5 most-replayed lost more (-0.162 +/- 0.030). **Q3:** 27% vs 23% of
  clean repetition's improvement. After the result (not scored): bursts of rarely replayed
  memories activate less of their code (43% vs 62%) and lead the runner-up by less (0.10 vs 0.21).
  Reading: the uneven number of replays is not by itself the limit; replay quality goes with
  frequency, and the receiver result's association is not explained by frequency alone.
- **2026-12-17, pre-registration: how much can a measurement that does not know the answer key
  tell you about a memory system?** (ame/brain/readouts.py, scripts/readout_bench.py; written
  before circuits 201-212 are run.)
  - **The distinction the experiment rests on.** A *proxy* is any measurement computable from the
    circuit's activity alone, without knowing which pattern was stored: firing rates of DG, CA3 and
    the two interneuron groups, share of CA3 cells active, population sparseness, spread of rates
    across cells, synchrony, and the share of population-rate power in theta (4-12 Hz) and gamma
    (25-100 Hz). *Ground truth* needs the stored code: completeness, whether the right memory won,
    and the margin between a memory and its similar partner. Only a model has both.
    **No proxy here is claimed to correspond to fMRI, EEG, MEG or LFP.** They are measurements
    internal to the model; the property that matters is only that they do not use the answer key.
  - **Motivation, stated carefully.** Trials have targeted hippocampal overactivity in early
    Alzheimer's on the view that calming it should help memory; the HOPE4MCI trial of low-dose
    levetiracetam reported no overall clinical benefit (Mohs et al. 2024, PMC10865488). That trial
    measured clinical outcomes and did **not** show that activity was normalised while memory stayed
    impaired, so nothing here explains that result. It motivates the question only.
  - **Protocol.** Frozen circuit, new seeds 201-212. Memory design as in the inhibition experiment:
    4 distinct memories and 4 similar pairs (50% shared input), half cues, scored against codes
    taken from the untrained circuit. Unlike that experiment the perturbation is present the whole
    time (learning, rest and recall), which is the realistic case and is not a timing test.
  - **Conditions (21):** control; loss of CA3 inhibition at 0.1-0.9; loss of DG inhibition at
    0.1-0.9; scopolamine at 0.1-0.9; ketamine at 0.1-0.9. 252 simulations.
  - **Three measurement windows:** while each memory is learned (1 s), the last 5 s of the 15 s
    rest, and each 200 ms recall. Band power is only computed on windows of at least 500 ms, so it
    is absent for recall.
  - **Scoring, fixed now.** Per circuit, every value is differenced against that circuit's own
    control. `damaged` = completeness falls by at least 0.05. A proxy reads `normal` when its raw
    value lies inside mean +/- 2 SD of the 12 control circuits for that proxy and window. Then per
    proxy and window: **false-rescue rate** = P(normal | damaged), the headline; false-alarm rate =
    P(not normal | not damaged); Spearman correlation between the change in the proxy and the change
    in completeness, pooled and within each of the four perturbation families; and the spread of
    that correlation across families, to catch a proxy that works only while the cause is held fixed.
    Best proxy = lowest false-rescue rate, ties by larger pooled |correlation|.
  - **Limits stated in advance:** proxies are model-internal and are not validated stand-ins for any
    real measurement; the 0.05 and 2 SD thresholds are arbitrary but fixed before the run; one
    circuit design and one memory load; the perturbation is always present, so nothing here speaks
    to when a treatment should act.
- **2026-12-17, two protocol fixes from the check on training circuits 21-22, before the counted
  run** (not results; the check output is results/readout_bench_check.md).
  1. **The off-task window was silent by construction.** Quiet wakeful rest in this model has no
     spontaneous drive and EC near zero, so every proxy was exactly 0 and could carry no
     information. Replaced by a 10 s sleep with learning off, run on a branch that is restored
     away before recall, so measuring cannot change what it is measuring. DG and its interneurons
     are silent during sleep by design, so those two proxies are reported as carrying no
     information in that window rather than scored.
  2. **The ranking rule had a degenerate winner.** Ranking by false-rescue rate alone rewards a
     proxy whose control band is narrow: it calls everything abnormal, so it never misses damage
     and scores 0%, while raising a false alarm almost every time. In the check this made
     sync_ca3 "best" at 0% false rescue and 88% false alarm. Proxies are now ranked by **balanced
     accuracy**, 1 - (false rescue + false alarm) / 2, with the correlation as tie-break. Both
     error rates are still reported, and the headline still quotes the false-rescue rate.
  Nothing else changed: the proxies, thresholds (0.05, 2 SD), conditions, seeds and windows are as
  pre-registered. Estimated counted run 6 h; the script checkpoints each simulation and resumes.

**Result, readout bench (circuits 201-212, 252 simulations, results/readout_bench.md).** 124 of 240
perturbed simulations damaged memory by at least 0.05. Best proxy overall: CA3 firing rate at
recall, balanced accuracy 88%, false rescue 0%, false alarm 23%, pooled correlation +0.45 but
-0.09 within the weak-DG-inhibition family. Best off-task proxy: CA3 synchrony during sleep,
balanced accuracy 81%, false rescue 2%, false alarm 36%, correlation +0.64; gamma power during
sleep had the strongest pooled correlation (+0.82) with 7% false rescue. Spread of the correlation
across the four causes reached 1.65-1.80 for most recall proxies, so a proxy calibrated on one
cause does not transfer. Ripple rate was near the floor (66% false rescue) and DG rates are silent
during sleep by design, so neither is informative here.
  **Presentation change, 2026-12-17, after the run (no number changed).** The table reported one
  "worst family" per proxy, chosen as the correlation nearest zero. That hid sign inversions: CA3
  rate at recall is -0.92 under lost CA3 inhibition and +0.68/+0.73 under the two drugs, which the
  single column summarised as dg_inh -0.09. All four per-family correlations are now printed, with
  an "inverts?" flag when correlations of at least 0.3 occur in both directions. Prompted by an
  outside question asking whether the sleep gamma result was pooled or per family.
  **Second presentation change, same day, prompted by an audit.** The "inverts?" flag alone was
  misleading: a proxy flat in most families scores "no" without being useful. A `works in` column
  now counts families where |correlation| reaches 0.3 (cut chosen after the run), and the headline
  lists, per window, the proxies that both keep one direction and work in at least 3 of 4 families
  - computed from the table rather than written by hand, after a hand-written claim that the
  consistent proxies were all in the sleep window turned out to be false. Also recorded: the band
  is taken across control circuits on purpose, since no patient has a pre-disease scan of
  themselves, while the correlations use each circuit's own control and so are the easier test.
  Not scored: `right` (whether the right memory won) and `pair_margin` (confusion with a similar
  partner) were recorded for all 252 simulations but the pre-registration scored completeness only.
  They remain available for a separate, clearly post-hoc analysis.
  **Audit, same day, post hoc.** 34 of 240 sleep windows and 10 of 240 recall windows contain no
  CA3 spikes at all, all of them ketamine at 0.5-0.9. A silent window gives every proxy its floor
  while memory is badly damaged, so it can carry a correlation on its own. Recomputed without them:
  sleep rate_ca3 +0.45 -> +0.17, rate_ca3_i +0.45 -> +0.18, cv_ca3 +0.51 -> +0.25, sparse_ca3
  +0.19 -> -0.25, pow_theta +0.06 -> -0.46, pow_theta_gamma -0.01 -> -0.57, ripple_hz +0.07 ->
  -0.26, sync_ca3 +0.64 -> +0.47, pow_gamma +0.82 -> +0.73. Recall proxies change by at most 0.15.
  Also noted: active_ca3 during sleep sits at its ceiling (>= 0.98) in 62% of simulations, so its
  sleep numbers rest on the minority below ceiling. Reported in results/readout_bench.md under
  "Does a silent circuit carry the correlation?"; no pre-registered number was changed.
  **Consistency note, 2026-12-17.** Two findings read as contradictory: the trade-off map says 25
  of 50 conditions lost memory with "CA3 activity in the normal range", while the readout bench
  gives CA3 rate at recall a 0% false-rescue rate. They use different bands - the map calls 0.5x to
  2x of control normal (a fixed fold-change tolerance, so scopolamine at 1.33x counts as normal),
  the bench uses mean +/- 2 SD across the 12 control circuits, which is far tighter. Both numbers
  stand; the finding is restated so that the dependence on the threshold is the claim, rather than
  stating either as the answer.

**2026-12-26, learning-free re-analysis of the inhibition run (post hoc, no new simulations).**
The counted run already contains a learning-off copy of every condition. Its completeness verdicts
subtract that copy; its confusion verdicts did not, so they could not separate a change in the
stored memories from a change in how the circuit answers a cue. Applying the same subtraction:
- **DG, withdrawn.** Published +0.014/+0.010/+0.025/+0.027/+0.055 across the five losses; a circuit
  that stored nothing gives +0.003/+0.006/+0.012/+0.025/+0.042. Corrected, 0 of 5 levels clear
  2 SE (largest +0.013 +/- 0.025). The verdict "similar memories are less confused" is withdrawn,
  and with it the claim that the model disagrees with people on DG.
- **CA3, kept.** Learning-off effects are 0.000 at every level, so the corrected values equal the
  published ones (-0.025, -0.058, -0.102, -0.147 at 0.3 to 0.9). Noted as a new caveat: of the four
  levels where it holds only 0.3 is inside the normal activity band; 0.5, 0.7 and 0.9 are flagged
  over-active. Also noted: the CA3 control is weak, because with learning off the manipulation is
  nearly inert (0.20x normal activity against 131x with learning on) - the runaway needs the
  recurrent weights learning creates.
Reported in results/learning_free_check.md, which the script of the same name regenerates.
  **2026-12-26, post hoc, prompted by the DG re-analysis.** The readout bench treated weak DG
  inhibition as one of four causes of damage, but it damaged memory in 0 of 60 simulations (mean
  change in completeness +0.004, SD 0.024, against -0.101, -0.129 and -0.259 for the other three).
  A cause that leaves memory intact gives a readout nothing to track, so a near-zero correlation
  inside it is noise, not a readout failing. The report now lists damage per cause, and computes
  the robustness columns (spread, works in, inverts) over the 3 causes that damage memory while
  still showing all four per family. The earlier claim that every surviving readout shared one
  blind spot is withdrawn: the blind spot was an empty family. Effects: sleep gamma power's spread
  falls from 0.92 to 0.14 and it is consistent across all 3 real causes; the sign-inversion result
  is unchanged, since it rests on ca3_inh against scopolamine, both of which damage memory.

**Pre-registration, 2026-12-26: does the CA3 storing result depend on this one architecture?**
Written before any architecture run. Every result in this project comes from one wiring design;
changing the seed changes the particular wiring, not the design. This asks whether the project's
strongest finding - weak CA3 inhibition damages memories while they are stored, not while they are
recalled - is a property of the mechanism or of the circuit we happened to build.

- **Architectures.** The frozen design, plus two deliberately different ones, each a parameter the
  hippocampus literature actually argues about rather than an arbitrary knob:
  V1, mossy-fibre fan-out halved (DG contacts fewer CA3 cells, more sparsely and strongly);
  V2, CA3 recurrent connection density halved (less autoassociation to run away with).
  Only that one number changes in each; everything else stays at the frozen value.
- **Matched baselines first.** A variant that cannot store memories would make every later
  difference meaningless. Each variant is therefore re-tuned on training circuits 21-23 only, to a
  target fixed now: healthy completeness within 0.05 of the frozen design's, and healthy pair
  margin within 0.05 of it. Tuning adjusts only the global excitatory scale of the changed
  pathway. If a variant cannot reach the target in 8 attempts, it is reported as unreachable and
  dropped, not tuned further. Each variant is then frozen and committed before any counted run.
- **The counted run.** Circuits 241-252 (12 fresh seeds per architecture), CA3 inhibition at the
  five standard levels, applied while storing only, while recalling only, or both, with a
  learning-off arm for every condition. That is the inhibition experiment restricted to CA3.
- **The verdict, fixed now.** The finding reproduces in a variant if, at 3 of the 5 levels, the
  storing-only effect is negative beyond 2 SE and the recall-only effect is not, which is the rule
  the original run used. Reported per architecture; no pooling across architectures.
- **What either outcome means.** If it reproduces in both variants, the result is about the
  mechanism and the write-up may say so. If it fails in either, every claim in this project is
  restated as holding in one design, and that becomes the headline limitation rather than a
  footnote. Nothing is re-tuned after seeing a counted result.
- **Cost.** 3 architectures x 12 circuits x 11 conditions is 396 simulations, roughly 4 hours at
  the throughput the readout bench measured, plus the tuning, which is likely to take longer than
  the run.
  **Correction to the 2026-12-26 identification analysis, same day.** Its first version concluded
  that naming the mechanism before reading the memory does not help (65% against 88% at storing,
  58% against 83% at recall). That was wrong. A damage rule fitted inside the dg_inh family is
  undefined, because that family damages memory in none of its 60 simulations, and the fallback
  predicted damage for about half of them; all 60 are intact, so the pooled balanced accuracy
  collapsed. With the correct rule for such a family ("intact"), the mechanism-aware figures are
  93%, 94% and 93% against 88%, 87% and 83% for one global rule, so naming the cause first helps
  by 5 to 10 points and a guessed cause does as well as the true one. This is the third error in
  this project traceable to the same empty family.
  **Completion map, two changes from the protocol check, before the counted run (2026-12-26).**
  (1) The outcome rule used an absolute bar, T_HIT = half the healthy own-match = 0.26. The check
  showed a circuit that never learned already scores 0.356 at the fullest cue, because the codes
  are recorded from the untrained circuit, so the bar was below the no-learning baseline and
  "correct" would have been meaningless. Outcomes are now decided by which code wins and by how
  much (margin 0.05, floor 0.05), which no baseline can inflate, and the class "partial" is
  dropped since it existed only to carry the absolute bar. (2) A second, independent scoring is
  recorded for every recall - the overlap of the sets of cells that fired, ignoring rate - and
  reported beside the correlation scoring, because this project has already found one scoring bug.
  The check also recorded, on training circuits, that at the smallest cue the best rival already
  outscores the memory's own code on average (0.133 against 0.114), which is the effect the
  experiment was built to find; the counted run tests whether that holds on fresh circuits.

**Completion map, counted run (2026-12-26).** Circuits 221-232, 72 simulations, 6,912 recalls,
85 minutes. Commit dad0770, rules at 7ee442f. Headline: across similarity the wrong-memory rate
rises 12% to 31% while mean completeness rises 0.357 to 0.416, so the project's single score moves
against the thing it is meant to detect. Weak CA3 inhibition at 0.7 drops correct recalls 51% to
19% and turns the margin negative, with learning-off copies flat at every level, which is a
properly controlled strengthening of the CA3 finding. A second scoring reproduces all of it.

**Interference intruders (2026-12-26, no new simulations).** Re-read of the completion map using
the saved winning-rival index. Second-list capture of wrong recalls goes 5% to 44% once that list
is learned (+33% +/- 15%, 11 of 12 circuits), against a measured baseline rather than the 52%
arithmetic one, because codes are recorded in the untrained circuit before anything is learned.
Substitution not decay: new intrusion 1% to 11% of all recalls while old intrusion fell 18% to
13%; learning-off copies moved 36% to 42%. The predicted similar-plus-thin-cue interaction is
absent and the similarity trend reverses. Not established: whether the new memory is retrieved
instead of the target or the target became less accessible. That needs a condition this run does
not contain.

**Architecture test, control arm (2026-12-27).** The frozen design re-run on fresh circuits
241-252, commit 258dc50, reproduces the CA3 storing result at 4 of 5 levels under the
pre-registered rule: storing-only -0.142 at 70% and -0.224 at 90% against -0.134 and -0.232 in the
original run on circuits 141-152, recall-only +0.001 and -0.019 against +0.000 and -0.027. Two
things to carry forward. The recall arm is damaged at the 90% level in both runs, so the
storing-versus-recall separation is not clean at the most extreme level and never was; the rule
asked for 3 of 5 for this reason. And the 131x CA3 runaway that made the 90% level hard to read in
the original run did not recur here, topping out at 3.42x, so that runaway was a property of those
particular circuits and the damage result does not depend on it. The caveat recorded against the
0.9 level after the learning-free re-analysis should be narrowed accordingly once the variants are
in.

**Architecture test, result (2026-12-27).** All three designs finished on circuits 241-252,
commit 258dc50, 432 simulations. The frozen design and the halved mossy-fibre design reproduce the
CA3 storing result at 4 of 5 levels with the recall arm spared at 4 of 5; the halved CA3
recurrent-density design reaches 2 of 5 and does not reproduce under the rule fixed beforehand.
The verdict is reported as the rule gives it, and the rule is not revised after the fact. But the
failure is not a reversal and must not be written as one: every recur effect points the same way,
severe loss still damages memory there (-0.054 +/- 0.018 at 70%, -0.148 +/- 0.018 at 90%), and its
recall arm is the cleanest of the three at 5 of 5. What moved is the threshold - at 50% the damage
falls from -0.058 to -0.017 and stops clearing 2 SE. The claim is therefore restated as
qualitatively robust across the three designs and quantitatively architecture-dependent, and no
average across designs is reported, since averaging would hide exactly the disagreement that is
the result. Nothing was re-tuned after seeing this, and the two matched baselines were frozen in
phase 1 before any counted simulation ran.

**Activity against wiring (2026-12-27, no new simulations).** Added after the run at a reviewer's
request, and declared as a post-hoc analysis rather than a pre-registered test: the three runs
re-read with the damage plotted against the CA3 rate during the learning window, which is the
exposure, rather than the rate at test that results/architecture.md prints. Within a design the
two track each other (rho -0.98, -0.98, -0.89; 12 of 12 circuits each). Across designs at matched
rate they do not: of 8 cross-design pairs whose storing rate differs by under 0.10 Hz, 4 differ in
damage beyond 2 SE, the clearest being frozen and recur at 70% - 2.78 against 2.71 Hz, -0.142
against -0.054. Stated as evidence against activity level alone explaining the damage, not as an
isolation of firing rate, because the designs differ in connectivity as well as rate; isolating it
would need a run holding wiring fixed while moving the rate, which is not planned. Two honest
limits recorded with it: the 4 pairs that agree mostly sit near zero damage, so their agreement is
partly a floor rather than evidence; and the comparison was made available by the designs
happening to land at nearly the same healthy storing rate (1.899 and 1.889 Hz), which was not
arranged in advance.

**Correction carried into the write-up (2026-12-27).** A claim made in conversation from the
ratio column - that the recurrent-thinned design fires hardest yet holds its memories best - is
wrong in absolute terms. That design has the largest rise against its own healthy baseline (3.80x)
and the lowest absolute rate of the three (4.80 Hz against 5.83 and 7.19) at the 90% level. Both
numbers are now printed side by side in results/architecture_activity.md so the ambiguity cannot
be repeated.

**The 0.9-level caveat, narrowed (2026-12-27).** The 131x CA3 runaway did not recur in any of the
three architectures, topping out at 3.4x, 2.6x and 3.8x of each design's own healthy rate, so it
was a property of the original circuits and the damage result does not rest on it. Narrowed, not
withdrawn, and two things are explicitly not implied. Severe inhibition loss is not harmless where
no runaway occurs: the recurrent-thinned design loses -0.148 +/- 0.018 at 90% with no runaway at
all. And the absence is established for these three architectures under these conditions, not for
every configuration. Verdicts resting on the 90% level stay flagged for the separate reason that
the recall arm leaks there in 2 of the 3 designs.

**Second scoring of the CA3 claim (2026-12-27, no new simulations, post-hoc).** Every inhibition
run had saved `right` - 0/1 for whether a memory's own code beat every rival and the response was
not silent - beside the `own` correlation that all verdicts used. Re-scored with it, the original
run still reproduces at 4 of 5, but the frozen and mossy designs drop to 2 of 5 and fail the rule.
The reason is precision, not disagreement: the point estimates match closely (frozen at 50%,
-0.058 own against -0.062 right; mossy at 50%, -0.046 against -0.057) and `right` is the larger
effect at 70% and 90% in all four runs, but its error bars are five to eight times wider. Recorded
as a limit on the project's own phrasing: 'holds at N of 5 levels' appears throughout, and that
count is partly a statement about how precisely a measure sees. A rule fixed in advance does not
escape this, because it was fixed in advance for one measure. The verdict in
results/architecture.md stands as the pre-registered rule gives it and is not revised.

Two consequences recorded rather than smoothed over. Severe loss of CA3 inhibition damages storage
on both measures in all four runs, so the substance is unaffected. But under `right` all three
architectures give 2 of 5, so the recur failure - the main result of the architecture test - would
not have been visible at all with the coarser measure, which bounds how finely this project can
resolve architecture effects. And of the four matched-activity pairs, 1 rather than 4 differs
beyond 2 SE under `right`, three keeping their sign, so that result also rests on the finer
measure.

**The 0.9-level narrowing, withdrawn the same day (2026-12-27).** The entry above claiming the
131x CA3 runaway did not recur is wrong and is withdrawn. It compared two different quantities:
3.4x, 2.6x and 3.8x are the storing-only arm measured at normal recall, while the 131x was
measured with CA3 inhibition also weakened at recall. In that window the runaway reproduces in
every design - 132x original, 133x frozen, 121x mossy, 138x recur - and the original and frozen
runs agree in both windows to two decimal places (3.51x and 132x against 3.51x and 133x). So the
caveat on the 0.9 level stands exactly as it did, and the attempt to narrow it was an error of the
same kind this project keeps making: comparing a number from one condition against a number from
another because both were labelled the same way.

How it was found is the point. The validity checker written hours later reads every test window
rather than the one a report happens to print, and flagged 157x in the original run and up to 203x
in the variants on its first pass over the real records. The error had been committed that
morning in VIRTUAL_BRAIN.md and in this log. It is the checker's first catch, it was a mistake of
mine rather than a historical one, and it is the best evidence available that the tool is worth
having: the regression suite was built to replay old errors and caught a new one before the suite
was even finished.

**Similarity and displacement, pre-registered (2026-12-27).** A test of a hypothesis this project
generated after the fact. results/interference.md found that new memories capture 44% of wrong
recalls against a measured 5%, and that the rise ran backwards across similarity - smallest where
the target's own partner was most similar - suggesting the closest rival absorbs the wrong answers
and shields the target. scripts/interference_similarity.py tests that directly on circuits
261-272, with the rules fixed here first.

Three arms differing only in what the six new memories resemble: unrelated (built independently),
like_target (similar to the memory under test), like_rival (similar to that memory's partner).
Similarity is fixed at 0.55 in both B and C, so the arms differ in which old memory the new one
resembles and never in how similar it is. Normal inhibition throughout, because this asks about
similarity structure rather than damage. Every arm runs with learning on and with learning off,
and every reported number is the difference.

Primary measure: the share of wrong recalls whose winner is a second-list memory, after the
second list minus before it. An arm shows displacement if that rise clears 2 SE across the twelve
circuits. The hypothesis test is the paired B-against-C difference, which must clear 2 SE.
Secondary, reported per arm: the change in the tested memory's own completeness, and whether wrong
recalls are blends or outright intrusions. The prediction is stated before the run - B larger if
displacement follows resemblance to the target, C larger if it follows resemblance to the
competitor - and the rule does not move afterwards.

One design trap, found while writing the script rather than after running it: "similar to the
target's rival" applied to all twelve targets yields the same set of patterns as "similar to the
target", because partnering is symmetric, so the two arms would have been identical. The contrast
exists only per target. Within each pair one member is the memory under test and the other is its
rival; six memories are tested per circuit, one per overlap, and the rivals are stored to compete
but never scored. Recording it because the near-miss is the kind of thing this project's own
history says to expect.

A manifest for the validity checker is committed with these rules, before the first counted
simulation - the first experiment here to do so rather than have one reconstructed afterwards.

**Changed after the protocol check, before the counted run (2026-12-27).** The check on training
circuits 21 and 22 broke the primary measure, which is what a check is for. As pre-registered it
was the share of *wrong* recalls won by a second-list memory - a ratio whose denominator is only
10 to 20 recalls per circuit, and fewer with learning off. The check returned two infinite
standard errors, from circuits with no wrong recalls in a pass, and a corrected value of +53.8%
+/- 41.0% for the unrelated arm. No verdict can rest on that. The primary measure is now
second-list intrusions as a share of *all* recalls, whose denominator is fixed by the design and
identical with learning on and off; re-scored that way the same check gives +8.3% +/- 8.3%, +6.2%
+/- 4.2% and +4.2%, with every circuit contributing. The share-of-wrong version is still reported
as a secondary measure, because it is the one comparable with results/interference.md, with the
instability that retired it stated beside it.

The check also showed the design underpowered for the comparison it exists to make: arms B and C
sat about a percentage point apart, which twelve circuits cannot resolve. The counted run
therefore uses twenty circuits (261-280) and six cue fractions rather than twelve and four.
Buying power cannot select an outcome, the check ran only on training circuits, and both changes
are recorded here before the first counted simulation. The check numbers quoted above came from
the four-cue version; the check is re-run on the final protocol before the counted run starts, so
that what was validated is what ran.

**Result of the similarity-displacement experiment (2026-12-28).** 120 simulations, all at commit
910d21c, scored against the rules above. The pre-registered hypothesis test is **null**: B minus
C, paired across the twenty circuits, is +1.7% +/- 4.4%, nowhere near the 2 SE the rules demanded,
and B is larger in 12 of 20 circuits. Neither account of displacement is supported over the other.
The sign leans toward resemblance to the memory under test; that is recorded here and is not a
result.

The run was not wasted, because the third arm answers a question the rules did not foreground.
Corrected new-memory intrusions are +0.0% +/- 1.9% for a second list built independently of
everything stored, +6.8% +/- 3.1% when it resembles the memory under test, and +5.1% +/- 4.6% when
it resembles that memory's rival. Resemblance is therefore necessary for displacement in this
circuit, and storing more on its own is not sufficient - a conclusion the design supports because
the unrelated arm was included as a floor, not because it was the comparison of interest. Target
accessibility falls in all three arms (-0.029, -0.036, -0.044), the one measure on which the
unrelated arm is not inert.

The validity checker failed this run on one check and was wrong to. It compared the stimulus hash
across conditions, and the three arms deliberately store different second lists, so the hash must
differ between them. The check now takes a declared `code_group` and requires identity within each
arm instead of across them, which was verified to still catch a mismatch inside an arm. Scoping a
check to what a design actually fixes is a narrowing; it is logged here because any change to a
checker after seeing it fail deserves to be visible.
