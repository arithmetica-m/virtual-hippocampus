# Matching each architecture to the frozen design

Training circuits (21, 22, 23), 8 attempts per variant, only the one strength adjusted. Target: healthy completeness and pair margin both within 0.05 of the frozen design.

Frozen design: completeness **0.399**, pair margin **0.148**.

## mossy - mossy-fibre fan-out halved: each CA3 cell hears half as many DG cells

| x g_dg_ca3 | completeness | pair margin | within 0.05 of frozen? |
|---|---|---|---|
| 0.6 | 0.130 | 0.104 | no |
| 0.7 | 0.248 | 0.161 | no |
| 0.8 | 0.329 | 0.180 | no |
| 0.9 | 0.402 | 0.202 | no |
| 1 | 0.457 | 0.227 | no |
| 1.6 | 0.469 | 0.199 | no |
| 2.2 | 0.446 | 0.168 | **yes** |
| 3 | 0.442 | 0.180 | **yes** |

**Matched at x2.2**: completeness 0.446 against 0.399, pair margin 0.168 against 0.148. Frozen here; the counted run does not touch it again.

## recur - CA3 recurrent density halved: half as many links for the loop to run on

| x g_rec | completeness | pair margin | within 0.05 of frozen? |
|---|---|---|---|
| 1 | 0.428 | 0.215 | no |
| 1.4 | 0.386 | 0.166 | **yes** |
| 1.6 | 0.362 | 0.159 | **yes** |
| 1.8 | 0.301 | 0.102 | no |
| 2.2 | 0.275 | 0.086 | no |
| 2.6 | 0.229 | 0.049 | no |
| 3 | 0.206 | 0.030 | no |

**Matched at x1.4**: completeness 0.386 against 0.399, pair margin 0.166 against 0.148. Frozen here; the counted run does not touch it again.
