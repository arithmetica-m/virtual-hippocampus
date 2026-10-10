# Step 7b -- the cost of fast consolidation

Predictions P7/P8 fixed beforehand (docs/damage_repair_plan.md). 100 held-out lives.
Accuracy on current/past/event questions from the damage day on (± standard error).

**P8 check:** undamaged answers identical for every kappa and iota tested: **True**

## d=0.75 on day 240

| interference iota | kappa=0.003 | kappa=0.01 | kappa=0.03 | kappa=0.1 | kappa=0.3 | kappa=1.0 | best kappa |
|---|---|---|---|---|---|---|---|
| 0.0 | 0.652 ±0.009 | 0.871 ±0.006 | 0.934 ±0.004 | 0.973 ±0.002 | 0.984 ±0.002 | 0.988 ±0.002 | **1.0** |
| 0.05 | 0.652 ±0.009 | 0.870 ±0.006 | 0.933 ±0.004 | 0.973 ±0.002 | 0.984 ±0.002 | 0.961 ±0.007 | **0.3** |
| 0.1 | 0.652 ±0.009 | 0.870 ±0.006 | 0.933 ±0.004 | 0.973 ±0.002 | 0.982 ±0.002 | 0.275 ±0.009 | **0.3** |
| 0.2 | 0.650 ±0.009 | 0.869 ±0.006 | 0.933 ±0.004 | 0.972 ±0.002 | 0.898 ±0.005 | 0.275 ±0.009 | **0.1** |

## d=1.0 on day 240

| interference iota | kappa=0.003 | kappa=0.01 | kappa=0.03 | kappa=0.1 | kappa=0.3 | kappa=1.0 | best kappa |
|---|---|---|---|---|---|---|---|
| 0.0 | 0.377 ±0.010 | 0.682 ±0.007 | 0.821 ±0.006 | 0.858 ±0.005 | 0.869 ±0.005 | 0.872 ±0.005 | **1.0** |
| 0.05 | 0.376 ±0.010 | 0.673 ±0.008 | 0.809 ±0.006 | 0.849 ±0.005 | 0.853 ±0.006 | 0.376 ±0.037 | **0.3** |
| 0.1 | 0.375 ±0.010 | 0.668 ±0.008 | 0.797 ±0.006 | 0.831 ±0.006 | 0.798 ±0.015 | 0.048 ±0.004 | **0.1** |
| 0.2 | 0.374 ±0.010 | 0.658 ±0.008 | 0.777 ±0.007 | 0.796 ±0.006 | 0.030 ±0.004 | 0.036 ±0.004 | **0.1** |

## progressive (day 180 -> 0.9)

| interference iota | kappa=0.003 | kappa=0.01 | kappa=0.03 | kappa=0.1 | kappa=0.3 | kappa=1.0 | best kappa |
|---|---|---|---|---|---|---|---|
| 0.0 | 0.847 ±0.004 | 0.941 ±0.003 | 0.967 ±0.002 | 0.982 ±0.001 | 0.987 ±0.001 | 0.989 ±0.001 | **1.0** |
| 0.05 | 0.847 ±0.004 | 0.940 ±0.003 | 0.967 ±0.002 | 0.982 ±0.002 | 0.987 ±0.001 | 0.851 ±0.016 | **0.3** |
| 0.1 | 0.846 ±0.004 | 0.940 ±0.003 | 0.966 ±0.002 | 0.982 ±0.002 | 0.987 ±0.001 | 0.581 ±0.007 | **0.3** |
| 0.2 | 0.845 ±0.004 | 0.940 ±0.003 | 0.966 ±0.002 | 0.981 ±0.002 | 0.675 ±0.008 | 0.567 ±0.007 | **0.1** |

## Verdicts

- **P8 supported.** The undamaged engine gives identical answers for every κ and ι: with
  an intact hippocampus, the cortical copy isn't needed. The trade-off is invisible until the
  hippocampus fails.
- **P7 supported.** With no interference cost (ι = 0), the fastest consolidation is the most
  robust, as in step 7. As soon as fast learning has a cost, an intermediate κ wins, and the
  best κ moves slower as the cost grows: 1.0 → 0.3 → 0.1 at full damage. Slow consolidation
  comes out as the optimum.

**Unexpected: a tipping point, not a slope.** Fast consolidation doesn't degrade gradually as
interference rises; it collapses (κ = 1 at full damage: 0.872 → 0.376 → 0.048). The cause is
a feedback loop:

1. Interference erodes cortical copies.
2. Replay then relearns them in big steps.
3. Big steps raise the night's squared learning S.
4. Higher S erodes everything more, back to step 1.

Once ι·S nears 1, the cortex is wiped every night. Slow learning never enters the loop.

**Honest limits.**

- ι is not measured from biology, so only the *pattern* is claimed (an optimum exists and
  moves slower as interference grows), not the numbers.
- The best κ here (0.1–0.3 per night, half-consolidated in 2–7 days) is much faster than
  human systems consolidation (months to years) and than the step-7 value 0.0115. The
  simulated lives last one year and the world has far fewer memories than a person, so
  interference per night is small. The time scale is therefore not claimed to match people.

**Operating point for step 8:** ι = 0.1, where both costs are real. Repairs are compared at
the best κ for that ι (0.1) and at the slower, more brain-like κ = 0.0115.
