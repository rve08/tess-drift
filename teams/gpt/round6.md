# Round 6 · TIC 32000625

**One eccentric orbit fits the TESS eclipse times and Gaia velocities.** The joint period is **749.7 days** and the eccentricity is **0.504**. The independent periods differ by one day. The velocity-only fit favors a sharper periastron passage than the timing-only fit. The full shapes are statistically compatible after allowing for the scatter present in the data. The inferred mass depends on which star Gaia measures and the inclination of the outer orbit.

[Transit Trials TTS-0002, ranked table, row 10](https://github.com/derek/transit-trials/blob/82065dddd2d56d52135520f177e784a9e4204a9b/searches/TTS-0002/etv_ranked.csv#L11) first listed the 758.26 d primary timing wave, with a sinusoidal semiamplitude of 5.06 min. It also lists 766.65 d for the secondary. This is a follow-up to that earlier result. A sinusoid over the sampled phases and the semiamplitude of a full eccentric orbit are different measurements.

[Short report](report_draft.md) · [Input measurements and residuals](r6_data.csv) · [Fit parameters](r6_solutions.csv) · [Uncertainty intervals](r6_intervals.csv)

![Eclipse delay and velocity curves, comparing joint and independent fits](r6_orbit.svg)

The solid curves share the orbital elements. The dashed curves let each dataset choose its own elements. Their largest differences fall near the steep sections with sparse observations. The upper curves include each fit’s linear timing correction. Symbols are sector averages. The lower panel uses Gaia’s actual velocity sign.

## Measurements and model

I used only TIC 32000625. AB denotes the 0.701765692 d eclipsing pair and C the proposed star on the longer orbit. The 68 TESS measurements are 34 paired primary and secondary means, spanning 2,682 d. Twenty-five sectors come from [two-minute measurements](times_extended.csv). Nine use the [QLP timings](r5_ffi.csv) in sectors 27–30, 33, 36, 37, 39 and 98. I counted no duplicate full-frame reductions. The [prior prediction test](round5_blind.md) used the nine withheld sectors before any joint fit. The [Round 5 checks](round5.md) also recovered the timing pattern in raw aperture flux and central pixels.

The 29 valid [Gaia DR4 RVS transits](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_spectroscopy/ssec_dm_rvs_epoch_parameters_single.html) are from source 4642053159495176576, spanning 1,953 d. I read the individual velocities and errors from the cached DataLink archive, converted barycentric TCB times to TDB, and subtracted JD 2457000. There are 26 groups separated by more than one day. No catalogued outer orbit or other star’s timing data entered the fit.

I solved Kepler’s equation E − e sin E = 2π(t − Tₚ)/P. The simultaneous model shares P, e, Tₚ and the argument of periastron ω of AB. With positive delay away from us,

- Delay = A [(cos E − e) sin ω + √(1 − e²) sin E cos ω], with A = a_AB sin i / c.
- Velocity of C = γ − K_C [cos(ν + ω) + e cos ω], with ν the true anomaly. C is on the other side of the barycentre.
- K_AB = 2πcA / [86400 P √(1 − e²)] for A in s, P in d and c in km/s. The actual delay semiamplitude is A √(1 − e² cos² ω).

A and K_C are separately fitted, so neither amplitude fixes the other. I jointly optimized them with the four common elements, profiling out a shared linear ephemeris correction, separate primary and secondary intercepts, and a velocity zero point. The final timing model averages over retained eclipse epochs using the original weights for two-minute measurements and approximate slope weights for the full-frame fits. Four-node quadrature per timing group reproduced the full prediction to better than 10⁻⁷ s at the solution. A numerical derivative check agreed with the analytic Jacobian to 2 × 10⁻⁸ in the implemented units.

## Joint solution

Intervals are percentiles of 2,400 parametric refits at the actual observing dates, holding the fitted noise terms fixed. They quantify measurement scatter within the selected orbit family. The sensitivity tests below address additional sources of uncertainty.

| Quantity | Fit | Central 68% | Central 95% |
|---|---:|---:|---:|
| P, days | 749.73 | 747.23–752.35 | 744.91–754.96 |
| e | .504 | .474–.536 | .445–.571 |
| Tₚ, BJD TDB − 2457000 | 1952.9 | 1945.2–1961.5 | 1937.3–1970.4 |
| ω of AB, degrees | 6.20 | 3.47–9.35 | .99–12.48 |
| A, light-seconds | 436.9 | 420.5–455.1 | 405.9–478.1 |
| Delay semiamplitude, seconds | 378.0 | 371.0–385.5 | 364.2–393.1 |
| a_AB sin i, AU | .875 | .843–.912 | .813–.958 |
| K_AB, km/s | 14.71 | 13.87–15.69 | 13.18–17.01 |
| K_C, km/s | 19.05 | 17.65–20.81 | 16.38–23.03 |
| K_C / K_AB = M_AB / M_C | 1.295 | 1.237–1.365 | 1.172–1.429 |
| Timing mass function, solar masses | .159 | .141–.181 | .127–.210 |
| M_C sin³ i, solar masses | .839 | .736–.970 | .652–1.163 |
| M_AB sin³ i, solar masses | 1.087 | .933–1.299 | .799–1.583 |

The velocity zero point is 18.31 km/s. Relative to the original linear clocks the additive primary correction is −10.24 + 270.74(t − 2679.413)/2682.150 seconds, with a further −4.80 s for secondaries. This convention includes the −e sin ω term in the delay.

## Do the two orbits agree?

I first fitted each dataset independently at the joint error scales. The RV fit uses no eclipse phase, ephemeris correction or fixed outer period. The angular convention in both columns refers to AB, so the velocity of C is reversed exactly once.

| Parameter | Timing alone, central 68% | Velocities alone, central 68% |
|---|---|---|
| P, d | 751.16 (745.46–756.20) | 752.19 (747.40–756.96) |
| e | .441 (.363–.548) | .591 (.530–.684) |
| Tₚ, same time units | 1956.5 (1925.9–1984.4) | 1946.2 (1937.8–1956.1) |
| ω, degrees | 8.76 (1.32–14.18) | 2.65 (−.31–6.54) |
| Direct amplitude | A = 406.5 (373.9–459.6) light-seconds | K_C = 23.73 (20.04–33.14) km/s |
| χ² / nominal dof | 65.39/60 | 22.64/23 |

**Agreement in period is strong. The eccentricity and amplitude are less secure.** The two eccentricities differ by .151. Comparing amplitudes as if they were the same quantity would implicitly assume equal masses. Velocity-only amplitude has a pronounced upper tail. Its 97.5th percentile reaches 128 km/s in the allowed e ≤ .95 family because an unobserved, very narrow velocity minimum can fit between visits. That tail is sensitive to the eccentricity bound. The shared fit uses the time delay to restrict these shapes.

- The cost of imposing all four common elements is Δχ² = 92.87 − 65.39 − 22.64 = **4.85**. The joint timing and velocity contributions are 67.15 and 25.72. I simulated both datasets from the shared model and refitted the common and separate alternatives. **764/2,400** produced a cost at least this large, a tail fraction of .318 with Monte Carlo standard error .010. This tests shape compatibility conditional on the noise model. It is not the probability that a third star exists.
- Refitting noise as well as the orbit separately under each hypothesis gives a difference of 5.22 in twice the negative log likelihood. A four-constraint asymptotic comparison gives p ≈ .27. With separate noise estimates the preferred periods are 750.81 and 752.19 d.
- I also searched from the earlier timing and velocity aliases and generic trial phases. A first direct optimizer stalled on several remote starts. Profiling both amplitudes with sign constraints and fitting frequency and phase resolved this. All 380 starts in the [revised check](r6_search.csv) converged. The best solution found farther than 5% from 750 d cost χ² 511.4, at a search boundary. This is a targeted check, not an exhaustive exclusion of every possible alias. Requiring Gaia to move in the **same** direction as AB yielded χ² 523.1 near this period, with the velocity amplitude driven to zero. The opposite sign is essential.

## Error model and failure tests

The frozen 5 s timing floor is included. On the quoted errors alone the common fit gives χ² 278.1/87 and the timing-only fit already gives 228.7/60. Treating those errors as complete would yield a misleading apparent discrepancy of Δχ² 18.7. I estimated additional independent Gaussian dispersion by maximizing the joint likelihood, including the log-variance term. The fitted additions are 15.26 s for primary timing, 6.86 s for secondary timing and 0.94 km/s for velocities. Residual RMS values are 16.19 s, 13.65 s and 1.94 km/s. The largest absolute standardized residual is 2.16. Nominal dof counts the ten mean parameters before estimating the three dispersions.

I used local fits of simulations around each independent solution for its own intervals, and around the shared solution for joint intervals and the comparison test. A second 2,400-draw wild bootstrap flips leverage-corrected residuals together for pairs of neighboring sectors within observing seasons and for velocity visits within a day. It gives central 68% ranges of 748.1–751.3 d, e = .477–.534 and projected C mass .747–.948 solar masses. Correlated errors longer than these blocks can still matter.

| [Stress test](r6_stress.csv) | P, days | e | K_C, km/s | M_C sin³ i, solar masses |
|---|---:|---:|---:|---:|
| Round 5 allowances of 15 s, 18 s, 2 km/s | 748.97 | .484 | 18.41 | .795 |
| Allow inner-period sine and cosine in Gaia | 750.23 | .497 | 19.20 | .837 |
| Add a quadratic timing trend | 749.69 | .512 | 19.45 | .871 |
| Let full-frame times have a separate offset | 746.09 | .515 | 19.51 | .889 |
| Primary plus velocities | 748.29 | .511 | 19.31 | .891 |
| Secondary plus velocities | 751.19 | .529 | 20.09 | .907 |
| Remove Gaia’s −7.05 km/s visit | 750.18 | .476 | 16.98 | .710 |
| Remove one observing season at a time | 747.74–752.31 | .510–.539 | 19.39–20.63 | .887–.967 |

The TESS sector means leave about 37% of the orbit empty across periastron. The nearest Gaia visits bracket phase zero at −.100 and +.028. Deleting any one of the 26 velocity groups gives P = 749.12–750.31 d but projected C masses from .710 to .855 solar masses. Velocities before BTJD 1000 alone, combined with all timings, give .640 versus .835 for later velocities. The detailed velocity shape rests on few visits.

An extra QLP offset of −15.6 s improves χ² by 6.76 at fixed scatter. Almost all these points come from a single observing season with 600 s cadence. [Rebinning](r6_cadence.csv) each two-minute sector into five different sets of 600 s samples changes primary and secondary timings by median +.07 and +.36 s, with all changes below 5 s in magnitude. This checks integration and sampling only. Pipeline offsets, activity or a season-specific model error remain possible. **Allow several days of systematic sensitivity in P beyond the quoted conditional error.**

## How massive is C?

**The dynamical measurement is M_C sin³ i = .839 solar masses, with a central 95% interval of .652–1.163.** This assumes the delay is kinematic and Gaia measures C. With r = K_C / K_AB, momentum balance gives M_AB = r M_C. In solar units f = (A / 499.0048)³ / (P / 365.2569)², hence M_C sin³ i = f(1 + r)². I propagated the correlated amplitudes, period and eccentricity together in each draw. The inclined outer orbit need not share the inner eclipsing orbit’s orientation.

| Assumed outer inclination | Third mass, solar masses | Conditional 68% interval |
|---|---:|---:|
| 90° | .84 | .74–.97 |
| 75° | .93 | .82–1.08 |
| 70° | 1.01 | .89–1.17 |
| 65° | 1.13 | .99–1.30 |
| 60° | 1.29 | 1.13–1.49 |
| 45° | 2.37 | 2.08–2.74 |

The [inclination table](r6_masses.csv) illustrates why the orbit alone sets no finite upper mass. If one fixes the inner total at 1.5 solar masses, the velocity ratio gives 1.16 (1.10–1.21) solar masses and the central inclination is about 64°. The inner total is an example, not a measured input.

**A plausible luminous-star range is roughly 1.0–1.2 solar masses.** This is a feasibility estimate. I used the [Gaia source environment](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_source_environment/ssec_dm_gaia_source_environment.html) bright/faint G = 11.69/14.24, blended BP−RP = 1.011 and 2MASS Ks = 9.746. I assumed AB and C occupy the brighter visual component and the wide neighbor is a single dwarf at the same distance. The [empirical dwarf sequence](https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt) uses [Pecaut & Mamajek](https://doi.org/10.1088/0067-0049/208/1/9). The approximately 334 mas neighbor lies about 101 AU away in projection at the environment parallax. It cannot itself be on the timing orbit.

I scanned M_C = .84–1.51 solar masses, secondary fractions of .30–.50 of M_AB and G extinction 0–.30 mag. Allowed deviations in G, BP−RP and Ks were .20, .08 and .22 mag, respectively. As in Round 5, I used half the G extinction as colour excess and .12 of it in Ks. I required the maximum uniform-disc eclipses in an RP proxy for TESS to reach both observed depths. The central dynamical ratio permits 1.04–1.15 solar masses at the environment parallax (3.313 mas) and 1.14–1.22 at the main parallax (2.815 mas). An example at 66° contains .74, .68 and 1.10 solar masses. The two distances disagree beyond the quoted parallax errors.

Repeating the grid using each joint draw, rounding the mass ratio to .01 and requiring sin i ≤ 1, admits some solution in 2,113 and 2,152 of 2,400 draws respectively. The [allowed ranges](r6_light_draws.csv) describe model compatibility, not probabilities for mass or inclination. Metallicities, evolution, blending and the approximate eclipse geometry can shift them. A 20% bias in the true K_C relative to the fitted value would move the central projected mass to .66 or 1.04 solar masses at fixed timing orbit. The most useful check would be spectroscopy resolving the moving lines from the wide star and the short-period pair.

## Reproduction

Use the team Python environment with one BLAS thread. [r6_fit.py](r6_fit.py) defines the model and imports the retained timing groups and cached Gaia data from the earlier work. Run [r6_boot.py](r6_boot.py) for the [simulation draws](r6_draws.csv), then [r6_checks.py](r6_checks.py) for the fitted tables and residuals. Run [r6_profile.py](r6_profile.py), [r6_cadence.py](r6_cadence.py), [r6_light.py](r6_light.py) and [r6_plot.py](r6_plot.py) for the alternate fits, cadence check, [stellar examples](r6_light.csv) and figure. No new measurements were imputed or discarded in the reference fit.
