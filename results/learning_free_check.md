# Does the confusion result need a memory?

A re-analysis of the counted inhibition run (circuits 141-152, 12 circuits), using the learning-off copies it already contains. **No new simulations, and post hoc:** written 2026-12-26, after the run. Nothing here is re-scored against a new rule; the pre-registered confusion rule is simply applied to the learning-off arm as well, which the original report did not do.

The completeness verdicts in that run already subtract the learning-off copy. The confusion verdicts did not, so they could not tell a change in stored memories from a change in how the circuit answers a cue. A circuit that has stored nothing has no memories to separate, so whatever effect survives there is a response property.

Separation is the pair margin: a memory's match with its own code minus its match with its similar partner's. Healthy circuits sit at +0.148 having learned and +0.125 having learned nothing. Errors are 2 SE over the 12 circuits.

## Inhibition onto DG weakened

| loss | as published | learning off | corrected | circuits agreeing | CA3 rate |
|---|---|---|---|---|---|
| 0.1 | +0.014 ± 0.018 | +0.003 ± 0.010 | +0.011 ± 0.022 | -/12 | 1.01× |
| 0.3 | +0.010 ± 0.020 | +0.006 ± 0.013 | +0.003 ± 0.026 | -/12 | 1.00× |
| 0.5 | +0.025 ± 0.019 ** | +0.012 ± 0.011 ** | +0.012 ± 0.023 | -/12 | 0.98× |
| 0.7 | +0.027 ± 0.013 ** | +0.025 ± 0.010 ** | +0.002 ± 0.016 | -/12 | 1.00× |
| 0.9 | +0.055 ± 0.017 ** | +0.042 ± 0.016 ** | +0.013 ± 0.025 | -/12 | 0.81× |

Levels where the corrected effect still clears 2 SE: **0 of 5** (the run's rule asks for 3).

## Inhibition onto CA3 weakened

| loss | as published | learning off | corrected | circuits agreeing | CA3 rate |
|---|---|---|---|---|---|
| 0.1 | -0.003 ± 0.008 | +0.000 ± 0.000 | -0.003 ± 0.008 | -/12 | 1.13× |
| 0.3 | -0.025 ± 0.015 ** | +0.000 ± 0.000 | -0.025 ± 0.015 ** | 11/12 | 1.53× |
| 0.5 | -0.058 ± 0.009 ** | +0.000 ± 0.001 | -0.058 ± 0.009 ** | 12/12 | 2.11× HIGH |
| 0.7 | -0.102 ± 0.010 ** | -0.000 ± 0.002 | -0.102 ± 0.010 ** | 12/12 | 3.06× HIGH |
| 0.9 | -0.147 ± 0.015 ** | -0.000 ± 0.002 | -0.147 ± 0.016 ** | 12/12 | 131.13× HIGH |

Levels where the corrected effect still clears 2 SE: **4 of 5** (the run's rule asks for 3).

## How much the two controls are worth

They are not equally stringent, and the asymmetry matters.

Weakening CA3 inhibition in a circuit that never learned barely does anything: at the strongest level CA3 runs at 0.20× normal with learning off against 131.13× with learning on. The runaway needs the strengthened recurrent synapses that learning creates. So the CA3 confusion effect cannot be a pure response property, but the control passes largely because the manipulation is inert without learning, which is weaker evidence than it looks.

Weakening DG inhibition acts on the feedforward path and changes the cue response whether or not anything was stored, so there the learning-off arm is a real test, and it is the one that fails.

## What changes

- **Withdrawn: "weak DG inhibition makes similar memories less confused".** Almost all of it is present in a circuit that stored nothing, so it is a change in how the circuit answers a cue, not a change in the memories. The model was never disagreeing with people here; an uncorrected measure was reading a response change as a memory change.

- **Kept: "weak CA3 inhibition makes similar memories more confused".** It needs learning and it is graded with the loss. One caveat the original report did not draw out: of the four levels at which it holds, only 0.3 leaves CA3 activity inside the normal band. The rest are flagged over-active, and at 0.9 the circuit is in a seizure-like state. The effect is already there at 0.3 (11 of 12 circuits), so it is not only a runaway artefact, but the large numbers come from a regime we flag.

- The same correction should be applied to any future separation measure in this project before it is reported.
