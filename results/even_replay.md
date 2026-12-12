# Does spreading replay evenly transfer more memories?

Circuits 173-184 (new; frozen hippocampus). Receiver setting unchanged from the receiver test (rate 0.01, gain 3.0). Rules: spec change log 2026-12-12, fixed before these circuits were recorded. Completeness of recall from half cues, hippocampus disconnected; differences paired by circuit, mean ± SE.

| Events | none | natural | even | perfect | even − natural |
|---|---|---|---|---|---|
| 400 | 0.154 | 0.405 | 0.388 | 0.512 | -0.017 ± 0.013 |
| 800 | 0.154 | 0.383 | 0.344 | 0.986 | -0.038 ± 0.016 |

- **Q0 Does the receiver result replicate on new circuits? yes.** Natural replay at 800 vs none: +0.228 ± 0.015 (needs ≥ +0.10 beyond 2 SE; was +0.232).
- **Q1 Does even replay transfer more overall? worse.** Even − natural at 800: -0.038 ± 0.016 (at 400: -0.017 ± 0.013, reported).
- **Q2 Who gains and who pays?** The 5 least-replayed memories per circuit: +0.085 ± 0.017 (gain); the 5 most-replayed: -0.162 ± 0.030 (lose).
- **Q3 Share of the improvement clean repetition gives, at 800:** natural 27%, even 23%.

Memories with fewer than 80 labelled bursts in the whole 60 s (their bursts were reused): 4.5 per circuit. A computational stand-in for the cortex; event counts are not nights.

## Checks made after seeing the result (not scored)

- **Bursts that replay rarely replayed memories are weaker copies.** Across circuits 173-184, a burst labelled with one of a circuit's 5 least-replayed memories activated on average 43% of that memory's strong CA3 cells, against 62% for the 5 most-replayed; its lead over the next-best memory was 0.10 against 0.21. So giving neglected memories more events mostly gave the receiver more blurred, mixed signals (many of them repeats, since these memories average fewer than 80 bursts in 60 s), while taking clean events away from the favoured memories.
- **What this means for the earlier explanation:** the receiver test found that memories replayed more gained more. Making replay even did not raise transfer, so the uneven *number* of replays is not, by itself, what limits it here. The favoured memories are also the ones CA3 replays most faithfully. Frequency and quality go together in this circuit, and quality looks like the stronger constraint. This reading comes after the result and was not tested directly.
