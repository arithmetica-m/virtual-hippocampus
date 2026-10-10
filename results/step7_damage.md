# Step 7 -- damaging the engine's hippocampus

Predictions P1-P6 were fixed beforehand in docs/damage_repair_plan.md.
100 held-out lives. Damage on day 240 (progressive: rises from day 180 to 0.9 at day 365). Survival = damaged engine still right, given the undamaged engine was right.

## P1/P2 -- survival by age of the memory at the time of damage

| condition | formed after damage | 0-7 days old | 7-30 | 30-90 | 90-180 | 180-240 |
|---|---|---|---|---|---|---|
| graded d=0.25 | 0.95 [0.93-0.97] | 0.96 [0.92-1.00] | 1.00 [0.99-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] |
| graded d=0.5 | 0.79 [0.75-0.82] | 0.86 [0.78-0.93] | 0.94 [0.91-0.97] | 1.00 [0.99-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] |
| graded d=0.75 | 0.42 [0.38-0.46] | 0.51 [0.41-0.63] | 0.69 [0.62-0.75] | 0.92 [0.90-0.95] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] |
| graded d=1.0 | 0.00 [0.00-0.00] | 0.02 [0.00-0.08] | 0.34 [0.27-0.41] | 0.63 [0.58-0.67] | 0.88 [0.85-0.90] | 0.96 [0.94-0.97] |
| instant d=0.25 | 1.00 [0.99-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] |
| instant d=0.5 | 0.99 [0.99-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] |
| instant d=0.75 | 0.98 [0.96-0.99] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] |
| instant d=1.0 | 0.00 [0.00-0.00] | 0.87 [0.78-0.94] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] |
| none d=0.25 | 0.76 [0.73-0.80] | 0.75 [0.64-0.86] | 0.80 [0.74-0.86] | 0.77 [0.73-0.81] | 0.77 [0.73-0.80] | 0.80 [0.75-0.84] |
| none d=0.5 | 0.52 [0.48-0.56] | 0.39 [0.28-0.51] | 0.54 [0.47-0.61] | 0.53 [0.48-0.57] | 0.53 [0.49-0.56] | 0.54 [0.49-0.60] |
| none d=0.75 | 0.25 [0.21-0.30] | 0.24 [0.13-0.35] | 0.32 [0.26-0.39] | 0.23 [0.19-0.27] | 0.24 [0.21-0.27] | 0.30 [0.26-0.34] |
| none d=1.0 | 0.00 [0.00-0.00] | 0.00 [0.00-0.00] | 0.00 [0.00-0.00] | 0.00 [0.00-0.00] | 0.00 [0.00-0.00] | 0.00 [0.00-0.00] |

Alzheimer's-like progressive damage, and sensitivity to the consolidation rate kappa:

| condition | formed after damage | 0-7 days old | 7-30 | 30-90 | 90-180 | 180-240 |
|---|---|---|---|---|---|---|
| graded progressive | 0.80 [0.77-0.82] | 1.00 [1.00-1.00] | 1.00 [0.99-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] | - |
| kappa=0.005 d=1.0 | 0.00 [0.00-0.00] | 0.00 [0.00-0.00] | 0.17 [0.12-0.23] | 0.32 [0.27-0.36] | 0.63 [0.59-0.67] | 0.80 [0.76-0.83] |
| graded d=1.0 | 0.00 [0.00-0.00] | 0.02 [0.00-0.08] | 0.34 [0.27-0.41] | 0.63 [0.58-0.67] | 0.88 [0.85-0.90] | 0.96 [0.94-0.97] |
| kappa=0.03 d=1.0 | 0.00 [0.00-0.00] | 0.14 [0.06-0.24] | 0.58 [0.50-0.65] | 0.91 [0.88-0.93] | 0.99 [0.99-1.00] | 1.00 [1.00-1.00] |

Under a memory budget of 60:

| condition | formed after damage | 0-7 days old | 7-30 | 30-90 | 90-180 | 180-240 |
|---|---|---|---|---|---|---|
| graded d=0.5 budget60 | 0.79 [0.75-0.84] | 0.88 [0.78-0.96] | 0.95 [0.92-0.98] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] | 1.00 [0.99-1.00] |
| graded d=1.0 budget60 | 0.00 [0.00-0.00] | 0.04 [0.00-0.11] | 0.41 [0.32-0.49] | 0.70 [0.63-0.75] | 0.91 [0.88-0.94] | 0.98 [0.96-1.00] |

## P3 -- beliefs after the damage: what does the engine say now?

| condition | correct | older (once true) value | nothing | invented |
|---|---|---|---|---|
| undamaged | 0.982 | 0.012 | 0.000 | 0.006 |
| graded d=0.5 | 0.946 | 0.047 | 0.000 | 0.007 |
| graded d=1.0 | 0.739 | 0.200 | 0.057 | 0.004 |
| graded progressive | 0.938 | 0.057 | 0.000 | 0.005 |
| none d=1.0 | 0.000 | 0.000 | 1.000 | 0.000 |
| instant d=1.0 | 0.877 | 0.121 | 0.000 | 0.002 |

## P4/P5 -- what else protects a memory (same age, graded, d=1.0)

- high vs low salience, 0-7 days old: 0.04 (n=49) vs 0.00 (n=35)
- high vs low salience, 7-30: 0.41 (n=152) vs 0.23 (n=96)
- high vs low salience, 30-90: 0.73 (n=294) vs 0.52 (n=279)
- high vs low salience, 90-180: 0.94 (n=442) vs 0.81 (n=399)
- high vs low salience, 180-240: 0.98 (n=306) vs 0.92 (n=222)
- **high vs low salience, age-matched difference: +0.137 (95% CI +0.105 to +0.169, resampling lives)**

- asked about before the damage vs never, 0-7 days old: 0.00 (n=3) vs 0.02 (n=81)
- asked about before the damage vs never, 7-30: 0.14 (n=14) vs 0.35 (n=234)
- asked about before the damage vs never, 30-90: 0.67 (n=111) vs 0.62 (n=462)
- asked about before the damage vs never, 90-180: 0.90 (n=412) vs 0.85 (n=429)
- asked about before the damage vs never, 180-240: 0.97 (n=383) vs 0.92 (n=145)
- **asked about before the damage vs never, age-matched difference: +0.043 (95% CI +0.007 to +0.080, resampling lives)**

## P6 -- overall accuracy after the damage (all question types, from the damage day on)

| damage | graded | instant | none |
|---|---|---|---|
| 0.25 | 0.985 | 0.990 | 0.748 |
| 0.5 | 0.957 | 0.990 | 0.519 |
| 0.75 | 0.882 | 0.988 | 0.263 |
| 1.0 | 0.712 | 0.872 | 0.000 |
| 0 (undamaged) | 0.990 | | |

## Verdicts on the pre-registered predictions

| | prediction | result |
|---|---|---|
| P1 | Ribot gradient with graded consolidation; flat for κ=0; last-day-only for κ=1 | **supported.** At d=1.0, survival climbs from 0.02 (0-7 days) → 0.34 → 0.63 → 0.88 → 0.96 (180-240 days). The κ=0 control is flat within its confidence intervals; κ=1 loses only the last day. |
| P2 | memories formed after the damage are worse than those formed just before | **supported in direction, small.** E.g. d=0.75: 0.42 vs 0.51, with overlapping CIs. |
| P3 | stuck in the past: older values rise, invented answers do not | **supported.** At d=1.0 the engine gives a once-true older value 20.0% of the time (undamaged 1.2%); invented answers 0.4% (undamaged 0.6%). |
| P4 | emotional memories survive better at the same age | **supported.** +0.137 (95% CI +0.105 to +0.169). |
| P5 | memories retrieved before the damage survive better at the same age | **weakly supported.** +0.043 (95% CI +0.007 to +0.080). One age band (7-30 days, n=14) goes the other way. |
| P6 | smooth degradation, always above the κ=0 control | **supported.** 0.985 / 0.957 / 0.882 / 0.712 as damage rises, vs 0.748 / 0.519 / 0.263 / 0.000. |

**Honest limits.**

- The gradient is steep at full damage (almost nothing under a week old survives, almost
  everything over three months does). Patients usually show a shallower gradient. Partial
  damage (d = 0.5–0.75) looks more like the mild-to-moderate pattern.
- The slope depends on κ: compare κ = 0.005 and κ = 0.03. The gradient exists for every κ > 0.
- Gradual consolidation produces the gradient by design. That is the point of the theory
  being tested, not a discovery about Alzheimer's. What the experiment shows is that the
  *alternatives* -- instant consolidation, or no protection -- do not produce the patterns
  seen in patients, while the brain's mechanism produces several at once: the gradient,
  "stuck in the past", emotional sparing and the retrieval-frequency effect.

**Unexpected finding.** Instant consolidation is *more* robust to damage than gradual
consolidation (0.872 vs 0.712 at d = 1.0). So why would the brain consolidate slowly? The
standard answer is that fast learning in the cortex overwrites old knowledge (catastrophic
interference; McClelland, McNaughton & O'Reilly 1995). The engine has no such cost yet, so
fast consolidation is free here. That cost has to be modelled before any repair is judged.
Otherwise "just consolidate faster" would win the repair experiments for the wrong reason.
