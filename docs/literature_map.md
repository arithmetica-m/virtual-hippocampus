# Phase 2: literature map (2026-10-11)

**Caution on sources.** Most entries were read at the level of the abstract page or search
summaries, not the full paper. Each needs its full text checked before it is cited in a
report. The 2026 preprints are recent and may not be peer-reviewed.

## The question this project is narrowing to

> When an AI cannot keep everything, how can it predict which parts of its experience will
> matter later, and how far is it from the best possible?

## Closest existing work

| Work | What it does | Signals used to decide what to keep | Evaluated on | Oracle / ceiling | How it relates to this project |
|---|---|---|---|---|---|
| **Chen & Cheng 2026**, "Learning What to Remember: A Cognitively Grounded Multi-Factor Value Model" (arXiv 2606.12945) | One learned score controls encoding depth, forgetting and retrieval | Seven interpretable factors: emotional intensity, goal relevance, value alignment, self/user relevance, task utility, reliability, usage history. Weights learned (gradient-free). Recency only as a baseline | LongMemEval (479 cases) + a synthetic task; CPU only, no API calls; open-source | No explicit bound; warns that scoring against the test question inflates results, and uses a "blind" regime | **The closest.** Same idea as our emotional tagging + learned need weights. Reports gold-evidence retention 0.770 (learned) vs 0.657 (uniform) vs 0.368 (recency). Its factor list does **not** include surprise / belief change, explicit "remember this", repetition or how long a belief was held |
| **Kang et al. 2026**, OSL-MR, "Observability-Safe Memory Retention via Constrained Optimization" (arXiv 2606.10616) | Retention as constrained optimisation with delayed costs (missing, re-acquiring, stale information) | A learned evidence predictor trained on which evidence was actually needed; a hand-built mixed score as prior | LoCoMo, LongMemEval | Proves the multi-step problem NP-hard; compares with the dynamic-programming optimum on small instances | Formalises exactly our "best possible" problem, and shows the exact optimum is intractable in general. Our audit's caution about oracle assumptions is confirmed |
| **Lia & Mazumder 2026**, LRE, "Learning What Not to Forget" (arXiv 2606.20954) | A tiny learned scorer decides which history units to keep verbatim | Learned relevance; can train from the system's own behaviour | Agent tasks, LoCoMo | Compares with keeping the full history (93% of its accuracy) | Shows a very small learned predictor can work; "keep verbatim" rather than summarise |
| **Colaco & Lahjouji 2026**, "What to Keep, What to Forget: A Rate–Distortion View" (arXiv 2607.08032) | Survey/position: all memory compaction as one rate–distortion problem | — (argues recency / attention-based choices fail because the query is not yet known) | A small reference experiment; proposes a benchmark | A layer-agnostic lower bound | States our diagnosis as the field's open problem |
| **Zou et al. 2026**, DeMem (arXiv 2605.10870) | Memory should keep what matters for decisions, not descriptions; fixed number of slots | Splits a slot only when sharing it would cause a decision conflict | Synthetic + conversational benchmarks | A memory–distortion frontier; regret guarantees | A theory-first version of budgeted memory |
| **Wu & Huang 2026**, CrystalMem (arXiv 2608.00303) | Memories move between four fidelity levels as the byte budget shrinks and grows | "Advantage-weighted influence" | 7 environments, 17 methods | Proves keep-or-drop policies have a floor | This is the "multi-resolution storage" idea. Use and cite; do not claim |
| **Behrouz et al. 2025**, Titans (arXiv 2501.00663) | A neural memory that memorises surprising inputs at test time | Surprise (a gradient-based measure), inside the model's parameters | Language modelling, long-context tasks | — | Surprise as a write signal exists, but inside a network's weights, not an inspectable store |
| **Park et al. 2023**, Generative Agents | Retrieval score = recency + importance + relevance | Importance rated 1–10 by the model at write time; never updated | Simulated town | — | The standard "importance score" baseline |
| **Zhong et al. 2023**, MemoryBank | Forgetting by an Ebbinghaus curve, reinforced on recall | Time and recall | Dialogue | — | Human forgetting curve applied to AI memory already |
| **Mem0, Zep/Graphiti, Letta (MemGPT)** | Production memory layers: vector notes, a temporal knowledge graph of changing facts, agent-managed memory blocks | Mostly model-written notes; Zep tracks when facts become invalid | LoCoMo, LongMemEval (vendor-reported, disputed) | — | Zep's temporal graph covers "what changed and when", like our belief timeline |
| **Wu et al. 2024**, LongMemEval (ICLR 2025) | Benchmark: 500 questions; information extraction, multi-session reasoning, temporal reasoning, knowledge updates, abstention | — | Three versions: evidence-only ("oracle"), S (~40 sessions, ~115k tokens), M (~500 sessions). Marks which turns hold the answer. MIT licence | Direct context reading as reference | **The external test bed.** Its "has_answer" marks give exactly the labels needed to study what predicts future need |
| **Anderson & Schooler 1991**; **Nagy, Török & Orbán 2020** | Human memory as adapted to future need; forgetting as optimal lossy compression | Recency, frequency, spacing | Human data | — | The cognitive-science origin of the whole question (already in docs/neuroscience.md) |

## What is already done (so not ours to claim)

- Framing memory under a budget as an optimisation / rate–distortion problem.
- Learning which memories to keep from interpretable, cognitively inspired factors, including
  emotional intensity, and beating recency on LongMemEval.
- Comparing against an optimum on small instances; proving the general problem intractable.
- Multiple fidelity levels chosen by value per byte.
- Surprise as a signal for what to memorise.
- Human forgetting curves in AI memory.

## Where a gap may remain (to be confirmed by reading the full papers)

1. **Signals the closest work leaves out.** Chen & Cheng's seven factors do not include
   **belief change** (a statement that contradicts or updates what the system believed),
   **explicit "remember this" requests**, **repetition**, or **how long a belief was held**.
   These are exactly the signals this project's engine computes: change detection, take-backs,
   reasons, tenure.
2. **Belief updating under noise.** Telling a real change of mind from a passing remark, and a
   correction from a take-back, with the past kept recoverable. LongMemEval has a
   "knowledge update" category; how well retention policies handle it is a narrower question.
3. **What breaks first under damage.** The lesion / fault-injection lens (which memories are
   lost first when the store is damaged, and whether repair restores them) comes from
   neuroscience and is not the focus of the papers above. CrystalMem's "squeeze and recover"
   is the nearest.

## Candidate research question (precise, testable, on data we did not write)

> On LongMemEval, do **belief-change signals** (does this turn update or contradict what the
> system believed?), **explicit memory requests**, **repetition** and **belief tenure** predict
> which turns later hold an answer, **beyond** recency, frequency and emotional intensity?
> How much of the gap between a recency baseline and the hindsight ceiling do they close under a
> fixed memory budget?

Why this one:

- LongMemEval marks which turns contain each answer, so "was this turn needed later?" is a
  given label, written by other people.
- The closest paper runs on a CPU with no AI calls and is open-source, so the comparison can
  be run without quota limits.
- It tests the engine's own distinctive machinery, on someone else's data, against someone
  else's baseline.
- It can fail cleanly: if these signals add nothing beyond the published factors, that is a
  reportable result.

## Honest positioning

This field moved very fast in 2026. A brand-new *kind* of memory system is unlikely to come out
of this project. What it can offer is:

- a specific tested hypothesis on a public benchmark;
- an engine and method that are fully understood;
- the brain-damage lens;
- an honest record of what failed.
