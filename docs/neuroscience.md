# From brain research to memory design

Every mechanism in the Adaptive Memory Engine comes from an established research finding, not an isolated article. For each mechanism, this document gives five things:
1. **the finding**, with its source;
2. **what it means**, in plain words;
3. **how it's translated** into the engine;
4. **the testable prediction**: what should improve, and on which score;
5. **the limits** of the analogy.

Each mechanism is added in its own version and later switched off one at a time (ablation), so every claim below can fail.

---

## 1. Two memory systems: complementary learning systems

**Finding.** The brain uses two complementary learning systems:
- **The hippocampus** records specific experiences quickly, after a single exposure.
- **The neocortex** learns slowly, extracting general structure across many experiences.

New experiences are held by the hippocampus and gradually integrated into the cortex, much of it offline during sleep. Fast learning in a single system would overwrite old knowledge ("catastrophic interference"); two systems avoid that.

**Sources.**
- McClelland, McNaughton & O'Reilly (1995), *Psychological Review* 102(3):419–457.
- Kumaran, Hassabis & McClelland (2016), "What learning systems do intelligent agents need? Complementary learning systems theory updated", *Trends in Cognitive Sciences* 20(7):512–534.

**In plain words.** A notebook for today (fast, detailed), and a slowly updated encyclopedia of the person (general, lasting).

**Translation.**
- An **episodic buffer** stores each statement and event as a trace.
- A **semantic store** holds one belief record per topic, with its *history* of past values.
- A nightly **consolidation** step moves the day's traces into long-term storage.

**Prediction.** Keeping history as compact belief records (instead of every raw statement) gives high `past_acc` at a much smaller `mean_size` than Log.

**Limits.** The real hippocampus and cortex are distributed neural networks, not two tables. This copies their *division of labour*, not their mechanism.

---

## 2. Belief updating as change detection: latent causes, prediction error, volatility

**Finding 1: new memory or updated memory.** Whether new experience *updates* an old memory or creates a *new* one depends on inference about hidden causes. If new observations look like they come from the *same* cause, the old memory is modified. If they're too surprising, a *new* cause is inferred and a new memory is formed.
- Gershman, Monfils, Norman & Niv (2017), "The computational nature of memory modification", *eLife* 6:e23763.

**Finding 2: changeability sets the learning rate.** People estimate how **volatile** their environment is and set their learning rate to match: they update faster where things change often. This volatility estimate is tracked in the anterior cingulate cortex.
- Behrens, Woolrich, Walton & Rushworth (2007), *Nature Neuroscience* 10:1214–1221.

**In plain words.** When the person says something different, ask: "is this a real change, or a blip?" Answer it with evidence, not with how many times the old thing was repeated. Someone who has changed their mind before gets believed faster next time: the old memories are used to draw a conclusion about the person.

**Translation.** A small Bayesian change-point filter per topic. It's the textbook model of a hidden state that occasionally jumps:
- each topic keeps a probability for each value it might currently have;
- between statements, a *hazard* (the chance of a change) mixes in a probability of switching; this hazard is the topic's **volatility**, learned from how often that topic changed before;
- each statement is weighed by its likelihood, allowing that some statements are misleading;
- once the belief switches, the old value goes into history rather than being deleted.

**Prediction.** Fewer out-of-date answers than ACT-R, which suffers proactive interference because repetitions pile up, while staying less gullible than Log. This is the direct fix for ACT-R's measured weakness (10% stale).

**Limits.** People also change their minds for reasons they state explicitly ("I've decided…"). The simulation doesn't model those cues yet.

---

## 3. Reconsolidation: recalled memories become editable

**Finding 1.** A consolidated memory, when reactivated, becomes temporarily unstable and must be re-stored. During that window it can be changed or weakened.
- Nader, Schafe & LeDoux (2000), *Nature* 406:722–726.

**Finding 2.** In humans, destabilisation requires a **prediction error**: a mismatch between what the memory predicts and what happens.
- Sevenster, Beckers & Kindt (2013), "Prediction error governs pharmacologically induced amnesia for learned fear", *Science* 339:830–833.

**In plain words.** A memory can only be corrected when something surprising reopens it.

**Translation.** An explicit retraction ("forget what I said about…") is a prediction error for that topic. It reopens the belief and restores the state from before the surprising statement. A belief switch that isn't followed by confirmation gets reverted and removed from history.

**Prediction.** Lower `misled_rate`, and a cleaner history (`past_acc`).

---

## 4. Emotional tagging: the amygdala modulates consolidation

**Finding 1.** Emotional arousal activates the amygdala, which strengthens the *consolidation* of the experience in the hippocampus and cortex (via noradrenergic signalling). So emotionally arousing events are remembered better and longer.
- McGaugh (2004), *Annual Review of Neuroscience* 27:1–28.

**Finding 2.** Emotion tends to sharpen memory for the central part of an event, sometimes at the cost of peripheral details (the "emotion-induced memory trade-off").
- Kensinger (2009), "Remembering the details: effects of emotion", *Emotion Review* 1(2):99–113.

**Translation.** Each trace gets a **tag strength** at encoding, from its emotional intensity and from explicit "remember this" requests. The tag weights consolidation and protects the memory when space runs out.

**Prediction.** Under a budget, `important_recall` rises clearly above `trivial_recall`. No baseline achieves that: all four keep important and trivial moments about equally.

**Limits, and the trap.** Emotion isn't the same as truth. In the simulation, misleading outbursts are *emotional* too. The engine must not let emotion change what it *believes*, only how strongly it *keeps* an episode.

---

## 5. Sleep triage: selective consolidation during sleep

**Finding.** Sleep doesn't consolidate everything equally. It performs "memory triage": it preferentially keeps emotional memories and those expected to be relevant in future, and lets mundane ones fade. It also extracts general patterns.
- Stickgold & Walker (2013), "Sleep-dependent memory triage: evolving generalization through selective processing", *Nature Neuroscience* 16:139–145.
- Payne et al. (2008), *Psychological Science* 19(8):781–788 (sleep selectively preserves emotional elements of scenes).

**Finding, on why forgetting is useful.** Partial forgetting is adaptive. It reduces the pull of outdated information and prevents overfitting to specific events, which helps generalisation.
- Richards & Frankland (2017), "The persistence and transience of memory", *Neuron* 94(6):1071–1084.

**Translation.** A nightly consolidation pass decides which of the day's episodic traces enter long-term memory, ranked by tag strength. Weak traces are discarded.

**Prediction.** Better important recall per unit of memory. In other words, a better budget curve.

---

## 6. Emotion reaches backwards: retroactive strengthening and tagging

**Finding 1.** When something later becomes emotionally significant, related earlier memories that were neutral when stored are selectively strengthened too.
- Dunsmoor, Murty, Davachi & Phelps (2015), "Emotional learning selectively and retroactively strengthens memories for related events", *Nature* 520:345–348.

**Finding 2.** At the cellular level: a weak memory can be stabilised if a strong event occurs close in time ("synaptic tagging and capture").
- Frey & Morris (1997), *Nature* 385:533–536.
- In behaviour: Moncada & Viola (2007), *Journal of Neuroscience* 27(28):7476–7481.

**In plain words.** Your point exactly: an emotional moment pulls the ordinary things around it into long-term memory with it.

**Translation.** When a strongly tagged event is encoded, traces within a short time window around it get a share of its strength and a **link** to it.

---

## 7. Remembering one thing brings back its context: retrieved-context models

**Finding 1.** Memories are bound to a slowly drifting "temporal context". Retrieving one memory reinstates its context, which cues memories that were experienced nearby (the contiguity effect).
- Howard & Kahana (2002), "A distributed representation of temporal context", *Journal of Mathematical Psychology* 46(3):269–299.

**Finding 2.** The emotional version of this model (eCMR) treats emotion as part of that context. It explains why emotional memories are advantaged, especially after a delay, and how they cue one another.
- Talmi, Lohnas & Daw (2019), "A retrieved context model of the emotional modulation of memory", *Psychological Review* 126(4):455–485.

**Translation.** Links created by mechanism 6 let an emotional memory act as an **anchor**: recalling it can bring back its linked neighbours.

**Prediction, and how it's measured honestly.** A new, separate score, `context_recall`: "what else happened around that important moment?". It's reported on its own and **not** added to the overall score, because we chose to ask those questions. Folding it in would reward the mechanism by construction.

---

## 8. Transformation: details fade, gist remains

**Finding.** Over time, detailed episodic memories are transformed into more schematic, "gist-like" semantic versions. Details fade; the meaning remains.
- Winocur & Moscovitch (2011), "Memory transformation and systems consolidation", *Journal of the International Neuropsychological Society* 17(5):766–780.

**Translation (v5).** When space is needed, a topic's old history is folded into one compact summary ("considered architecture, medicine"). Together with the confirmed-change count from mechanism 2, this answers "how settled is it?" and "what has she considered?".

**Result.** The confirmed-change count (volatility) gives the biggest gain, at almost no cost. Folding details into a summary improves "what she considered", but under a tight item budget it costs space: one old detail becomes one summary. Transformation pays when many similar details compress into one, which is the case for repeated events. Testing that is proposed follow-up work.

---

## 9. Forgetting curve and spacing: the baseline we build on

**Finding.** Memory strength reflects how often, and how recently, something was encountered. It follows a power law that mirrors how often information is needed in the real world.
- Anderson & Schooler (1991), "Reflections of the environment in memory", *Psychological Science* 2(6):396–408.
- The spacing effect in the same framework: Pavlik & Anderson (2005), *Cognitive Science* 29(4):559–586.

**Use.** ACT-R is the strongest baseline (step 3). Its activation equation is reused *inside* the engine for strength, and extended by tagging (mechanisms 4–6).

---

## 10. Learning over time: the brain tunes its own memory

Steps 1–4 fix the engine's settings in advance. Brains don't work that way. They keep adjusting what they store, and how much they trust new evidence, from experience. Step 5 copies three findings.

**10a. Memory tracks what is likely to be needed (rational analysis).**
- **Finding.** How strongly something is remembered mirrors how likely it is to be needed again, as estimated from past experience (Anderson & Schooler 1991).
- **Finding.** Dopamine, which signals motivationally important events, modulates the hippocampus. It biases memory toward what matters for future behaviour ("adaptive memory"; Shohamy & Adcock 2010, *Trends in Cognitive Sciences* 14(10):464–472).
- **Translation.** Every question the person asks is evidence of what gets needed. The engine updates, online, how much each cue (emotion, "remember this") predicts a memory being asked about later. It starts from the built-in rule, like an inborn amygdala response, and shifts only as evidence accumulates.
- **What testing showed.** Three things had to be fixed before this worked:
  - it must learn *which cues* matter, not the overall rate, because a 1-to-1 comparison of asked and not-asked memories makes half of them look needed;
  - it must re-rank events without inflating them against beliefs;
  - it must start from the built-in rule.

**10b. Retrieval strengthens memory (the testing effect).**
- **Finding.** Retrieving information strengthens long-term retention more than restudying it (Roediger & Karpicke 2006, *Psychological Science* 17:249–255).
- **Translation.** A memory that is asked about is refreshed. This applies to belief histories too, not only events: when only events were refreshed, they crowded out history.

**10c. Neuromodulators set how fast to update (expected uncertainty).**
- **Finding.** Acetylcholine appears to control how fast memory is updated (Doya 2002, *Neural Networks* 15:495–506). It is proposed to signal **expected uncertainty**, the known unreliability of cues, while noradrenaline signals **unexpected uncertainty**, sudden changes (Yu & Dayan 2005, *Neuron* 46(4):681–692).
- **Translation.**
  - The engine estimates how often *this person's* contradicting statements turn out to be blips (the ACh-like signal). That sets how much evidence a change needs.
  - Per-topic volatility, learned since v2, plays the NE-like role.

## 11. Changing your mind without erasing the past (step 6e)

**11a. A change you announce is a direct signal that the world changed.**
- **Finding.** Noradrenaline is proposed to signal **unexpected uncertainty**: evidence that the situation itself has changed, as opposed to ordinary noise. That signal makes learning drop old expectations quickly (Yu & Dayan 2005, *Neuron* 46(4):681–692). In change-point tasks, people raise their learning rate sharply when a change is likely (Nassar et al. 2010, *Journal of Neuroscience* 30(37):12366–12378).
- **Translation.**
  - When someone *says* the old value no longer holds ("…instead of medicine", "I changed my mind"), the reader flags it.
  - For that one statement, the engine sets the chance that a change happened to `explicit_h` = 0.9.
  - So one clear statement is enough to switch the belief.
  - An offhand remark with no such signal still has to be confirmed. That caution is what protects against things the person later takes back.

**11b. An old belief that was replaced is suppressed, not erased.**
- **Finding.** After extinction, the original learning is still there and can come back:
  - with time (*spontaneous recovery*; Rescorla 2004, *Learning & Memory* 11:501–509);
  - in the old context (*renewal*; Bouton 2004, *Learning & Memory* 11:485–494).
  
  Extinction adds new, context-dependent learning on top of the old learning; it doesn't delete it.
- **Translation (`recovery`).**
  - When a belief changes, the engine doesn't treat every value as equally likely to be the new one. Part of the probability goes *back* to values the person held for a long time, in proportion to how long they held them.
  - So a single hint that medicine is back is taken more seriously than a hint about something they never wanted.
  - The engine also keeps the reason they gave for each change (`Topic.why`) and can answer "what was it before?" (`previous`).

**11c. Long-held beliefs are kept longer.**
- **Finding.** Memory's forgetting tracks how likely an item is to be needed again (Anderson & Schooler 1991, *Psychological Science* 2:396–408). A question about "back then" lands on a period with probability proportional to how long that period lasted.
- **Translation (`tenure`).** A superseded belief's strength gets a bonus of `tenure × ln(1 + days held / 30)`, so two years of wanting medicine outlasts a two-day whim.
- **What testing showed.** See results/step6e.md, on 100 held-out simulated lives:
  - At a budget of 30, memory of past beliefs rises sharply, and "what have I considered?" improves too.
  - The price is that space shifts away from one-off events.
  - At a budget of 60, there is space for both, and the effect is small but positive.
  - `recovery` neither helps nor hurts there. This is expected, because the simulated people never go back to an old value more often than chance. It is tested on text instead.

## 12. Systems consolidation, and what damage reveals (step 7)

- **Finding.** A memory first depends on the hippocampus. Repeated replay gradually
  establishes it in the cortex, over weeks to years. After damage to the medial temporal lobe,
  recent memories are impaired and remote ones spared: the temporal gradient of retrograde
  amnesia, Ribot's law (Ribot 1881; network model: Alvarez & Squire 1994, *PNAS*
  91:7041–7045). Alzheimer's disease affects the hippocampus early and often shows such a
  gradient, though in many studies it is shallow. Autobiographical memory in Alzheimer's
  also depends on how often a memory has been retrieved.
- **A competing theory.** Multiple trace theory holds that detailed episodic memories always
  need the hippocampus, and that each retrieval lays down a new trace (Nadel & Moscovitch
  1997, *Current Opinion in Neurobiology* 7:217–227). The engine currently implements the
  standard consolidation view. A switch for the multiple-trace view is a planned comparison.
- **Translation.**
  - Every memory has a hippocampal link and a slowly built cortical copy.
  - Damage weakens the link and slows replay.
  - Recall needs link + copy to reach the memory's robustness.
  - Retrieval counts as a replay; emotional memories are replayed more.
- **What testing showed** (results/step7_damage.md; predictions fixed beforehand in
  docs/damage_repair_plan.md):
  - the gradient, "stuck in the past" beliefs, emotional sparing and a small
    retrieval-frequency effect all appear;
  - instant consolidation and unprotected storage do not produce these patterns.
- **Open problem it exposed.** Slow consolidation makes the engine *less* damage-robust,
  because the engine has no cost for fast cortical learning. In the brain that cost is
  catastrophic interference (McClelland, McNaughton & O'Reilly 1995). Modelling it is the
  next step.

## What the brain does *not* justify

- **The memory budget.** There's no known fixed capacity for long-term memory; only working memory is small (Cowan 2001, *Behavioral and Brain Sciences* 24:87–114). The budget is an engineering constraint (context-window size, cost, distraction), not a neuroscience claim.
- **Symbolic storage.** The engine stores discrete records, whereas the brain stores distributed patterns. The claim is that the *computational principles* transfer, not the biology.

## Build order

| Version | Adds | Mechanisms |
|---|---|---|
| v1 | two memory systems plus nightly consolidation, latest statement wins | 1 |
| v2 | change detection with learned volatility, plus reconsolidation | 2, 3 |
| v3 | emotional tagging plus sleep triage | 4, 5 |
| v4 | retroactive tagging plus context retrieval (plus the `context_recall` score) | 6, 7 |
| v5 | gist and conclusions from history (built; see README for results) | 8 |
| 6e | announced changes count at once; old beliefs kept, can return, with reasons | 11 |
| 7 | gradual systems consolidation; damage experiments | 12 |
