# Architecture: where every part came from

This page traces each structure in the code back to the research that inspired it. For each one it also gives the test that checks the behaviour and what it measurably contributed. The research itself (findings, sources, limits) is in [neuroscience.md](neuroscience.md).

## The whole system at a glance

```
 what the person says ──▶ READER ─────────────▶ ENCODING ─────────────▶ STORAGE ──────────────▶ RECALL
 (natural sentences)     (language → memory)    (how strongly?)                                  (answering)
                          │                      │                       │                        │
                          │ pretrained meaning   │ emotional tag         │ episodic buffer        │ current belief
                          │ + trained classifiers│ ("amygdala")          │ ("hippocampus")        │ history ("as of day d")
                          │                      │ remember-request tag  │   ▼ nightly            │ context via links
                          │                      │ retroactive capture   │ semantic beliefs       │ conclusions (gist)
                          │                      │ (tag & capture)       │ ("neocortex")          │
                          ▼                      ▼                       │   change detection     ▼
                    perception/encoding    amygdala modulation           │   reconsolidation   retrieved context
                    (engineering, not      of consolidation              │   gist / summaries  (Howard & Kahana)
                     a brain claim)        (McGaugh)                     ▼
                                                                  FORGETTING under a budget: the weakest go first,
                                                                  strength = tag − decay·ln(age)  (ACT-R + tagging)
```

## Structure by structure

| Code structure | Brain structure / theory | Finding it copies | Source | Test that checks it | Measured effect |
|---|---|---|---|---|---|
| `AdaptiveMemory.buffer` + nightly `sleep()` | hippocampus holds new experiences; consolidated offline | complementary learning systems: fast episodic learning, slow cortical integration | McClelland, McNaughton & O'Reilly 1995; Kumaran et al. 2016 | `test_triage_keeps_emotional_and_requested_moments` | v1 keeps history at 128 items against Log's 312 |
| `Topic` (belief + `history`) | neocortex: semantic knowledge | semantic memory keeps general knowledge, including how it changed | Tulving 1972; McClelland et al. 1995 | `test_confirmed_change_wins_despite_30_old_repetitions` | 99% accuracy about the past (unlimited budget) |
| `_update_changepoint` (Bayesian change detection) | inference about hidden causes | a new experience updates an old memory or creates a new one, depending on inferred cause | Gershman, Monfils, Norman & Niv 2017 | `test_one_blip_does_not_flip_the_belief` | out-of-date 9.9% → 4.4%; fooled 1.5% → 0.2% |
| `Topic.n_changes` → hazard rate | anterior cingulate cortex tracks volatility | people learn how changeable things are and adjust their learning rate | Behrens et al. 2007 | `test_volatility_is_learned` | "how settled is she?" 66% → 97% |
| `_reconsolidate` | reconsolidation | a reactivated memory becomes editable, and a prediction error is needed | Nader et al. 2000; Sevenster et al. 2013 | `test_retraction_restores_previous_belief` | small (−0.001 when switched off); retractions are rare |
| `Trace.tag` from emotion + request | amygdala modulates consolidation | emotional arousal strengthens storage of an experience | McGaugh 2004 | `test_budget_evicts_the_weak_not_the_old` | **biggest contributor**: −0.123 overall when switched off; important recall 54% → 99.5% |
| `_strength` = tag − d·ln(age) | forgetting curve | memory strength follows a power law of time | Anderson & Schooler 1991 | `test_actr_equation` | protects what matters while letting trivia fade |
| `triage` in `sleep()` | sleep-dependent memory triage | sleep selectively keeps emotional and relevant memories | Stickgold & Walker 2013 | `test_triage_keeps_emotional_and_requested_moments` | **not supported here**: no effect once forgetting is strength-based |
| `_capture` + `Trace.links` | synaptic tagging and capture; retroactive strengthening | a strong event stabilises weak memories near it in time, before and after | Frey & Morris 1997; Dunsmoor et al. 2015 | `test_emotional_moment_rescues_its_neighbours_both_directions` | context recall 34% → 65% (budget 60) |
| context answering through links | retrieved-context theory | recalling a memory brings back its temporal and emotional context | Howard & Kahana 2002; Talmi, Lohnas & Daw 2019 | `test_recalling_the_anchor_brings_back_context` | as above |
| `Topic.gist` (v5) | memory transformation | details fade into gist-like, semantic versions | Winocur & Moscovitch 2011 | `test_transformation_keeps_the_gist_when_details_are_forgotten` | "what she considered" +0.03 to +0.08; costs space at budget 30 |
| `_tag` with `learn_need` (learned cue weights) | dopamine-dependent "adaptive memory"; rational analysis | memory favours what is likely to be needed, learned from experience | Anderson & Schooler 1991; Shohamy & Adcock 2010 | `test_learns_which_cues_predict_being_asked` | see results/step5.md |
| `Trace.last_used` / `Topic.last_used` | testing effect | retrieval strengthens retention | Roediger & Karpicke 2006 | `test_retrieval_refreshes_a_memory` | see results/step5.md |
| `_eps` with `learn_noise` | acetylcholine ~ expected uncertainty | neuromodulators set how fast memory updates, and how much to trust cues | Doya 2002; Yu & Dayan 2005 | `test_learns_how_noisy_a_person_is` | noisy talker: fooled 1.9% → 0.3% |
| `explicit_change` → `explicit_h` | noradrenaline ~ unexpected uncertainty | a signalled change resets expectations fast | Yu & Dayan 2005; Nassar 2010 | `test_explicit_change_counts_after_one_statement` | example: right on the day after the switch |
| `recovery`, `Topic.why`, `previous` | extinction ≠ erasure | old learning returns (spontaneous recovery, renewal) | Bouton 2004; Rescorla 2004 | `test_long_held_belief_comes_back_more_easily` | neutral on simulated lives (no relapses there) |
| `tenure` | rational analysis of memory | need ∝ how long a period lasted | Anderson & Schooler 1991 | `test_long_held_belief_outlasts_a_brief_one_under_a_budget` | see results/step6e.md |
| memory budget | *none*: an engineering constraint | long-term memory has no known fixed capacity; only working memory is small | Cowan 2001 | `test_budget_is_enforced` | — |
| `Reader` (+ meaning vectors) | *none*: perception is engineered here | — | pretrained model: all-MiniLM-L6-v2 | `reader_accuracy` on unseen phrasings | see results/step6.md |

## An emergent effect nobody programmed

With emotional tagging but no retroactive capture (v3), the engine kept emotional moments and lost what surrounded them: context recall fell to 7% in the untuned run. People show the same pattern, the **emotion-induced memory trade-off** (Kensinger 2009). Adding tagging and capture (v4) restores the context, and the trade-off curve shows it can't be restored for free when space is tight.

## What is borrowed and what isn't

**Borrowed:** the *computational principles*, i.e. what gets stored, when, how strongly, how beliefs change, what gets forgotten.

**Not borrowed:** the biology. Records and tables aren't neurons, and "hippocampus" and "neocortex" name *roles*, not anatomy.

**Engineered, with no brain claim:** the reader and the memory budget.
