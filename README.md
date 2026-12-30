# Virtual hippocampus, and the memory engine it grew out of

A simulated hippocampus of 1,580 spiking neurons in Brian2, built to ask something you cannot ask
in a person. When a drug or early Alzheimer's damages memory, is the memory stored badly, or
stored fine and then not found again? In a person the drug is present for both. Here the circuit
is copied and the change applied to one phase only.

**Live demo and findings:** <https://arithmetica-m.github.io/virtual-hippocampus/>

**What the project turned into.** Several of my early results could not have answered the
questions I asked them. One control condition had stored no memories at all and still showed most
of the effect I was claiming. Another score went up while memory was getting worse. So I stopped
running experiments and built a checker: give it a written statement of what an experiment was
meant to be, plus the records of what actually happened, and it reports whether the experiment
could have tested its claim. Four hours after it worked it failed a claim I had written that
morning. Later it failed an experiment that was correctly designed, which meant the checker was
wrong and I had to fix it. Three findings here were withdrawn. They are still in the record, with
the reason, because a page without them would look better than the work was.

**You can check all of it.** The rule each experiment would be scored by was committed before the
experiment ran, every simulation is stamped with the commit that produced it, and
`scripts/provenance.py` traces each claim back to the runs, the code and the rules behind it,
including the claims that died. `python -m unittest discover -s tests` runs 138 tests.

| Start here | For |
|---|---|
| [the demo](https://arithmetica-m.github.io/virtual-hippocampus/demo/) | the circuit running, and what I found |
| [VIRTUAL_BRAIN.md](VIRTUAL_BRAIN.md) | results, where the model breaks, how to reproduce |
| [WRITEUP.md](WRITEUP.md) | what the project is about and what went wrong in it |
| [docs/progress.html](https://arithmetica-m.github.io/virtual-hippocampus/progress.html) | the build log, week by week |

The rest of this README is the earlier project the hippocampus grew out of.

# The AI memory engine

**How should an AI decide what to keep, update, consolidate, weaken or forget about a person over
months, without being ruled by out-of-date information?** And do mechanisms borrowed from human
memory help?

The memory system is engineered and tested here. A language model (LLM) is only a front end, added
last.

## Plan

| Step | What | Status |
|---|---|---|
| 1 | Simulated life with an answer key (`ame/world.py`) | ✅ done |
| 2 | Grader: metrics reported separately, memory budget enforced (`ame/evaluate.py`) | ✅ done |
| 3 | Baselines: log, profile, fixed decay, ACT-R (`ame/systems/baselines.py`); similarity search moved to step 6 | ✅ done |
| 4 | Brain-inspired versions v1–v5 with ablations (`ame/systems/adaptive.py`, design in [docs/neuroscience.md](docs/neuroscience.md)) | ✅ done |
| 5 | Learning over time: the engine keeps learning about the person while it runs | ✅ done |
| 6 | Language: varied phrasing, a trained reader, similarity-search (RAG) baseline, chat demo | ✅ done (Claude reader: later) |
| 7 | Memory room VR visualisation | |

Human-memory mechanisms to test:
- forgetting curve and spacing effect
- two memory systems (fast episodic, slow semantic; complementary learning systems)
- sleep replay and consolidation
- emotional tagging
- reconsolidation on retrieval
- pattern separation
- interference

## Step 1: the simulated life

`generate_life(seed)` produces a year of things a person **says** (about 570 observations) while secretly recording what is **true** each day. It then asks about 250 questions with known answers. People in the simulation:
- change their minds (goals and preferences change, at least 3 weeks apart)
- repeat what matters to them
- say misleading things (about 4% per topic per week), sometimes taking them back later
- have many forgettable days and a few important ones (emotional salience)
- occasionally say "please remember this"

Question types:

| Type | Example | What it tests |
|---|---|---|
| `current` | "What does she want to study *now*?" | ignoring out-of-date information |
| `past` | "What did she want to study on day 40?" | keeping superseded beliefs as history instead of deleting them |
| `episode` | "What happened at the concert?" | keeping important moments |
| `unknown` | a topic never mentioned | saying "I don't know" instead of guessing |

Each question is weighted by how much it matters. Questions about meaningful moments come up far more often than questions about lunch.

**Simplifications (deliberate, for now).** Topics and values come from a fixed list, and episodes are asked about by their ID. So the tests measure *what the memory kept*, not language understanding. The LLM front end in step 6 is where natural language comes in.

```bash
python scripts/show_life.py 0
python -m unittest discover -s tests -v
```

## Step 2: the grader

Every memory system implements one small interface (`ame/memory.py`): `observe`, `answer`, `size`, and optionally `advance`. It only ever receives **visible** copies of statements and questions. Hidden truth (whether a statement was misleading, true importance, whether a question is unanswerable) is stripped out, so a system can't cheat.

`run_life` plays a life in time order and asks each question on its day. `evaluate` repeats this over many lives. Each score is reported separately with a 95% confidence interval, and `paired_difference` compares two systems life by life on the same lives.

| Score | Meaning | Better |
|---|---|---|
| `current_acc` | right about what's true now | ↑ |
| `stale_rate` | answered with an out-of-date value (for topics that changed) | ↓ |
| `misled_rate` | answered with something that was never true | ↓ |
| `past_acc` | right about what was true on an earlier day | ↑ |
| `important_recall` | remembers meaningful moments | ↑ |
| `trivial_recall` | remembers trivial moments (low is fine) | — |
| `abstain_rate` | says "I don't know" when nothing is known | ↑ |
| `mean_size` | items stored: the memory's cost | ↓ |
| `overall` | importance-weighted accuracy over every question (a summary only) | ↑ |

**Memory budget.** Systems are graded at budgets of **30, 60 and unlimited** items. A typical life mentions about 170 things, about 45 of them important. A system that goes over its budget is disqualified (`BudgetExceeded`), not just penalised.

**Grader checks.** A cheating Oracle scores 100%. An Amnesic system scores 0 on recall but is perfectly honest. "First impression" (believes the first thing it heard) scores 0.83 overall, but its out-of-date rate is **94%**. That's why the scores are never collapsed into one number.

```bash
python scripts/run_benchmark.py 50        # unlimited budget
python scripts/run_benchmark.py 50 30     # budget of 30 items
```

## Step 3: baselines

| Baseline | How it works | Modelled on |
|---|---|---|
| `Log` | stores every statement; drops the oldest when full; latest wins | chat history / recency window |
| `Profile` | one note per topic, overwritten; no history | assistant "saved memories" |
| `FixedDecay` | everything fades at one rate; forgotten after L days unmentioned | simple decay |
| `ACTR` | activation A = ln Σ (now − tⱼ)^(−d); recall only above the threshold τ; strongest wins | ACT-R base-level learning (Anderson & Schooler 1991) |

**Similarity search (RAG)** is postponed to step 6. It compares the wording of questions with stored text, and this structured exam has no wording yet, so a version built now would be a strawman.

**Fair tuning.** Settings (L, d, τ) are chosen on 30 training lives. Every reported number comes from 100 separate test lives. Full tables: [results/baselines.md](results/baselines.md).

| Overall score (100 test lives) | unlimited | budget 60 | budget 30 |
|---|---|---|---|
| Log | 0.959 (312 items) | 0.624 | 0.498 |
| Profile | 0.910 | 0.786 | 0.654 |
| Fixed decay | 0.959 (L = ∞) | 0.798 (L = 120) | 0.638 (L = 60) |
| **ACT-R** (d = 0.7, τ = −4) | **0.970** | **0.824** | **0.711** |

**What the baselines reveal:**
- **ACT-R is the one to beat.** It's almost never fooled by one-off misleading remarks (1.5%), but it's **out of date 10% of the time**: an old value repeated many times outcompetes a new one. That's proactive interference, a well-known feature of human memory.
- **With unlimited memory, forgetting never helps.** Tuned fixed decay chooses L = ∞. Forgetting only pays under a budget.
- **Under a budget, no baseline keeps important moments better than trivial ones.** At budget 60, important and trivial recall are both about 0.55 for ACT-R. None of them uses emotion or "please remember this". **That's the gap the brain-inspired mechanisms should close.**

```bash
python scripts/baselines.py      # ~5 min; writes results/baselines.md
```

## Step 4: the brain-inspired engine (v1–v4)

Each version adds one mechanism from memory research. The findings and sources are in [docs/neuroscience.md](docs/neuroscience.md), and the full tables in [results/step4.md](results/step4.md).

| Version | Mechanism | Research basis |
|---|---|---|
| v1 | two memory systems: episodic buffer plus semantic beliefs with history; nightly consolidation | complementary learning systems |
| v2 | change detection with learned volatility; reconsolidation on retraction | latent-cause inference, adaptive learning rate, prediction-error reconsolidation |
| v3 | emotional tagging sets strength at encoding; the weakest are forgotten first | amygdala modulation of consolidation |
| v4 | retroactive tagging: emotional moments lend strength to, and link, the moments around them | synaptic tagging and capture; retroactive strengthening; retrieved context |

**Results** (100 test lives; every system tuned on separate training lives):

| | ACT-R (best baseline) | v2 | v4 |
|---|---|---|---|
| overall, unlimited | 0.970 | **0.992** | **0.992** |
| overall, budget 60 | 0.824 | 0.826 | **0.949** |
| overall, budget 30 | 0.711 | 0.708 | **0.855** |
| out-of-date answers | 9.9% | **4.4–6.8%** | **4.4–6.7%** |
| fooled by misleading remarks | 1.5% | **0.2–0.3%** | **0.2%** |
| important moments kept, budget 60 | 54% | 62% | **99.5%** |
| context around them, budget 60 | 51% | 58% | **65%** |

All differences in overall against ACT-R under a budget have p < 10⁻⁵⁶ (paired over the same 100 lives).

**What each mechanism contributed** (ablation at budget 60, change in overall when switched off):

| Mechanism | Effect when switched off | What it shows |
|---|---|---|
| emotional tagging | −0.123 | the biggest contributor |
| change detection | −0.060 | trades waiting for confirmation (stale 1.5% → 5%) for far fewer false beliefs (misled 6.4% → 0.2%) |
| reconsolidation | −0.001 | real but tiny: retractions are rare, and change detection already resists noise |
| sleep triage | 0 | **not supported here**: once forgetting is strength-based, a separate nightly cull adds nothing, and the tuner switches it off |
| retroactive tagging | +0.008 | a deliberate trade: +0.31 context recall for −0.008 overall |

**Honest limits:**
- **v4 beats ACT-R, but it still has a gap on history under a tight budget:** past_acc at budget 30 is 0.81 against 0.92. ACT-R spends its space on topic history, v4 on important moments.
- **Emotional context has a price.** The trade-off curve shows context recall peaking around 72% (budget 60), after which important moments start being lost. At budget 30 it's barely affordable. This mirrors the emotion-induced memory trade-off in people.
- **Robustness.** With a much noisier emotion signal (standard deviation 0.15 → 0.5), v4 still beats ACT-R (0.909 against 0.824 at budget 60), with important recall 0.89. Emotion helps even when it's an unreliable cue, but the simulation links emotion to importance by design. Real-language data (step 6) is the real test.

```bash
python scripts/step4.py      # ~20 min; writes results/step4.md
```

## v5: conclusions from history (memory transformation)

Two new **separate** scores (never part of `overall`):
- **`volatility_acc`**: "how settled is it?" (stable / changed once / changes often)
- **`considered_f1`**: "what has she considered?" (overlap with the values genuinely held)

v5 folds a topic's old history into one compact summary when space is needed: details fade, the gist stays (Winocur & Moscovitch 2011). Full tables: [results/v5.md](results/v5.md).

| Budget 60 (100 test lives) | ACT-R | v4 | v5 |
|---|---|---|---|
| "how settled is she?" | 66% | **97%** | **97%** |
| "what has she considered?" | 0.91 | 0.97 | **0.99** |
| overall | 0.824 | **0.949** | 0.945 |

**Findings:**
1. **Most of the benefit comes from v2, not v5.** Judging how settled someone is means counting *real* changes. Baselines count every misleading blip as a change of mind, so they conclude people are far more changeable than they are (ACT-R: 50–79% right). The engine's change detection keeps a count of confirmed changes: its learned volatility (Behrens et al. 2007) is itself the most useful conclusion, and it costs almost nothing.
2. **Transformation helps "what she considered"** (+0.028 at budget 60, +0.077 at 30; both p < 10⁻¹¹) **but it isn't free.** At budget 30 it costs overall (−0.018) and history (−0.055), because a summary takes a slot.
3. **Why:** summarising saves space only when many details fold into one. Most topics change only once or twice, so one old detail becomes one summary: same cost, less detail. Compression should pay off for **repeated similar episodes** (e.g. many lunches becoming "usually has pasta"). That's a proposed follow-up, not yet tested.

```bash
python scripts/v5.py      # writes results/v5.md
```

## Step 6: from structured facts to language

Where every structure came from: [docs/architecture.md](docs/architecture.md). Full tables: [results/step6.md](results/step6.md).

- **`ame/language.py`**: the person speaks in varied sentences, with synonyms, emotion in wording, vague take-backs, typos and filler. **Training and test lives use different phrasebooks**, so readers are tested on wordings and synonyms they've never seen.
- **`ame/reader.py`**: a reader trained here turns sentences back into memories. It comes in two versions: spelling patterns only, and with a pretrained sentence model (all-MiniLM-L6-v2) that knows meaning. Intent (fact / event / take-back; "remember this") is judged from meaning only.
- **`ame/systems/rag.py`**: similarity-search memory, the way most chatbots remember. It uses the same reader, so the comparison is about memory design.

| Reader on unseen phrasings | spelling only | + meaning |
|---|---|---|
| which topic | 75% | **94%** |
| catches take-backs | 34% | **92%** |
| catches "remember this" | 0% | **86%** |

| Budget 60, 50 test lives | perfect reading | meaning reader |
|---|---|---|
| **engine (v4)** | **0.948** | **0.902** |
| ACT-R | 0.824 | 0.785 |
| RAG | 0.606 | 0.565 |
| Log | 0.625 | 0.594 |

- **The engine stays best under imperfect reading** (p < 10⁻²⁸ against every baseline).
- **RAG is out of date 35% of the time with unlimited memory:** similarity isn't recency.
- **Lesson:** a memory can't be better than what it perceives. Reading errors become false memories, just as encoding errors do in people.

**Demo:** `python scripts/chat.py`. Talk to the engine. `/memory` shows what it stored, labelled with the brain mechanism behind each part.

## Step 5: learning about the person over time

The engine keeps learning while it runs, **never from answers**, only from which memories get asked about. Research basis: [docs/neuroscience.md §10](docs/neuroscience.md). Full tables: [results/step5.md](results/step5.md).

| Learning loop | What it learns | Research basis |
|---|---|---|
| cue weights | which cues (emotion, "remember this") predict being asked about later | rational analysis (Anderson & Schooler 1991); dopamine and adaptive memory (Shohamy & Adcock 2010) |
| refresh on retrieval | memories that get asked about are kept, beliefs as well as events | testing effect (Roediger & Karpicke 2006) |
| noise rate | how often *this* person says things they don't mean | acetylcholine as expected uncertainty (Doya 2002; Yu & Dayan 2005) |

**Results** (budget 60, 100 test lives per kind of person; learning minus fixed, paired):

| Person | Overall | Most telling change |
|---|---|---|
| standard | ±0.000 (p = 0.68) | no cost: the built-in rule already fits |
| noisy talker | **+0.003** (p = 0.005) | fooled by misleading remarks **halved**: 1.4% → 0.7% (p < 10⁻⁶) |
| dramatic | **+0.007** (p < 10⁻⁹) | important moments kept **+3.2 points** (p < 10⁻¹³) |
| calm | +0.001 (p = 0.29) | history +1.1 points |

**It improves over time.** The advantage grows through the year as evidence accumulates. For the dramatic person the gain per quarter is +0.001, +0.002, +0.007, then **+0.013**; for the noisy talker it reaches +0.008 by the fourth quarter.

**Getting learning right took three fixes, each found by testing one part at a time:**
1. start from the built-in rule;
2. learn only *which cues* matter, not the overall rate;
3. re-rank events without inflating them against beliefs.

Before these fixes, learning *hurt* (−0.02 overall).

**Honest limit:** the gains are real but modest. For the dramatic person the engine recovers only a small part of what the misleading emotional cues cost (0.839, against 0.949 for a standard person). Learning is deliberately cautious: the built-in rule is worth 20 retrievals of evidence. Faster, still-safe learning is open work.

### Step 5b: learning at the right rate, on one common scale (`learn=True, adaptive=True`)

Each mechanism comes from research:

| Mechanism | What it does | Source |
|---|---|---|
| arbitration by reliability | the built-in and learned rules each keep a running score of how well they predict; the more reliable one gets more say, *per person* | Daw, Niv & Dayan 2005; Lee, Shimojo & O'Doherty 2014 |
| surprise-driven learning rate | learn fast while predictions fail, slow down once they succeed (no over-learning) | Pearce & Hall 1980 |
| familiarity traces | a forgotten moment leaves a content-free record of its cues, so asking about it still teaches something; this removes the survivorship bias | Yonelinas 2002 |
| one common currency | each night, events **and old beliefs** are fitted on one scale, the probability of being needed, using everything ever encountered | Anderson & Schooler 1991; offline consolidation |

**How it was found.** A ceiling model (knows true importance) showed the dramatic person's missing ground was mostly in *history*. Learning could only re-rank events, never judge them against beliefs. Fixing that took two survivorship biases (forgotten events, forgotten beliefs) and the common scale.

**It adapts per person** (inspected): for a standard person both rules are equally reliable (0.90–0.95), so they're blended and learning is slow (surprise 0.05–0.10). For a dramatic person the built-in rule fails (reliability 0.32–0.71), so the learned rule takes over (trust 0.93–1.0) and learns faster. What it learns about emotion: about +2.8 for a standard person, **about −0.2 for a dramatic one**.

**Results** (100 test lives per person, budget 60, unified learning minus fixed, paired; full tables in [results/step5.md](results/step5.md)):

| Person | Overall | History | Important moments |
|---|---|---|---|
| standard | **+0.004** (p < 10⁻⁶) | +5.8 points | −0.3 |
| noisy talker | **+0.005** (p < 10⁻⁴) | +5.4 | −0.3 |
| dramatic | **+0.025** (p < 10⁻²⁰) | +12.1 | **+6.0** |
| calm | **+0.014** (p < 10⁻¹⁶) | **+22.2** | −1.3 |

**Learning curve.** The advantage grows every quarter, reaching +0.013 to +0.039 by the fourth quarter. **The ceiling** (knows true importance) is still higher for the dramatic person (0.955 against 0.863), so there's room left.

## Step 6d: real language with Gemini (free tier), topics created on their own

- **`ame/llm_reader.py`**: Gemini reads messages in batches (12 messages and 7 questions use only about 4 requests). It finds the current models automatically, honours Google's rate-limit instructions, and switches model if one is busy or out of daily quota. Answers are cached locally; the key is read from `GEMINI_API_KEY`.
- **Topics are created and merged by meaning** (`SchemaRegistry`): assimilation into existing schemas (Tse et al. 2007), separation of different things (Yassa & Stark 2011). Clear cases are decided by meaning similarity (measured thresholds), unclear ones by the language model. Questions never create topics.
- **Real-conversation test**: `python scripts/real_test.py` on your own files in `data/real/`. The fictional example is in `data/real_example/`. Models that work right now: `python scripts/gemini_probe.py`.

**Fictional example** (12 messages, 7 questions, `gemini-3-flash-preview`):

| | no memory limit | memory limit 5 |
|---|---|---|
| engine | 7/7 | **5/7** |
| log | 7/7 | 3/7 |
| RAG | 7/7 | 3/7 |

**Under the limit, only the engine kept:**
- the sister's name ("please remember this");
- that she had considered both medicine and computer science.

**Fixes found by testing on real language:**
- a take-back of the *first* statement on a topic now removes the belief;
- an event lookup with no matching memory says "I don't know" instead of offering an unrelated memory (no confabulation);
- "in March" means the middle of March;
- list answers must contain every item to count as correct.

## Step 6e: changing your mind without erasing the past

Three additions (research in docs/neuroscience.md §11, simulated test in results/step6e.md):

- **An announced change counts at once.** If the person says "...instead of medicine", the reader flags it and the engine treats it as a signal that something really changed (unexpected uncertainty; Yu & Dayan 2005). Offhand remarks still need confirming.
- **Old beliefs are suppressed, not erased.** A long-held belief keeps a head start to come back (spontaneous recovery and renewal; Bouton 2004). The engine also keeps *why* each change happened, and can answer "what was it before?".
- **Long-held beliefs are kept longer** under a budget (`tenure`; need ∝ how long a period lasted; Anderson & Schooler 1991). On 100 simulated test lives at budget 30:
  - past answers improved from 0.58 to 0.90, and overall from 0.840 to 0.852 (p = 1e-11);
  - in exchange, important-event recall fell from 0.78 to 0.72.

  At budget 60 there is room for both.

Fictional example (16 questions asked over time, `scripts/real_test.py --example`):

| memory | engine | log | RAG | chatbot re-reading its history |
|---|---|---|---|---|
| unlimited | **16/16** | 12/16 | 11/16 | 15/16 |
| 5 items (chatbot: last 5 messages) | **14/16** | 5/16 | 5/16 | 10/16 |

## Step 7: damaging the engine's hippocampus

Plan and pre-registered predictions: docs/damage_repair_plan.md. Results:
results/step7_damage.md. Research: docs/neuroscience.md §12.

- **Change.** Consolidation is now gradual (`consolidation=κ`): each memory has a hippocampal
  link and a cortical copy that nightly replay builds up slowly. Undamaged, the engine
  answers exactly as before (tested).
- **Experiment.** Damage on day 240, on 100 held-out lives, compared with two other fault
  models. The brain-like design reproduces:
  - Ribot's gradient: at full damage, memories 0–7 days old survive 2% and 180–240 days
    old 96%;
  - "stuck in the past" beliefs: a once-true older value 20% of the time, vs 1% undamaged;
  - emotional sparing: +14 points;
  - a small retrieval-frequency effect: +4 points.

  Uniform random loss and instant consolidation reproduce none of these.
- **Open problem.** Instant consolidation is more damage-robust, because fast cortical
  learning has no cost in the engine yet. That cost is modelled next.

### Step 7b: why the brain consolidates slowly

Fast cortical learning now has a cost: catastrophic interference. Learning raises
well-learned memories' error ~ step², because they sit at an error minimum. With that cost,
the best consolidation rate is intermediate, and it gets slower as interference grows. Fast
consolidation doesn't fade gradually: it hits a tipping point and the cortex is wiped. The
undamaged engine is unaffected. Results: results/step7b_interference.md.

## Step 8: repairs as engineering trade-offs

Five repairs: prioritised replay, spaced practice, schema speed-up, notebook and redundant
traces. They were judged against a target written beforehand: at 75% damage, overall
accuracy ≥ 0.95, important ≥ 0.90 and stale ≤ 0.02, using ≤ 10 extra items and ≤ 1
self-test a day.

Iteration 1 met none of it; three of my design flaws were found and logged. In iteration 2,
the best design within budget is the schema speed-up plus a "current facts first" notebook:
0.944 / 0.918 / 0.018 with 10 items. That misses only overall, by 0.006. Reaching 0.95 takes
about 24 items.

The result is the cost frontier, not a pass. Spaced practice barely helps, because it runs
through the damaged hippocampus. Results: results/step8_repairs.md (and _iter1.md).

## Validation: does it behave like human memory?

Before the engine is used as a testing ground for memory interventions, it is checked against
established findings (plan written first: docs/validation_plan.md; results:
results/validation.md).

- **AI mode** (the engine of steps 1–8) never forgets when undamaged, so it reproduces none of
  them. That is correct for an assistant, but not a model of a person.
- **Brain mode** (`ame/systems/brain.py`) adds a hippocampal link per memory that fades, made
  of multiple traces, with sleep, emotion and new-learning interference all shaping
  forgetting. It reproduces:
  - the forgetting curve;
  - the spacing and testing effects;
  - the sleep benefit;
  - the Ribot gradient (the only untouched prediction);
  - emotion's growing advantage;
  - the spaced-retrieval benefit with damage (on a declared replication).

  The spacing sweet spot and the quiet-rest benefit are only partly reproduced.
- **Errorless learning comes out the opposite way.** In the model, with damage, attempting
  answers helps more than the errors hurt. This is recorded as a disagreement, with the
  testable condition under which it would flip.
- Most mechanisms were added after a test failed, each from published theory, and every
  change is logged. The suite shows consistency, not independent proof.

## Neural prototype: the same architecture built from neurons

`ame/neural.py` contains:
- a dentate gyrus (pattern separation);
- a CA3 attractor network (one-shot storage and pattern completion);
- a back-projection;
- a cortex trained only by nightly replay.

Requirements were written beforehand (docs/neural_plan.md); results are in results/neural.md.

**Emerged without being programmed:**
- a capacity limit;
- the Ribot gradient after a CA3 lesion (0% → 99% from newest to oldest);
- separation of look-alike memories (confusions 0.14 vs 0.47 without the dentate gyrus);
- graceful degradation up to 50% neuron loss (0.79 vs 0.50 for slot storage), then a sharp
  collapse.

**Did not emerge:** the step-7b fast-learning tipping point. With interleaved replay, the
cortex network barely suffers from fast learning. This corrects step 7b, whose cost formula
was assumed.

Recall from partial cues beats the engine's exact lookup, but not plain nearest-neighbour
search.
