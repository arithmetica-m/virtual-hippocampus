# Spec: a memory model fitted to one person (written BEFORE building, 2026-10-12)

## What is being built

A system that works out, **only from everyday signals**, what a person with memory loss still
remembers, and uses that to choose what a memory panel should show.

It is a *simplified computational model of memory, fitted to an individual*. It is not a brain
model and not a medical device. It is tested on simulated patients whose true state is known.

```
person's memory (hidden) ──► signals (recognised / not) ──► ESTIMATOR ──► PLANNER ──► memory panel ─┐
        ▲                                                                                             │
        └─────────────────────────────── shown to the person ◄───────────────────────────────────────┘
```

## Part 1: the memory model (shared by the simulated patient and the estimator)

Each memory *i* has: the day it was formed, an emotion level e (0–1), an importance w (0–1, rated
by family), and a fixed hidden robustness u (0–1).

- **Long-term copy** c: grows by nightly replay toward a ceiling K = 1 + γ·e. Emotional memories
  build more reserve. Growth per night = κ·(1+γ·e)·(1 − d_h)·(K − c). (Steps 7–7b; McClelland
  et al. 1995; McGaugh 2004.)
- **Short-term link** h: fades as a power law since the memory was last brought to mind,
  h = (1 + days/τ)^−β. (Brain mode; Wixted & Ebbesen 1991.)
- **Disease stage** s (0–1), rising at a rate r per day. It drives two kinds of damage, in the
  order the disease spreads (Braak staging):
  - hippocampal damage d_h = s / 0.5, complete by mid-stage;
  - cortical damage d_c, starting only at s = 0.3: d_c = (s − 0.3) / 0.7.
- **Recall strength** R = c·(1 − d_c) + h·(1 − d_h), limited to 0–1. The memory can be brought
  to mind if u ≤ R.
- **Showing a memory** (with full support: photo, name, story) refreshes its link and adds to
  its long-term copy: a·(1 − d_h)·(1 − R)·(K − c). (Bjork & Bjork 1992.)
- **Signals are noisy**: a memory that came to mind shows no sign 10% of the time (slip), and
  one that did not appears recognised 10% of the time (guess).

Parameter values are copied from the earlier validated steps (κ = 0.0115, γ = 1, τ = 0.5,
β = 0.5, a = 0.3). The cortical-damage stage is **new** and is an assumption: late Alzheimer's
also loses old memories, which the earlier hippocampus-only model could not show.

## Part 2: the estimator

It never sees s, r or any u. It keeps many guesses ("particles"), each a possible (stage, rate)
with its own simulated copy of the person's memory. After every signal it applies Bayes' rule:
guesses that predicted the signal well gain weight, the others lose it. For each memory it also
tracks what the signals imply about that memory's hidden robustness (a memory recognised when
recall strength was only 0.4 must have robustness below 0.4).

This is a Rao-Blackwellised particle filter, a standard method for tracking a hidden state
from noisy measurements. Outputs:

- an estimate of the stage with a 90% range;
- for every memory, the probability it can still be brought to mind;
- a forecast of the stage.

## Part 3: the planner

Each day it chooses 3 memories to show. Rules, each from research:

- **Choose memories likely to succeed** (estimated probability ≥ 0.5): errorless learning
  (Baddeley & Wilson 1994; Clare et al. 2002).
- **Among those, prefer important ones that are fading** (showing them does the most good):
  spaced retrieval.
- **One of the three is always a strong, important memory**, for comfort: reminiscence.

## Tests (fixed before running). 60 simulated patients unless stated; 180 days; 100 memories each

- **T1 Recovery.** The estimated stage should approach the true stage: average error below 0.10
  by day 90 and below 0.07 by day 180. The 90% range should contain the truth in 80–97% of
  cases.
- **T2 Calibration.** Predicted probabilities should match outcomes: expected calibration error
  below 0.05.
- **T3 Better than a simple method.** Predicting each signal: the model should beat a
  "remember each memory's past hit rate" baseline on accuracy of probabilities (Brier score)
  and on ranking (AUC).
- **T4 Forecast.** At day 90, predict the stage at day 180: average error below 0.10.
- **T5 Mismatch.** The patient is the neural-network model (`ame/neural.py`), which works
  differently from what the estimator assumes: no cortical damage, and a different learning
  rule. Expected: clearly worse than T2–T3, but still useful. Calibration error below 0.15, AUC
  above 0.65, and the estimated hippocampal damage rising with the true fraction of neurons
  lost (rank correlation above 0.7).
- **T6 Planner.** Against random, fixed-rotation and most-important-first schedules on the same
  40 patients: more important memories still recallable at day 180, with at least as many
  successful showings.
- **T7 Limits.** Give the estimator wrong assumptions (signal noise twice as high as it thinks;
  consolidation twice as fast) and report how much T1–T2 degrade. No pass mark: this documents
  where it breaks.

A failed test is reported as failed. Any change made after seeing results is logged below and
the affected test is re-labelled.

## Out of scope for this version

Onset during the observation period (early detection); repeated-question signals; real people. These are the next steps, not claims.

## Change log

- **2026-10-12, before any test was run.** A smoke test on three patients showed that with only
  old memories an early-stage patient can still recall everything, so the signals carry no
  information about the stage. In real early Alzheimer's the telling sign is failing to keep
  *new* information. "New memories formed during use" is therefore moved **into** scope: each
  patient also has 60 events logged during the 180 days (as a family would log a visit). All
  tests T1–T7 are run with this. Nothing else in the spec changed.
- **2026-10-12, after the first run (results/person_model.md).** T1–T4 passed; T5 and T6 failed;
  T7 documented. Nothing was changed to make a failed test pass. Follow-ups, each to be
  specified before it is run:
  - a harder mismatch patient for T5;
  - the planner's claim narrowed to "fewer failed showings";
  - the signal noise level learned per person.
