# Does a new memory displace an old one by resembling it, or by resembling its rival?

Protocol check on training circuits: 2 circuits, three arms, each with learning on and off. Scored against the rules fixed in the spec before the run; the prediction was recorded there too.

New memories in arms B and C are similar to their anchor at 0.55, the same value in both, so the arms differ only in which old memory they resemble. Six memories are tested per circuit, one per overlap in (0.1, 0.25, 0.4, 0.55, 0.7, 0.85), each cued at (0.2, 0.3, 0.45, 0.6, 0.75, 0.9).

## Primary measure: new-memory intrusions as a share of all recalls

Second-list memories winning a recall outright, counted against every recall in the pass rather than against the wrong ones only. The denominator is fixed by the design, which is why this replaced the share-of-wrong measure after the protocol check.

| arm | before | after | rise, learning on | rise, learning off | corrected |
|---|---|---|---|---|---|
| A unrelated - built independently of everything stored | 0% | 0% | +0.0% ± 0.0% | -1.4% ± 2.8% | **+1.4% ± 2.8%** (not beyond 2 SE) |
| B like_target - similar to the memory under test | 1% | 3% | +1.4% ± 2.8% | +0.0% ± 11.1% | **+1.4% ± 8.3%** (not beyond 2 SE) |
| C like_rival - similar to that memory's partner | 0% | 8% | +8.3% ± 16.7% | -1.4% ± 2.8% | **+9.7% ± 19.4%** (not beyond 2 SE) |

## The hypothesis test: B against C, paired by circuit

B minus C, over 2 circuits: **-8.3% ± 11.1%**, not clearing 2 SE. B is larger in 0 of 2 circuits.

Neither account is supported over the other by this test. The sign points to resemblance to the competitor, but within noise, and the rule fixed in advance was 2 SE.

## Secondary: the same thing as a share of wrong recalls only

The measure the rules originally named, kept because it is the one comparable with results/interference.md, and reported with the instability that retired it: its denominator is a handful of recalls per circuit, so a single recall moves it several points.

| arm | rise, learning on | rise, learning off |
|---|---|---|
| unrelated | +0.0% ± 0.0% (2 circuits) | -16.7% ± 33.3% (2 circuits) |
| like_target | +1.4% ± 2.8% (2 circuits) | -11.7% ± 76.7% (2 circuits) |
| like_rival | +30.0% ± 60.0% (2 circuits) | -16.7% ± 33.3% (2 circuits) |

## Secondary: is the target still accessible?

Change in the tested memory's own completeness, after the second list minus before, with the learning-off arm subtracted.

| arm | change in completeness |
|---|---|
| A unrelated | -0.049 ± 0.004 |
| B like_target | -0.045 ± 0.041 |
| C like_rival | -0.069 ± 0.070 |

## Secondary: blends or outright intrusions

| arm | pass | correct | blend | wrong | nothing |
|---|---|---|---|---|---|
| unrelated | before | 53% | 11% | 28% | 8% |
| unrelated | after | 42% | 12% | 38% | 8% |
| like_target | before | 43% | 26% | 24% | 7% |
| like_target | after | 28% | 31% | 31% | 11% |
| like_rival | before | 43% | 28% | 22% | 7% |
| like_rival | after | 25% | 18% | 44% | 12% |

## Per circuit

| arm | circuits with a positive corrected rise | wrong recalls scored, before / after |
|---|---|---|
| unrelated | 1 of 2 | 72 / 72 |
| like_target | 1 of 2 | 72 / 72 |
| like_rival | 1 of 2 | 72 / 72 |
