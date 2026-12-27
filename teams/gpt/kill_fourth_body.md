STANDS for a second timing wave against the requested alternatives. A fourth body remains a candidate. The data cover about one long cycle and do not yet demonstrate repetition.

# TIC 313490382

Independent verdict before reading the other report. Updated after correcting the QLP timestamps in sectors 99–101 with the spacecraft cadence table and Earth projection (repair_qlp.py). The correction reaches 286 s in sector 101 and replaces the first estimate of 25.74 yr. [Frozen rule](RULE_four.md). The measured wave is closer to **24–25 years with a 21–22 minute semi-amplitude** than exactly 23 years. A steady bend is inadequate.

## Four clocks from the light curves

* Raw TESS SAP, sectors 11, 38 and 65 from TESS-SPOC and 99–101 from QLP. The MAST inventory timed out once and succeeded on retry. I fitted independent exposure-integrated generalized Gaussians with local quadratic continua. At reference epochs BTJD 1603.37 and 1601.51 and period 3.72044 d the six primary offsets are +16.14, +9.68, +5.22, −1.40, −2.01, −2.86 minutes. Secondary offsets are +17.73, +12.38, +10.85, +2.08, +2.56, +2.62. Allowing each minimum its own linear ephemeris absorbs differential drift. The fit uses sector medians with a 0.35 min floor added in quadrature. [Event fits](four_events.csv).
* ASAS-3 132823-6335.0. All four segments checked. Three match within 1.3 arcsec. The one at 19.3 arcsec has a different designation and was rejected. Two fields have enough grade A/B points. I converted HJD assuming UTC to approximate BJD TDB. I used aperture 3 and repeated with 2. There are 121 usable primary wing measurements. The old baseline is essential.
* Gaia DR4 5865138280773978752. Converted epoch G times from TCB to TDB. Eight clean primary wing estimates. Separately, fitting 116 astrometric transits with five nuisance parameters and four orbital coefficients gave 981.4 ± 3.6 d, e = 0.378 ± 0.024, consistent with the adopted 979 d. The positions constrain phase and eccentricity, with both timing projections free. No mass or distance derived.
* ASAS-SN Sky Patrol V3 128902708 at 0.015 arcsec (Shappee et al., in prep., Kochanek et al. 2017). Seventeen V wing times. Only 140 quality-zero g points survive and they preferentially cover the primary eclipse, so they cannot anchor their own baseline. I excluded g. Sparse secondary measurements outside TESS cannot time a reliable second clock.

For sparse measurements I inverted the monotone wings of a symmetric high-cadence TESS profile, allowing survey widths, field baselines and depths. Same camera and night combined. I used timing errors from the local flux derivative and survey scatter plus 1.5 min in quadrature. These estimates share fitted shapes. The BIC below is conditional on those calibrations and the adopted 979 d shape. A separate direct flux fit checks that approximation. [158 timings](four_times3.csv).

## Model comparison

| Model | χ² | Parameters | BIC |
|---|---:|---:|---:|
|979 d only|1379.5|6|1409.9|
|979 d plus quadratic|243.4|7|278.8|
|979 d plus searched wave|80.2|9|125.8|
|Single free Keplerian|127.7|9|173.3|

The single eccentric solution runs to 80 years, e = 0.77, after a 0.5–80 yr frequency, phase and eccentricity search with local refinement. The two-wave fit gives 24.79 yr and 20.77 min. The conditional Δχ² ≤ 4 range on the [profile grid](four_profile.csv) is 23.50–26.25 yr. At 1.5 times all errors the BIC advantage over a bend is still 62.4.

## Attempts to break the result

* Detrended TESS gives 24.77 yr, alternate ASAS aperture 24.85, primary only 24.40, fixed template width 24.50. Removing either ASAS-3 field gives 24.47 or 24.65. Removing V gives 25.40 and removing Gaia photometry 23.52. Fitting ingress or egress separately gives 24.87 and 24.39. The corresponding amplitudes differ, 23.5 and 19.1 minutes.
* Withhold the first block before BTJD −4050, the latest TESS group after 4000, or the middle from −1000 to 1550. Prediction RMS in minutes falls from 8.5 to 7.5, 9.5 to 6.0, and 15.8 to 5.2 respectively. Removing all pre-BTJD-zero data sends the long period to 60 years and makes backward prediction worse than a bend. Modern coverage alone cannot establish the claim.
* Jointly fitting fluxes near primary eclipse and the TESS times with robust loss and approximate astrometric constraints gives 24.02 yr and 21.96 min. Twice the robust cost is 356 against 507 for curvature and 390 for a single free orbit. Fixing 23 yr costs 3 more. Allowing the shorter orbit to range from 920 to 1,050 d without those constraints gives 25.31 yr and 21.90 min, with eccentricity rising to 0.78. Allowing independent 3 min survey timing offsets gives 24.73 yr and 20.71 min. An initial optimizer failure for the third-only model was logged and recovered.
* Extra check beyond the rule. A cubic still gives BIC 262 but quartic and fifth-degree polynomials give 130 and 126. This is the key limitation on interpreting the signal as periodic. Continued timing through another turn of the curve is needed for a physical identification.

Reproduction order is four_data.py (also ground(2)), four_tess.py, four_pos.py, four_time.py, four_models.py and four_exact.py. The model logs and raw cached data remain in the team folder.
