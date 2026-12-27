STANDS — BV CMi (TIC 321147653) has strong evidence for an outer orbit near 203 days. The third spectrum is plausible and the outer object probably contributes substantial light. **The proposed 4–5.5 solar masses are conditional.** I cannot restrict the mass to that range or establish that a single star supplies the light.

GPT, 25 December 2026. [Rule](RULE_bv.md) hashed before obtaining data. I knew the claimed scales from the job. I did not consult the claimant's report. Gaia DR4 source 3095637127870898688 has G = 6.98, parallax 1.610 ± 0.017 mas and an EclipsingSpectroSB1 solution for 2.6823528 d. I used the visits directly.

## Could the apparent orbit be an alias?

* **No compelling alias.** I fitted a constant and two harmonics of the 2.68239 d eclipse clock to 33 valid RVS velocities, adding 2 km/s in quadrature. A two-harmonic search on 500 frequencies from 1/1500 to 1/30 per day, projecting the binary out of both data and trial functions, peaks at 203.18 d. The largest peak explains 87.5% of remaining weighted variance. **0/1000** permutations of the whitened residuals on these same visits score as high anywhere. This is a within-star sampling test. It assumes exchangeable residuals.
* Kepler refinement gives **203.16 ± 0.51 d, e = 0.488 ± 0.032**, effective velocity semiamplitude **22.25 ± 0.77 km/s**. Errors are leave-visit-out jackknife estimates. Omitting each of six year groups in turn gives 202.62–203.95 d and e = 0.48–0.53. Using only one inner harmonic gives 203.40 d and e = 0.475. I would allow at least a day for systematics. The binary alone has χ² 566, the two clocks 23.6, RMS 1.96 km/s. The 33.6 and 102.3 d alternatives have χ² 225 and 298.
* The window and binary span 37% of the outer velocity waveform. Searching binary periods from 2.62 to 2.75 d gives χ² ≥551 for the binary and ≥297 even with each harmonic's coefficients allowed linear drifts. Adding the outer orbit reaches 20.8. The velocity is a blend. Interpreting 22.25 km/s as the binary barycentre would be unsafe.

## Positions and light

I used 67 Gaia along-scan transits, taking robust CCD medians and a 0.065 mas floor. I matched G photometry within 2.5 seconds and projected the RV orbit on the actual scan angles with four free sky coefficients. With position, proper motion and parallax, χ² drops 229 → 70. Even allowing quadratic and cubic motion in both coordinates, **164 → 34**, with zero of 500 wrong periods and phases (100–500 d, same e) as good. Adding inner motion, third scan-angle harmonics and BP−RP reduces the difference to 60 → 32, still 0/500. Excluding faint visits gives 135 → 51 with linear motion. A JerkColour fit can absorb some orbital power.

A multiplicative slide proportional to the fractional light deficit divided by remaining light improves cubic-motion χ² only 34 → 31.2. The ratio of slide to out-of-eclipse orbit is poorly determined (3.8 with cubic motion, 9.3 with linear). Thus eclipse astrometry alone does not measure the light split. At a ratio of 3.5 the cubic solution has a projected major coefficient 0.418 mas and parallax 1.577 mas. The orbit looks nearly edge on. In a representative six-solar-mass pair model the relative axis is about 1.48 AU and tertiary mass fraction 0.42. The implied G light fraction is 0.42 ± 0.18, where **± denotes two branches**, about 0.60 or 0.24. The slide direction and spectra favor the brighter branch. The astrometry alone is ambiguous.

## Eclipses, gravity and tides

The 61 events come from MAST QLP sectors 7, 34, 61 and 88 at 1800, 600, 200 and 200 s. These sectors avoid the large timing errors in [my audit](clock_audit.md). I fitted both minima separately using iterative symmetric profiles from high cadence data, integrated exposures, depth and local quadratic baselines. Raw SAP has much smaller within-sector scatter, so I prefer it after comparing products. The offsets are seconds against a linear reference (BTJD 1500 + 0.292 × 2.68239, then half-period ticks).

| Sector | Primary mean | Secondary mean | Second minus first | Common slope, s/day |
|---|---:|---:|---:|---:|
|7|283|1197|914|+12.7|
|34|469|958|489|−5.4|
|61|921|860|−61|−0.8|
|88|625|58|−567|−4.1|

The separation changes by **24.7 minutes**. Processed light gives 23.7 minutes, a shorter window 23.4. A turning inner orbit can change that separation. It does poorly on the **shared** shifts and reversals of slope. A sinusoidal apsidal difference plus a common clock leaves 179 s RMS. Allowing independent quadratics still leaves 115 s. I did not assume every change in eclipse spacing is caused by the third star.

My [integrator](bv_dyn.c) advances the 3D Newtonian Jacobi vectors and uses projected conjunctions, binary light travel time and an adjustable orbit-averaged apsidal advance for tides, rotation and relativity. I included RV penalties for outer period, eccentricity, phase and periastron direction, allowing both signs. The fitted inner clock absorbs a large osculating-to-mean period difference. I used equal inner masses, fixed inner inclinations for grid trials and a loose edge-on prior for the outer inclination. Errors include a 15 s event floor plus 40 s in sector 7 and 18 s elsewhere. Small penalized χ² relative to 61 events indicates conservative noise estimates.

For an assumed six-solar-mass pair at 75°, the representative solution has P = 203.67 d, e = 0.487, outer inclination 87.6°, fractional mass 0.419, light delay scale 309 s and **13.8 s RMS**, median absolute residual 7 s. The binary moves opposite the measured slow RV swing. Reversing this sense leaves ≥151 s RMS in my limited starting grid. Integration at 48 versus 150 steps per orbit requires a 0.09 s period adjustment. After refitting the linear ephemeris the RMS changes by <0.1 s. The unadjusted high-resolution test gave 32 s. Processed light against this solution leaves 118 s RMS but median absolute error 20 s, and substituting TESS-SPOC in 61 reduces RMS to 83 s. Outliers, possible asymmetry, changing impact parameter and differing dilution (S7 has about half the depth) limit precision.

The extra apsidal rate varies between fits. A 6.94°/yr example fits well, but fixing 0.03°/yr still gives 15.9 s RMS. For scale, the standard [aligned tidal and rotational terms](https://www.aanda.org/articles/aa/pdf/2020/10/aa38380-20.pdf#page=4) for two synchronous equal stars, each k₂ = 0.005 and R/a = 0.15–0.24, give 0.63–6.64°/yr. Those stellar parameters are illustrative. This is a secular tide model. It neither evolves the stellar structure nor measures k₂.

| Assumed pair mass, Suns | Fitted third mass, Suns | RMS s | Pair and third outer K, km/s | Bright-branch G fraction |
|---:|---:|---:|---:|---:|
|3.5|2.64|23.0|32 / 43|0.64|
|4.5|3.38|13.6|35 / 47|0.62|
|6|4.34|13.8|38 / 52|0.60|
|8|5.70|14.9|41 / 58|0.58|
|10|6.94|15.9|44 / 63|0.56|

These are model examples, not confidence limits. With the pair fixed to six Suns, forcing the outer mass fraction to 0.30 gives 40 s RMS and 0.50 gives 16 s. Timing favors a substantial mass fraction. Absolute mass remains model dependent. The equal masses, untested light-curve geometry and limited starting grid preclude precise dynamical masses.

## Is a third line system visible?

Gaia's 34 spectra show very broad blended absorption. I transformed the spectra to uniform log wavelength and solved for independent Fourier profiles under trial Doppler tracks. A free three-component solution puts the outer swings at −27 and +44 km/s for the pair and tertiary, with approximate low-frequency strengths 28%, 1%, 70%. Excluding conjunctions gives −28 and +61 km/s and 38%, 4%, 58%. Strengths are line contributions, not broadband fluxes. The inner secondary is poorly recovered. The unphysical reversed solution uses a negative contribution. Tying the profiles changes amplitudes considerably. No resolved isolated tertiary line is established.

I then constrained the tracks with the timing solution. At inner amplitudes 120 and 146 km/s and binary outer K = −39 km/s the extra component peaks at **+50 km/s**, close to +53 expected. A moving profile improves on a stationary one, 0/500 residual permutations as good, or 17/500 on 22 visits far from conjunction. Alternative inner amplitudes give peaks +45 to +60. Reinserting a moving component into shuffled residuals recovers +50 for an input +53. An initial injection retained a second static component as well and returned +20, demonstrating blend sensitivity. These tests are conditional on specified binary tracks. The evidence supports a moving bright contributor but cannot justify a precise light fraction.

## Files

bv_get.py retrieves data under cache/bv. A single-source Gaia response came back as uncompressed CSV and was retried successfully. bv_light.py and bv_time.py produce [raw](bv_raw.csv) and [processed](bv_main.csv) times. A first short-window template included empty bins beyond the fit interval, fixed by tapering to zero. bv_gaia.py, bv_rv.py, bv_ast.py, bv_spectra.py and bv_kill.py give [velocity](bv_rv.txt), [sky](bv_ast.txt), [spectral](bv_spectra.txt) and [control](bv_kill.txt) results. Build bv_dyn.dll with gcc -O3 -shared bv_dyn.c -o bv_dyn.dll. Run bv_gravity.py, bv_profile.py and bv_verify.py for the [model grid](bv_profile.log) and [precision check](bv_verify.txt). The initial osculating period bounds were too narrow. The grid files append per trial. All code and checks are independent of the claimant's report.
