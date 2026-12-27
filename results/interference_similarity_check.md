# Does a new memory displace an old one by resembling it, or by resembling its rival?

Protocol check on training circuits: 2 circuits, three arms, each with learning on and off. Scored against the rules fixed in the spec before the run; the prediction was recorded there too.

New memories in arms B and C are similar to their anchor at 0.55, the same value in both, so the arms differ only in which old memory they resemble. Six memories are tested per circuit, one per overlap in (0.1, 0.25, 0.4, 0.55, 0.7, 0.85), each cued at (0.2, 0.3, 0.45, 0.6, 0.75, 0.9).

## Primary measure: new-memory intrusions as a share of all recalls

Second-list memories winning a recall outright, counted against every recall in the pass rather than against the wrong ones only. The denominator is fixed by the design, which is why this replaced the share-of-wrong measure after the protocol check.

| arm | before | after | rise, learning on | rise, learning off | corrected |
|---|---|---|---|---|---|
| A unrelated - built independently of everything stored | 0% | 2% | +2.1% ± 4.2% | -6.2% ± 4.2% | **+8.3% ± 8.3%** (not beyond 2 SE) |
| B like_target - similar to the memory under test | 0% | 6% | +6.2% ± 12.5% | +0.0% ± 8.3% | **+6.2% ± 4.2%** |
| C like_rival - similar to that memory's partner | 0% | 10% | +10.4% ± 12.5% | +6.2% ± 12.5% | **+4.2% ± 0.0%** |

## The hypothesis test: B against C, paired by circuit

B minus C, over 2 circuits: **+2.1% ± 4.2%**, not clearing 2 SE. B is larger in 1 of 2 circuits.

Neither account is supported over the other by this test. The sign points to resemblance to the target, but within noise, and the rule fixed in advance was 2 SE.

## Secondary: the same thing as a share of wrong recalls only

The measure the rules originally named, kept because it is the one comparable with results/interference.md, and reported with the instability that retired it: its denominator is a handful of recalls per circuit, so a single recall moves it several points.

| arm | rise, learning on | rise, learning off |
|---|---|---|
| unrelated | +3.8% ± 7.7% (2 circuits) | -50.0% ± 33.3% (2 circuits) |
| like_target | +0.0% ± inf% (1 circuits) | +8.3% ± 83.3% (2 circuits) |
| like_rival | +8.3% ± inf% (1 circuits) | +37.5% ± 75.0% (2 circuits) |

## Secondary: is the target still accessible?

Change in the tested memory's own completeness, after the second list minus before, with the learning-off arm subtracted.

| arm | change in completeness |
|---|---|
| A unrelated | -0.051 ± 0.072 |
| B like_target | -0.045 ± 0.019 |
| C like_rival | -0.069 ± 0.016 |

## Secondary: blends or outright intrusions

| arm | pass | correct | blend | wrong | nothing |
|---|---|---|---|---|---|
| unrelated | before | 38% | 15% | 44% | 4% |
| unrelated | after | 25% | 25% | 46% | 4% |
| like_target | before | 40% | 25% | 23% | 12% |
| like_target | after | 29% | 29% | 33% | 8% |
| like_rival | before | 40% | 25% | 23% | 12% |
| like_rival | after | 23% | 25% | 44% | 8% |

## Per circuit

| arm | circuits with a positive corrected rise | wrong recalls scored, before / after |
|---|---|---|
| unrelated | 2 of 2 | 48 / 48 |
| like_target | 2 of 2 | 48 / 48 |
| like_rival | 2 of 2 | 48 / 48 |
