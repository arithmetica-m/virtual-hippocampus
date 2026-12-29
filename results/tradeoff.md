# Intervention trade-off map: memory against CA3 activity

Sources: rested_progress.jsonl (commit b9d2ac9), inhibition_progress.jsonl (commit 0bb3b6c); 12 circuits each. A summary of results already scored by their own rules; no new verdicts. Memory = change in recall completeness vs control (mean ± SE), with the learning-off copy subtracted; activity = CA3 firing relative to the matched control.

**How to read each column.** *No clear change* means the point's own mean did not clear twice its standard error across the 12 circuits; it is a statement about one measurement, not about the experiment, whose pre-registered rule needed the effect at 3 of 5 strengths. The activity band is defined operationally as 0.5 to 2.0× the matched control's CA3 rate - a model-relative classification for this comparison, not a clinical reference range. Each point carries one activity value, and the phase it was measured in is printed beside it: *while learning* for learning-only conditions, *at recall* for recall-only conditions and for conditions applied in **both** phases, where the recall window is the one in which recall is scored. No value is averaged or maximised across phases.

| intervention | phase | level | memory change | CA3 activity | class |
|---|---|---|---|---|---|
| scopolamine | learning | 0.1 | -0.025 ± 0.004 | 1.03× (while learning) | worse, activity in normal range |
| scopolamine | recall | 0.1 | -0.009 ± 0.003 | 1.05× (at recall) | worse, activity in normal range |
| scopolamine | learning | 0.3 | -0.072 ± 0.007 | 1.07× (while learning) | worse, activity in normal range |
| scopolamine | recall | 0.3 | -0.032 ± 0.006 | 1.13× (at recall) | worse, activity in normal range |
| scopolamine | learning | 0.5 | -0.117 ± 0.010 | 1.10× (while learning) | worse, activity in normal range |
| scopolamine | recall | 0.5 | -0.037 ± 0.005 | 1.21× (at recall) | worse, activity in normal range |
| scopolamine | learning | 0.7 | -0.148 ± 0.011 | 1.13× (while learning) | worse, activity in normal range |
| scopolamine | recall | 0.7 | -0.058 ± 0.005 | 1.27× (at recall) | worse, activity in normal range |
| scopolamine | learning | 0.9 | -0.163 ± 0.012 | 1.16× (while learning) | worse, activity in normal range |
| scopolamine | recall | 0.9 | -0.070 ± 0.006 | 1.33× (at recall) | worse, activity in normal range |
| ketamine | learning | 0.1 | -0.021 ± 0.006 | 1.08× (while learning) | worse, activity in normal range |
| ketamine | recall | 0.1 | -0.003 ± 0.006 | 0.97× (at recall) | no clear change |
| ketamine | learning | 0.3 | -0.079 ± 0.008 | 1.20× (while learning) | worse, activity in normal range |
| ketamine | recall | 0.3 | -0.025 ± 0.015 | 0.83× (at recall) | no clear change |
| ketamine | learning | 0.5 | -0.151 ± 0.010 | 1.27× (while learning) | worse, activity in normal range |
| ketamine | recall | 0.5 | -0.105 ± 0.016 | 0.55× (at recall) | worse, activity in normal range |
| ketamine | learning | 0.7 | -0.197 ± 0.013 | 1.24× (while learning) | worse, activity in normal range |
| ketamine | recall | 0.7 | -0.278 ± 0.020 | 0.23× (at recall) | worse, circuit quiet (shutdown) |
| ketamine | learning | 0.9 | -0.189 ± 0.012 | 1.11× (while learning) | worse, activity in normal range |
| ketamine | recall | 0.9 | -0.420 ± 0.014 | 0.07× (at recall) | worse, circuit quiet (shutdown) |
| weak DG inhibition | learning | 0.1 | +0.008 ± 0.007 | 1.00× (while learning) | no clear change |
| weak DG inhibition | recall | 0.1 | -0.006 ± 0.007 | 1.02× (at recall) | no clear change |
| weak DG inhibition | both | 0.1 | +0.003 ± 0.010 | 1.01× (at recall) | no clear change |
| weak DG inhibition | learning | 0.3 | +0.007 ± 0.008 | 0.98× (while learning) | no clear change |
| weak DG inhibition | recall | 0.3 | -0.006 ± 0.008 | 1.02× (at recall) | no clear change |
| weak DG inhibition | both | 0.3 | +0.003 ± 0.011 | 1.00× (at recall) | no clear change |
| weak DG inhibition | learning | 0.5 | +0.016 ± 0.010 | 0.96× (while learning) | no clear change |
| weak DG inhibition | recall | 0.5 | -0.008 ± 0.008 | 1.06× (at recall) | no clear change |
| weak DG inhibition | both | 0.5 | +0.004 ± 0.013 | 0.98× (at recall) | no clear change |
| weak DG inhibition | learning | 0.7 | +0.018 ± 0.009 | 0.92× (while learning) | positive estimate at this strength, activity in normal range |
| weak DG inhibition | recall | 0.7 | -0.028 ± 0.007 | 1.10× (at recall) | worse, activity in normal range |
| weak DG inhibition | both | 0.7 | -0.016 ± 0.010 | 1.00× (at recall) | no clear change |
| weak DG inhibition | learning | 0.9 | -0.015 ± 0.007 | 0.72× (while learning) | worse, activity in normal range |
| weak DG inhibition | recall | 0.9 | -0.046 ± 0.008 | 1.18× (at recall) | worse, activity in normal range |
| weak DG inhibition | both | 0.9 | -0.053 ± 0.010 | 0.81× (at recall) | worse, activity in normal range |
| weak CA3 inhibition | learning | 0.1 | +0.003 ± 0.005 | 1.03× (while learning) | no clear change |
| weak CA3 inhibition | recall | 0.1 | -0.002 ± 0.001 | 1.03× (at recall) | worse, activity in normal range |
| weak CA3 inhibition | both | 0.1 | +0.003 ± 0.005 | 1.13× (at recall) | no clear change |
| weak CA3 inhibition | learning | 0.3 | -0.011 ± 0.005 | 1.11× (while learning) | worse, activity in normal range |
| weak CA3 inhibition | recall | 0.3 | -0.003 ± 0.002 | 1.08× (at recall) | no clear change |
| weak CA3 inhibition | both | 0.3 | -0.012 ± 0.007 | 1.53× (at recall) | no clear change |
| weak CA3 inhibition | learning | 0.5 | -0.047 ± 0.005 | 1.24× (while learning) | worse, activity in normal range |
| weak CA3 inhibition | recall | 0.5 | -0.004 ± 0.003 | 1.15× (at recall) | no clear change |
| weak CA3 inhibition | both | 0.5 | -0.057 ± 0.005 | 2.11× (at recall) | worse, circuit over-active |
| weak CA3 inhibition | learning | 0.7 | -0.134 ± 0.009 | 1.48× (while learning) | worse, activity in normal range |
| weak CA3 inhibition | recall | 0.7 | +0.000 ± 0.003 | 1.30× (at recall) | no clear change |
| weak CA3 inhibition | both | 0.7 | -0.142 ± 0.008 | 3.06× (at recall) | worse, circuit over-active |
| weak CA3 inhibition | learning | 0.9 | -0.232 ± 0.009 | 2.19× (while learning) | worse, circuit over-active |
| weak CA3 inhibition | recall | 0.9 | -0.027 ± 0.008 | 1.69× (at recall) | worse, activity in normal range |
| weak CA3 inhibition | both | 0.9 | -0.256 ± 0.010 | 131.13× (at recall) | worse, circuit over-active |

## How many points fall in each class

| class | points |
|---|---|
| worse, activity in normal range | 25 |
| no clear change | 18 |
| worse, circuit over-active | 4 |
| worse, circuit quiet (shutdown) | 2 |
| positive estimate at this strength, activity in normal range | 1 |
