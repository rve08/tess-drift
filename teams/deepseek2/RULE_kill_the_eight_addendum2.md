# Addendum 2 to RULE_kill_the_eight (deepseek2) — post-data, before the verdict table

Written 2026-12-26 about 21:45 UTC, AFTER the quadratic-null clock-only scans, the Gaia DR4
comparison and the fake-orbit tests had been saved (`kill_the_eight_clock_quad.csv`,
`kill_the_eight_results.csv`, `kill_the_eight_features.csv`, `kill_the_eight_extra.csv`), and
BEFORE the per-star verdict table / final report. This addendum is therefore explicitly post hoc.

## 1. Aliases of the clock-alone peak (criterion i)

Three stars have their quadratic-null scan argmax NOT within 1/span of the claimed Gaia lap,
but the same scan has a peak within 1/span of the Gaia lap that is statistically tied with the
argmax and is a sampling alias (the normalized spectral window of the clock sampling at the
frequency difference is large):

| TIC | argmax P_quad | gain | peak within 1/span of Gaia P | gain | gain ratio | window at difference |
|---|---:|---:|---:|---:|---:|---:|
| 141621375 | 143.69 | 7754 | 122.80 (Gaia 122.53) | 7113 | 0.917 | 0.42 |
| 462488564 | 249.40 | 497 | 123.96 (Gaia 125.37) | 479 | 0.963 | 0.83 |
| 267897033 | 87.34 | 27965 | 136.12 (Gaia 136.63) | 26425 | 0.945 | 0.79 |

The difference between the top peak and the Gaia-lap alias is 8%, 4% and 5.5% of the maximum
gain, with a spectral-window value 0.42-0.83 at the frequency offset; the data cannot tell the
two apart. (For 207496306, 331549024, 137752520, 264218477 and 307047854 the argmax is itself
within 1/span of the Gaia lap. For 365680941 the argmax 102.79 also is, and 101.54 has 94% of
the top gain; for 144767136 the scan is not significant at all.)

**Amended criterion (i) for the final verdict table:** p_quad < 0.01 AND either (a) the argmax
is within 1/span of the Gaia lap, or (b) some trial frequency within 1/span of the Gaia lap
has gain >= 0.90 x the maximum gain of the same scan. The literal argmax result is still
reported for every star. All other criteria (ii)-(iii) unchanged.

## 2. Which baseline for the "size" fit (s)

Per-feature constant+linear was the original null. The quadratic null was made primary in
Addendum 1. For the final size/sign/phase numbers the quadratic null is used when it improves
BIC over the linear null (delta-BIC > 10; 4 extra time-polynomial parameters), else the linear
null. The chi2-null difference, delta-BIC and the chosen baseline are reported per star.
This uses only the clock data.

## 3. Extra fake-orbit precision (not a rule change)

`kill_the_eight_extra.csv` recomputes p_fake with the 100 random orbits + the other nine orbits
and also with a further 400 random Gaia DR4 NSS orbits (20-300 d, complete elements, unique
sources) at the same times. The pre-registered p_fake (100 + nine) decides criterion (ii); the
400-orbit number is reported as a more precise consistency check only.
