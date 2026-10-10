# Step 7–8 plan: damage and repair (written BEFORE running the experiments)

The predictions below are fixed before any result is seen (pre-registration), so the results
can't be tuned to look good afterwards. Any change to them later is recorded at the bottom,
with the date and the reason.

## The question

> When the engine's "hippocampus" is damaged, does it fail the way human memory fails in
> Alzheimer's disease -- and can we engineer it to fail more gracefully?

This is **fault-injection and reliability engineering** on a memory system, with the brain as
the reference design. Damage is injected in a controlled way. We measure the *shape* of the
degradation, not just how much is lost, and then test repairs as engineering trade-offs (how
much function each restores, at what cost).

## Why the engine needed a change first

Until step 6e, nightly sleep moved a memory to long-term storage in one step. After one night
a week-old and a ten-year-old memory were equally safe, so hippocampal damage could only
remove *today's* memories. That doesn't match the brain.

In the brain, memories start out depending on the hippocampus. They become established in the
cortex only gradually, through repeated replay (systems consolidation). After hippocampal
damage, recent memories are lost and very old ones are spared (Alvarez & Squire 1994, *PNAS*
91:7041; McClelland, McNaughton & O'Reilly 1995). This is Ribot's law (1881).

## The mechanism added (step 7a: gradual systems consolidation)

Every memory -- each one-off event, and each belief in a topic's history -- now has two
supports:

- **hippocampal link** -- present from the moment of learning; damage weakens it;
- **cortical copy** `ctx` (0 → 1) -- built slowly by nightly replay:
  `ctx += κ · (1 − damage) · (1 + γ·tag) · (1 − ctx)`.
  - Emotional or "remember this" memories are replayed more (`γ`; McGaugh 2004).
  - Repeating a belief also strengthens its cortical copy.

Each memory has a fixed robustness `u` (drawn once, uniform 0–1). Under damage `d`, a memory
can be recalled if `u ≤ ctx + (1 − d)`.

- **Undamaged** (`d = 0`): everything stored can be recalled. The intact engine behaves
  exactly as before, which is checked by the benchmark tests.
- **Fully damaged** (`d = 1`): only memories with a strong enough cortical copy survive.
- For a belief, the answer is the **latest recallable** value in its history.

Nothing about "recent memories go first" or "stuck in the past" is programmed directly. If
those patterns appear, they come out of gradual consolidation.

Two other fault models are run on the same lives as controls:

- **instant consolidation** (κ = 1, the old engine): consolidated after one night;
- **no consolidation protection** (κ = 0): uniform random loss -- what deleting stored items
  from a database looks like.

## Pre-registered predictions (damage, step 7)

Protocol: 100 held-out simulated lives (seeds 1000–1099). Damage is applied on day 240, at
d = 0.25, 0.5, 0.75 and 1.0. There is also a progressive version (d rises from 0 on day 180
to 0.9 on day 365, Alzheimer's-like). Budget: unlimited, plus a budget of 60.

- **P1 -- Ribot gradient.** Among memories formed before the damage, the deficit (intact
  minus damaged recall) is largest for the most recent memories and shrinks with age. The
  κ = 0 control shows a flat deficit; κ = 1 shows a deficit only for the last day.
- **P2 -- anterograde amnesia.** Events after the damage are recalled worse than events
  formed shortly before it (their consolidation is impaired too).
- **P3 -- stuck in the past.** When a belief changed shortly before or after the damage, the
  damaged engine often answers the *older* value, as patients do. Its stale rate rises; its
  rate of invented answers (misled) does not.
- **P4 -- emotional sparing.** High-salience events survive damage better than low-salience
  events of the same age.
- **P5 -- retrieval frequency.** Memories asked about more often before the damage survive
  better than memories of the same age asked about less. This matches the finding in
  Alzheimer's patients that remembering depends on how often a memory has been retrieved.
  The engine predicts this only because retrieval also acts as replay. That link is added
  here: a retrieval counts as one replay.
- **P6 -- graceful degradation.** Overall accuracy falls smoothly with damage, not as a
  cliff, and stays above the κ = 0 control at every damage level.

Honest expectation: in patients the gradient is often **shallow** (it is clear in some
studies and not in others). A steep, perfect gradient would therefore be a sign of a model
that is too simple, not a success. The slope is reported alongside how sensitive it is to κ.

## Repair (step 8) -- engineering, not treatment

This is a model, not medicine. The repairs are engineering strategies, each inspired by a
real finding. Each is compared under the same damage, by **function restored per unit of
cost** (replay events, stored items):

| Repair | Inspired by | Cost |
|---|---|---|
| R1 prioritised replay: spend the limited replay on what will be needed | targeted memory reactivation in sleep (Rudoy et al. 2009); prioritised replay (Mattar & Daw 2018) | replay budget |
| R2 spaced self-retrieval: rehearse at growing intervals | spaced-retrieval training, effective in Alzheimer's (systematic review, Oren et al. 2014) | rehearsal events |
| R3 schema-accelerated consolidation: memories that fit known topics consolidate faster | Tse et al. 2007 | none |
| R4 external memory aid: a small damage-proof notebook of the most needed facts | memory books / external aids used in dementia care | budget items |
| R5 redundancy: important memories stored as several independent traces | multiple trace theory (Nadel & Moscovitch 1997); RAID-style redundancy | budget items |

Outputs: a cost–benefit curve for each repair, the best combination within a fixed cost (a
Pareto front), and a final **fault-tolerant design** tested on new lives.

## Visual model (step 9)

A 3D/VR view of a brain with the hippocampus and cortex highlighted, driven by the engine's
exported daily state:

- memories as points of light in the hippocampus;
- replay as light flowing to the cortex at night;
- damage shown as the hippocampus dimming;
- forgotten memories fading out.

It is a schematic of the *engine's* state mapped onto anatomy, and is labelled as such. It is
not a biological simulation.

## Changes to this plan

- 2026-10-03, before interpreting any result: the first run showed the "no consolidation"
  control was not flat across ages. Cause: a bug. Every life drew its memories' robustness
  numbers from the same random sequence, so the k-th memory of every life got the same
  value. Fixed by deriving each memory's robustness from the memory itself. All reported
  results come from the fixed version; the predictions were not changed.
- 2026-10-03, after step 7: instant consolidation turned out more damage-robust than gradual
  consolidation, because the engine has no cost for fast cortical learning. Before step 8,
  a catastrophic-interference cost is added (McClelland et al. 1995), so that "consolidate
  faster" is judged fairly as a repair.

## Step 7b -- the cost of fast consolidation (added 2026-10-04, before running)

Mechanism: the night's total *squared* cortical learning S erodes every cortical copy by the
factor (1 − ι·S).

Justification: a well-learned memory sits at a minimum of its own error, so any change of
size s to the shared store raises that error ~ s² (there is no first-order term at a minimum).
Many small, interleaved steps therefore cost far less than one big step (McClelland et al.
1995). Learning from retrieval and repetition is counted too.

- **P7.** With ι = 0 the fastest consolidation (κ = 1) is the most damage-robust, as in
  step 7. With ι > 0, an **intermediate** κ gives the best accuracy after damage, and the best
  κ gets **slower** as ι grows. In other words, slow consolidation becomes the optimum, not an
  assumption.
- **P8.** The undamaged engine's answers do not depend on κ or ι. Recall with an intact
  hippocampus doesn't need the cortical copy, so the trade-off only shows when the
  hippocampus fails.

Sweep: ι ∈ {0, 0.05, 0.1, 0.2} × κ ∈ {0.003, 0.01, 0.03, 0.1, 0.3, 1}. Damage d = 0.75 and
1.0 on day 240, plus the progressive schedule. 100 held-out lives.

## Step 8 -- repairs: specification and predictions (added 2026-10-04, before running)

Operating point (from 7b): interference ι = 0.1, consolidation κ = 0.0115 (slow, brain-like)
and κ = 0.1 (the optimum for this world). Damage: d = 0.75 on day 240, and the progressive
schedule. Every repair uses the engine's **own** estimate of what will be needed (its learned
encoding tag), never the answer key.

How each repair is built:

- **R1 prioritised replay.** The same total replay, redistributed in proportion to estimated
  need (instead of emotion alone). Cost: none extra.
- **R2 spaced self-retrieval.** Memories in the top part of estimated need are self-tested
  at expanding intervals (1, 2, 4, 8 … days). A test only succeeds, and strengthens the
  memory, if the memory is still recallable, as in spaced-retrieval training. Cost:
  rehearsal events per day, plus the interference they add.
- **R3 schema-accelerated consolidation.** A new value on a topic held for over 30 days, or an
  event linked to an emotional anchor, consolidates (1 + s) times faster. Cost: none stored,
  but bigger learning steps add interference.
- **R4 external notebook.** K damage-proof slots, written at the moment of learning, keep the
  most-needed facts and the *current* value of each topic in them. Used when recall fails, or
  instead of a stale belief. Cost: K stored items.
- **R5 redundant traces.** Memories above a need threshold get c independent hippocampal
  traces; any surviving trace allows recall. Cost: c − 1 items each.

**Engineering target (the specification the final design must meet):**

At d = 0.75, κ = 0.0115, ι = 0.1, after the damage:

- overall accuracy ≥ 0.95;
- important-event recall ≥ 0.90;
- stale-belief rate ≤ 0.02;

all within ≤ 10 extra stored items on average and ≤ 1 rehearsal per day. The design is
chosen on training lives (seeds 0–49) and verified once on the held-out lives (1000–1099).

Predictions:

- **P9.** R1 helps important-event recall at zero cost, but cannot fix stale beliefs.
- **P10.** R2 has diminishing returns, and past some intensity its interference makes things
  worse.
- **P11.** R4 is the only repair that fixes "stuck in the past", because it holds the current
  value outside the damaged system.
- **P12.** No single repair meets the whole specification; a combination does.

### Step 8 change log (2026-10-04, after iteration 1)

Iteration 1 (results/step8_repairs_iter1.md) met **none** of the specification. The causes,
found in my own design:

1. The notebook let current facts compete with events for slots, and events crowded them out.
   P11 failed: the stale rate barely moved (0.108 → 0.106).
2. Spaced practice restarted a belief's schedule at every mention: about 3 self-tests a day
   for almost no gain.
3. The schema speed-up (R3), the best single repair, was left out of the combination search.

Iteration 2:

- the notebook keeps current facts first;
- practice runs only when a belief is new or has changed;
- R3 is added to the search.

Because these changes were made after seeing the held-out results, the final design is
verified on **fresh** lives (seeds 2000–2099), never used before. P9–P12 are judged on
iteration 1 as pre-registered; iteration 2 is reported separately.
