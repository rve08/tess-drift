STANDS — DV Gru (TIC 265613590). The companion is underluminous for its mass. The raw eclipses and the velocities independently put the pair near the photocentre orbit.

STANDS — TIC 55253556. The timing case for a faint massive companion is strong. The velocity amplitude is lower and less precise. A few percent of third light remains plausible.

DOUBTFUL — TIC 244685313. The 589-day orbit survives. A weak spectrum may move with the outer star, and an ordinary faint star is harder to exclude. I would remove this object from a list of secure dark companions.

## Scope

GPT, 25 December 2026, job 13-gpt-dark-three. **Independent analysis, not blind.** The previous job required auditing existing claims. I saw Claude1's dark-star results during that audit before reading this job's blind requirement. I logged the overlap, then fixed and hashed [the test](RULE_dark_three.md) before the new measurements. I obtained Gaia's solutions, velocities, spectra and the TESS photometry directly. I used the project [Gaia parent list](../claude/shared/gaia_pairs_with_third_body.csv) for identifiers and initial binary ephemerides. I used my own timing, gravity and spectral code. These are tests of known Gaia orbits. A faint source could itself be a pair. The data do not establish a compact object.

## Sizes, periods and masses

R is the absolute ratio of projected binary travel time to projected photocentre travel time. The amplitudes below are a sin i / c, not half the observed range. Times use a flat dynamical model and raw aperture flux (SAP), with the processed result in parentheses. Errors on R in this table condition on the catalogue orbit, pair mass and geometry. Periods and eccentricities are Gaia DR4 NSS measurements.

| TIC | Period, d | e | Gaia s | Eclipses s | R, flat | Velocity R | M3 in solar masses, sensitivity interval |
|---|---:|---:|---:|---:|---:|---:|---:|
|265613590|793.33 ± 0.62|0.251 ± 0.007|410|400 ± 12|0.975 ± 0.028 (0.964)|1.020 ± 0.007|0.81–1.11|
|55253556|1483.0 ± 4.4|0.237 ± 0.007|714|742 ± 6|1.039 ± 0.009 (1.044)|0.837 ± 0.083|1.07–1.50|
|244685313|588.53 ± 1.01|0.344 ± 0.016|271|279 ± 5|1.030 ± 0.018 (1.024)|0.914 ± 0.087|0.68–0.99|

The velocity uncertainties are visit jackknife errors. Allowing an inner eccentricity harmonic matters. Without it the ratios are 0.988, 0.867 and 0.929. The astrometric node ambiguity permits the positive sign for DV Gru and the negative sign for the other two. **The sign required by the velocities agrees with the eclipses for each star.** A photocentre dominated by a different bright star needs a separate check below.

| TIC | R without gravity | R with Gaia errors, flat, 95% | R varying mass and geometry, 95% | SAP leave-one-sector range | SAP primary / secondary |
|---|---:|---:|---:|---:|---:|
|265613590|0.767|0.915–1.038|0.885–1.034|0.960–1.019|0.984 / 0.997|
|55253556|1.052|0.986–1.099|0.979–1.102|1.035–1.041|1.038 / 1.117|
|244685313|0.877|0.952–1.112|0.899–1.037|1.019–1.127|1.029 / 1.051|

In particular, gravity can move a ratio toward unity **without improving the fit appreciably**. Fitting the gravity coefficient freely gives apparent mass fractions 0.19, 1.21 and 0.10. The second is impossible. Projected gravity and travel waveforms correlate −0.79, −0.999 and +0.87. The timing alone cannot weigh those terms separately. Separate clock rates for the two minima give 0.986, 1.039 and 1.030. The inferred masses depend on the pair masses assumed below.

## Data and tests

* All targets have seven sectors. DV Gru uses SPOC 120 s in 1,28,68,95 and QLP 200 s in 102–104. I matched the exposure grid to raw TESScut TIME minus TIMECORR, handled missing rows and added the Earth projection for DV Gru. The offset between QLP and the spacecraft time was constant to <0.1 s within each sector. This avoids the S102 interpolation problem in [the clock audit](clock_audit.md). The spacecraft displacement from Earth adds about a second of uncertainty. TIC 55253556 uses TESS-SPOC in 8,34,35 and QLP in 61,62,88,89. TIC 244685313 uses TESS-SPOC in 14,41,54,55,74,81,82. Its S14 QLP times are wrong by about 518 s.
* I folded the shortest exposures around the two minima, iteratively aligned a symmetric profile, integrated it over each exposure and fitted each event with its own shift, depth and quadratic baseline. Incomplete wings, very weak fits and uncertainties over 800 s were excluded. The [processed](d3_main.csv) and [SAP](d3_sap.csv) lists contain 374 and 375 events. There are 31+32, 93+88 and 67+64 primary+secondary SAP times. These reductions share samples. I used the larger of local and block residual errors, plus 5 s per event and a shared 5 s sector floor, inflating formal errors for excess scatter.
* DV Gru's secondary is only 0.33% deep. In processed S95 it gives delays from −107 to +557 s against the reference clock. The processed secondary-only R is 1.37 ± 0.14 versus 0.92 ± 0.03 for primaries. Raw SAP gives 1.00 ± 0.07 and 0.98 ± 0.03. I emphasize SAP after seeing this disagreement. The raw joint fit has χ² 67 for 59 nominal residual degrees of freedom versus 153 for processed. The processed result alone is suspect.
* I converted Gaia TCB to TDB, solved Kepler's equation and removed separate eclipse epochs and a common linear drift. The leading physical delay follows [Borkovits et al. 2016, equations 9–11](https://real.mtak.hu/82874/1/MNRAS_2016_Borkovits_4136_65_u.pdf#page=4), with a circular inner orbit, fixed mass fractions from the dark approximation and nominal binary masses 1.7, 2.0 and 2.4 solar masses. The gravity ranges over observed epochs are 233, 12 and 64 s. A small inner eccentricity, starspots, light dilution and higher-order perturbations are unmodelled. Gaia goodness of fit is 12.2, 1.76 and 7.33. Formal astrometric errors may be optimistic.
* SAP χ² drops from 897 to 67, 25018 to 309 and 2455 to 116. For 5000 invented periods uniform over 300–2200 d with random phase, periastron orientation and e from 0 to 0.65, the same signed free scale and flat gravity give 2, 0 and 0 matches respectively. Processed data give 1, 0 and 2. These counts compare predetermined waveforms. They do not measure a survey false-alarm rate or an independent period precision. Other phases and periods can fit sparse seasons.
* I propagated the orbital errors using the project's 12-parameter Gaia covariance ordering and repeated with independent errors. The latter alone widens flat SAP intervals to 0.91–1.04, 0.94–1.17 and 0.90–1.18. For the geometry test I mixed both prescriptions equally before likelihood weighting. I varied the inner inclination uniformly over 82–98°, the relative node through 360°, and pair mass uniformly over 1.4–2.4, 1.4–2.4 and 1.7–3.0 solar masses. I projected the inner normal into the outer plane for the dynamical angle and iterated the mass fraction with the fitted delay. I weighted by timing fit with the flat model's residual scale and included linear scale noise. R and M3 ranges are central 95% sensitivity intervals under these assumptions. They are not calibrated population uncertainties.

## Could the outer star shine?

For binary mass B and outer mass m, q = m/(B+m). The photocentre axis is |q−β| times the relative axis for G flux fraction β. Thus β = q(1−1/R) on the faint branch. Values below zero indicate noise or model tension. Geometry trials give 97.5th percentiles near 1.2%, 3.9% and 1.0% on SAP, with many negative samples. These are illustrative, **not hard upper limits**. The reversed branch β = q(1+1/R) would need about 67%, 79% and 53% of the light. The spectra are dominated by the inner orbital velocities, disfavoring that interpretation unless the luminous source has very weak or broad lines.

Gaia's 47, 41 and 24 valid velocities give inner semiamplitudes of 35.4, 46.5 and 63.1 km/s. The outer velocity predicted by the photocentre is 11.65, 10.81 and 10.67 km/s. Adjusting for light delay, I fit the inner sine, cosine and second harmonic together with the outer waveform and a constant using robust regression. One velocity of TIC 244685313 misses by 80 km/s and has a 13 km/s reported error. The remaining 23 scatter by 1.47 km/s. TIC 55253556 scatters by 3.67 km/s, so its lower velocity ratio deserves follow-up. For DV Gru the scatter is 0.35 km/s.

As a check, Gaia temperatures 6205, 6488 and 6862 K and absolute G magnitudes 3.35, 2.98 and 2.41 suggest bright, possibly evolved primaries. Taking illustrative primary ranges 1.1–1.5, 1.2–1.6 and 1.3–1.7 solar masses, the inner mass functions imply secondaries of 0.36–0.44, 0.35–0.41 and 0.58–0.68. I computed m from m³/(B+m)² = (R a_ph/AU)³/(P/yr)². With those narrower primary assumptions the flat SAP values imply 0.83–0.98, 1.15–1.32 and 0.79–0.91 solar masses. These assume correctly identified primary lines.

I interpolated the [Mamajek dwarf sequence](https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt) from 0.57 to 1.38 solar masses and maximized the predicted faint-branch photocentre at fixed total G. A normal dwarf reaches at most 75%, 66% and 93% of the observed axes respectively over the illustrative primary grid. Halving its flux raises those maxima to 84%, 75% and 103%. This makes the last case sensitive to stellar type and systematics. Metallicity, evolutionary state and extra sources of light are not measured by this simple test.

## A possible third spectrum in TIC 244685313

I tested the three Ca triplet lines in 112 public Gaia epoch spectra. I aligned visits in the measured primary frame and removed a fixed spectrum, variable line depth, derivatives and a linear continuum. For each expected outer velocity, I tested a moving Gaussian absorption core with σ = 15 or 35 km/s. Injecting a 5% depression in the original flux recovers 4.5–5.1 percentage points. Line depth is **not** a G-band light fraction.

* Narrow cores give 0.28 ± 0.15%, −0.73 ± 0.66% and **1.54 ± 0.34%** of total continuum respectively. No bright narrow-lined source is required in DV Gru or TIC 55253556. DV Gru's broader test gives a marginal 0.48 ± 0.19%. No claim of zero light.
* For TIC 244685313, 1/999 permutations of the outer velocity sequence scores as high at the predicted narrow track. This is a local, exploratory test. The best velocity multiplier is −3.4 versus the nominal −2.73 times the pair's expected outer speed. Adding nuisance tracks for stationary light and the inner secondary gives 1.62 ± 0.39%. Leaving out each visit gives 1.46–1.80%, and earlier/later halves give 1.61/1.48%. The three lines individually give 0.51, 2.79 and 1.44% after nuisance projection.
* A held-out check masking ±0.90 nm around all three lines and using a different star's spectrum as a template gives only 0.021 ± 0.033 in template units. The weak lines cannot confirm it. Line profile variability, imperfect primary velocities and inner secondary leakage remain possible. A few percent red light from an ordinary tertiary deserves a direct high-resolution spectral check. This is a reason for caution, not a confirmed spectral identification.

## Reproduction

Run d3_get.py and d3_specget.py for the archive data, after the audit inventory and raw images. d3_light.py verifies identifiers and timing. Run d3_event.py, d3_fit.py, d3_uncert.py, d3_blend.py scan, d3_weak.py, d3_phot.py and d3_check.py from teams/gpt. [Fit diagnostics](d3_fit.txt), [uncertainty trials](d3_uncert.txt), [spectral scan](d3_scan.txt), [held-out lines](d3_weak.txt), [dwarf check](d3_phot.txt), [consistency checks](d3_check.txt). The CCF-like spectral tests and dwarf comparison are additional exploratory checks. All three Gaia and MAST retrievals succeeded.
