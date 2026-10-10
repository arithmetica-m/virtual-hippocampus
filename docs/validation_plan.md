# Validation suite: does the engine behave like human memory? (written BEFORE running)

Goal: before the engine is used as a testing ground for memory interventions, it must
reproduce well-established findings about human memory. A model that gets known answers
wrong cannot be trusted on unknown ones.

## Two engines, two purposes

- **AI mode** (steps 1–8): an AI's memory. Undamaged, it never forgets anything it has
  stored. That is good for an assistant, but it is not how people work.
- **Brain mode** (new, `BrainMemory`): adds the forgetting that healthy people show, so that
  interventions can be tested on it. AI-mode results are unchanged.

## Brain-mode mechanisms (built from theory, before running)

1. **Two strengths per memory**, following the New Theory of Disuse (Bjork & Bjork 1992):
   - *retrieval strength*: a hippocampal link that fades with time since the memory was
     last used, as a power law, `h = (1 + Δt/τ)^−β` (forgetting curves are power-like;
     Wixted & Ebbesen 1991);
   - *storage strength*: the cortical copy built by replay (steps 7–7b), which does not
     fade with time.

   Recall happens if `u ≤ ctx + h·(1 − damage)`.
2. **Learning is bigger when recall is harder.** A study event or a successful retrieval adds
   storage strength in proportion to how hard the memory currently is to recall,
   `(1 − R)` (Bjork & Bjork 1992). A successful retrieval adds more than re-studying
   (a_test > a_study). Both reset the hippocampal link.
3. Event learning passes through the hippocampus, so damage scales it by `(1 − damage)`.

Parameters (τ = 0.5 day, β = 0.5, a_study = 0.3, a_test = 0.6) are set once, from the
calibration findings only, and are not changed to fit the validation findings.

## Calibration set (used to design mechanisms 1–2, so passing proves little)

- **C1 forgetting curve:** healthy recall falls with delay, fast at first and then more
  slowly.
- **C2 spacing effect:** three spaced study sessions beat three massed ones, tested the same
  time after the last session (Cepeda et al. 2006 meta-analysis).
- **C3 testing effect:** after 7 days, practice tests beat re-studying; at 5 minutes,
  re-studying is as good or better (Roediger & Karpicke 2006).

## Validation set (NOT used in design; these are predictions)

- **V1 sleep:** learning before sleep beats learning before a waking day over the same
  12 hours (Gais, Lucas & Born 2006, *Learning & Memory* 13:259).
- **V2 Ribot gradient in brain mode:** damage spares older memories, relative to healthy
  recall at the same delay (as in step 7).
- **V3 spaced retrieval in memory impairment:** with damage, expanding-interval retrieval
  practice with feedback beats both no practice and massed practice. Spaced-retrieval
  training is effective in Alzheimer's (systematic review, Oren et al. 2014). Step 8 failed a
  version of this.
- **V4 errorless learning:** guessing wrong before being corrected hurts memory-impaired
  learners more than healthy ones; errorless learning helps them more (Baddeley & Wilson
  1994, *Neuropsychologia* 32:53). The robust claim is this interaction, because errorful
  learning can help some patients in some tasks.
- **V5 emotion over time:** the advantage of emotional over neutral memories grows with delay
  (Sharot & Phelps 2004, *Cognitive, Affective & Behavioral Neuroscience* 4:294).

Each test uses 400 items per condition. "Passes" means the effect has the right direction and
is larger than twice its standard error. Only directions are claimed, not human effect
sizes; the size the model produces is reported next to the human one.

## Rules for fixing failures

When a validation test fails, any change to the engine must:

- come from a published mechanism, not from the failing result itself;
- be re-checked against ALL tests, so that one fix doesn't break the others;
- be logged here.

A test that was failed and then fixed moves to the calibration side for honesty: it no
longer counts as an independent prediction.

## Change log

### 2026-10-05 -- first run (results kept in results/validation_run1.md)

AI mode failed all 8 tests. That was expected: undamaged, it never forgets.

Brain mode passed C1, C2 and V2, and failed C3, V1, V3, V4 and V5. Causes and fixes, each
taken from published work and not from the failing number:

- **C3 testing effect.** Tests happened while recall was easy, so they added almost nothing.
  Fix: every study or successful retrieval lays down a new trace (multiple trace theory,
  Nadel & Moscovitch 1997), and retrieval traces weigh more than re-study traces
  (Bjork 1975). The hippocampal strength is the sum of decaying traces.
- **V1 sleep.** The link faded with clock time, so a night counted like a day. Fix: forgetting
  happens mostly through waking experience, so time asleep counts only 10%
  (Jenkins & Dallenbach 1924; Ellenbogen et al. 2006).
- **V4 errorless.** The engine always chose the most recent answer, even when damaged. Fix:
  memory for the order of events depends on the hippocampus (Fortin, Agster & Eichenbaum
  2002). With damage d, a share d of choices go to the *stronger* answer instead of the
  newer one, and retrieving an answer strengthens it, even when it is wrong. The
  protocol was also made faithful to the original: 3 learning trials, where the errorful
  learner answers before being told (Baddeley & Wilson 1994).
- **V5 emotion.** Fix: emotional memories are forgotten more slowly, through amygdala
  binding (Yonelinas & Ritchey 2015). The decay exponent is scaled by (1 − 0.6·emotion).
- **V3 spaced retrieval.** No separate fix. It is re-tested after the C3 fix, but because it
  was seen failing, it is no longer counted as an independent prediction.
- **V2 pass rule.** "Strictly increasing" failed in AI mode only because two bars tied at
  1.00 (ceiling). The rule becomes "never decreasing, and the last higher than the first".
  This change doesn't affect brain mode, which passed either way.

Tests that were failed and then fixed (C3, V1, V3, V4, V5) now count as **calibration**.

**New untouched validation tests, added BEFORE the fixes are run:**

- **V6 spacing sweet spot** (Cepeda et al. 2008, *Psychological Science* 19:1095). For a
  10-day test delay, the gap between two study sessions has an optimum. It is not the
  shortest or the longest gap, and lies roughly at 10–30% of the delay.
- **V7 quiet rest** (Dewar et al. 2012, *Psychological Science*; Dewar, Della Sala & Cowan
  in amnesia). Quiet rest right after learning beats a busy interval (learning other items),
  measured 7 days later, with a larger benefit when memory is impaired.

Honest prediction: **V7 will fail**. The sleep fix makes forgetting depend on time asleep
vs awake, not on how busy waking time is, so nothing in the engine yet makes busy waking
worse than rest.

### 2026-10-05 -- second run (results/validation_run2.md)

Brain mode now passes C1, V1, V2 and V5, and fails C2, C3, V3, V4, V6 and V7.

- **C2 and C3 failed through a ceiling I introduced.** Summing traces without a limit made
  three or four repetitions give 100% recall in every condition. Fix: each trace is an
  **independent chance** of recall, `h = 1 − Π(1 − f_k)`, so more traces help with
  diminishing returns.
- **V7 failed, as predicted beforehand.** Fix: a newly formed trace is fragile for about an
  hour. Each new memory encoded in that window weakens it by ψ (retroactive interference by
  new learning; Wixted 2004; Dewar et al.). Its vulnerability grows with damage,
  ψ·(1 + 2d), because consolidation is slower when the hippocampus is impaired. The factor 2
  is an **assumption**, not a measured value. V7 therefore becomes calibration.
- **V6 and V4.** Both had the right direction but were too weak to pass (V6's best gap was
  0.5–1 day vs ~2 expected). I saw these numbers before the fix above, so **V6 is no longer
  an untouched prediction**. It is reported before and after. No change targets V6 or V4.

### 2026-10-05 -- third run (final for now; results/validation.md)

- Passing: C1, C2, C3, V1, V2, V5.
- V3 passes on the replication rule declared before running it: an effect in the predicted
  direction but under 2 SE gets one replication with 2,000 new item IDs, reported either way.
  V3 was the only test that qualified.
- Not passing: V4 (the opposite direction), V6 (optimum too short) and V7 (impaired benefit
  larger only in relative terms). These are reported as they are, with no further tuning.

### 2026-10-06 -- round 4: two principled fixes + two new untouched tests (written BEFORE running)

**New untouched tests:**

- **V8 equal vs expanding retrieval practice** (Karpicke & Roediger 2007, *JEP:LMC*
  33:704). Three practice tests without feedback, either expanding (at 1, 6 and 15 minutes)
  or equally spaced (at 5, 10 and 15 minutes). Expanding should be as good or better 10
  minutes later; **equal should be better 2 days later**. The main prediction is the
  2-day result.
- **V9 priming survives amnesia** (Graf, Squire & Mandler 1984, *JEP:LMC* 10:164).
  Memory-impaired learners are much worse at cued recall but **normal at word completion**
  (saying the first answer that comes to mind). This is close to fix (b) below, so it counts
  as a *weak* check, not strong evidence.

**Fixes:**

- **(a) Deficient processing** (Hintzman 1974; Mozer et al. 2009). A new trace laid down while
  the memory is still fresh is weaker: weight w·(1 − λ·h_now), with λ = 0.8. It applies to
  study and to retrieval, because effortful retrieval helps more (retrieval effort).
- **(b) An implicit fluency system**, spared by damage (Baddeley & Wilson 1994; Graf et al.
  1984):
  - every time an answer is perceived it gains fluency 1; every time it is *produced*
    (guessed or retrieved) it gains 2, following the generation effect (Slamecka & Graf 1978);
  - fluency fades with a lifetime of 0.1 day (~2.4 h), because priming fades within about
    2 hours (Graf et al.);
  - when the order of events is lost (damage), the **most fluent** recallable answer wins;
  - when nothing is consciously recalled, the most fluent answer is said if its fluency is
    at least 0.5, which is how memory-impaired people complete cues.

Honest predictions for the fixes:

- **V6 sweet spot:** the best gap should move later.
- **V4 errorless:** with a single guess per item and a test one day later, priming will have
  faded, so the fix may **not** change V4. If so, V4 stays a disagreement.
- **The other tests must not break.**

### Round 4 also: consistency

The damage (step 7) and repair (step 8) experiments ran on AI mode. They are re-run in brain
mode, and every difference is reported.

### 2026-10-06 -- round 4 results (results/validation.md; previous: validation_run3.md)

- **Now passing:** C1, C2, V1, V2, V5, V6 (fixed: the best gap is 1 day, 10% of the delay),
  V9 (a weak check), and V3 on the declared replication (2,000 new items: 0.228 > 0.174 >
  0.154).
- **New untouched prediction V8 failed:** equal and expanding practice are identical at 2
  days (0.72 vs 0.72).
- **A side effect:** C3's 5-minute part flipped slightly (restudy 0.97 vs test 1.00), because
  re-study now counts as new learning that interferes with fragile traces. The 7-day testing
  effect holds (0.59 vs 0.47).
- **V4 still fails:** errorful is better for both groups, with the impaired gap only +0.03.
- **V7 unchanged.**

**Conclusion.** Each added mechanism fixes one finding and shifts others. That is the usual
sign that an abstract model is near its limit. No further tuning was done. The next step for
realism is a more mechanistic (neural-level) model whose behaviour can be compared with this
one; see the README.
