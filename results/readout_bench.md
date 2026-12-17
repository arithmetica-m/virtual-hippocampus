# Which measurements track memory without knowing the answer key?

Circuits 201-212 (frozen circuit, new seeds); 252 simulations. Rules: spec change log 2026-12-17, written before the run. A **proxy** is computable from activity alone; **ground truth** (completeness) needs the stored code. Each condition is compared with the same circuit's control. `damaged` = completeness falls by at least 0.05. A proxy reads `normal` inside mean +/- 2 SD of the controls. No proxy here is a validated stand-in for fMRI, EEG, MEG or LFP; they are measurements internal to the model.

Of 240 perturbed simulations, 124 damaged memory by at least 0.05 and 116 did not.

## Measured while memories are stored

| proxy | balanced accuracy | false rescue | false alarm | correlation with memory change | worst family | spread across families |
|---|---|---|---|---|---|---|
| rate_dg | 49% | 47% | 56% | +0.16 | dg_inh -0.17 | 0.89 |
| rate_ca3 | 60% | 33% | 47% | -0.49 | dg_inh +0.00 | 1.62 |
| rate_dg_i | 52% | 48% | 48% | +0.74 | dg_inh -0.16 | 1.07 |
| rate_ca3_i | 74% | 35% | 18% | +0.21 | dg_inh -0.04 | 1.73 |
| active_ca3 | 76% | 9% | 40% | -0.84 | dg_inh -0.05 | 0.89 |
| sparse_ca3 | 68% | 20% | 43% | -0.79 | dg_inh -0.09 | 0.87 |
| cv_ca3 | 65% | 23% | 47% | +0.77 | dg_inh +0.07 | 0.90 |
| sync_ca3 | 78% | 9% | 35% | -0.85 | dg_inh -0.02 | 0.88 |
| pow_theta | 57% | 67% | 20% | -0.14 | dg_inh -0.16 | 0.82 |
| pow_gamma | 71% | 21% | 36% | +0.19 | ketamine +0.15 | 1.56 |
| pow_theta_gamma | 63% | 58% | 16% | -0.15 | dg_inh -0.19 | 1.34 |

Best in this window: **sync_ca3** (balanced accuracy 78%, false rescue 9%, false alarm 35%, correlation -0.85).

## Measured while asleep, off task

| proxy | balanced accuracy | false rescue | false alarm | correlation with memory change | worst family | spread across families |
|---|---|---|---|---|---|---|
| rate_ca3 | 75% | 0% | 50% | +0.45 | dg_inh -0.04 | 1.55 |
| rate_ca3_i | 79% | 0% | 42% | +0.45 | dg_inh +0.00 | 1.77 |
| active_ca3 | 74% | 34% | 18% | +0.54 | dg_inh +0.03 | 0.75 |
| sparse_ca3 | 79% | 13% | 28% | +0.19 | dg_inh +0.20 | 1.56 |
| cv_ca3 | 80% | 11% | 28% | +0.51 | dg_inh -0.21 | 1.04 |
| sync_ca3 | 81% | 2% | 36% | +0.64 | ca3_inh +0.03 | 0.85 |
| pow_theta | 74% | 1% | 51% | +0.06 | ca3_inh +0.03 | 1.28 |
| pow_gamma | 79% | 7% | 35% | +0.82 | dg_inh -0.04 | 0.92 |
| pow_theta_gamma | 73% | 6% | 48% | -0.01 | dg_inh -0.12 | 1.38 |
| ripple_hz | 66% | 66% | 3% | +0.07 | dg_inh +0.06 | 1.16 |

Carrying no information in this window (identical in every circuit and condition, so not scored): rate_dg, rate_dg_i.

Best in this window: **sync_ca3** (balanced accuracy 81%, false rescue 2%, false alarm 36%, correlation +0.64).

## Measured while recalling

| proxy | balanced accuracy | false rescue | false alarm | correlation with memory change | worst family | spread across families |
|---|---|---|---|---|---|---|
| rate_dg | 55% | 60% | 30% | +0.72 | dg_inh -0.13 | 1.07 |
| rate_ca3 | 88% | 0% | 23% | +0.45 | dg_inh -0.09 | 1.65 |
| rate_dg_i | 58% | 60% | 24% | +0.68 | dg_inh -0.14 | 1.04 |
| rate_ca3_i | 83% | 1% | 34% | +0.43 | dg_inh -0.06 | 1.61 |
| active_ca3 | 86% | 1% | 28% | +0.47 | dg_inh +0.01 | 1.74 |
| sparse_ca3 | 87% | 1% | 26% | +0.47 | dg_inh +0.05 | 1.73 |
| cv_ca3 | 83% | 2% | 32% | -0.19 | dg_inh -0.11 | 1.80 |
| sync_ca3 | 84% | 0% | 33% | +0.45 | dg_inh +0.16 | 1.62 |

Best in this window: **rate_ca3** (balanced accuracy 88%, false rescue 0%, false alarm 23%, correlation +0.45).

## Headline

- **Best proxy overall: rate_ca3, measured during recall** (balanced accuracy 88%, false rescue 0%, false alarm 23%, correlation +0.45).
- It never reads normal while memory is damaged, but it raises a false alarm 23% of the time, so it separates damaged from intact only by over-calling damage.
- Its pooled correlation is +0.45, but within its worst family (dg_inh) it is -0.09: the pooled number comes mostly from differences between causes, not from tracking memory within one cause.
- Correlations move by up to 1.65 between perturbation families, so a proxy validated against one cause need not hold when the cause changes.

Thresholds (0.05 and 2 SD) were fixed before the run. The perturbation is present throughout, so nothing here speaks to when a treatment should act. One circuit design, one memory load.
