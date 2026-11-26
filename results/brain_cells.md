# Virtual brain, week 1: building-block checks

Each block on its own, compared with textbook physiology (not with any drug's memory effect). Produced by scripts/brain_cell_checks.py.

| check | result | numbers |
|---|---|---|
| N1 firing rises with input | pass | rates (Hz) at 0.2-1.0 nA: [0, 0, 14, 40, 60] |
| N2 spike-frequency adaptation | pass | first interval 24.2 ms, last 61.4 ms |
| N3 acetylcholine raises excitability (M-current) | pass | spikes in 0.5 s: low ACh 1, normal ACh 7, ACh with receptors blocked 1 |
| R1 NMDA magnesium block | pass | open fraction at -70/-30/0 mV: 0.044 / 0.36 / 0.78 |
| R2 AMPA potential is fast | pass | peak 0.33 mV, half-width 11.5 ms |
| R3 NMDA potential is slow | pass | NMDA half-width 96.8 ms vs AMPA 11.5 ms |
| R4 GABA-A inhibits; stronger GABA-A inhibits more | pass | potential at -55 mV: normal -0.47 mV, GABA-A x2 -0.93 mV |
| P1 pairing potentiates the synapse (exact rule) | pass | change +0.518 |
| P2 one side alone does not potentiate (exact rule) | pass | pre only +0.000, post only +0.000 |
| P3 blocking NMDA prevents potentiation (exact rule) | pass | change +0.000 |
| P4 timing matters: post-before-pre depresses (exact rule; Bi & Poo 1998) | pass | pre->post +0.518, post->pre -1.163 (emerges from the calcium rule) |
| P1 pairing potentiates the synapse (fast rule) | pass | change +0.398 |
| P2 one side alone does not potentiate (fast rule) | pass | pre only +0.000, post only +0.000 |
| P3 blocking NMDA prevents potentiation (fast rule) | pass | change +0.000 |
| P4 timing matters: post-before-pre depresses (fast rule; Bi & Poo 1998) | pass | pre->post +0.398, post->pre -0.459 (emerges from the calcium rule) |
| P5 fast rule agrees with exact rule on every protocol | pass | paired: +0.52 vs +0.40; pre_only: +0.00 vs +0.00; post_only: +0.00 vs +0.00; blocked: +0.00 vs +0.00; reverse: -1.16 vs -0.46 |
| P6 circuit setting (k_post 1.01): single spikes do not potentiate, bursts do | pass | 1 spike -0.097, 2 spikes +0.333, 3-spike burst +0.794 |
| P7 circuit setting: burst potentiation still needs both sides, NMDA, and pre-before-post | pass | pre only +0.000, post burst only -0.226, NMDA blocked -0.226, burst before pre -0.248 |
