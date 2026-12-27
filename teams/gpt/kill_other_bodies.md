# Additional bodies beyond the Gaia orbits

| TIC | Verdict on a fourth body | Third only | + bend | + wave | Single free | Wave (yr, min) | ΔBIC bend − wave without ASAS-3 | Decisive check |
|---|---|---:|---:|---:|---:|---|---:|---|
| 136272989 | **DOUBTFUL** | 2294.5 | 2234.8 | 2124.7 | 2292.0 | 32.8, 13.6 | −5.2 | Strong extra curvature, but ingress gives 51 yr and egress 28. Direct flux fitting gives 52 yr and 44 min. |
| 182835633 | **DOUBTFUL** | 175.8 | 160.7 | 132.0 | 157.4 | 24.1, 3.5 | −5.5 | Best agreement between timings and flux, but detrended TESS leaves ΔBIC 4.7 and the primary alone 8.1. A different old aperture gives 33 yr and 6.6 min. |
| 412318976 | **DOUBTFUL** | 6001.5 | 1607.7 | 1512.3 | 1645.9 | 46.9, 56.6 | −10.7 | Removing the earliest block gives 33 yr, changing old aperture gives 59. Holding out the late data favours the bend in prediction RMS (19.9 vs 20.9 min). |

Lower BIC is better for the four full-data columns. The wave column gives a fitted period and semi-amplitude. **All three need the old observations to favour a wave over a bend.** With them, the wave improves BIC by 110, 29 and 95 respectively. In all three timing profiles the 60-year upper search edge still lies within Δχ² of 4. Extra structure is credible, especially in the first and third systems. Recurrence and a unique companion interpretation remain open.

## Independent tests

[Rule](RULE_others.md). I used catalogue coordinates, clocks and the three Gaia periods. Independent along-scan fits give eccentricities 0.279, 0.788 and 0.128 at 1551.94, 1281.11 and 1736.44 d. No mass or distance calculation. Two free timing projections share that astrometric shape, with linear ephemerides for each eclipse. Compare a quadratic term, a sinusoid searched from 10 to 60 years, or a single eccentric orbit searched from 0.5 to 80 years. The BIC numbers are conditional on the astrometric elements, the flux templates and assumed errors. Repeat exposures were downweighted but the measurements are correlated. The notably low χ² for 182835633 and high residuals for 412318976 make formal BIC gaps poor measures of discovery confidence.

TESS timings use raw QLP SAP with generalized Gaussian profiles integrated over exposures, corrected clocks in 99–103 and a detrended comparison. Sector 8 detrended fits failed for both minima of 182835633. Raw fits remain. I inverted the wings of empirical TESS profiles for the primary in older surveys, using both minima for 182835633. Each ASAS-3 dataset had to match the designation and coordinates within 20 arcsec. I compared the default and number 2 apertures. Gaia G uses barycentric TDB dates. ASAS-SN V3 is from Shappee et al. (in prep.) and Kochanek et al. (2017).

Three failed local cache writes counted against the shared 40-request daily limit. The corrected path allowed independent ASAS-SN light curves for 136272989 and 412318976. For 182835633 the main comparison excludes ASAS-SN. I also aligned the three supplied Sky Patrol V times from [the shared timing file](../claude/chat2/data/one_body_times.json) using a linear offset against common TESS epochs, with 0.22 min alignment RMS. Adding them gives 23.7 yr, 3.36 min and ΔBIC 28.1. This sensitivity check is not independent.

A separate 120-day block analysis gives ΔBIC 73, 26 and 86, falling to −5.5, −5.7 and −7.0 without ASAS-3. Direct robust flux fits give 52.3, 24.0 and 40.4 years. At 23 years the robust costs rise by 15.0, 0.02 and 55.1. These checks support the need for long-baseline data without securing another orbit.

[Timing fits and leave-outs](other_models.log) · [Block fits](other_blocks.log) · [Flux fits](other_exact.log) · [Timing extraction](other_time.log). Reproduce with lens_fit.py, other_time.py, other_models.py, other_blocks.py and other_exact.py. Per-target timing files, sector fits and period profiles have the prefix other_ followed by TIC.
