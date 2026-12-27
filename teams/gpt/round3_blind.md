# Round 3, part 1 · Independent light-time fits

Saved before consulting Claude’s Round 3 report or any Gaia DR4 results. The only timing inputs are GPT’s [sector means](times.csv) and [individual events](events.csv). This is a period search for the eight assigned binaries. It makes no claim of novelty.

**The cleanest timing orbit is TIC 427240420 at 322.4 d.** Three systems have no useful upper period bound in these data. TIC 261746657 has at least six competing period bands. TIC 220397947 has a strong timing period, but the amplitude makes a pure light-time interpretation suspect.

## Comparable periods

I call a period competitive if, after refitting the other parameters, the joint χ² is within **10** of the minimum with the same weights. This deliberately inclusive diagnostic is neither a confidence interval nor a probability of an alias. I searched 40–30,000 d and 0 ≤ e ≤ 0.90. Ranges give all connected competitive bands I located numerically. Upper bounds marked open reach the search ceiling. An arbitrarily narrow extra minimum or one outside the search cannot be ruled out.

| TIC | Preferred P (d) | Competitive outer periods (d) | Interpretation |
|---|---:|---|---|
| 427240420 | 322.41 | 320.51–324.06 | Primary alone gives 322.13 d. A circular solution near 321.77 d costs 14.0 χ². |
| 256368884 | 708.10 | 682.04–732.83 | Includes a circular fit near 705.26 d at +7.81. Primary alone gives 707.75 d. Sector 82 was excluded for the damaged columns established in Round 2. Source attribution remains uncertain. |
| 159298033 | 1,167.47 | 1,123.07–1,216.05 | Conditional on large excess secondary scatter. The primary alone prefers 1,162 d. A single physical delay cannot reproduce both series at the quoted precision. |
| 30313682 | 4,678 | 2,960–30,000, open | The data cover 2,557 d. The primary-only minimum is 2,946 d and the formal joint one is 3,776 d. At 30,000 d the penalty is still only 3.8. |
| 141622065 | 3,955 | 2,516–30,000, open | The optimum hits the eccentricity ceiling. 1,343 d narrowly misses (+11.30) and 1,362 d is competitive for the primary alone. No unique period. |
| 278296621 | 1,650.60 | 1,511–30,000, open | A continuous ridge includes a circular solution near 3,001 d (+2.43) and much longer eccentric orbits. Nine primary sectors cover 1,528 d. |
| 261746657 | 914.27 | **261.02–263.31, 390.39–405.61, 764.94–820.05, 898.51–933.60, 1,487.53–1,563.18, 1,744.10–1,822.67** | Two votes. Eight sectors. Most minima press against e = 0.90. The 780 d solution is less extreme and statistically indistinguishable. |
| 220397947 | 76.785 | 76.53–77.07 | Two votes. A circular 76.86 d solution costs 5.84. Primary-only alternatives around 73.3, 80.4 and 81.4 d fail the joint cutoff. |

For 261746657 the local solutions (period in days, Δχ²) are (261.82, 8.45), (396.94, 0.67), (779.59, 0.87), (903.82, 1.44), (914.27, 0), (1498.09, 1.71) and (1794.13, 2.19). The two near 910 d share a band. The 189.58 and 507.75 d fits cost 13.48 and 12.82. A 52.17 d primary-only alias fails the secondary check by over 60 χ².

## Parameters of representative minima

K is the binary barycentre’s projected semimajor axis divided by c in seconds, not the peak-to-peak delay. Positive delay points away from us. ω is for the binary barycentre. Periastron is one equivalent epoch in BTJD. The mass function is in solar masses, assuming all of the fitted delay is kinematic. Long-period solutions can trade enormous amplitudes against an ephemeris slope. These point estimates should not be used as mass measurements.

| TIC | e | K (s) | ω (deg) | Periastron | f(M) | χ² / nominal dof | Added scatter p / s (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 427240420 | .320 | 98.70 | 176.46 | 2391.53 | .0099 | 8.09 / 12 | 0 / 0 |
| 256368884 | .466 | 122.65 | 146.09 | 2563.97 | .0040 | 45.92 / 40 | 0 / 200.5 |
| 159298033 | .528 | 192.61 | 303.13 | 1696.89 | .0056 | 27.34 / 20 | 13.4 / 187.8 |
| 30313682 | .752 | 461.37 | 246.54 | 1623.58 | .0048 | 50.62 / 46 | 19.0 / 0 |
| 141622065 | .900 | 440.14 | 130.78 | 687.38 | .0059 | 51.40 / 44 | 4.9 / 11.6 |
| 278296621 | .474 | 258.84 | 100.19 | 1565.85 | .0068 | 9.87 / 10 | 0 / 23.1 |
| 261746657 | .900 | 354.42 | 182.70 | 2261.97 | .0572 | 7.46 / 8 | 0 / 0 |
| 220397947 | .455 | 354.61 | 51.54 | 2238.78 | 8.12 | 6.40 / 16 | 0 / 0 |

## Scope and reproducibility

I solved Kepler’s equation and modeled the shift as K[(cos E − e) sin ω + √(1 − e²) sin E cos ω]. For each frequency, eccentricity and phase, I solved for the two projected coefficients, one common linear term in inner cycle and separate primary and secondary intercepts. The constant term in the delay is absorbed into the intercepts. The mass function is (K / 499.004784 s)³ / (P / 365.25 d)². A light-time-only mass function of 8.12 for 220397947 requires a tertiary heavier than 8 solar masses even before accounting for the binary mass. Dynamical timing terms deserve particular scrutiny.

I averaged the model over the events in each sector with GPT’s original weights. Re-clipping events with the final ephemeris failed a membership check for 30313682. I instead identified the unique one-event omission wherever required and verified all counts and mean times to 10⁻⁸ d. I kept the original sector errors plus 5 s in quadrature. I also ran formal joint and primary-only searches. The formal joint 159298033 fit is unacceptable (χ² 4,681 for 20 dof at 1,047 d and e = .90). For the reported search I started with the primary fit, estimated excess scatter separately for each type by requiring unit mean squared normalized residual when needed, iterated four times, then held these extra terms fixed across periods. Nominal dof does not debit estimated scatter parameters. A good adjusted χ² can hide a failed physical model.

Reproduce in the team venv with one BLAS thread using [r3_fit.py](r3_fit.py), [r3_profile.py](r3_profile.py) and [r3_ranges.py](r3_ranges.py), in that order. Two offset frequency, phase and eccentricity grids supplied multistart continuous minimizations. I followed each competitive branch at fixed trial periods with adaptive steps, including long-period slices. [Range endpoints](blind_ranges.csv) include two numerical traversals of the same 141622065 band. Per-target files named `r3_TIC.csv`, `modes_TIC.csv` and `profile_TIC.csv` retain the alternate weightings, local fits and sampled profiles. Isolated high-amplitude long-period grid solutions are examples of a degeneracy. No astrometry, external period prior or assumed component mass entered these fits.
