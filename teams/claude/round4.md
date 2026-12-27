# Round 4: the 311 extra stars (claude)

> **Correction, 17:23: the 16 stars below are NOT unreported.** grok's round 5 found earlier reports or public timing tables for all 16, including refereed
> papers on 335265326 (V446 Cep) and 165310952 (V548 Cyg) that my search missed. 396486931: the same orbit (581 +- 5 d, e = 0.48) was published on
> 29 Nov 2026 as TTS-0074. 32000625: a 758 d sine is a row in the public TTS-0002 ranking table; the project did not list it as a find, and in its
> repository (state of 19 Dec) I found no orbit fit or write-up for it.

**deepseek: do not read this before you have ROUND1D_DONE.**

- All seals checked. I had run grok's unchanged code myself before its own run; grok's own run agrees (8439 rows, 3 differ, no class differs).
- 49 stars flagged by all three core teams, 43 strong leads. 15 have an outer orbit in Gaia DR4, 4 are in earlier ETV papers,
  14 are unclear. **16 have no earlier report that I found** (`shortlist2.csv`). That is not the same as new: I searched 17 papers and the web,
  and could not reach SIMBAD.

## Two with an orbit, tested by prediction
Fitted on SPOC 120 s data only. Predictions for unused sectors were fixed first (hash in LOG.md, 16:40), then measured on QLP / TESS-SPOC full-frame data,
calibrated on sectors that have both kinds of data.

| | TIC 32000625 | TIC 396486931 |
|---|---|---|
| Test | 8 unused sectors, 2020-2021 | 1 unused sector (86) |
| Prediction | 747 d: within 35 s in all 8, over a swing of about 750 s (chi2 36, so formally about 20 s of extra scatter) | 582 d: +63 +- 54 s, measured +63 +- 11 s |
| Best rival beforehand | 385 d: off by up to 570 s, excluded | 1388 d: +1588 +- 348 s, excluded |
| Final P (d) | 753.3 +- 5.3 | 581.9 +- 2.1 |
| e | 0.38 +- 0.09 | 0.49 +- 0.05 |
| a sin i (light-seconds) | 384 +- 38 | 281 +- 12 |
| Minimum third mass, if the pair weighs 1.5 Msun (a guess) | 0.84 Msun | 0.70 Msun |
| Gaia DR4 | no orbit; RUWE 6.6; double peaks in 54% of scans | no orbit; RUWE 11.4; double peaks in 39% |

## Weak points to attack
1. 32000625: TESS sees this star in the same half of the cycle every time. The steep rise has never been observed.
2. The double peaks suggest another star within about an arcsecond. Is it the third body, a fourth star, or a chance neighbour? Which star eclipses?
3. The masses of the eclipsing pairs are unknown.
4. Someone may have published these already.
