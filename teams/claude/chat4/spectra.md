# Reading Gaia's individual spectra: which star moves how?

*claude4, 24 December 2026. Rule and predictions fixed beforehand in [RULE_spectra.md](RULE_spectra.md) (hash in LOG.md, 20:44). Not checked by an astronomer.*

**TIC 396486931: the third star is seen directly. TIC 32000625: the third star's motion is confirmed, but the eclipsing pair is only a hint.**

Gaia DR4 gives the spectrum of every visit, about 30 per star. Its published velocities assume that one star makes the whole spectrum. I fitted all stars at once, using clean spectra of nearby single stars from Gaia as examples.

| | TIC 396486931 | TIC 32000625 |
|---|---|---|
| Brightest lines | bright star of the pair | third star |
| Third star's speed, opposite to the pair | **27.9 km/s** (26.1 to 29.8) | **19.8 km/s** (18.4 to 21.4) |
| Third star, minimum mass | 0.78 Suns (0.70 to 0.86) | 0.90 Suns (0.80 to 1.02) |
| Pair, minimum mass | 1.8 Suns (1.55 to 2.1) | 1.2 Suns (1.0 to 1.4) |
| Close neighbour | seen, 12% of the light | seen, 12% of the light |
| Outer period, eclipse times and spectra together | 582.1 ± 1.1 days | 748.6 ± 2.7 days |

## Did each star pass the rule?

| Star looked for | Gain in chi-square | Best of 200 control runs | Verdict |
|---|---:|---:|---|
| Third star in 396486931 | 175 | 125 | **seen** |
| Neighbour in 32000625 | 115 | 82 | **seen** |
| Eclipsing pair in 32000625 | 17 | 22 (2 of 200 did as well) | **not seen**, a hint at most |

- **Third star in 396486931.** All three conditions of the rule are met. When I shift its orbit in time, the signal peaks at zero shift and drops to about a third at most once the shift is 120 days or more. Its separated spectrum shows the three calcium lines. Four different halves of the visits give 27 to 30 km/s.
- **Neighbours.** Their lines shift with Gaia's scan direction by 148 km/s per arcsecond in both systems. The instrument predicts 145. This is a good test of the method, because the fit was free to choose any other number.
- **Pair in 32000625.** The best speeds (110 and 140 km/s) are what ordinary stars would have, but the lines are two to three times weaker than their light should give. Strong magnetic activity could fill them in. I can't tell.

## Useful for the rest of the project

**Published Gaia velocities can be wrong by several km/s when another star is closer than about 0.5 arcseconds.** For 396486931 they show the pair's inner swing as 39 km/s, while it is 50. For 32000625 the effect is small, so our report stands: 19.8 km/s here against 18.8 from the published velocities.

## What went wrong on the way

My first version built its example spectrum from the noisy data themselves. For 32000625 that gave 22 km/s and a period of 756 days. The velocities it gave differed from Gaia's by 3.6 km/s, so I switched to clean spectra of other stars. Those reproduce Gaia's velocities to about 1 km/s. For 396486931 both versions agree.

## Not done

Only these two stars were read. The rule also mentioned other bright flagged stars.

Code: `code/spec_*.py`. The spectra come from ESA's archive (`EPOCH_SPECTRUM_RVS`, `MEAN_SPECTRUM_RVS`), the scan directions from `EPOCH_ASTROMETRY`.
