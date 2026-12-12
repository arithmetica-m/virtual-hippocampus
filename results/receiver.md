# Can a second memory system learn from hippocampal replay alone?

Circuits 161-172 (frozen hippocampus, new circuits); receiver setting rate 0.01, gain 3.0 (chosen on training circuits 21-23 from 'none' and 'perfect' only). Rules: spec change log 2026-12-11, fixed before these circuits were recorded. Bursts per 60 s sleep: 1003-1101. Completeness = share of a memory's receiver code rebuilt from half its input, hippocampus disconnected. Differences paired by circuit, mean ± SE.

| Replay events | genuine | shuffled | perfect (upper bound) | genuine − none |
|---|---|---|---|---|
| 0 | 0.162 | 0.162 | 0.162 | +0.000 ± 0.000 |
| 25 | 0.172 | 0.167 | 0.171 | +0.010 ± 0.003 ↑ |
| 50 | 0.182 | 0.178 | 0.187 | +0.019 ± 0.003 ↑ |
| 100 | 0.209 | 0.207 | 0.213 | +0.046 ± 0.005 ↑ |
| 200 | 0.299 | 0.312 | 0.285 | +0.136 ± 0.007 ↑ |
| 400 | 0.414 | 0.310 | 0.539 | +0.252 ± 0.014 ↑ |
| 800 | 0.394 | 0.308 | 0.987 | +0.232 ± 0.018 ↑ |

- **Q1 Does real replay build recall without the hippocampus? yes.** 800 events vs none: +0.232 ± 0.018 (none 0.162; needs ≥ +0.10 beyond 2 SE).
- **Q2 Is it the memory content, not just activity? yes.** Genuine vs shuffled at 800: +0.086 ± 0.022.
- **Q3 Dose: turns down.** Doses beyond 2 SE above none: [25, 50, 100, 200, 400, 800]; best mean at 400. 800 vs 400: −0.021 ± 0.007 (lower in 9 of 12 circuits). A small drop: transfer peaked at 400 events here; this does not show that more replay damages memory.
- **Q4 Share of the upper bound reached at 800 events:** 28% (perfect − none +0.825), i.e. (0.394 − 0.162) / (0.987 − 0.162): real replay gave 28% of the *improvement over no replay* that clean repetition gave. It does not mean 28% of memories were transferred.
- Descriptive: memories replayed more often gained more? correlation +0.82 (120 memories).

A computational stand-in for the cortex, not cortical neurons. Event counts are not nights. Replay comes from one 60 s sleep with hippocampal learning off.

## Checks made after seeing the result (not scored)

- **"Perfect" is the same as repeated awake exposure in this receiver.** A perfect event sends a memory's true CA3 code through the index links, which turn it into exactly that memory's receiver code (tests/test_brain_receiver.py). So the upper bound also answers "what if the memory were simply shown again while awake?". By construction, not by evidence.
- **Replay is very uneven, and that explains most of the result.** In each circuit the 2 most-replayed memories took on average 43% of the first 800 bursts (most-replayed single memory: 17-34%). Those memories were rebuilt almost fully (gains of +0.7 to +0.9 at 800 events), the rarely replayed ones gained close to nothing, and about 1.7 memories per circuit gained more than +0.5. In circuit 167 the two dominant memories gained +0.86 and +0.76 while the other 8 lost a little (-0.04 to -0.20).
- **Why shuffled replay keeps up until 200 events:** a burst activates about 110 CA3 cells, so even random cells overlap many memories' codes and push the receiver toward some stored pattern. Genuine replay pulls ahead only once it has repeated its favoured memories enough (400 events: +0.10 over shuffled).
- **So the answer is "yes, but selectively".** Hippocampal replay can teach a second system memories it can recall alone, but in this circuit it teaches the memories it happens to favour, at the expense of the rest. Real replay reaches 28% of the improvement clean repetition gives. Uneven replay is the likely explanation, but so far it is only an association: whether spreading replay evenly would raise transfer has not been tested.
