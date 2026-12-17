# Which measurements track memory without knowing the answer key?

Circuits 21-22 (frozen circuit, new seeds); 42 simulations. Rules: spec change log 2026-12-17, written before the run. A **proxy** is computable from activity alone; **ground truth** (completeness) needs the stored code. Each condition is compared with the same circuit's control. `damaged` = completeness falls by at least 0.05. A proxy reads `normal` inside mean +/- 2 SD of the controls. No proxy here is a validated stand-in for fMRI, EEG, MEG or LFP; they are measurements internal to the model.

Of 40 perturbed simulations, 16 damaged memory by at least 0.05 and 24 did not.

## Measured while memories are stored

| proxy | false rescue | false alarm | correlation with memory change | worst family | spread across families |
|---|---|---|---|---|---|
| rate_dg | 31% | 67% | +0.27 | ketamine -0.08 | 0.87 |
| rate_ca3 | 19% | 67% | -0.41 | dg_inh -0.09 | 1.73 |
| rate_dg_i | 25% | 67% | +0.70 | dg_inh +0.44 | 0.50 |
| rate_ca3_i | 0% | 100% | +0.23 | dg_inh +0.05 | 1.83 |
| active_ca3 | 0% | 46% | -0.67 | dg_inh -0.01 | 0.75 |
| sparse_ca3 | 6% | 58% | -0.64 | dg_inh +0.08 | 0.88 |
| cv_ca3 | 0% | 62% | +0.64 | dg_inh -0.08 | 0.88 |
| sync_ca3 | 0% | 88% | -0.67 | dg_inh +0.05 | 0.90 |
| pow_theta | 62% | 8% | -0.39 | dg_inh -0.36 | 0.45 |
| pow_gamma | 6% | 71% | -0.04 | scopolamine -0.05 | 0.79 |
| pow_theta_gamma | 56% | 17% | -0.32 | ca3_inh -0.19 | 0.56 |

Best in this window by the pre-registered rule: **sync_ca3** (false rescue 0%, correlation -0.67).

## Measured while asleep, off task

| proxy | false rescue | false alarm | correlation with memory change | worst family | spread across families |
|---|---|---|---|---|---|
| rate_ca3 | 0% | 58% | +0.26 | ketamine +0.29 | 1.31 |
| rate_ca3_i | 0% | 54% | +0.24 | ketamine +0.28 | 1.53 |
| active_ca3 | 0% | 96% | +0.64 | ca3_inh +0.25 | 0.59 |
| sparse_ca3 | 12% | 17% | +0.23 | ca3_inh -0.13 | 1.38 |
| cv_ca3 | 12% | 12% | +0.42 | ca3_inh +0.13 | 1.18 |
| sync_ca3 | 0% | 54% | +0.47 | ca3_inh +0.01 | 1.27 |
| pow_theta | 0% | 71% | +0.19 | ca3_inh +0.12 | 1.23 |
| pow_gamma | 6% | 21% | +0.85 | dg_inh +0.42 | 0.45 |
| pow_theta_gamma | 0% | 83% | +0.14 | ca3_inh -0.24 | 1.39 |
| ripple_hz | 0% | 50% | +0.01 | ca3_inh +0.15 | 0.95 |

Carrying no information in this window (identical in every circuit and condition, so not scored): rate_dg, rate_dg_i.

Best in this window by the pre-registered rule: **active_ca3** (false rescue 0%, correlation +0.64).

## Measured while recalling

| proxy | false rescue | false alarm | correlation with memory change | worst family | spread across families |
|---|---|---|---|---|---|
| rate_dg | 50% | 42% | +0.68 | dg_inh +0.44 | 0.45 |
| rate_ca3 | 0% | 21% | +0.21 | scopolamine +0.31 | 1.25 |
| rate_dg_i | 56% | 33% | +0.61 | dg_inh +0.44 | 0.47 |
| rate_ca3_i | 0% | 38% | +0.23 | ketamine +0.37 | 1.28 |
| active_ca3 | 0% | 42% | +0.31 | dg_inh -0.10 | 1.55 |
| sparse_ca3 | 0% | 50% | +0.31 | dg_inh -0.04 | 1.55 |
| cv_ca3 | 0% | 42% | -0.01 | dg_inh +0.13 | 1.41 |
| sync_ca3 | 0% | 29% | +0.21 | scopolamine +0.21 | 1.30 |

Best in this window by the pre-registered rule: **sparse_ca3** (false rescue 0%, correlation +0.31).

## Headline

- **Best proxy overall: sync_ca3, measured during learn** (false rescue 0%, false alarm 88%, correlation -0.67).
- A false-rescue rate of 0% means that even the best measurement in this model reads normal that often while the memory is in fact damaged.

Thresholds (0.05 and 2 SD) were fixed before the run. The perturbation is present throughout, so nothing here speaks to when a treatment should act. One circuit design, one memory load.
