# Phase 1 audit (2026-10-11)

Purpose: before any new work, check that what exists is correct, repeatable and fairly measured.
Nothing in the engine was changed for this audit.

## 1. Can the old results be reproduced?

Re-run from scratch on the 100 held-out simulated lives (seeds 1000–1099), with the current code:

| | recorded in results/step4.md | re-run today |
|---|---|---|
| engine v4, memory limit 60 | 0.949 | **0.949** |
| ACT-R, limit 60 | 0.824 | **0.824** |
| engine v4, limit 30 | 0.855 | **0.853** |
| ACT-R, limit 30 | 0.711 | **0.711** |

- **Three of the four numbers reproduce exactly.** The fourth differs by 0.002.
- The 0.002 difference is not yet explained. The likely cause is a later rule change (step 6e
  made a retracted single statement delete its topic), or a setting from step 4's limit-30
  tuning that the summary table doesn't record.
- The simulation is deterministic: the same seeds give the same result every time.
- **The real-conversation results are not reproducible in the same sense.** They depend on
  Gemini's answers, which are only repeatable through the local cache. They also depend on the
  daily quota.

## 2. Is "memory size" counted fairly?

**In the simulation**, the limit counts *items*: each remembered event and each entry in a
belief's history is one item. Beyond that, each system keeps information that is **not
counted**:

| system | kept but not counted |
|---|---|
| engine | for each topic: the names of values it once held (`post`, `held_gone`), the reasons, and consolidation numbers; a registry of every belief period that ever existed (no values, unbounded); up to 500 "familiarity" records of forgotten events (cues only, no content); links between events; learned weights |
| ACT-R | every time each item was mentioned (a growing list of timestamps) |
| RAG | a meaning-vector per item |
| log | nothing |

- None of the uncounted engine information is used to *answer* a question directly, but it is
  real storage, and the engine keeps the most of it.
- So the simulation's limit is a limit on **content items**, not on bytes. Any claim about
  "using less memory" must say so, or be re-measured in bytes.

**In the real-conversation test**, the limit counts characters of stored text.

- The engine and RAG also keep a meaning-vector (384 numbers) for every message, used for
  search, and these were **not counted**. A vector is larger than the message it describes.
  The chatbot and the notes memory keep none.
- Fix for the next round: either count the vectors, or recompute them from the stored text
  when a question arrives (which costs computing time, not storage) and state that.

## 3. What does the "best possible" calculation assume?

results/frontier_real.md reports the best score any memory could reach with hindsight. It is
exact only under these assumptions:

1. Each question is answered by exactly one source message (true for these 14 questions).
2. All the memory questions are asked on one date, so one fixed set of kept messages serves
   them all (true here: 19 of 20 are dated 20 September). In general a memory must be held
   *over time* until it is needed, which is a harder scheduling problem.
3. The AI answers perfectly from a kept message. In reality the chatbot, reading everything,
   scored 17/20, so the realistic ceiling is about 17–19, not 20.
4. Whether a one-line gist is enough to answer was judged by hand (13 of 14).
5. It added 12 characters per message for a date; the test's own accounting counts text only.
   The bound is therefore slightly conservative.

It is an **upper bound with hindsight**, never a fair competitor.

## 4. A problem in the simulated world itself

The simulated people are written so that **meaningful moments are asked about more often** than
trivial ones, and so that a moment's emotional tone signals how meaningful it is (plus noise).
The questions about meaningful moments also carry more weight in the score.

- So the result "emotional tagging raises important-event recall from 52% to 100%" is partly
  **built into the world**. It shows the engine can exploit such a signal when it exists. It
  does not show that emotion predicts what real people ask about.
- The "dramatic person" test (where emotion is misleading) does break the link, and the
  learning engine adapted. That part is a genuine test of *learning*.
- In the user's real fresh questions, several were about trivial things (lunch, a card), which
  the simulated world would rarely ask about.
- **Consequence for the next phase.** The question "which signals predict what will be needed
  later?" **cannot be answered on the simulated lives**, because we wrote the answer into them.
  It needs data whose questions we did not write: a public benchmark, and real conversations.
  The simulation can still answer "can a system *learn* whatever the signal is?" and "how
  close to the best possible does it get?".

## 5. Known bugs and limitations (complete list)

**Method and infrastructure**
- The project is not under version control: there is no dated record of changes.
- Three engine variants exist with different rules: the simulation engine (`adaptive.py`),
  brain mode (`brain.py`) and the real-conversation memory manager (`assistant.py`). The last
  only received the validated emotion weighting in run 7.
- Many optional switches (more than 25); only some combinations have been tested.

**Real-conversation test**
- One person; 33 + 20 questions; differences of 1–2 questions are within noise.
- Automatic marking is unreliable (e.g. "break 20 minutes" marked different from "sub-20").
- The reader is brittle, especially with the lite model: wrong topic merges still occur.
- The long-history fillers are synthetic.
- The two long-history runs of run 7 never finished.
- The first 33 questions were used while redesigning; the 20 "fresh" ones have now been seen once.

**Results that did not hold or were corrected**
- "Same accuracy with ~9× less memory" (run 4) held only on the 33 seen questions.
- The run-7 diagnosis (full-size storage is the bottleneck) was wrong: with hindsight, whole
  messages fit. The bottleneck is keeping the wrong things.
- The step-7b "tipping point" came from an assumed formula; the neural model did not show it.
- The repair study did not meet its own specification.
- Validation against human memory: 7 of 10, mostly after fixes (calibration, not prediction).
  Errorless learning comes out opposite to the classic result.
- Sleep triage (step 4) was not supported.

## 6. Current architecture

```
                         ┌──────────────── simulated lives (answer key) ────────────────┐
 structured statements ─►│  SIMULATION ENGINE  ame/systems/adaptive.py                   │
                         │   short-term buffer ─ nightly sleep ─► long-term events        │
                         │   topics: belief history, change detection, take-backs         │
                         │   strength = 10 × (emotion + "remember this") − 0.5·ln(age)    │
                         │   learns which cues predict being asked (step 5)               │
                         └──────────► graded by ame/evaluate.py (limit = number of items) ┘

 real messages ─► READER (Gemini, ame/llm_reader.py) ─► facts / events / take-backs
                         │
                         ▼
                 MEMORY MANAGER  ame/assistant.py
                   kept messages (as written) + belief timeline (from the engine above)
                   working memory: newest 4 messages protected
                   weakest item forgotten first (limit = characters of text)
                         │
                         ▼
                 ANSWERING AI (Gemini) reads: timeline + 8 most relevant kept messages

 competitors: chatbot (latest messages), RAG + AI (8 most similar), notes memory (AI-written notes)

 supporting studies: brain mode + damage/repair (brain.py, repair.py), neural prototype (neural.py)
```

## 7. What the audit means for the plan

1. **Put the project under version control** before anything else, so the protocol has a date.
2. **Count memory in bytes**, including everything each system keeps, in the main experiment.
3. **Use the simulation for:** the best-possible (hindsight) bound, the gap to it, and whether a
   system can learn a signal. **Do not use it for:** which signals matter in real life.
4. **Use data we did not write** for the prediction question (a public benchmark first).
5. **Replace automatic marking** on real text with a fixed, checked marking procedure.
