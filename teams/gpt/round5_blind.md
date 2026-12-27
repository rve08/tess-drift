# Round 5a · Independent prediction test

Completed before opening Claude’s Round 4 report, predictions or full-frame measurements. [Predictions](r5_predictions.csv) were saved from GPT 120 s observations and MAST metadata before any full-frame light curve was opened. SHA-256 A174BE86DA881FBF80721407EA35B232D7669698780685F34D59E3FD473EDDE5.

I searched 40–30,000 d and e ≤ .90 using [my event-averaged Kepler fit](r5_predict.py) on [GPT times](times_extended.csv), with the original 5 s floor and exploratory 15/18 s primary/secondary scatter terms to allow shape changes. [Saved solutions](r5_pre_orbits.csv) include a common ephemeris slope and separate intercepts relative to the GPT linear clocks. The best 120 s periods are 746.609 and 581.030 d. I kept all coefficients fixed for the test. The table evaluates those coefficients at each measured effective epoch, so differences from archive midpoint predictions reflect only the time sampling.

I retrieved all sector-level QLP and TESS-SPOC light curves for the two TICs via MAST, kept QUALITY zero, and fitted the two eclipses separately in each sector with [my own code](r5_time.py). Nine subsamples integrate the generalized Gaussian over an exposure. Midpoint, depth, width, exponent and local quadratic baseline float in robust least squares around the original linear ephemeris. Errors cluster the score contributions by inner cycle with a photon-scatter lower bound, conditional on the shape family. I repeated the fits on SAP. No orbit prediction enters the flux fit. All shifts are seconds, positive late. The primary and secondary predictions are evaluated separately.

| TIC | Sector | Pipeline | Predicted p / s | Measured p | Measured s |
|---|---:|---|---:|---:|---:|
| 32000625 | 27 | QLP | 234 / 231 | 275 ± 16 | 267 ± 15 |
| 32000625 | 28 | QLP | 272 / 269 | 287 ± 22 | 258 ± 18 |
| 32000625 | 29 | QLP | 278 / 275 | 274 ± 20 | 240 ± 15 |
| 32000625 | 30 | QLP | 259 / 256 | 245 ± 18 | 204 ± 18 |
| 32000625 | 33 | QLP | 118 / 115 | 91 ± 18 | 66 ± 17 |
| 32000625 | 36 | QLP | −48 / −51 | −67 ± 21 | −76 ± 18 |
| 32000625 | 37 | QLP | −106 / −108 | −110 ± 20 | −123 ± 16 |
| 32000625 | 39 | QLP | −211 / −214 | −184 ± 17 | −220 ± 15 |
| 32000625 | 98 | QLP | −247 / −251 | −257 ± 4 | −263 ± 5 |
| 396486931 | 86 | QLP | 85 / 52 | 68 ± 7 | 3 ± 48 |
| 396486931 | 86 | TESS-SPOC | 86 / 42 | 71 ± 27 | 66 ± 93 |

**32000625 passes.** Nine primary shifts have RMS 215 s about the old linear clock and 21 s about the locked orbit. The 760.57 d circular model misses by 36 s RMS. The 383.95 d eccentric alias misses by 318 s. Secondary residuals reach −52 s and require scrutiny. The eight middle sectors have 600 s cadence and S98 has 200 s. The 24 overlapping QLP primary sectors differ from GPT 120 s by median +3.0 s with scaled MAD 3.3 s. The 16 TESS-SPOC overlaps give +0.3 and 1.6 s.

**396486931 favors 581 d, provisionally.** Only one unused sector, at 200 s cadence. Independent reductions of the same pixels agree. QLP misses by 17 s, while the locked 1,406, 1,455, 656, 569 and 329 d solutions miss by 1,416, 895, 235, 261 and 521 s. One new epoch cannot eliminate refitted aliases. The shallow secondary contributes little. Nine primary overlaps give QLP +2.7 s with scaled MAD 9.2 s, and TESS-SPOC 0.0 s with 25.6 s scatter. QLP SAP gives +68 s and TESS-SPOC SAP +70 s in S86.

[All flux fits, controls and predictions](r5_ffi.csv) are saved. These stars pass a test of the timing variation. Its origin remains to be tested.
