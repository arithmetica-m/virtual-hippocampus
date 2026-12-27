# Is it the activity or the wiring?

The architecture run reports the damage and the CA3 rate in separate columns. This asks whether they track each other. No new simulations: the same three runs, re-read.

The exposure is the CA3 rate **while memories were being stored**, when inhibition was weakened. The rate the main report prints is measured afterwards, at test, with inhibition restored - that is what learning under weak inhibition left behind, not what the memories were stored under. Both are below.

## Healthy baselines differ, so the ratios and the raw rates disagree

| design | healthy rate while storing | healthy rate at test |
|---|---|---|
| frozen | 1.899 Hz | 1.706 Hz |
| mossy | 2.242 Hz | 2.735 Hz |
| recur | 1.889 Hz | 1.261 Hz |

This is worth stating plainly because it reverses a claim. At 90% inhibition lost, recur shows the largest rate rise *relative to its own healthy baseline* (3.80x against frozen's 3.42x) and the **lowest absolute rate** (4.80 Hz against frozen's 5.83 and mossy's 7.19). Any sentence about which design 'fires hardest' has to say which of the two it means.

## The fifteen cells on one set of axes

| design | inhibition lost | damage while storing | rate while storing | at test |
|---|---|---|---|---|
| frozen | 10% | +0.002 ± 0.008 | 1.96 Hz (1.03x) | 1.92 Hz (1.13x) |
| frozen | 30% | -0.016 ± 0.012 | 2.11 Hz (1.11x) | 2.47 Hz (1.45x) |
| frozen | 50% | -0.058 ± 0.017 | 2.34 Hz (1.23x) | 3.28 Hz (1.92x) |
| frozen | 70% | -0.142 ± 0.017 | 2.78 Hz (1.46x) | 4.52 Hz (2.65x) |
| frozen | 90% | -0.224 ± 0.020 | 4.10 Hz (2.16x) | 5.83 Hz (3.42x) |
| mossy | 10% | -0.005 ± 0.009 | 2.30 Hz (1.03x) | 2.92 Hz (1.07x) |
| mossy | 30% | -0.018 ± 0.012 | 2.47 Hz (1.10x) | 3.43 Hz (1.25x) |
| mossy | 50% | -0.046 ± 0.013 | 2.69 Hz (1.20x) | 4.02 Hz (1.47x) |
| mossy | 70% | -0.106 ± 0.017 | 3.01 Hz (1.34x) | 4.70 Hz (1.72x) |
| mossy | 90% | -0.239 ± 0.017 | 4.46 Hz (1.99x) | 7.19 Hz (2.63x) |
| recur | 10% | -0.003 ± 0.010 | 1.94 Hz (1.03x) | 1.36 Hz (1.08x) |
| recur | 30% | -0.002 ± 0.016 | 2.09 Hz (1.10x) | 1.64 Hz (1.30x) |
| recur | 50% | -0.017 ± 0.018 | 2.31 Hz (1.22x) | 2.21 Hz (1.75x) |
| recur | 70% | -0.054 ± 0.018 | 2.71 Hz (1.43x) | 3.22 Hz (2.55x) |
| recur | 90% | -0.148 ± 0.018 | 3.65 Hz (1.93x) | 4.80 Hz (3.80x) |

## Within a design, more activity does go with more damage

Per circuit, across the five levels, the rank correlation between the rate while storing and the damage. Negative means more activity, more damage.

| design | rho per circuit | circuits in that direction | cell-level rho |
|---|---|---|---|
| frozen | -0.98 ± 0.02 | 12/12 | -1.00 |
| mossy | -0.98 ± 0.03 | 12/12 | -1.00 |
| recur | -0.89 ± 0.07 | 12/12 | -0.90 |

So within one wiring scheme the association is real and in the obvious direction. The question is whether it transfers across schemes.

## Matched activity, different outcome

Every pair of cells from different designs whose rate while storing differs by less than 0.10 Hz. The circuits are the same seeds, so the damage difference is paired and its spread is a paired SE.

| pair | rate while storing | activity gap | damage | damage gap |
|---|---|---|---|---|
| mossy 10% vs recur 50% | 2.30 vs 2.31 Hz | 0.00 Hz | -0.005 vs -0.017 | +0.011 ± 0.022 |
| frozen 10% vs recur 10% | 1.96 vs 1.94 Hz | 0.01 Hz | +0.002 vs -0.003 | +0.005 ± 0.014 |
| mossy 50% vs recur 70% | 2.69 vs 2.71 Hz | 0.02 Hz | -0.046 vs -0.054 | +0.008 ± 0.024 |
| frozen 30% vs recur 30% | 2.11 vs 2.09 Hz | 0.02 Hz | -0.016 vs -0.002 | -0.014 ± 0.024 |
| frozen 50% vs recur 50% | 2.34 vs 2.31 Hz | 0.03 Hz | -0.058 vs -0.017 | -0.042 ± 0.028 **differs** |
| frozen 50% vs mossy 10% | 2.34 vs 2.30 Hz | 0.04 Hz | -0.058 vs -0.005 | -0.053 ± 0.019 **differs** |
| frozen 70% vs recur 70% | 2.78 vs 2.71 Hz | 0.07 Hz | -0.142 vs -0.054 | -0.088 ± 0.019 **differs** |
| frozen 70% vs mossy 50% | 2.78 vs 2.69 Hz | 0.09 Hz | -0.142 vs -0.046 | -0.096 ± 0.026 **differs** |

4 of 8 matched-activity pairs differ in damage beyond 2 SE. Where that happens, the same CA3 rate during storage produced different amounts of damage in differently wired circuits.

## What this supports, and what it does not

Activity level alone does not explain the damage: within a design it tracks it, across designs at the same rate it does not. The designs differ in connectivity as well as rate, so this is evidence against a rate-only account rather than an isolation of rate as a cause. A run that holds the wiring fixed and moves the rate on its own would be needed for that, and has not been done.
