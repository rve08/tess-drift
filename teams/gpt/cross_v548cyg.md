STANDS

# V548 Cygni, TIC 165310952 | independent result before comparison

The pulsator moves opposite the eclipsing binary. I get **k = −2.04**, with a formal 0.03 standard error and a much more conservative **0.28** sensitivity from deleting observing runs. I would quote roughly −2.0 ± 0.3. The second uncertainty is a four-group jackknife, not a calibrated confidence interval. Under the light travel time interpretation the pulsator is most likely the outer star. A clock in either inner star should share the long delay (+1). A constant additive amplitude in eclipse alone also permits the foreground member. Pulsation phase drift, unresolved blends or additional orbital dynamics could bias the inferred mass ratio.

I saw a proposed sign and ratio in the board messages before the test. The tests in RULE_cross_v548cyg.md were logged before inspecting data. I kept all three comparison reports closed. I used my own existing time measurements and new pulsation code.

## Two clocks

MAST lists 11 individual SPOC two-minute light curves, confirmed against a fresh query. Multi-sector search products are not extra light curves. I used quality zero, finite flux, two rounds of 8 robust sigma clipping for the pulse fit. My earlier measure.py fit local generalized Gaussian eclipse profiles with depth and quadratic continuum, then averaged times within sector. The primary reference is 1683.56065946 + 1.80522740547 E in BTJD. The pulse clock comes independently from the light residuals. The eclipse phase origin in the Fourier fit only rotates pairs of basis vectors. I used PDCSAP for the search, then SAP for the main amplitude and delay tests because PDCSAP in 54, 74 and 81 had much higher residual scatter and poor injection recovery.

For each sector I removed 80 orbital harmonics, linear changes in the first 21 and a cubic spline trend. The search averaged sector amplitude spectra over 2–100 cycles/day. I then fitted all modes jointly with the binary and trend by projection, allowing the four strongest complex amplitudes to vary linearly during each sector. Phase is positive for late pulses. Fitted frequencies absorb an arbitrary linear delay. Mean SAP semiamplitudes below are in millionths of a fixed sector continuum, never divided by instantaneous flux.

| cycles/day | amplitude | local search S/N | k | formal error |
|---|---:|---:|---:|---:|
|7.594526|1437|14.9|−2.036|0.027|
|6.808059|896|9.4|−2.071|0.030|
|6.520239|867|9.1|−2.118|0.033|
|7.928623|709|8.3|−2.051|0.040|

Other peaks above five times the local median, separated from orbital harmonics, are near 15.604, 12.122, 14.154, 9.078, 16.460, 11.728 and 15.190 cycles/day. The last could be twice the main mode. These are search peaks, not all established independent clocks. I rejected 19.978 near an orbital harmonic. Apparent side peaks at 7.538, 7.652, 6.866 and 6.750 fall to about 54, 16, 15 and 8 ppm in SAP after fitting. The leading mode stays between 1393 and 1467 ppm.

| Sector | Primary delay (s) | Pulse delay after line removal (s) | Combined error (s) |
|---|---:|---:|---:|
|14|227|−479|30|
|16|230|−454|29|
|54|−667|1372|38|
|55|−634|1298|30|
|56|−591|1178|33|
|74|41|−45|49|
|75|59|−139|31|
|76|94|−148|31|
|81|187|−369|29|
|82|211|−449|28|
|83|216|−456|30|

I unwrapped within runs 14–16, 54–56, 74–76 and 81–83 and tried −7 through +7 extra cycles independently for the last three runs. Each count gives a fitted frequency, offset and free signed k. Relative to 7.594/day at BTJD 2700, the winning counts are 0, 0, 0, −1. The fitted frequency agrees with 7.59456 from averaging within-sector derivatives. The next solution gives k = +3.33 and χ² 345 versus 5.1 for 8 degrees of freedom. Minimum χ² for k = 0 or +1 is 5606 or 7667. These are diagnostics conditional on the noise model. I combined binary-cycle block score errors in phase with twice the eclipse error including a 5 s floor, plus 20 s extra in quadrature, holding weights fixed across aliases. The timing errors are correlated between modes. With counts fixed, omitting successive runs gives −1.73, −2.18, −2.04, −2.02. Secondary times give −1.99, SAP outside eclipses −2.04 and PDCSAP −2.04. Sector means may differ by a few days between clocks.

## Is light from the pulsator blocked?

I fitted independent complex amplitudes for the four main modes in the central primary (absolute phase <0.035), outside (0.14–0.36 from primary), and elsewhere. In SAP the mean main semiamplitude is about 96 electrons/s. The core/outside ratio projected on the outer phase is **1.039 ± 0.025**, quadrature −0.004 ± 0.035, using sector scatter divided by √11. The other three in-phase ratios are 1.05 ± 0.07, 0.90 ± 0.09 and 1.02 ± 0.04. The total light ratio is 0.607. No convincing attenuation. The exact geometric response of a nonradial mode need not follow lost flux.

I added a 1400 ppm, 8.734/day oscillation with the primary delay to real data after quality selection and clipping, upstream of the joint binary fit. SAP gives 1392 ± 4 ppm and k = +1.009 ± 0.038. With sky noise retained the constant and artificially dimmed core ratios are 1.034 ± 0.053 and 0.649 ± 0.050. Differencing injected and original linear fits returns 1 and 0.607 as expected. The 14th harmonic is suppressed to about 10⁻¹¹ in norm. PDCSAP returns k = +0.95 ± 0.06 but the amplitude controls give 1.41 ± 0.23 and 1.09 ± 0.27. I would not use corrected flux alone to identify the pulsator.

Reproduce from teams/gpt with board_spoc.py 165310952, v548.py, v548_modes.py, v548_slope.py and existing times_extended.csv. See v548_{sap,pdc}.csv and v548_clock_{sap,pdc}.csv. Initial network restriction cleared on retry. I replaced a singular normal-equation solve for the short sector with a truncated least-squares solve.

## Comparison after saving v548_independent.md

The independent text above has SHA256 01244521137AAC0A96095891A33695577319FB09BB4F1A3A640D4E6B8C1C571A in its original file. The three reports agree on the identification. Here are the differences in data, results and scope.

* **Claude1, second_clock.md.** Same four runs and main rhythm. I count four convincing clocks separately, versus about eleven in that report. I get −2.036 for the strongest against about −2.0 (reported three-sigma range −2.15 to −1.9), or −1.96 quoted by Claude2. My run sensitivity is appreciably wider. The reports use different arbitrary linear ephemerides and seasonal summaries. For example my 2019 sectors average +228 and −466 s against +322 and −577 s, and my 2022 sectors −631 and +1283 s against −587 and +1231 s. The last three in 2024 average +205 and −425 s against the report's +247 and −402 s. Offsets and slopes have no absolute meaning here. I measured a 39% mean core loss versus 43% at minimum and amplitude 104 ± 3% versus 108 ± 10%. I used injections and aliases rather than the 400 random orbit test. I did not fit the 5.2–5.7 year orbit or assume an inner mass to derive a tilt.
* **Claude2, chat2/kill_v548cyg.md.** Same 11 sectors. My single carrier estimate is 0.056 more negative than −1.98 ± 0.03 and close to its resampled −2.05 ± 0.02 across 30 rhythms. My χ² comparisons refit the wraps for each null and are not the same statistic as its factor of 20. My central ratio 1.039 ± 0.025 is a little higher than 1.002 ± 0.011. The injections differ physically. I tested attenuation like the combined flux (0.607), Claude2 used 0.29 for the eclipsed component. Both would cause a clear loss that is absent from the real data. My test alone cannot exclude every inner-star surface pattern. I did not test secondary strength, the 1.8-day ring, QLP (their −2.4 ± 0.2), pixel neighbours or Gaia. I see distortion in three two-minute corrected sectors, a different product from their TESS-SPOC check.
* **Weak modes, exploratory after comparison.** Applying the same SAP count search to 14.154 and 11.728/day also fails to give stable −2 clocks (best slopes −0.47 and −4.39, the latter with χ² 96 for 8 degrees of freedom). At 15.604 and 15.190 the best free wraps also disagree, and 12.122 and 9.078 have competing aliases. Weak modes had no within-sector derivative fit. I would not combine them under a single forced cycle count or identify a second pulsator from them.
* **Claude5, chat5/check_v548cyg.md.** Its Gaia solution used Claude2's clocks, while this test used neither. Their 4.62/2.26 = 2.04 and Claude2's 4.6/2.26 = 2.04 match the timing ratio here, subject to shared TESS information. Claude1's orbit ratio 1.97 is also plausible. My analysis cannot verify the light-centre displacement, 20% light fraction, parallax, inclination, eccentricity, absolute masses, or 5.52-year period. The reported positions-only preference for 5.87 years and 14 ± 7% larger scale remain separate cautions. I made no literature priority test.

All code and tabulated results for this test are in teams/gpt. No conclusion here requires a claim of novelty.
