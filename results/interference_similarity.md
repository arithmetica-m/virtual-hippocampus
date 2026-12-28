# Does a new memory displace an old one by resembling it, or by resembling its rival?

Counted run: 20 circuits, three arms, each with learning on and off. Scored against the rules fixed in the spec before the run; the prediction was recorded there too.

New memories in arms B and C are similar to their anchor at 0.55, the same value in both, so the arms differ only in which old memory they resemble. Six memories are tested per circuit, one per overlap in (0.1, 0.25, 0.4, 0.55, 0.7, 0.85), each cued at (0.2, 0.3, 0.45, 0.6, 0.75, 0.9).

## Primary measure: new-memory intrusions as a share of all recalls

Second-list memories winning a recall outright, counted against every recall in the pass rather than against the wrong ones only. The denominator is fixed by the design, which is why this replaced the share-of-wrong measure after the protocol check.

| arm | before | after | rise, learning on | rise, learning off | corrected |
|---|---|---|---|---|---|
| A unrelated - built independently of everything stored | 1% | 1% | +0.4% ± 1.2% | +0.4% ± 1.6% | **+0.0% ± 1.9%** (not beyond 2 SE) |
| B like_target - similar to the memory under test | 0% | 9% | +8.2% ± 3.5% | +1.4% ± 2.7% | **+6.8% ± 3.1%** |
| C like_rival - similar to that memory's partner | 1% | 6% | +5.1% ± 3.4% | +0.0% ± 1.8% | **+5.1% ± 4.6%** |

## The hypothesis test: B against C, paired by circuit

B minus C, over 20 circuits: **+1.7% ± 4.4%**, not clearing 2 SE. B is larger in 12 of 20 circuits.

Neither account is supported over the other by this test. The sign points to resemblance to the target, but within noise, and the rule fixed in advance was 2 SE.

## Secondary: the same thing as a share of wrong recalls only

The measure the rules originally named, kept because it is the one comparable with results/interference.md, and reported with the instability that retired it: its denominator is a handful of recalls per circuit, so a single recall moves it several points.

| arm | rise, learning on | rise, learning off |
|---|---|---|
| unrelated | +0.5% ± 7.7% (19 circuits) | +1.9% ± 15.3% (20 circuits) |
| like_target | +37.3% ± 13.7% (19 circuits) | +15.1% ± 21.9% (19 circuits) |
| like_rival | +19.7% ± 12.3% (20 circuits) | +16.4% ± 18.8% (20 circuits) |

## Secondary: is the target still accessible?

Change in the tested memory's own completeness, after the second list minus before, with the learning-off arm subtracted.

| arm | change in completeness |
|---|---|
| A unrelated | -0.029 ± 0.012 |
| B like_target | -0.036 ± 0.014 |
| C like_rival | -0.044 ± 0.014 |

## Secondary: blends or outright intrusions

| arm | pass | correct | blend | wrong | nothing |
|---|---|---|---|---|---|
| unrelated | before | 58% | 17% | 17% | 8% |
| unrelated | after | 54% | 20% | 18% | 9% |
| like_target | before | 50% | 21% | 21% | 8% |
| like_target | after | 42% | 28% | 22% | 8% |
| like_rival | before | 51% | 20% | 21% | 8% |
| like_rival | after | 42% | 26% | 25% | 8% |

## Per circuit

| arm | circuits with a positive corrected rise | wrong recalls scored, before / after |
|---|---|---|
| unrelated | 7 of 20 | 720 / 720 |
| like_target | 16 of 20 | 720 / 720 |
| like_rival | 11 of 20 | 720 / 720 |
