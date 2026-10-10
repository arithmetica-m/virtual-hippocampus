# Step 7 -- damaging the engine's hippocampus

Predictions P1-P6 were fixed beforehand in docs/damage_repair_plan.md.
100 held-out lives. Damage on day 240 (progressive: rises from day 180 to 0.9 at day 365). Survival = damaged engine still right, given the undamaged engine was right.

## P1/P2 -- survival by age of the memory at the time of damage

| condition | formed after damage | 0-7 days old | 7-30 | 30-90 | 90-180 | 180-240 |
|---|---|---|---|---|---|---|
| graded d=0.25 | 0.82 [0.78-0.86] | 0.87 [0.79-0.94] | 0.90 [0.85-0.94] | 0.96 [0.94-0.98] | 0.99 [0.99-1.00] | 0.99 [0.98-1.00] |
| graded d=0.5 | 0.59 [0.54-0.63] | 0.68 [0.55-0.80] | 0.77 [0.70-0.83] | 0.90 [0.88-0.93] | 0.97 [0.96-0.98] | 0.99 [0.97-1.00] |
| graded d=0.75 | 0.30 [0.26-0.36] | 0.40 [0.27-0.53] | 0.61 [0.53-0.69] | 0.80 [0.75-0.83] | 0.94 [0.92-0.96] | 0.98 [0.97-0.99] |
| graded d=1.0 | 0.00 [0.00-0.00] | 0.03 [0.00-0.09] | 0.41 [0.33-0.49] | 0.67 [0.63-0.71] | 0.89 [0.87-0.91] | 0.96 [0.94-0.97] |
| instant d=0.25 | 1.00 [0.99-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] |
| instant d=0.5 | 0.99 [0.99-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] |
| instant d=0.75 | 0.99 [0.98-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] |
| instant d=1.0 | 0.00 [0.00-0.00] | 0.87 [0.77-0.95] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] |
| none d=0.25 | 0.38 [0.33-0.43] | 0.22 [0.11-0.33] | 0.32 [0.24-0.40] | 0.20 [0.16-0.23] | 0.23 [0.20-0.27] | 0.34 [0.29-0.39] |
| none d=0.5 | 0.24 [0.19-0.28] | 0.16 [0.06-0.27] | 0.23 [0.16-0.29] | 0.16 [0.13-0.20] | 0.21 [0.18-0.25] | 0.33 [0.29-0.39] |
| none d=0.75 | 0.11 [0.08-0.14] | 0.07 [0.00-0.16] | 0.14 [0.09-0.20] | 0.10 [0.07-0.13] | 0.18 [0.15-0.22] | 0.32 [0.27-0.37] |
| none d=1.0 | 0.00 [0.00-0.00] | 0.00 [0.00-0.00] | 0.01 [0.00-0.02] | 0.05 [0.03-0.07] | 0.14 [0.11-0.17] | 0.27 [0.22-0.32] |

Alzheimer's-like progressive damage, and sensitivity to the consolidation rate kappa:

| condition | formed after damage | 0-7 days old | 7-30 | 30-90 | 90-180 | 180-240 |
|---|---|---|---|---|---|---|
| graded progressive | 0.67 [0.64-0.70] | 0.88 [0.81-0.94] | 0.94 [0.91-0.97] | 0.97 [0.95-0.98] | 0.99 [0.98-0.99] | - |
| kappa=0.005 d=1.0 | 0.00 [0.00-0.00] | 0.00 [0.00-0.00] | 0.20 [0.14-0.27] | 0.36 [0.31-0.40] | 0.65 [0.62-0.69] | 0.80 [0.76-0.84] |
| graded d=1.0 | 0.00 [0.00-0.00] | 0.03 [0.00-0.09] | 0.41 [0.33-0.49] | 0.67 [0.63-0.71] | 0.89 [0.87-0.91] | 0.96 [0.94-0.97] |
| kappa=0.03 d=1.0 | 0.00 [0.00-0.00] | 0.18 [0.07-0.29] | 0.66 [0.58-0.74] | 0.95 [0.93-0.97] | 1.00 [1.00-1.00] | 1.00 [1.00-1.00] |

Under a memory budget of 60:

| condition | formed after damage | 0-7 days old | 7-30 | 30-90 | 90-180 | 180-240 |
|---|---|---|---|---|---|---|
| graded d=0.5 budget60 | 0.61 [0.56-0.66] | 0.65 [0.51-0.79] | 0.82 [0.74-0.88] | 0.94 [0.91-0.97] | 0.99 [0.97-1.00] | 1.00 [0.99-1.00] |
| graded d=1.0 budget60 | 0.00 [0.00-0.00] | 0.04 [0.00-0.13] | 0.47 [0.38-0.57] | 0.72 [0.66-0.78] | 0.92 [0.89-0.95] | 0.98 [0.96-1.00] |

## P3 -- beliefs after the damage: what does the engine say now?

| condition | correct | older (once true) value | nothing | invented |
|---|---|---|---|---|
| undamaged | 0.973 | 0.021 | 0.000 | 0.006 |
| graded d=0.5 | 0.944 | 0.054 | 0.000 | 0.002 |
| graded d=1.0 | 0.728 | 0.189 | 0.083 | 0.000 |
| graded progressive | 0.939 | 0.059 | 0.000 | 0.001 |
| none d=1.0 | 0.373 | 0.115 | 0.511 | 0.002 |
| instant d=1.0 | 0.889 | 0.110 | 0.000 | 0.002 |

## P4/P5 -- what else protects a memory (same age, graded, d=1.0)

- high vs low salience, 0-7 days old: 0.04 (n=45) vs 0.00 (n=23)
- high vs low salience, 7-30: 0.46 (n=144) vs 0.31 (n=72)
- high vs low salience, 30-90: 0.74 (n=294) vs 0.59 (n=247)
- high vs low salience, 90-180: 0.94 (n=442) vs 0.84 (n=388)
- high vs low salience, 180-240: 0.98 (n=306) vs 0.92 (n=222)
- **high vs low salience, age-matched difference: +0.106 (95% CI +0.075 to +0.139, resampling lives)**

- asked about before the damage vs never, 0-7 days old: 0.00 (n=3) vs 0.03 (n=65)
- asked about before the damage vs never, 7-30: 0.45 (n=11) vs 0.40 (n=205)
- asked about before the damage vs never, 30-90: 0.71 (n=109) vs 0.66 (n=432)
- asked about before the damage vs never, 90-180: 0.91 (n=409) vs 0.87 (n=421)
- asked about before the damage vs never, 180-240: 0.97 (n=383) vs 0.92 (n=145)
- **asked about before the damage vs never, age-matched difference: +0.045 (95% CI +0.006 to +0.082, resampling lives)**

## P6 -- overall accuracy after the damage (all question types, from the damage day on)

| damage | graded | instant | none |
|---|---|---|---|
| 0.25 | 0.942 | 0.989 | 0.710 |
| 0.5 | 0.909 | 0.988 | 0.611 |
| 0.75 | 0.850 | 0.985 | 0.474 |
| 1.0 | 0.702 | 0.877 | 0.291 |
| 0 (undamaged) | 0.962 | | |
