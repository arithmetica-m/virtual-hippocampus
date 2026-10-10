# Neural prototype: the same architecture built from artificial neurons (written BEFORE building)

## Why

The engine summarises the hippocampus and cortex with equations, and some numbers in it were
assumed: the interference cost ι and the consolidation rate κ. Validation round 4 showed the
limit of that approach: each new rule fixes one finding and shifts another. A neural version
asks whether these behaviours **emerge** from networks of simple neurons. It is only kept
if it delivers **functions the current engine lacks**, each with a measurable test.

## Architecture (complementary learning systems; McClelland, McNaughton & O'Reilly 1995)

- **Input (entorhinal cortex).** Each memory is a pattern over N_in units: a cue part (what
  you are reminded by) plus a content part (what you remember).
- **Dentate gyrus.** A fixed random projection into a larger layer, keeping only the top k%
  most active units (k-winners-take-all). Similar inputs become dissimilar codes: pattern
  separation (Yassa & Stark 2011).
- **CA3.** A recurrent attractor network. Each memory is stored in **one exposure** with a
  Hebbian (covariance) rule. Recall repeatedly updates the activity until it settles, so a
  partial cue is completed to the whole stored pattern (pattern completion; Hopfield 1982;
  Marr 1971).
- **Back-projection (CA3 → output).** A one-shot Hebbian mapping from the CA3 code back to the
  full input pattern, so recall yields content.
- **Cortex.** A slow network trained only by **replay**: each night CA3 reactivates stored
  memories, and the cortex takes small error-correcting learning steps (delta rule) from cue to
  content. Its learning rate η is the neural counterpart of κ.
- **Recall.** Both routes are tried, and the answer is the stored item closest to the output.
- **Damage.** Removing a fraction of CA3 units and their synapses (Alzheimer's affects the
  entorhinal cortex and hippocampus early).

## Functional requirements (each part must earn its place)

- **F1 partial-cue recall.** When 30–60% of the cue is missing or wrong, CA3 recall must beat
  exact-key lookup (the current engine) by a wide margin. It is also compared with plain
  nearest-neighbour search over stored cues (the RAG-like baseline). The prediction, honestly:
  nearest-neighbour is strong at this, so CA3 may only match it. CA3's real advantage should
  appear in F2.
- **F2 graceful degradation.** As stored units are destroyed, the distributed store should
  lose accuracy *gradually*. A one-memory-one-place store (the engine, RAG) loses exactly the
  memories that were hit. The measure is accuracy vs fraction of units lost.
- **F3 pattern separation.** On pairs of very similar memories, with the dentate gyrus vs
  without it (CA3 fed the raw input), the dentate gyrus must reduce confusions between
  similar memories.
- **F4 emergent Ribot gradient.** After CA3 is lesioned, older memories (cortex trained by
  more nights of replay) must survive better. No consolidation rate is hand-set: it comes
  from η and replay.
- **F5 emergent cost of fast learning.** As η rises, old cortical memories must start being
  overwritten by new learning (catastrophic interference) with no interference parameter.
  The question is whether a tipping point appears, as in step 7b.

**Rule.** A part that fails its requirement is reported and removed (or redesigned with a
logged reason). The prototype is judged first on F2, F4 and F5, because these are the
functions and emergent behaviours the equation engine can't provide.

## Scope

- Simplified neurons (activity levels, not spikes); numpy only.
- Memories are random binary patterns, so that capacity, overlap and damage can be measured
  exactly.
- Connecting it to language (Gemini) and to the life simulations comes later, only if
  F1–F5 hold.
