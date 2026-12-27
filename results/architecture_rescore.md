# The same verdict, scored a second way

No new simulations: the four inhibition runs re-read with the measure swapped. `own` is the correlation with the memory's own code, which every verdict in this project used. `right` asks only whether that code beat every rival and the response was not silent - 0 or 1 per memory, averaged over the eight.

**Post-hoc.** The pre-registered rule named `own`, so nothing here changes the verdict in [architecture.md](architecture.md). `right` is also the blunter measure, 0/1 over four memories per class against a continuous correlation, so it is the less sensitive test of a small effect and is expected to find less, not more. It is worth reading because the two can move in opposite directions, as the completion map found.

## original (141-152)

| inhibition lost | storing, `own` | storing, `right` | recall, `own` | recall, `right` |
|---|---|---|---|---|
| 10% | +0.003 ± 0.010 | +0.010 ± 0.051 | -0.002 ± 0.001 | -0.016 ± 0.027 |
| 30% | -0.011 ± 0.010 | -0.073 ± 0.037 | -0.003 ± 0.004 | -0.036 ± 0.050 |
| 50% | -0.047 ± 0.011 | -0.130 ± 0.070 | -0.004 ± 0.007 | -0.036 ± 0.054 |
| 70% | -0.134 ± 0.018 | -0.281 ± 0.121 | +0.000 ± 0.007 | -0.052 ± 0.051 |
| 90% | -0.232 ± 0.018 | -0.536 ± 0.116 | -0.027 ± 0.016 | -0.115 ± 0.048 |

`own`: storing damaged at 4 of 5, recall spared at 3 of 5 - **reproduces**. `right`: 4 of 5 and 3 of 5 - **reproduces**.

## frozen

| inhibition lost | storing, `own` | storing, `right` | recall, `own` | recall, `right` |
|---|---|---|---|---|
| 10% | +0.002 ± 0.008 | +0.052 ± 0.081 | +0.001 ± 0.003 | +0.010 ± 0.014 |
| 30% | -0.016 ± 0.012 | +0.005 ± 0.092 | -0.002 ± 0.006 | -0.010 ± 0.034 |
| 50% | -0.058 ± 0.017 | -0.062 ± 0.092 | +0.001 ± 0.007 | +0.047 ± 0.064 |
| 70% | -0.142 ± 0.017 | -0.307 ± 0.144 | +0.001 ± 0.008 | +0.021 ± 0.060 |
| 90% | -0.224 ± 0.020 | -0.526 ± 0.128 | -0.019 ± 0.016 | -0.073 ± 0.085 |

`own`: storing damaged at 4 of 5, recall spared at 4 of 5 - **reproduces**. `right`: 2 of 5 and 5 of 5 - **does not reproduce**.

## mossy

| inhibition lost | storing, `own` | storing, `right` | recall, `own` | recall, `right` |
|---|---|---|---|---|
| 10% | -0.005 ± 0.009 | +0.000 ± 0.041 | -0.000 ± 0.003 | -0.005 ± 0.032 |
| 30% | -0.018 ± 0.012 | -0.062 ± 0.077 | +0.001 ± 0.006 | +0.005 ± 0.029 |
| 50% | -0.046 ± 0.013 | -0.057 ± 0.060 | -0.001 ± 0.009 | -0.021 ± 0.042 |
| 70% | -0.106 ± 0.017 | -0.130 ± 0.093 | -0.010 ± 0.011 | -0.026 ± 0.047 |
| 90% | -0.239 ± 0.017 | -0.406 ± 0.125 | -0.069 ± 0.036 | -0.167 ± 0.102 |

`own`: storing damaged at 4 of 5, recall spared at 4 of 5 - **reproduces**. `right`: 2 of 5 and 4 of 5 - **does not reproduce**.

## recur

| inhibition lost | storing, `own` | storing, `right` | recall, `own` | recall, `right` |
|---|---|---|---|---|
| 10% | -0.003 ± 0.010 | -0.042 ± 0.066 | +0.001 ± 0.003 | +0.021 ± 0.044 |
| 30% | -0.002 ± 0.016 | +0.000 ± 0.058 | -0.002 ± 0.008 | +0.000 ± 0.041 |
| 50% | -0.017 ± 0.018 | -0.083 ± 0.091 | -0.001 ± 0.008 | +0.005 ± 0.032 |
| 70% | -0.054 ± 0.018 | -0.188 ± 0.123 | -0.005 ± 0.009 | -0.026 ± 0.066 |
| 90% | -0.148 ± 0.018 | -0.427 ± 0.156 | -0.003 ± 0.010 | -0.062 ± 0.069 |

`own`: storing damaged at 2 of 5, recall spared at 5 of 5 - **does not reproduce**. `right`: 2 of 5 and 5 of 5 - **does not reproduce**.

## The matched-activity pairs under the second measure

[architecture_activity.md](architecture_activity.md) found pairs of conditions in different designs that stored at nearly the same CA3 rate yet lost different amounts of memory. Those pairs were found with `own`, so they are the other thing a second measure can undercut.

| pair | `own` | `right` |
|---|---|---|
| frozen 50% vs recur 50% | -0.042 ± 0.028 **differs** | +0.021 ± 0.114 |
| frozen 50% vs mossy 10% | -0.053 ± 0.019 **differs** | -0.062 ± 0.118 |
| frozen 70% vs recur 70% | -0.088 ± 0.019 **differs** | -0.120 ± 0.144 |
| frozen 70% vs mossy 50% | -0.096 ± 0.026 **differs** | -0.250 ± 0.177 **differs** |

Under `right`, 1 of the 4 differs rather than 4 of 4. Three keep the sign and one grows (frozen 70% against mossy 50%, -0.096 becoming -0.250); the frozen-against-recur pair at 50% changes sign, though to +0.021 ± 0.114, which is noise either way. So the wiring-beats-activity result is not overturned, but as stated it rests on the finer measure, and only the pair with the largest gap survives the coarser one.

## Do the two measures agree on the verdict?

| run | `own` | `right` | agree |
|---|---|---|---|
| original (141-152) | 4/5, pass | 4/5, pass | yes |
| frozen | 4/5, pass | 2/5, fail | **no** |
| mossy | 4/5, pass | 2/5, fail | **no** |
| recur | 2/5, fail | 2/5, fail | yes |

## What actually differs, and what does not

The two measures barely disagree about the size of the damage. Frozen at 50% is -0.058 ± 0.017 under `own` and -0.062 ± 0.092 under `right`; mossy at 50% is -0.046 against -0.057. The point estimates track each other, and at 70% and 90% `right` is the larger of the two in every run, because losing the memory outright costs more on a 0/1 score than on a correlation. What differs is the spread: `right`'s error bars are five to eight times wider, which is what a 0/1 score over four memories buys.

So the honest reading is uncomfortable but narrow. **Severe loss of CA3 inhibition damages storage on both measures, in all four runs** - 70% and 90% clear 2 SE under `right` everywhere, and the original run clears at 30% and 50% as well. What does not survive the measure change is the *count*: 'damaged at 4 of 5 levels' is a property of `own`, and under `right` the same simulations give 2 of 5 in three of the four runs. The pre-registered rule asks an effect to clear 2 SE at 3 of 5 levels, and that bar is partly a statement about how precisely the measure can see, not only about the effect. A rule fixed in advance does not escape this: it was fixed in advance *for one measure*.

This also flattens the architecture comparison. Under `right`, frozen, mossy and recur all give 2 of 5, so the difference between the designs is itself clearer in `own` than in `right`, and the recur failure reported in [architecture.md](architecture.md) would not have been distinguishable here. That is a limit on how finely this project can resolve architecture effects at all, and it is worth more than the verdict it qualifies.
