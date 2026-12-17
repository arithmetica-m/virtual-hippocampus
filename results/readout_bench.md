# Which measurements track memory without knowing the answer key?

Circuits 201-212 (frozen circuit, new seeds); 252 simulations. Rules: spec change log 2026-12-17, written before the run. A **proxy** is computable from activity alone; **ground truth** (completeness) needs the stored code. Each condition is compared with the same circuit's control. `damaged` = completeness falls by at least 0.05. A proxy reads `normal` inside mean +/- 2 SD of the controls. No proxy here is a validated stand-in for fMRI, EEG, MEG or LFP; they are measurements internal to the model.

Of 240 perturbed simulations, 124 damaged memory by at least 0.05 and 116 did not.

## Measured while memories are stored

| proxy | balanced accuracy | false rescue | false alarm | correlation, pooled | ca3_inh | dg_inh | scopolamine | ketamine | spread | inverts? |
|---|---|---|---|---|---|---|---|---|---|---|
| rate_dg | 49% | 47% | 56% | +0.16 | n/a | -0.17 | +0.67 | -0.22 | 0.89 | no |
| rate_ca3 | 60% | 33% | 47% | -0.49 | -0.91 | +0.00 | +0.71 | -0.06 | 1.62 | **yes** |
| rate_dg_i | 52% | 48% | 48% | +0.74 | n/a | -0.16 | +0.71 | +0.91 | 1.07 | no |
| rate_ca3_i | 74% | 35% | 18% | +0.21 | -0.92 | -0.04 | +0.78 | +0.81 | 1.73 | **yes** |
| active_ca3 | 76% | 9% | 40% | -0.84 | -0.70 | -0.05 | -0.93 | -0.94 | 0.89 | no |
| sparse_ca3 | 68% | 20% | 43% | -0.79 | -0.70 | -0.09 | -0.94 | -0.96 | 0.87 | no |
| cv_ca3 | 65% | 23% | 47% | +0.77 | +0.55 | +0.07 | +0.95 | +0.97 | 0.90 | no |
| sync_ca3 | 78% | 9% | 35% | -0.85 | -0.90 | -0.02 | -0.65 | -0.77 | 0.88 | no |
| pow_theta | 57% | 67% | 20% | -0.14 | +0.34 | -0.16 | -0.49 | -0.46 | 0.82 | **yes** |
| pow_gamma | 71% | 21% | 36% | +0.19 | -0.88 | +0.20 | +0.68 | +0.15 | 1.56 | **yes** |
| pow_theta_gamma | 63% | 58% | 16% | -0.15 | +0.74 | -0.19 | -0.60 | -0.52 | 1.34 | **yes** |

Best in this window: **sync_ca3** (balanced accuracy 78%, false rescue 9%, false alarm 35%, correlation -0.85).

## Measured while asleep, off task

| proxy | balanced accuracy | false rescue | false alarm | correlation, pooled | ca3_inh | dg_inh | scopolamine | ketamine | spread | inverts? |
|---|---|---|---|---|---|---|---|---|---|---|
| rate_ca3 | 75% | 0% | 50% | +0.45 | -0.94 | -0.04 | +0.59 | +0.61 | 1.55 | **yes** |
| rate_ca3_i | 79% | 0% | 42% | +0.45 | -0.93 | +0.00 | +0.84 | +0.57 | 1.77 | **yes** |
| active_ca3 | 74% | 34% | 18% | +0.54 | +0.55 | +0.03 | +0.09 | +0.77 | 0.75 | no |
| sparse_ca3 | 79% | 13% | 28% | +0.19 | -0.34 | +0.20 | -0.80 | +0.76 | 1.56 | **yes** |
| cv_ca3 | 80% | 11% | 28% | +0.51 | +0.34 | -0.21 | +0.83 | +0.66 | 1.04 | no |
| sync_ca3 | 81% | 2% | 36% | +0.64 | +0.03 | -0.07 | +0.78 | +0.64 | 0.85 | no |
| pow_theta | 74% | 1% | 51% | +0.06 | +0.03 | -0.11 | -0.62 | +0.65 | 1.28 | **yes** |
| pow_gamma | 79% | 7% | 35% | +0.82 | +0.74 | -0.04 | +0.87 | +0.80 | 0.92 | no |
| pow_theta_gamma | 73% | 6% | 48% | -0.01 | -0.34 | -0.12 | -0.75 | +0.64 | 1.38 | **yes** |
| ripple_hz | 66% | 66% | 3% | +0.07 | +0.23 | +0.06 | -0.65 | +0.51 | 1.16 | **yes** |

Carrying no information in this window (identical in every circuit and condition, so not scored): rate_dg, rate_dg_i.

Best in this window: **sync_ca3** (balanced accuracy 81%, false rescue 2%, false alarm 36%, correlation +0.64).

## Measured while recalling

| proxy | balanced accuracy | false rescue | false alarm | correlation, pooled | ca3_inh | dg_inh | scopolamine | ketamine | spread | inverts? |
|---|---|---|---|---|---|---|---|---|---|---|
| rate_dg | 55% | 60% | 30% | +0.72 | n/a | -0.13 | +0.66 | +0.94 | 1.07 | no |
| rate_ca3 | 88% | 0% | 23% | +0.45 | -0.92 | -0.09 | +0.73 | +0.68 | 1.65 | **yes** |
| rate_dg_i | 58% | 60% | 24% | +0.68 | n/a | -0.14 | +0.45 | +0.89 | 1.04 | no |
| rate_ca3_i | 83% | 1% | 34% | +0.43 | -0.92 | -0.06 | +0.69 | +0.53 | 1.61 | **yes** |
| active_ca3 | 86% | 1% | 28% | +0.47 | -0.92 | +0.01 | +0.82 | +0.78 | 1.74 | **yes** |
| sparse_ca3 | 87% | 1% | 26% | +0.47 | -0.92 | +0.05 | +0.81 | +0.80 | 1.73 | **yes** |
| cv_ca3 | 83% | 2% | 32% | -0.19 | +0.90 | -0.11 | -0.90 | +0.23 | 1.80 | **yes** |
| sync_ca3 | 84% | 0% | 33% | +0.45 | -0.91 | +0.16 | +0.65 | +0.71 | 1.62 | **yes** |

Best in this window: **rate_ca3** (balanced accuracy 88%, false rescue 0%, false alarm 23%, correlation +0.45).

## Headline

- **Best proxy overall: rate_ca3, measured during recall** (balanced accuracy 88%, false rescue 0%, false alarm 23%, correlation +0.45).
- It never reads normal while memory is damaged, but it raises a false alarm 23% of the time, so it separates damaged from intact only by over-calling damage.
- Its pooled correlation is +0.45, but within its worst family (dg_inh) it is -0.09: the pooled number comes mostly from differences between causes, not from tracking memory within one cause.
- Correlations move by up to 1.65 between perturbation families, so a proxy validated against one cause need not hold when the cause changes.
- **Ranking by balanced accuracy picks the wrong readout.** The winner above inverts: a proxy that keeps its direction across all four causes is worth more than a few points of accuracy, and the non-inverting ones all sit in the sleep window.
- The per-family columns are the point of this table. A proxy marked **yes** under 'inverts?' has correlations of at least 0.3 in both directions depending on the cause: the same reading means intact memory in one family and damaged memory in another. Added 2026-12-17 after the run, as presentation; no number changed.

Thresholds (0.05 and 2 SD) were fixed before the run. The perturbation is present throughout, so nothing here speaks to when a treatment should act. One circuit design, one memory load.
