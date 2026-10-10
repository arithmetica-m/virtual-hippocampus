# Neural prototype -- functions and emergent behaviour

Requirements fixed beforehand: docs/neural_plan.md. CA3: 1,000 neurons, 3% active.

## F1 recall from a damaged cue (300 memories stored)

| cue damage | CA3 attractor | exact lookup (engine) | nearest neighbour (RAG-like) |
|---|---|---|---|
| 0% missing | 1.00 | 1.00 | 1.00 |
| 30% missing | 1.00 | 0.00 | 1.00 |
| 30% replaced by wrong bits | 0.90 | 0.00 | 1.00 |
| 50% missing | 0.99 | 0.00 | 1.00 |
| 50% replaced by wrong bits | 0.40 | 0.00 | 1.00 |
| 70% missing | 0.85 | 0.00 | 1.00 |
| 70% replaced by wrong bits | 0.05 | 0.00 | 0.32 |

## F2 losing storage (300 memories stored)

| fraction destroyed | CA3 (neurons killed) | one memory per slot (engine) | nearest-neighbour store (records lost) |
|---|---|---|---|
| 0.00 | 1.00 | 1.00 | 1.00 |
| 0.10 | 0.99 | 0.90 | 0.89 |
| 0.30 | 0.95 | 0.70 | 0.67 |
| 0.50 | 0.79 | 0.50 | 0.51 |
| 0.70 | 0.22 | 0.30 | 0.26 |
| 0.85 | 0.04 | 0.15 | 0.14 |

## F3 telling similar memories apart (100 pairs sharing 80% of their active units)

| | correct | recalled its look-alike |
|---|---|---|
| with dentate gyrus (sparse, expanded code) | 0.85 | 0.14 |
| without (CA3 gets the raw input pattern) | 0.53 | 0.47 |

## F4 Ribot gradient from replay alone (40 days, 8 memories/day, then CA3 lesioned)

- CA3 lesion 100%: 0-5 days: 0.00, 5-10 days: 0.15, 10-20 days: 0.55, 20-30 days: 0.86, 30-40 days: 0.99
- CA3 lesion 70%: 0-5 days: 0.12, 5-10 days: 0.10, 10-20 days: 0.47, 20-30 days: 0.82, 30-40 days: 0.99

## F5 cortical learning rate (full CA3 lesion; cortex only)

| eta | old memories (20-40 days) | recent (0-10 days) | all |
|---|---|---|---|
| 0.005 | 0.74 | 0.00 | 0.41 |
| 0.02 | 0.88 | 0.03 | 0.52 |
| 0.05 | 0.93 | 0.07 | 0.62 |
| 0.2 | 0.98 | 0.34 | 0.77 |
| 0.5 | 0.99 | 0.50 | 0.83 |
| 1.0 | 0.95 | 0.50 | 0.81 |

## Verdicts (against docs/neural_plan.md)

| | requirement | result |
|---|---|---|
| F1 | partial-cue recall beats the engine's exact lookup | ✅ vs the engine (it fails every damaged cue). ❌ vs nearest-neighbour search, which matches or beats CA3, as predicted beforehand. CA3 is strong with **missing** cue parts (0.85 even with 70% missing) and weak with **wrong** ones (0.40 at 50% wrong) |
| F2 | graceful degradation as storage is destroyed | ✅ **up to 50% loss** (0.79 vs 0.50 for one-memory-per-slot storage), **then a sharp collapse** (0.22 at 70%, below slot storage) |
| F3 | the dentate gyrus prevents mixing up similar memories | ✅ correct 0.85 vs 0.53; look-alike confusions 0.14 vs 0.47 |
| F4 | Ribot gradient emerges from replay, with no hand-set consolidation rate | ✅ after a full CA3 lesion: 0.00 (0–5 days) → 0.15 → 0.55 → 0.86 → 0.99 (30–40 days) |
| F5 | a cost of fast cortical learning emerges | ❌ **mostly not.** Faster learning is better up to η = 0.5; only at η = 1.0 do old memories dip slightly (0.99 → 0.95). There is no tipping point. |

**What F5 means.**

- Nightly replay here is **interleaved**: old memories are replayed alongside new ones.
  Interleaving is the complementary-learning-systems solution to catastrophic interference
  (McClelland et al. 1995), so the cortex network is protected and fast learning costs little.
- The step-7b tipping point therefore came from the **assumed** interference formula, not from
  anything that emerges in this network. That is a real correction to step 7b: the
  squared-step cost overstates interference when replay is interleaved. The neural model
  predicts that fast consolidation should only be dangerous when replay is **not**
  interleaved, a testable refinement.

**What F2 means.** Distributed storage holds up well through moderate neuron loss and then
fails quickly. In very mild Alzheimer's disease, a large share of layer-II entorhinal neurons
is already lost (Gómez-Isla et al. 1996, *J Neurosci* 16:4491). A memory system that copes
until much of it is gone and then fails fast is *consistent* with symptoms appearing late.
That is consistency, not proof.

**What emerged without being programmed:**

- a capacity limit (recall falls from 100% to 76% between 300 and 600 memories);
- the Ribot gradient;
- the advantage of pattern separation;
- graceful-then-sudden degradation.

**What did not:** the fast-learning tipping point.
