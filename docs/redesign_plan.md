# Redesign after the first real-conversation test (written BEFORE building, 2026-10-09)

## What failed (run 1, results kept privately in data/real/results_run1_*.txt)

The engine scored 9/33 on the user's real conversation vs 28/33 for a chatbot re-reading the
whole history. Tracing every message through the reader showed five causes:

1. **Topics lumped together.** The 5k goal, summer plans, the university choice and projects
   were all filed under one topic, "study_goal".
2. **Corrections read as take-backs.** "Take that back, noodles are my favourite" deleted
   souvlaki instead of recording a change. A misread take-back on 7 September also cancelled
   the switch back to MIT.
3. **One value per topic.** "20:30 intermediate, sub-20 long-term" could not be held.
4. **Event lookup ignored dates.** It answered about a workout that was never mentioned.
5. **Question kinds misread** by the question parser.

The underlying problem: the engine kept only the reader's one-line summary of each message.
Every reader mistake was permanent, while the chatbot read the original words.

## The redesign: hippocampus + cortex, as in the brain

- **Episodic store (hippocampus).** Every real message is kept **as written**, with its date.
  The engine decides which to keep under a memory limit. Strength comes from:
  - emotion;
  - "remember this" requests;
  - **surprise**, i.e. the message changes a belief (novelty and prediction error boost
    encoding; Lisman & Grace 2005, *Neuron*);
  - recency, with a power-law decay;
  - being used to answer a question (the testing effect).

  Fixed beforehand: strength = emotion + 1.0·remember + 0.5·changes-a-belief
  − 0.5·ln(1 + days since last used).
- **Belief timeline (cortex).** The existing engine's topics, values over time, reasons,
  change detection and long-held-belief protection, built from the reader.
- **Answering.** An AI model receives the belief timeline plus the most relevant kept messages
  (up to 8, chosen by meaning similarity, only those dated up to the day of the question). It
  answers *only* from those. The engine is the **memory manager** for the AI, not a
  replacement for it.

**Reader fixes (prompt):**

- one topic per distinct thing, never a catch-all like "goal" or "plans";
- a take-back is only when something was *never true or not meant*; changing your mind or
  correcting yourself is a **change**, not a take-back;
- separate topics for separate facts in one message (e.g. intermediate vs long-term target).

## Fair comparison

Memory limits are measured in **characters kept** (like an AI's context window). "Budget N"
means N average messages' worth of text, for every system:

- **chatbot**: re-reads the latest messages that fit;
- **RAG + AI**: keeps the latest messages that fit and retrieves the 8 most relevant;
- **engine + AI**: keeps whatever the engine chooses (messages + belief timeline) within the
  same number of characters.

All three AI-based systems use the same model and the same answer instructions. The old
slot-only engine is also run, for reference.

## Predictions and an honesty note

- **H1.** Unlimited memory: engine + AI scores within 3 questions of the chatbot. When
  everything fits, re-reading everything is hard to beat.
- **H2.** Budget 10: engine + AI beats both the chatbot (last 10 messages' worth) and RAG + AI.
- **H3.** The reader fixes remove the specific failures listed above: no false take-back on
  7 September, and separate topics for university / 5k / projects.

**Honesty note.** These 33 questions were seen before the redesign, and the fixes target the
failures found on them. A good result here is therefore **not** independent evidence. A
**fresh question set**, written by the user without seeing these results, is needed for a
fair final test.

## Results, run 2 (2026-10-09; per-question output kept privately in data/real/results_run2_*.txt)

Automatic marks, then hand-corrected. "sub-20" and "break 20 minutes" were marked wrong
automatically although they mean the same; one essay answer was correct.

| | engine (slots only) | engine + AI | RAG + AI | chatbot |
|---|---|---|---|---|
| unlimited (auto) | 21 | 27 | 28 | 26 |
| unlimited (hand-corrected) | 21 | **29** | 30 | 29 |
| budget 10 (auto) | 19 | 23 | 25 | 25 |
| budget 10 (hand-corrected) | 19 | **24** | 27 | 27 |

- **H3 supported.** The reader fixes removed the diagnosed failures: no false take-back, and
  separate topics for university, 5k, projects and food. The *old* slot engine alone went from
  9 to 21 with just the reader fixes.
- **H1 supported.** Unlimited: engine + AI is within one question of the chatbot and RAG + AI.
- **H2 not supported.** Budget 10: engine + AI (24) is below RAG + AI and the chatbot (27 each).

**Why H2 failed (traced per question):**

1. The **belief timeline is counted in the budget** and took most of it (~1,200 of 1,683
   characters), leaving room for only 2–3 messages.
2. The episode strength rule keeps old emotional or surprising messages ahead of **brand-new**
   neutral ones. So a message was sometimes forgotten on the same day it was asked about
   (BanisterSAT; the 2 October decision factors). Recency-based systems never lose the newest
   message.

**Where engine + AI won under the budget:**

- "Why did I shift away from Arithmetica?" — only the engine kept the reason;
- "Have I changed my mind about my 5k goal?" — only the engine said "changed once"; the
  others said "stable".

Both come from the change history in the belief timeline, which recency-based memories lose.

**Conclusion.** This conversation is short (27 messages) and most questions ask about recent
messages, so keeping the latest messages is close to ideal. The engine's advantage (change
history, reasons, important old events) showed only on the questions that need history. The
fair next steps are:

- (a) a principled fix: protect the newest messages (working memory), and let the engine's
  forgetting apply to the timeline too;
- (b) a **fresh** question set;
- (c) a **long** history where keeping only the latest messages loses important old
  information.

## Run 3 plan (written BEFORE building, 2026-10-09)

**Fix A: working memory.** The newest messages, from the last 2 days and at most 4, can't be
forgotten. Working memory holds the most recent few items (about 4; Cowan 2001), so a message
is never lost on the day it arrives.

**Fix B: one forgetting rule for the whole memory.** Messages (hippocampus) and belief-timeline
topics (cortex) compete for the same space, scored on the same scale:

- message strength: emotion + 1.0·remember + 0.5·changed-a-belief − 0.5·ln(1 + days since used);
- topic strength: 0.5·(number of changes) + 0.5·(has a reason) + 1.0·(a "remember this") −
  0.5·ln(1 + days since updated or used);
- the weakest item is forgotten first. A topic is "used" when it is among the 4 topics most
  similar in meaning to a question being answered.

Static one-off facts with no reasons and no changes (e.g. "school year: final year") now
compete fairly instead of always taking space.

**Long-history test.** The 27 real messages are mixed with **300 everyday filler messages**
over the same months, generated from templates with a fixed seed:

- 60% neutral daily life;
- 25% on the same subjects but with **no new facts**, e.g. "did some SAT practice",
  "went for an easy run";
- 15% mildly emotional trivia.

The fillers never state a goal, choice, preference or reason, so the answer key is unchanged.
Same 33 questions. The budget stays at 1,683 characters (10 average *real* messages).

**Predictions:**

- **H4.** Short conversation, budget 10: engine + AI now scores ≥ RAG + AI.
- **H5.** Long history, budget 10: engine + AI beats RAG + AI and the chatbot by ≥ 4 questions
  (keeping only the latest messages loses old facts, reasons and change history).
- **H6.** Long history, unlimited: all AI-based systems stay within 3 questions of each other.

**Honesty note.** These are still the 33 seen questions. The fillers were designed so as not to
change any answer, and never with the questions' wording in mind.

## Results, run 3 (2026-10-09; per-question output private in data/real/results_run3_*.txt)

Hand-corrected for the clear marking errors ("break 20 minutes" = "sub-20"; "natural and
specific writing" = the essay answer). Automatic scores in brackets.

| | engine (slots only) | engine + AI | RAG + AI | chatbot |
|---|---|---|---|---|
| short, budget 10 | (19) | **(27)** | (25) | (25) |
| long (327 msgs), budget 1,683 chars | (18) | **27** (24) | **28** (26) | **27** (24) |
| long, unlimited | (18) | **30** (27) | **26** (24) | **30** (28) |

- **H4 supported.** Short conversation, budget 10: engine + AI now beats RAG + AI and the
  chatbot (27 vs 25 vs 25, automatic marks), up from 23 before fixes A and B.
- **H5 not supported.** Long history, budget: engine + AI 27, RAG + AI 28, chatbot 27, i.e.
  a tie. The engine's predicted advantage appeared on exactly the questions it was designed
  for, but was cancelled by new failures:
  - **Wins, only possible with old memories kept:**
    - "most recent first choice" (MIT; the others said "don't know");
    - "what did I first say my favourite food was" (souvlaki; the others: don't know);
    - "have I changed my mind about my 5k goal" (changed once; the others: stable).
  - **Losses:**
    - **the reader over-interpreted fillers.** "Had chicken for dinner" and "had a sandwich
      for lunch" were read as *favourite food changed*, giving the timeline souvlaki → noodles
      → chicken → salad → sandwich. The fillers state no preference, so this is a reader
      error, not a filler design error;
    - the two-target 5k message was stored as a third *change* ("changes often");
    - some reasons were kept only in part.
- **H6 partly supported.** Unlimited long history: engine + AI and the chatbot tie (30); RAG + AI
  drops to 26. Retrieving 8 messages out of 327 often picks fillers instead of the right one.

**Conclusion.**

- The memory-management design does what it was built to do: it keeps old facts, reasons and
  change history that recency-based memories lose. On these seen questions, that gives a tie
  overall, not a win.
- The limiting factor is now the **reader**, which turns casual mentions into belief changes,
  not the memory engine.
- Before more changes, the honest next step is a **fresh question set**. More fixes judged on
  these 33 questions would be overfitting.

## Run 4 (2026-10-10): reader v3, perfect-reader attribution, memory curve

Long history (327 messages), the same 33 questions, answering model fixed (gemini-3.5-flash-lite).
Hand-corrected for clear marking errors ("break 20 minutes" = "sub-20", etc.).

**Engine vs reader errors at a 1,683-character limit:**

| reader | engine + AI | RAG + AI | chatbot |
|---|---|---|---|
| Gemini lite, reader v3 (stated preferences only) | **30** | 28 | 28 |
| PERFECT reader (hand-labelled, data/real/gold_items.json) | **31** | 28 | 28 |

- **The reader fix worked.** Engine + AI went from 27 (run 3) to 30 with the same model. Only one
  question now differs between the real reader and a perfect one, so after v3 the reader causes
  ~1 error.
- **The remaining 2 errors are the engine's.**
  - "Most recently stated first choice" on 25 September: the topic and the message were both
    forgotten under the limit.
  - "Have I changed my mind about my top university?" → "changed once" instead of "changes often".
- **Where only the engine was right** (the others answered "don't know" or "stable"): favourite
  food now, the first-stated favourite food, and the 5k change. The old messages had dropped out
  of the recency-based memories; the engine kept them in the belief timeline.

**Memory curve (automatic marks, lite reader v3):**

| memory limit (chars) | engine + AI | RAG + AI | chatbot | text read per answer (engine / RAG / chatbot) |
|---|---|---|---|---|
| 840 | 26 | 27 | 26 | 1,589 / 1,179 / 1,575 |
| 1,683 | 27 | 26 | 25 | 1,997 / 1,277 / 2,600 |
| 3,366 | 27 | 28 | 26 | 2,563 / 1,419 / 4,526 |
| 6,732 | 28 | 28 | 27 | 2,662 / 1,438 / 7,919 |
| unlimited (run 3) | 30* | 26* | 30* | ~2,700 / ~1,400 / ~15,500 |

\* hand-corrected, run 3. The unlimited runs and the stronger-reader run in this round failed on
Google "server busy" errors and will be rerun.

**Memory efficiency (the important number).**

- Engine + AI at **1,683 characters** of memory scored **30 (hand-corrected)**. That equals the
  chatbot re-reading the **whole 15,526-character history** (30, run 3), while storing **~9×
  less** and reading **~8× less text per answer** (~2,000 vs ~15,500 characters).
- RAG reads even less per answer, but scores lower and keeps no change history.

**Caveats.**

- One person's conversation; 33 questions that were seen before the redesign; synthetic fillers.
- Differences of 1–2 questions are within noise.
- The fresh-question test is still the fair final measure.

## Run 5: FRESH questions (written BEFORE running, 2026-10-10)

There are 20 new questions written by the user after the redesign (data/real/questions_fresh.txt):
14 that test real memory and 6 that should be answered "I don't know". The engine is **not
changed** before or after seeing them. Same settings as run 4 (reader v3, lite model for reading
and answering).

- **H7.** Unlimited memory (short conversation): engine + AI is within 2 questions of the chatbot.
- **H8.** Long history at 1,683 characters: engine + AI ≥ RAG + AI and ≥ the chatbot.
  Most fresh questions are about one-off details from May–July, which a limited memory loses
  unless it keeps them.
- **Change, logged BEFORE running (2026-10-10):** the lite models hit the free tier's daily
  quota, so run 5 uses **gemini-3-flash-preview** (a stronger model) for both reading and
  answering, for every system equally. Predictions H7 and H8 are unchanged.

## Run 6 plan: ChatGPT-style notes memory as a competitor (written BEFORE running, 2026-10-10)

`NotesMemory`: every 5 messages (and before answering), the AI rewrites a list of short notes
about the person, adding, updating and removing facts. It answers only from the notes. Under a
limit, the notes must fit in the same number of characters. It is the same model as the other
systems.

- **H9.** Notes memory does well on stable facts but loses **one-off details** (lunch, the card,
  exact scores) and **change history** when it rewrites notes. On the fresh questions, engine + AI
  should beat it under the limit (long history, 1,683 characters) by ≥ 2 questions; with unlimited
  memory, by ≥ 1.
- It is run on the fresh questions and on the original 33, with the same model as run 5.
- **Logged BEFORE running (2026-10-11):** the daily quota reset, so run 5 goes back to the
  model originally planned (**gemini-3.5-flash-lite** for reading and answering), matching
  run 4. The stronger-model attempt on 10 October produced no results (quota exhausted), so
  nothing was seen. Runs 5 and 6 are combined: the notes-memory competitor (`--with-notes`)
  runs in the same pass as the other systems, on the fresh questions. Predictions H7, H8 and
  H9 are unchanged, and the engine is unchanged since run 4.
- Run order, in case the quota runs out again: short unlimited, long at 1,683 characters,
  short budget 10, long unlimited.

## Results, runs 5+6: FRESH questions (2026-10-11; private detail in data/real/results_run6_fresh_*.txt)

20 fresh questions (14 testing memory, 6 that should be "I don't know"). The engine was not
changed before the run. Automatic marks; hand-corrected in brackets where the marker was
clearly too strict (the SAT list; "stops overthinking"; "to get 100").

| | engine (slots) | engine + AI | RAG + AI | chatbot | notes memory |
|---|---|---|---|---|---|
| short, unlimited | 9 | 12 (14) | 12 (13) | **17 (19)** | 8 (9) |
| short, budget 10 | 4 | 6 (6) | 6 (7) | 6 (7) | **10 (11)** |
| long, 1,683 chars | 5 | 6 | 6 | 6 | **7** |
| long, unlimited | 4 | 9 | 9 | **16** | 9 |

**All three predictions failed.**

- **H7 failed.** Unlimited: engine + AI 12 vs chatbot 17 (predicted: within 2).
- **H8 failed in substance.** Long history under the limit: 6 vs 6 vs 6 is a tie only because
  every system got just the six "I don't know" questions.
- **H9 failed.** The notes memory beat engine + AI under the limit (10 vs 6; 7 vs 6). It was
  predicted to lose by ≥ 2.

**Causes, traced per question:**

1. **A flaw in my test harness.** 19 of the 20 questions are asked on the same date, and the
   harness answers all questions of one date in a single request with only **8 retrieved
   messages shared between them**. Engine + AI and RAG + AI fail the *same* questions (lunch,
   teacher's expectation, second choice, Arithmetica worry, what was being balanced), while the
   chatbot, which reads everything, gets them. Earlier question sets had 1–5 questions per
   date, so this never showed. It penalises engine + AI and RAG + AI equally and does not
   affect the chatbot or the notes memory.
2. **A real flaw in the redesigned engine's forgetting rule.** Under the limit, on 20 September
   the engine held only three topics, all "remember this" requests (5k target, financial aid,
   essay style). It had forgotten the dog's death, the maths result and the card. The rule is
   strength = emotion + … − 0.5·ln(1 + days). After four months the time term (−2.5) swamps
   even the strongest emotion (0.9), so in practice the store keeps what is recent or
   explicitly flagged, and loses emotional one-off events. The validated simulation engine
   scales emotion by β = 6–10; that scaling was **not carried over** into the redesign. The
   notes memory, with no explicit rule, kept the dog, the 95 and the card.

**What this means for earlier claims.** The run-4 result ("engine + AI 30 vs 28 at 1,683
characters; equal to the full-history chatbot with ~9× less memory") was measured on the 33
*seen* questions, which mostly ask about beliefs, changes and reasons, where the belief
timeline is strong. It does **not** generalise to fresh questions about old one-off details.
The honest summary so far:

- the engine is good at **what is true now, what changed, and why**;
- it is currently poor at **old one-off events** under a memory limit;
- on those, an AI simply told to keep notes does better.

## Run 7 plan: two fixes after the fresh test (written BEFORE building, 2026-10-11)

**Fix 1: test harness.** Each question is answered in its own request, with its own 8 retrieved
messages, for engine + AI and RAG + AI, as in a real assistant where questions arrive one at a
time. The chatbot and the notes memory do no retrieval, so they are unaffected.

**Fix 2: forgetting rule carried over from the validated engine.** The redesign's rule let time
swamp emotion. The simulation-validated engine (steps 4–6e, tuned on training lives only) uses:

- an event's strength = β·tag − 0.5·ln(age), with β = 10 and tag = emotion + 1.0·"remember this";
- a belief's base strength = 5, plus the long-held bonus 2·ln(1 + days held / 30).

Those values are copied, not re-tuned:

- message strength = 10·(emotion + 1.0·remember + 0.5·changed-a-belief) − 0.5·ln(1 + days since used);
- topic strength = 5 + 10·remember + 2·ln(1 + longest days held / 30) − 0.5·ln(1 + days since used).

No number is fitted to the fresh questions.

**Honesty note.** The 20 fresh questions have now been seen once, so this rerun is labelled
"seen once". A new fresh set is needed for the final verdict.

**Predictions:**

- **H10.** Short, unlimited: engine + AI within 2 of the chatbot (the harness flaw was the main
  cause of the gap).
- **H11.** Under the limit (short budget 10; long 1,683): engine + AI beats RAG + AI and the
  chatbot by ≥ 3, because it now keeps emotional old events.
- **H12.** Under the limit, engine + AI is within 2 of the notes memory, in either direction.
  About 10 messages' worth of space cannot hold all 14 facts as full messages.

## Results, run 7 (2026-10-11; fresh questions, now "seen once"; lite model)

The two long-history runs did not finish (daily quota / busy servers). Automatic marks.

| | engine + AI | RAG + AI | chatbot | notes memory |
|---|---|---|---|---|
| short, unlimited | **16** (was 12) | 16 (was 12) | 17 | 8 |
| short, budget 10 | **6** (was 6) | 6 | 6 | **10** |

- **H10 supported.** With one request per question, engine + AI is within 1 of the chatbot
  (16 vs 17). The unlimited-memory gap in runs 5–6 was the harness flaw.
- **H11 and H12 failed.** Under the limit, the engine still answered none of the 14 memory
  questions, and the notes memory still won (10 vs 6). Carrying over β did not help.

**Why.** With β copied over, "remember this" topics score 15+ and long-held topics 5–9. An old
emotional message scores about 6.5 and takes 80–150 characters, and each topic line takes
about 300. Within 1,637 characters the engine held three topic lines plus the four newest
messages (working memory), with no room for any old event. The notes memory held about 25
one-line notes in less space (1,422 characters).

**Conclusion.** The limit is not *which* memories are chosen. It is that each memory is kept
at **full size or not at all**. Under a tight limit, a system that stores everything as short
gists beats a system that stores a few things verbatim, however well it chooses. This is the
measured motivation for multi-resolution storage.

The reader also produced a wrong merge in this run: "financial aid" was filed as a value of
"first choice university". The reader remains brittle.
