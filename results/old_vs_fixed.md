# Original and corrected results (30 November 2026)

The original runs compared each stored memory with a different recall (a scoring bug). The
corrected runs recall once per cue. Circuits, seeds, levels, drug and disease rules and pass rules
are the same. The fix and rerun plan were committed (5daa5e5) before any corrected result existed.
As expected, D6 replay and activity during learning are identical in both runs.

| test | original (not valid) | corrected | what it can and cannot show |
|---|---|---|---|
| D1 scopolamine | partial | **pass** (4/5 levels) | New memories fall, old ones are spared. Learning or recall is not separated |
| D2 lorazepam | fail | **fail** (2/5) | New memories fall only at 0.7 and 0.9. Old memories are better at 4/5 levels, as predicted, but both parts hold at only 2/5 |
| D3 ketamine | partial | **pass** (4/5) | Same pattern, but at 0.9 old memories also fall (-0.46) |
| D4 donepezil + scopolamine | pass | pass | **Not evidence:** the two drugs cancel exactly by design |
| D5 placebo | pipeline check | pipeline check | **Not evidence** |
| D6 physostigmine in sleep | fail | **fail** | Replay did not fall. Lower recall after drugged sleep (-0.15 to -0.72 at 0.5-0.9) is not scored, and the awake half is built in |
| AD1a EC cell loss | partial | **partial** | Both memory types fall from 0.5. No clear order |
| AD1b weaker inhibition | partial | **partial** | Both memory types fall from 0.5. No clear order |
| AD2 levetiracetam | fail | **partial** (1/3) | Better only at 0.1. Activity rose, and the benefit is not shown to be specific to disease |

Baselines (right memory). Drug tests: old memories 0.83 -> 0.75, new memories 0.75 -> 0.90.
Disease tests: distinct 0.89 -> 0.81, similar 0.77 -> 0.82 (original -> corrected).

## Extra checks, made after seeing the corrected results (not scored)

- **D1 and D3 are not close calls on new memories.** At the levels that count, they fall by 5.0-9.3
  SE (scopolamine, 0.3-0.9) and by 2.1-14.9 SE (ketamine, 0.1-0.7; the 0.1 level is near the limit).
  Completeness falls too (scopolamine -0.06 to -0.09, ketamine -0.04 to -0.47). "Spared" only means
  no drop beyond 2 SE; it does not prove there was no harm.
- **Ketamine at 0.9:** new memories score 0.04, far below the 90% the model reached without
  learning in C1 (a different memory set, so only a rough guide). Lost learning alone is therefore
  an unlikely explanation. Recall on the drug may be affected too.
- **AD1:** the difference between the two drops exceeds 2 SE at 1 of 10 settings (EC loss 0.7,
  z = 2.03), with similar memories falling more. One borderline result in ten is not evidence of an
  order. The earlier claim that distinct memories fail first came from the bug and is withdrawn.
- **AD2 at 0.1:** +0.125 +/- 0.041 in the diseased circuit, but the benefit in disease minus the
  benefit in healthy circuits is +0.083 +/- 0.084, so it is not shown to be specific to disease.
  DG and CA3 activity rose (DG +0.0057, CA3 +0.0052 of cells), so "calming" did not cause the benefit.

## Limits

- These seeds had already been used, so this is a correction, not independent confirmation.
- There is no learning-off control, and the drug was on both while list 2 was learned and during
  all recall tests. These tests cannot say whether the drug affected learning, recall or both.
- List 1 reference codes were recorded without the drug and list 2 codes with it, so the two lists
  are not compared on equal terms.
- Some routes are part of the model's rules: acetylcholine gates learning (scopolamine), and the
  calcium learning rule depends on NMDA (ketamine). Harm to new learning is expected from these
  rules. The pattern across the two lists is the less obvious part.
- Scores are shares of memories within 12 simulated circuits. They do not predict effects in people.
