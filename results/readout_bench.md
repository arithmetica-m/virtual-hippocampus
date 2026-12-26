# Which measurements track memory without knowing the answer key?

Circuits 201-212 (frozen circuit, new seeds); 252 simulations. Rules: spec change log 2026-12-17, written before the run. A **proxy** is computable from activity alone; **ground truth** (completeness) needs the stored code. Each condition is compared with the same circuit's control. `damaged` = completeness falls by at least 0.05. A proxy reads `normal` inside mean +/- 2 SD of the controls. No proxy here is a validated stand-in for fMRI, EEG, MEG or LFP; they are measurements internal to the model.

The `normal` band is deliberately taken across control *circuits*, not from each circuit's own control, because a patient has no pre-disease scan of themselves to be compared against: the realistic test is whether a reading falls inside the spread of healthy individuals. The correlations below are per-circuit differences, which is the easier question, so they flatter the proxies relative to the band test.

`n/a` means the proxy does not vary at all within that family, so no correlation exists and `spread` covers the remaining families only. `works in` counts, among the causes that actually damage memory, those where |correlation| reaches 0.3; a proxy can score `no` under `inverts?` simply by being flat almost everywhere, so read the two columns together. The 0.3 cut is arbitrary and was chosen after the run, for presentation only.

Of 240 perturbed simulations, 124 damaged memory by at least 0.05 and 116 did not.

## Did every cause actually damage memory?

Checked 2026-12-26, after the run. A cause that leaves memory intact gives a readout nothing to track, so correlations inside it are noise and must not be read as a readout failing.

| cause | simulations that damaged memory | mean change in completeness | SD |
|---|---|---|---|
| ca3_inh | 34 of 60 | -0.101 | 0.103 |
| dg_inh | 0 of 60 | +0.004 | 0.024 |
| scopolamine | 41 of 60 | -0.129 | 0.105 |
| ketamine | 49 of 60 | -0.259 | 0.166 |

**dg_inh damaged memory in no simulation at all**, so that family is excluded from the robustness columns below (`spread`, `works in`, `inverts?`) while still being shown per family. This model is left with 3 causes that actually test a readout, not 4.

## Measured while memories are stored

| proxy | balanced accuracy | false rescue | false alarm | correlation, pooled | ca3_inh | dg_inh | scopolamine | ketamine | spread | works in | inverts? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| rate_dg | 49% | 47% | 56% | +0.16 | n/a | -0.17 | +0.67 | -0.22 | 0.89 | 1/3 | no |
| rate_ca3 | 60% | 33% | 47% | -0.49 | -0.91 | +0.00 | +0.71 | -0.06 | 1.62 | 2/3 | **yes** |
| rate_dg_i | 52% | 48% | 48% | +0.74 | n/a | -0.16 | +0.71 | +0.91 | 0.20 | 2/3 | no |
| rate_ca3_i | 74% | 35% | 18% | +0.21 | -0.92 | -0.04 | +0.78 | +0.81 | 1.73 | 3/3 | **yes** |
| active_ca3 | 76% | 9% | 40% | -0.84 | -0.70 | -0.05 | -0.93 | -0.94 | 0.24 | 3/3 | no |
| sparse_ca3 | 68% | 20% | 43% | -0.79 | -0.70 | -0.09 | -0.94 | -0.96 | 0.27 | 3/3 | no |
| cv_ca3 | 65% | 23% | 47% | +0.77 | +0.55 | +0.07 | +0.95 | +0.97 | 0.42 | 3/3 | no |
| sync_ca3 | 78% | 9% | 35% | -0.85 | -0.90 | -0.02 | -0.65 | -0.77 | 0.25 | 3/3 | no |
| pow_theta | 57% | 67% | 20% | -0.14 | +0.34 | -0.16 | -0.49 | -0.46 | 0.82 | 3/3 | **yes** |
| pow_gamma | 71% | 21% | 36% | +0.19 | -0.88 | +0.20 | +0.68 | +0.15 | 1.56 | 2/3 | **yes** |
| pow_theta_gamma | 63% | 58% | 16% | -0.15 | +0.74 | -0.19 | -0.60 | -0.52 | 1.34 | 3/3 | **yes** |

Best in this window: **sync_ca3** (balanced accuracy 78%, false rescue 9%, false alarm 35%, correlation -0.85).

## Measured while asleep, off task

| proxy | balanced accuracy | false rescue | false alarm | correlation, pooled | ca3_inh | dg_inh | scopolamine | ketamine | spread | works in | inverts? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| rate_ca3 | 75% | 0% | 50% | +0.45 | -0.94 | -0.04 | +0.59 | +0.61 | 1.55 | 3/3 | **yes** |
| rate_ca3_i | 79% | 0% | 42% | +0.45 | -0.93 | +0.00 | +0.84 | +0.57 | 1.77 | 3/3 | **yes** |
| active_ca3 | 74% | 34% | 18% | +0.54 | +0.55 | +0.03 | +0.09 | +0.77 | 0.68 | 2/3 | no |
| sparse_ca3 | 79% | 13% | 28% | +0.19 | -0.34 | +0.20 | -0.80 | +0.76 | 1.56 | 3/3 | **yes** |
| cv_ca3 | 80% | 11% | 28% | +0.51 | +0.34 | -0.21 | +0.83 | +0.66 | 0.49 | 3/3 | no |
| sync_ca3 | 81% | 2% | 36% | +0.64 | +0.03 | -0.07 | +0.78 | +0.64 | 0.75 | 2/3 | no |
| pow_theta | 74% | 1% | 51% | +0.06 | +0.03 | -0.11 | -0.62 | +0.65 | 1.28 | 2/3 | **yes** |
| pow_gamma | 79% | 7% | 35% | +0.82 | +0.74 | -0.04 | +0.87 | +0.80 | 0.14 | 3/3 | no |
| pow_theta_gamma | 73% | 6% | 48% | -0.01 | -0.34 | -0.12 | -0.75 | +0.64 | 1.38 | 3/3 | **yes** |
| ripple_hz | 66% | 66% | 3% | +0.07 | +0.23 | +0.06 | -0.65 | +0.51 | 1.16 | 2/3 | **yes** |

Carrying no information in this window (identical in every circuit and condition, so not scored): rate_dg, rate_dg_i.

Best in this window: **sync_ca3** (balanced accuracy 81%, false rescue 2%, false alarm 36%, correlation +0.64).

## Measured while recalling

| proxy | balanced accuracy | false rescue | false alarm | correlation, pooled | ca3_inh | dg_inh | scopolamine | ketamine | spread | works in | inverts? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| rate_dg | 55% | 60% | 30% | +0.72 | n/a | -0.13 | +0.66 | +0.94 | 0.28 | 2/3 | no |
| rate_ca3 | 88% | 0% | 23% | +0.45 | -0.92 | -0.09 | +0.73 | +0.68 | 1.65 | 3/3 | **yes** |
| rate_dg_i | 58% | 60% | 24% | +0.68 | n/a | -0.14 | +0.45 | +0.89 | 0.45 | 2/3 | no |
| rate_ca3_i | 83% | 1% | 34% | +0.43 | -0.92 | -0.06 | +0.69 | +0.53 | 1.61 | 3/3 | **yes** |
| active_ca3 | 86% | 1% | 28% | +0.47 | -0.92 | +0.01 | +0.82 | +0.78 | 1.74 | 3/3 | **yes** |
| sparse_ca3 | 87% | 1% | 26% | +0.47 | -0.92 | +0.05 | +0.81 | +0.80 | 1.73 | 3/3 | **yes** |
| cv_ca3 | 83% | 2% | 32% | -0.19 | +0.90 | -0.11 | -0.90 | +0.23 | 1.80 | 2/3 | **yes** |
| sync_ca3 | 84% | 0% | 33% | +0.45 | -0.91 | +0.16 | +0.65 | +0.71 | 1.62 | 3/3 | **yes** |

Best in this window: **rate_ca3** (balanced accuracy 88%, false rescue 0%, false alarm 23%, correlation +0.45).

## Does a silent circuit carry the correlation?

Added 2026-12-17 after the run, as a check, not a pre-registered measure. Some windows contain no CA3 spikes at all; every proxy then reads its floor while memory is badly damaged, which can produce a correlation by itself.

- learn: no silent windows.

- **sleep: 34 of 240 windows are silent**, all of them ketamine at 0.5, ketamine at 0.7, ketamine at 0.9.

| proxy | pooled | silent windows dropped | change |
|---|---|---|---|
| active_ca3 | +0.54 | +0.28 | -0.25 |
| cv_ca3 | +0.51 | +0.25 | -0.27 **(over half the correlation)** |
| pow_gamma | +0.82 | +0.73 | -0.09 |
| pow_theta | +0.06 | -0.46 | -0.52 |
| pow_theta_gamma | -0.01 | -0.57 | -0.56 |
| rate_ca3 | +0.45 | +0.17 | -0.29 **(over half the correlation)** |
| rate_ca3_i | +0.45 | +0.18 | -0.27 **(over half the correlation)** |
| ripple_hz | +0.07 | -0.26 | -0.32 |
| sparse_ca3 | +0.19 | -0.25 | -0.44 |
| sync_ca3 | +0.64 | +0.47 | -0.17 |

- **recall: 10 of 240 windows are silent**, all of them ketamine at 0.7, ketamine at 0.9.

| proxy | pooled | silent windows dropped | change |
|---|---|---|---|
| active_ca3 | +0.47 | +0.40 | -0.07 |
| cv_ca3 | -0.19 | -0.34 | -0.15 |
| rate_ca3 | +0.45 | +0.38 | -0.07 |
| rate_ca3_i | +0.43 | +0.37 | -0.06 |
| rate_dg | +0.72 | +0.69 | -0.04 |
| rate_dg_i | +0.68 | +0.63 | -0.04 |
| sparse_ca3 | +0.47 | +0.40 | -0.07 |
| sync_ca3 | +0.45 | +0.38 | -0.07 |

## Headline

- **Highest balanced accuracy: rate_ca3, measured during recall** (balanced accuracy 88%, false rescue 0%, false alarm 23%, correlation +0.45).
- It never reads normal while memory is damaged, but it raises a false alarm 23% of the time, so it separates damaged from intact only by over-calling damage.
- Its pooled correlation is +0.45, but that is an average over causes that disagree about its direction: ca3_inh -0.92, scopolamine +0.73, ketamine +0.68. A single pooled number hides a reversal.
- Correlations move by up to 1.65 between perturbation families, so a proxy validated against one cause need not hold when the cause changes.
- **Ranking by balanced accuracy picks the wrong readout.** Keeping one direction across causes matters more than a few points of accuracy.
  - Measured while storing: sync_ca3 (-0.85 pooled, 3/3 causes), active_ca3 (-0.84 pooled, 3/3 causes), sparse_ca3 (-0.79 pooled, 3/3 causes), cv_ca3 (+0.77 pooled, 3/3 causes) keep one direction and work in all 3 causes that damage memory.
  - Measured asleep, off task: pow_gamma (+0.82 pooled, 3/3 causes), cv_ca3 (+0.51 pooled, 3/3 causes) keep one direction and work in all 3 causes that damage memory.
  - Measured while recalling: none does both.
- The per-family columns are the point of this table. A proxy marked **yes** under 'inverts?' has correlations of at least 0.3 in both directions depending on the cause: the same reading means intact memory in one family and damaged memory in another. Added 2026-12-17 after the run, as presentation; no number changed.

Thresholds (0.05 and 2 SD) were fixed before the run. The perturbation is present throughout, so nothing here speaks to when a treatment should act. One circuit design, one memory load.
