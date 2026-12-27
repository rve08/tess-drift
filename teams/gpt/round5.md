# Round 5 · Are the two timing orbits real?

**Both survive. TIC 32000625 has the stronger independent confirmation.** The TESS timings give a 750.7-day light-time orbit. A search of Gaia’s individual velocities alone gives 752.4 days and the velocities run opposite to the predicted motion of the eclipsing pair. That is the expected sign if the measured spectrum is dominated by the third star.

**TIC 396486931 favors 582.7 days.** A nearly equal-brightness star 41″ away fails the pixel test. The timing period survives a change of aperture and is supported by Gaia velocities after fitting the inner orbit. The velocity period by itself is ambiguous. With two difficult TESS sectors removed, a 738-day timing alias ties. The velocities disfavor that alias.

**Both targets have a much wider visual companion in Gaia DR4.** The projected separations are about 101 and 44 AU. Neither visual companion can explain a roughly two-year orbit at those distances. If physically associated, each system could contain at least four stars. TESS does not resolve the close visual pairs. I make no priority or discovery claim.

![TESS delays and independent Gaia velocities at the timing periods](r5_evidence.svg)

The upper panels remove the inner linear ephemeris and separate eclipse offsets. The lower panels remove a fitted velocity zero point and inner sinusoid. The timing solution fixes the outer phase and shape. Only the signed velocity scale floats. Error bars include the extra scatter described below.

## A · Predictions tested before comparison

The [independent record](round5_blind.md) and [full-frame measurements](r5_ffi.csv) were saved and hashed before I opened [Claude’s Round 4 report](../claude/round4.md). I froze [predictions](r5_predictions.csv) using the GPT 120 s observations before opening any full-frame light curve. I used the original linear clocks, with no adjustment to match Claude. The two reductions of sector 86 share exposures.

| TIC | Unused data | Result on the frozen clock |
|---|---|---|
| 32000625 | QLP 27, 28, 29, 30, 33, 36, 37, 39 and 98 | Primary RMS was 215 s about a line and 21 s about the 746.61 d prediction. A 383.95 d prediction missed by 318 s RMS. S27 missed the best prediction by +41 s and the S30 secondary by −52 s. |
| 396486931 | QLP and TESS-SPOC 86 | QLP +68 ± 7 s and TESS-SPOC +71 ± 27 s against +85 and +86 s. The locked 1,406 d solution missed by 1,416 s. The weak secondary does little to distinguish models. |

I find the same broad pattern as Claude. My inventory also includes S98 of 32000625, with a primary at −257 ± 4 s against −247 s. My largest primary error in the original eight sectors exceeds Claude’s 35 s. The QLP primary overlap offsets have scaled MADs of 3.3 and 9.2 s, respectively. Prediction residuals also contain orbit uncertainty. The shifts in this table depend on the chosen ephemeris.

## B · Orbit fits and attempts to break them

I combined the original GPT sector means with **one** QLP measurement per type in each unused sector. I averaged the predicted signal over the retained single eclipses for the 120 s data and over approximate slope-weighted cycles for QLP. The delay is K[(cos E − e) sin ω + √(1 − e²) sin E cos ω], positive away from us. I fitted a shared slope and two intercepts. K is a projected semimajor axis divided by c. Times are BJD TDB minus 2457000.

| Timing fit | TIC 32000625 | TIC 396486931 |
|---|---:|---:|
| Sector count, primary + secondary | 34 + 34 | 10 + 10 |
| Period, days | 750.66 | 582.71 |
| Profile Δχ² ≤ 1, days | 743.50–757.27 | 578.70–586.86 |
| Profile Δχ² ≤ 10, days | 728.02–769.03 | 570.19–596.26 |
| e | .402 | .496 |
| K, light-seconds | 393.8 | 280.6 |
| ω of the eclipsing pair | 10.65° | 87.35° |
| Equivalent periastron epoch | 1958.60 | 2628.99 |
| Mass function, solar masses | .1164 | .0699 |
| Minimum mass if inner total is 1.5 solar masses | .867 | .696 |
| Timing χ² / nominal dof | 37.11/60 | 2.61/12 |
| Primary / secondary RMS, s | 13.3 / 15.8 | 2.7 / 19.7 |
| Primary-only / secondary-only P, days | 746.63 / 759.92 | 582.78 / 581.59 |
| P and χ² with only the original 5 s floor | 747.04, 228.73/60 | 582.70, 4.04/12 |

I kept the same 15 s primary and 18 s secondary allowances as in the prediction test, added in quadrature to the reported errors and 5 s floor. These are conservative working weights, especially for 396486931. The formal fit fails for 32000625. The two timing series share systematics, and the profile ranges are conditional diagnostics. In 300 local Gaussian refits the middle 68% for e and K were .31–.55 and 360–461 s for 32000625, .44–.63 and 266–319 s for 396486931. Both results are compatible with Claude’s periods, eccentricities and amplitudes within those uncertainties.

### Rival periods

I searched 40–30,000 d and 0 ≤ e ≤ .90 with repeated phase and frequency starts. I followed good modes at fixed P and relaxed the leading solutions to e ≤ .975. I found one connected Δχ² ≤ 10 band per target with all data. A narrow missed solution remains possible. Values below are χ² costs above the best timing model.

- **32000625.** The circular 769.37 d solution costs 30.83. The best separated alias is 393.97 d at +1,483, still over +1,425 at the higher e cap. Fixing P to 385 d gives χ² 2,393. Removing any one of the four broad observing groups leaves the preferred mode between 736.43 and 755.91 d. The closest separated rival costs at least 56. Removing S98 alone gives 750.94 d. The sector means leave 37% of one folded cycle empty across periastron. The sharp rise is inferred from the model. The uncertainty in eccentricity and hence mass deserves particular caution.
- **396486931.** A circular 583.68 d fit costs 47.65. The main separated minima are 1,216.07 d (+67.58), 266.85 d (+70.84), 674.24 d (+72.09) and 1,023.00 d (+96.29). The first three hit e = .90. Raising the cap retains penalties above 59. Omitting S86 brings back 1,406 d at +1.12. Omitting S18–19, S52–53, S58–59 or S73 individually as groups leaves aliases at 1,186, 737, 1,042 or 1,821 d within 5. Removing S25–26 together yields 738.00 versus 581.55 d at χ² 1.84 versus 1.86. With both sectors included the fixed 738 d fit gives χ² 475. The velocity comparison below matters here.

[32000625 modes](r5_fits_32000625.csv) · [396486931 modes](r5_fits_396486931.csv) · [fixed-period checks](r5_fixed.csv) · [32000625 omissions](r5_omit_32000625.csv) · [396486931 omissions](r5_omit_396486931.csv)

## Independent test with Gaia DR4 velocities

I downloaded the individual [Gaia RVS transits](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_spectroscopy/ssec_dm_rvs_epoch_parameters_single.html) through ESA DataLink. All 29 and 31 reported velocities passed the Gaia validity flag. I converted their barycentric TCB times from JD 2455197.5 to TDB. I differentiated the TESS timing model analytically, giving v_AB = c d(delay)/dt. A velocity trace dominated by AB should have a positive scale near one. A trace dominated by C should have a negative scale near −M_AB/M_C. A composite spectrum can bias both.

I fitted a constant and free sine and cosine at the inner period, evaluating the inner phase with the timing correction. Then I added the predicted outer velocity multiplied by one signed coefficient. To allow for spectral blending and excess scatter, I added 2 and 5 km/s in quadrature respectively. These rounded values are exploratory. Errors on the coefficient below condition on the timing shape and adopted velocity noise.

| Check | 32000625 | 396486931 |
|---|---:|---:|
| Inner model χ² → with outer term | 240.45 → 19.86 | 61.61 → 30.09 |
| Residual RMS, km/s | 8.43 → 2.29 | 7.23 → 5.07 |
| Signed scale | −1.301 ± .088 | +.743 ± .132 |
| Inner semiamplitude, km/s | 1.09 | 40.15 |
| Scale after dropping each one-day neighborhood | −1.36 to −1.20 | +.68 to +.83 |
| Earlier / later than BTJD 1000 | −1.06 / −1.50 | +.69 / +.69 |
| Scale outside inner conjunctions | −1.31 | +.90 |
| Fraction of phase shifts fitting at least as well | .0076 | .0079 |

The last row shifts the outer curve through 10,000 phases, refitting both signs and the nuisance coefficients. This is a fixed-shape diagnostic, not a discovery false-alarm rate. Including a second inner harmonic gives −1.29 and +.74. With a linear inner phase and **no timing correction** the scales are −1.30 and +.75. None of 25,000 permutations of whitened inner-model residuals reached the fixed-template improvement in either target. Residual exchangeability is uncertain. Local propagation of timing-shape uncertainty alone gives scale 5th–95th percentiles of −1.30 to −.79 and +.58 to +.75.

- **32000625.** Searching the velocities alone for an outer period from 100 to 3,000 d with e ≤ .85 gives 752.43 d, e = .58, χ² 11.55. The next separated mode I found at 1,478 d gives 100.64. The 752.43 d period costs only .07 on the TESS profile. The near-absence of the 0.70 d velocity and strong reversed outer motion favor a luminous third spectrum. Letting the timing shape move to improve both data sets gives 749.5 d, e = .477, K = 426 s and scale −1.31. If Gaia tracks only C this implies M_C sin³ i ≈ .79 solar masses from f(M)(1 + |scale|)². I would not infer a precision mass from the single-template velocities.
- **396486931.** Gaia clearly follows the 1.024 d inner pair. The RV-only search prefers 545.86 d at the e ceiling (χ² 22.69), with 268.66 and 289.52 d at 26.15 and 27.81. Their timing χ² values are 177, 95 and 517. The velocity-only period is not unique. The 738 d solution obtained without S25–26 gives velocity χ² 58.99 versus 26.70 at 581.55 d, with common inner-phase treatment. Relaxing the timing orbit to improve both datasets gives 584.2 d and e = .61. The result supports a long-period perturbation, while spectral dilution or departures from a simple Keplerian curve remain plausible.

[Transit data for 32000625](r5_rv_32000625.csv) · [Transit data for 396486931](r5_rv_396486931.csv) · [velocity stress tests](r5_velocity.csv) · [RV-only modes](r5_rvscan.csv)

## C · Which star eclipses?

I queried the [Gaia DR4 main catalogue](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_main_source_catalogue/ssec_dm_gaia_source.html) in two 46.8″ cones, including all 19 returned IDs in the [two-body orbit check](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_non--single_stars/ssec_dm_nss_two_body_orbit.html). The main and supplementary two-body tables, acceleration table and multiple-orbit table have no match. Claude’s RUWE and multiple-peak numbers reproduce. The [source environment](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_source_environment/ssec_dm_gaia_source_environment.html) required searching **parent_source_id**. Searching source_id alone missed both pairs.

| Gaia DR4 quantity | 32000625 | 396486931 |
|---|---:|---:|
| Parent source ID | 4642053159495176576 | 572053398603065728 |
| RUWE, multiple peaks | 6.58, 54% | 11.35, 39% |
| Main parallax, mas | 2.815 ± .127 | 3.941 ± .197 |
| Environment primary parallax, mas | 3.313 ± .019 | 4.894 ± .022 |
| Environment companion parallax, mas | 3.386 ± .078 | 4.939 ± .083 |
| Environment companion ID | 4642053159495176579 | 572053398603065731 |
| Environment G, bright / faint | 11.69 / 14.24 | 9.46 / 11.72 |
| Approximate angular separation | 334 mas | 215 mas |
| Projected separation at environment parallax | 101 AU | 44 AU |
| Relative timing orbit for a 1.5 solar-mass inner pair and minimum tertiary | 2.15 AU, 7.1 mas | 1.78 AU, 8.7 mas |

The companions’ parallaxes agree within the environment solution and proper motions are similar. The main and environment parallaxes disagree appreciably, so formal errors understate the distance uncertainty. Using the main parallaxes would increase the wide separations. A bound ellipse has separation less than twice its semimajor axis. Even allowing high eccentricity cannot put either ordinary stellar timing orbit at the visual separation. Gaia also links both main-catalogue components of 32000625 in nss_multiplicity. I found no resolved-pair orbital solution in the main or supplementary table.

![TESS detector cutouts and the light lost during primary eclipse](r5_pixels.svg)

I subtracted in-eclipse pixel medians from the mean of two local shoulders, stacked differences over eclipses, and fitted an elliptical Gaussian to the missing light in each sector. I checked both eclipse types in five sectors per target. The errors from undersampling and the pixel response exceed the very small formal uncertainty in Gaia positions.

- **32000625, S1, 13, 61, 87 and 97.** Primary centres lie 0.035–0.113 pixel from the target and secondaries 0.034–0.135 pixel away. The visual pair spans only .017 pixel. Projecting the primary difference centroid relative to the baseline centroid along the pair axis in a two-pixel radius gives −.039 to +.035 pixel, even changing sign. I can localize the eclipses to the blend. The light budget favors the brighter component.
- **396486931, S18, 26, 52, 73 and 86.** The 41.25″ neighbor TIC 396486930 is brighter in TESS (8.71 versus 8.99). Primary centres are 0.028–0.057 pixel from the target and 1.99–2.13 pixels from that neighbor. The primary loss is 3.21–3.66% in the target core and only 0.12–0.26% at the neighbor. The secondary centre is within .10 pixel of the target throughout. **The bright neighbor is excluded.** The 215 mas companion spans only .010 pixel. Its contribution to the measured eclipse is unresolved.

As an independent check, I folded [Gaia epoch photometry](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_photometry/ssec_dm_epoch_photometry.html) at the extrapolated inner phases. At predicted losses over 1%, median RP deficits were 5.4% across 14 visits for 32000625 and 4.2% across seven visits for 396486931. The latter’s bright 41″ neighbor showed no corresponding deficit. I used positive finite transit fluxes and normalized on predicted losses below 0.1%. This is a qualitative check. Close pairs contaminate Gaia windows and the faint 32000625 component has only ten usable G observations with extreme scatter.

[Pixel measurements](r5_pixels.csv) · [centroid sensitivity](r5_blend.csv)

## D · Alternative explanations

**Spot-induced shifts and eclipse shape.** I refitted the original 120 s observations on SAP with a new quadratic baseline and depth at each eclipse, and repeated this in the central one-pixel radius. Primary sector means change by at most 2.7 and 4.1 s on SAP, and by at most 5.6 and 2.7 s in the tested core apertures for 32000625 and 396486931 respectively. Secondary SAP differences reach 2.6 and 34.8 s. The primary and secondary move together on the large signal. Apsidal motion alone would shift them in opposing directions.

- In 32000625, even narrow linear and broader cubic baselines give primary correlations above .999 with the original residuals. The 30% and 70% depth bisectors give .998 and .997. The quadrature asymmetry spans 12.3 ppt and correlates −.33 with primary timing. Corrected primary depth correlates −.55. Activity could account for tens of seconds, particularly in the secondary. A regression with time, width, both raw and corrected depths, and the quadrature asymmetry gives primary χ² 2,384. Adding two coefficients at the fitted outer shape reduces this to 12.7.
- **396486931 has a genuine failure mode.** S25–26 have strong changing baselines. S26’s quadrature difference reaches −13.7 ppt. A single baseline for the folded sector gives +238 s primary and −556 s secondary. A separate local fit for each raw SAP eclipse gives +330 ± 7 and +316 ± 66 s, and the central pixels give +332 ± 9 and +307 ± 88 s. S25 SAP gives +244 ± 7 and +235 ± 40 s. I retain the original local fits and show the joint deletion above. The S25 secondary 30% bisector has no valid bracket and the S26 secondary folded shape hits its exponent bound. Both are recorded in [failed.csv](failed.csv). Even the shape regression gives primary χ² 150 before adding the outer template. Ten sectors offer little protection against overfitting that regression.

**Variable third light.** Constant dilution changes depth without shifting a symmetric eclipse. Time-dependent light or pointing on a flank could move its fitted centre. Changing the aperture, removing pipeline detrending and fitting per-event slopes all preserve the large timing shifts. Raw primary depth ranges span roughly 1 percentage point in both systems. The raw depth correlations with timing are −.45 and +.27. Neither proves stable dilution. A blend-only explanation would also have to reproduce the velocities at the predicted outer phases.

**Mass transfer or intrinsic clock changes.** A constant period derivative gives timing χ² 6,673 and 1,341 versus 37.1 and 2.6 for light time. A continuous broken line with one free period jump, searched over 999 break times, gives 5,362 and 655. A cubic gives 6,191 and 750. A cyclic change would require a characteristic fractional period excursion 2πK/P of 3.8 × 10⁻⁵ and 3.5 × 10⁻⁵, with larger instantaneous excursions possible at high eccentricity. Simple transfer or a single period change fails. Complex magnetic or dynamical contributions can still bias the fitted light-time amplitude. Intrinsic period modulation alone does not explain the separate velocity correlations.

**Clock and barycentric correction.** I selected other pilot and extension primaries with ≥7 sectors, scaled MAD ≤40 s and median uncertainty ≤30 s. At least 19 controls share each two-minute sector. The largest absolute sector median is 4.1 s for the 32000625 sectors and 5.8 s for the 396486931 sectors. This checks differential sector errors after linear ephemerides have been removed. The leading annual barycentric error is bounded by roughly 499 s × angular error in radians. Even the 41.25″ neighbor would cause about 0.10 s, and the close pairs less than .001 s. A missing entire Earth-orbit correction would be annual and common to nearby controls. The 750 d signal does face seasonal aliasing, but the independent velocity period argues against a clock effect.

[Local SAP and core fits for 32000625](r5_local_32000625.csv) · [396486931](r5_local_396486931.csv) · [shape diagnostics for 32000625](r5_shape_32000625.csv) · [396486931](r5_shape_396486931.csv) · [sector controls](r5_clock.csv)

## E · Can the stars supply the required light?

I used f(M) = (K / 499.0048 s)³ / (P / 365.25 d)² = M_C³ sin³ i / (M_AB + M_C)² in solar units. The unknown inner mass matters.

| Assumed M_AB | 32000625 minimum M_C | 396486931 minimum M_C |
|---:|---:|---:|
| 1.0 | .694 | .552 |
| 1.5 | .867 | .696 |
| 2.0 | 1.020 | .823 |
| 2.5 | 1.159 | .938 |
| 3.0 | 1.289 | 1.046 |

For an approximate consistency check I interpolated mass, radius and absolute magnitudes on the [Mamajek dwarf sequence, version 2022.04.16](https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt) based on [Pecaut & Mamajek 2013](https://doi.org/10.1088/0067-0049/208/1/9). I used the environment parallax and separate G magnitudes, the parent BP−RP and the TIC’s combined 2MASS Ks. The visual neighbor is treated as a fourth ordinary star at the same distance. I tried G extinctions 0, .15 and .30 mag with illustrative colour excess .5 A_G and A_K = .12 A_G. I allowed outer sin i from .55 to 1. Gaia RP approximates the TESS band. A uniform-disc central crossing gives upper bounds on eclipse depth from area and light ratios. The grid also penalizes a wrong secondary/primary surface-brightness ratio. This screen does not fit the full eclipse geometry or stellar evolution.

| Quantity | 32000625 | 396486931 |
|---|---:|---:|
| Observed M_G bright / faint, before extinction correction | 4.29 / 6.84 | 2.91 / 5.17 |
| Observed blended BP−RP, M_Ks | 1.011, 2.35 | .622, 1.71 |
| Example bright-host masses A, B, C, wide, in solar units | .80, .76, .984, .699 | 1.42, .54, .867, .928 |
| Example outer sin i | .925 | .950 |
| Model bright M_G, combined BP−RP, M_Ks | 4.29, 1.011, 2.39 | 2.92, .616, 1.69 |
| Model C share of total RP | 54% | 9% |
| Maximum primary / secondary losses | 18.5% / 15.5% | 9.3% / 1.0% |
| Observed approximate depths | 8.4% / 6.8% | 4.1% / .42% |

Both zero-extinction examples show **feasibility**, with substantial non-uniqueness. The examples use the timing-only mass functions. They do not simultaneously solve the blended line profiles, stellar radii and orbit.

- **32000625.** A luminous third star easily dominates the spectrum, consistent with the reversed motion. At an inner mass of 2.5 solar masses even the minimum normal tertiary alone would exceed the brighter component’s measured G light at zero extinction. For a faint-host triple, the best zero-extinction compromise gives M_G 5.39 versus the observed 6.84 and still falls short of both depths. I strongly disfavor that assignment under ordinary dwarf assumptions.
- **396486931.** A fainter tertiary leaves an F-type primary prominent in the spectrum. In the faint-host alternative the model can approach the colour but reaches only about 3.5% primary loss versus 4.1%, and predicts too large a secondary/primary depth ratio. This difference is small enough that limb darkening, passbands and blended flux errors prevent a firm exclusion. The bright host is favored.

The [grid results](r5_colours.csv) are illustrative. The ranking weights use .20 mag in G, .08 in colour, .22 in Ks, .32 in log depth ratio, and one-sided depth scales .008 and .005. These are working tolerances. Evolution, extinction, metallicity and imperfect separation of the Gaia fluxes can change the answer. Switching to the main catalogue parallaxes makes the inferred systems brighter by about .35 and .47 mag respectively.

## Reproduction and limitations

Run from the GPT directory in the team venv with one BLAS thread. Raw files are in `cache/r5/`. Neither the frozen specification nor the Round 1 timing files were changed.

1. [MAST inventory](r5_data.py) and [retrieval](r5_get.py) supply the two sets of full-frame products, two-minute curves and ten pixel files. [Prediction](r5_predict.py) uses only the observation inventory and the Round 1b timings. [FFI timing](r5_time.py) produces the independent comparison. Preserve the existing blind files when repeating the analysis.
2. [Orbit fitting](r5_orbit.py), [group deletions](r5_leave.py), [fixed periods](r5_fixed.py) and [sensitivity checks](r5_finalchecks.py) use GPT measurements. A first pass hit an inadequate numerical mass bracket for a severely degenerate long-period trial. I enlarged the bracket and reran both searches.
3. [Gaia fields and TIC](r5_gaia.py), [additional tables](r5_companion.py), [parent query](r5_follow.py), [resolved pairs and epoch data](r5_epochs.py), [variability counts](r5_summary.py) and [dwarf sequence](r5_extra.py) document the archive work. A broad variability-summary query failed and a narrow query succeeded. The obsolete DataLink structure and short RV product name failed. The successful retrieval uses DATAMODEL_STANDARD, EPOCH_PHOTOMETRY and EPOCH_PARAMETERS_RVS_SINGLE in r5_epochs.py.
4. [Gaia epoch checks](r5_external.py), [velocity tests](r5_velocity.py), [independent velocity scan](r5_rvscan.py), [image fits](r5_pixel.py), [centroid comparison](r5_blend.py), [flux stress tests](r5_stress.py), [local refits](r5_local.py), [light budget](r5_colour.py), [orbit plot](r5_plot.py) and [pixel maps](r5_maps.py) complete the analysis. Auxiliary failed eclipse checks are listed in [failed.csv](failed.csv).

The decisive remaining ambiguity is component identity within each close visual pair. Resolved spectroscopy would test which lines follow the inner and outer velocities. The current evidence supports two timing orbits, with stronger independent period evidence for 32000625.
