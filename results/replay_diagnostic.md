# Replay diagnostic: why the cortex did not learn from replay

Rules: spec change log 2026-12-11 (written before the run). Seeds 24-29 (training), the 12 stage-2 cortex settings of rounds 1 and 2. All recall numbers reproduce the logged ones exactly. Descriptive only; C4 and C5 stay failed.

| Setting | cortex alone before -> after | connected | bursts | CA3 selectivity | cortex code (cells) | cortex cells per burst (median) | spikes per active cell | cortex matches CA3's memory | link change, sleep vs one awake exposure | class |
|---|---|---|---|---|---|---|---|---|---|---|
| r1-1 | 0.35 -> 0.38 | 0.72 -> 0.88 | 177 | 0.21 | 27 | 77 | 1.11 | 54% | 14% (+0.1940 vs +1.3905) | c: the learning step fails (too little drive) |
| r1-2 | 0.53 -> 0.62 | 0.73 -> 0.90 | 177 | 0.21 | 32 | 120 | 1.04 | 61% | -25% (-0.4591 vs +1.8485) | c: the learning step fails (too little drive) |
| r1-3 | 0.47 -> 0.48 | 0.85 -> 0.88 | 177 | 0.21 | 22 | 24 | 1.05 | 62% | 27% (+0.3078 vs +1.1380) | none of the three |
| r1-4 | 0.50 -> 0.55 | 0.88 -> 0.83 | 177 | 0.21 | 21 | 18 | 1.00 | 65% | 6% (+0.0097 vs +0.1676) | c: the learning step fails (too little drive) |
| r1-5 | 0.62 -> 0.72 | 0.83 -> 0.92 | 177 | 0.21 | 25 | 57 | 1.06 | 71% | 155% (+0.6278 vs +0.4060) | none of the three |
| r1-6 | 0.60 -> 0.48 | 0.88 -> 0.92 | 177 | 0.21 | 24 | 146 | 1.03 | 38% | 15% (+0.2261 vs +1.5505) | c: the learning step fails (too little drive) |
| r2-1 | 0.07 -> 0.12 | 0.10 -> 0.25 | 177 | 0.21 | 13 | 18 | 6.49 | 9% | 44% (+0.1606 vs +0.3618) | b: replay reaches the cortex but no longer carries the memory |
| r2-2 | 0.10 -> 0.08 | 0.13 -> 0.32 | 177 | 0.21 | 17 | 20 | 5.05 | 11% | 40% (+0.1672 vs +0.4141) | b: replay reaches the cortex but no longer carries the memory |
| r2-3 | 0.12 -> 0.10 | 0.10 -> 0.13 | 177 | 0.21 | 14 | 21 | 4.81 | 13% | -2% (-0.0092 vs +0.3991) | b: replay reaches the cortex but no longer carries the memory |
| r2-4 | 0.12 -> 0.08 | 0.15 -> 0.12 | 177 | 0.21 | 14 | 26 | 6.05 | 14% | -37% (-0.1391 vs +0.3768) | b: replay reaches the cortex but no longer carries the memory |
| r2-5 | 0.32 -> 0.28 | 0.83 -> 0.87 | 177 | 0.21 | 17 | 11 | 1.01 | 67% | 18% (+0.0422 vs +0.2369) | c: the learning step fails (too little drive) |
| r2-6 | 0.42 -> 0.35 | 0.63 -> 0.70 | 177 | 0.21 | 26 | 51 | 1.19 | 42% | 103% (+0.6948 vs +0.6772) | none of the three |

**Classes:** c: the learning step fails (too little drive): 5; none of the three: 3; b: replay reaches the cortex but no longer carries the memory: 4

Link change = cortical recurrent links within a memory's code minus all others; index links (CA3 -> cortex) are in the JSON. Chance for 'matches' is 10%.

## What it shows (read after the run; the classes above follow the rule fixed before it)

- **Round 1 (6 settings): the memory arrived, but the cortex barely fired.** The cortex matched CA3's memory in 38-71% of bursts (chance 10%), so replay carried the memory. But active cortical cells fired about 1 spike per burst (1.00-1.11), and in 4 of 6 settings sleep changed the memory's links by under 25% of one awake exposure (class c, too little drive). In r1-2 sleep strengthened links *between* memories more than within them (+0.62 vs +0.16), so it blurred memories together.
- **Round 2 (stronger cortical NMDA) traded the memory for activity.** In 4 of 6 settings cortical cells fired 5-6.5 spikes per burst, but the cortex matched CA3's memory in only 9-14% of bursts, about chance (class b). Round 2 fixed the drive and lost the information, which is why it failed.
- **Where sleep did change the links as much as an awake exposure** (r1-5: 155%, r2-6: 103%; r1-3 just over the line at 27%), recall alone moved little (+0.10, -0.07, +0.02). One 10 s sleep (177 bursts) gave at most about one exposure's worth of learning; independent recall needs much more. This is the time-scale limit, now measured instead of assumed.
- **CA3's replay is itself only weakly selective:** the replayed memory had on average 0.21 more of its strong cells active than the runner-up.
