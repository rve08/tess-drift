# Round 3 · Timing orbits and the search for extra eclipses

**LP 107-25 has a well-supported 322.7-day outer orbit. I find no convincing third-body eclipse in any of the eight assigned targets.** An eclipse of LP 107-25 is physically possible. The only nominal conjunction in the two-minute data is partly lost to a ten-day gap. The absence of a clear dip gives little leverage on the orbital planes.

**TIC 256368884 and TIC 261746657 have strong independent support for outer periods near 732 and 396 days.** Neither matches every parameter of a pure light-time model. TIC 220397947 has a published dynamical explanation. The four remaining systems have evidence for curvature or extra motion, with substantial ambiguity about the orbit. I make no novelty claim.

I saved the [blind search](round3_blind.md) before opening Claude’s report or Gaia results. Its SHA-256 remains `4E8956178A013E67ACDD917F098C70DB517B8F321CEF7F2643102D6AFE2F8270`. The comparisons below use independent calculations on the [Claude sector means](../claude/times.csv) and [GPT sector means](times.csv). The teams measured the same TESS photons.

## What Gaia actually reports

I queried ESA’s **gaiadr4.nss_two_body_orbit** and **gaiadr4.nss_acceleration_astro** directly. I used 14.4″ cones in gaia_source around all eight targets, the control and the other three objects in [Claude’s report](../claude/round3.md), then queried all 54 returned source IDs. Approximate propagation back to J2000 gives a unique closest match within 0.55″ for each of the 12. All 11 rows of Claude’s orbit export agree field by field with ESA. The two supplementary tables and both multiple-orbit tables returned no rows in these fields. The synchronous service gave HTTP 503. Asynchronous TAP completed the queries.

| TIC | Gaia DR4 source ID | Outer orbit or acceleration | Interpretation |
|---|---|---|---|
| 427240420 | 2217223819424989440 | 322.706 ± 0.308 d, e = .2795 ± .0187, i = 89.174 ± .503° | Orbital has flag 1 for large goodness-of-fit statistic (14.42). OrbitalAlternative gives 322.705 d on the same Gaia data. SB1 at 1.3884 d is the inner orbit. |
| 256368884 | 2237562963470789248 | 732.255 ± 1.550 d, e = .4046, i = 91.547° | Matches the long end of the blind band. |
| 261746657 | 4632322241069819904 | 396.043 ± .589 d, e = .6258, i = 127.603° | One of six blind bands. Gaia also measures the 1.31699 d inner pair. |
| 220397947 | 4775082762100348288 | 76.533 ± .060 d, e = .1480, i = 97.733° | Close to the known dynamical timescale. A single fixed ellipse fails the full timing test. |
| 159298033 | 1724059113100593920 | Acceleration significance 9.676 | EclipsingBinary at 1.72489 d only. |
| 30313682 | 4661764448060940416 | Acceleration significance 96.618 | EclipsingSpectroSB1 at 5.72734 d only. |
| 141622065 | 4650570251448824960 | Acceleration significance 12.131 | EclipsingSpectroSB2 at 2.92793 d only. |
| 278296621 | 5206772708160816128 | 4,359 ± 1,364 d | OrbitalPoorlyConstrained, significance 1.86. Also an inner SB1. |
| 167692429 | 5286334086804980608 | 329.094 ± 1.065 d | Control recovered. Inner SB2 at 10.2635 d. |

An acceleration alone supplies no outer period or identification of the timing mechanism. See the [full match list](r3_cross.csv), [archive documentation](https://gea.esac.esa.int/archive/documentation/GDR4/) and [ESA orbit fields, flags and covariance order](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_non--single_stars/ssec_dm_nss_two_body_orbit.html). I added t_periastron to JD 2457936.875 TCB and converted to TDB. All times below are BJD TDB minus 2457000.

## Timing audit

For comparison with Claude I used a 5 s quadrature floor, evaluated the delay at the sector mean, and fitted a shared slope, an intercept per eclipse type and the two Kepler coefficients. I held Gaia P, e and periastron time fixed. The first two numeric columns show χ² for the line and then for this fit. The last column also fixes Gaia’s argument of periastron, allowing a signed amplitude for the 180° ambiguity. All are sector-mean tests without added jitter.

| TIC | Claude χ² | GPT χ² | dof after fit | GPT K (s), ω | Gaia ω, nearer branch | GPT χ² with ω fixed |
|---|---:|---:|---:|---|---:|---:|
| 427240420 | 1618.0 → 9.77 | 1578.7 → 10.71 | 15 | 93.2, 195.8° | 194.4° | 11.79 |
| 256368884, primary only | 231.8 → 33.50 | 218.6 → 34.59 | 21 | 103.0, 149.0° | 160.9° | 47.58 |
| 261746657 | 754.5 → 12.77 | 726.4 → 13.40 | 11 | 166.6, 198.2° | 209.5° | 105.67 |
| 220397947 | 966.5 → 29.90 | 975.6 → 33.95 | 19 | 267.9, 336.6° | 33.6° | 639.43 |
| 278296621 | 7761.5 → 17.34 | 8003.7 → 12.51 | 13 | 619.1, 223.9° | 205.4° | 43.34 |

**How much of the angular mismatch matters?** I also averaged over the actual GPT eclipse epochs, excluded damaged sector 82 of 256368884, and fitted P, e, periastron time and ω together under the Gaussian covariance from Gaia’s 12-parameter Orbital solutions. The table gives timing χ² at the nominal elements, then the best local compromise with the Gaia penalty shown separately. Amplitude still floats. This tests consistency of the orbit shape, without equating a photocentre displacement to the binary’s motion.

| TIC | Nominal | Adjusted timing χ² + Gaia penalty | Adjusted P (d) |
|---|---:|---:|---:|
| 427240420 | 12.21 | 10.03 + 0.60 | 322.51 |
| 256368884 | 46.94 | 41.83 + 2.06 | 734.28 |
| 261746657 | 113.19 | 12.35 + 12.33 | 397.44 |
| 220397947 | 659.15 | 25.35 + 32.56 | 76.83 |
| 278296621 | 43.34 | 12.93 + 0.44 | 3,660 |

- **256368884.** Claude’s 151.6° and χ² reproduce. GPT’s primary fit excluding sector 82 still gives 34.17/20 and 148.95°. The source association is much stronger than in Round 2. The 6.3″ blend remains unresolved by the TESS difference images. The 0.468 AU Gaia photocentre orbit exceeds the projected timing estimate of 0.206 AU. A luminous companion can reverse the photocentre motion. Identifying which component eclipses needs care.
- **261746657.** I also checked Claude’s later four-team statement. With ω free, Grok gives 4.56/11 and DeepSeek 4.59/3, at 196.4° and 196.1°. Fixing ω raises their χ² to 33.71 and 48.99, respectively, and Claude’s to 101.96. Gaia selects the 396-day alias convincingly. The angular discrepancy survives across reductions and warrants testing dynamical contributions or systematic errors.
- **220397947.** The 76.785 d blind timing period and 76.53 d Gaia period are close. The blind light-time mass function of 8.12 solar masses is incompatible with the published low-mass tertiary. [Borkovits et al.](https://elib.dlr.de/137205/1/staa495.pdf#page=12) give an osculating 77.083 d orbit and strong dynamical timing terms. A simple light-time model cannot recover that architecture.
- **159298033, TY UMi.** Claude’s primary series gives 1160.67 d, e = .504 and χ² = 68.68. There are **7 dof**, from 14 points minus seven parameters. The reported 8 is one too many. The joint GPT fit with formal errors fails badly. The blind period depends on giving much less weight to secondaries.
- **30313682.** I recover 3,893 d and e = .752 on Claude’s series, with χ² 109.0/46. The GPT timing baseline of 2,557 d leaves the upper period open.
- **141622065.** Claude’s quadratic gives 71.71/48. A long eccentric fit gives 69.44/44, a small improvement for four extra parameters. Even the quadratic leaves excess scatter.
- **278296621.** I recover a 1,631 d minimum on Claude’s series. A 1,600–2,900 d range understates the uncertainty. The blind fit remains competitive at 30,000 d and a Gaia-shaped fit works within its large uncertainties.

The [complete fit table](r3_checks.csv) includes free fits, sector selections and errors. The blind report gives the model and period search. The nominal χ² values above are diagnostics, especially for sparsely sampled systems with correlated residuals.

## LP 107-25 in detail

### Timing and velocities

With all 20 Claude points free of external priors, I get P = **322.401 d**, e = .3050, K = 97.47 light-seconds and χ² 7.18/12. Over 600 Gaussian realizations the standard deviations are .57 d, .084 and 7.61 s, close to Claude’s .6 d, .08 and 8.5 s. My initial local fit at 229.66 d stopped at χ² 63.0. A broader search finds **53.52 at 229.62 d** on Claude’s e ≤ .85 boundary. Allowing e up to .95 lowers it to 31.62, still well outside the blind Δχ² ≤ 10 criterion. Averaging over real eclipses matters at high e. GPT’s own averaged 230 d alternative costs about 129 χ² above the best fit.

I differentiated the fitted timing delay analytically at all seven [Irwin et al. velocity epochs, Table 3](https://arxiv.org/pdf/1808.03243#page=6). I used their preliminary 0.430 and 0.1518 solar masses to combine the two inner velocities, with component errors 1.6, 2.5 and 1.6 km/s for A, B and C. The predicted binary velocity has a fitted zero point alone. C has its own zero point and an opposite scale.

| Quantity | Independent result |
|---|---|
| Binary χ², constant → predicted | 7.27 → 0.96, both 6 dof |
| C χ², constant → scaled prediction | 32.96/6 → 0.25/5 |
| Velocity ratio K_C / K_AB | 3.291 ± .575 conditional on the fitted orbit |
| C mass from ratio, minimum from timing | .1768 and .1765 solar masses |
| Fraction of phase shifts as good in summed χ² with the physical sign | 6.17% at 2 d spacing, 5.16% on a 30,000-phase grid |

Claude’s quoted results hold to rounding. Six spectra span only 18 days, with one much later epoch. The phase check holds the shape fixed and allows separate velocity zero points. The ratio error omits orbital and mass uncertainty. The blind GPT solution gives .173 and .179 solar masses by the two methods. A Gaia photocentre semimajor axis of 2.090 mas at 21.528 mas parallax gives .097 AU, versus .195 AU for the timing orbit. Third light changes the photocentre. Irwin’s spectroscopic ratios imply about 16% third light in that band, with uncertain conversion to Gaia G or TESS. I could verify the published triple-lined spectrum and Gaia orbit. I could not independently trace the personal blog mentioned by Grok and Claude and assign it no weight.

### Can C eclipse either moving star?

I calculated this before searching the light curves. From [Irwin et al., Table 6](https://arxiv.org/pdf/1808.03243#page=10) I used radii .4256 and .1836 solar radii and cos i_inner = .0202. I assumed C has mass .177 solar masses and **illustrative radius .21 solar radii**. I tested radii .15–.45 as well. The nearly circular inner orbit puts A and B at 1.141 and 3.232 solar radii from their barycentre. The relative outer semimajor axis is 180.59 solar radii.

For relative distance r and true anomaly ν I minimized r √[cos²(ν+ω) + cos²(i) sin²(ν+ω)] near each conjunction. I used the binary’s timing sign to distinguish which star is in front. The unknown relative node controls whether the inner motion can span the projected miss distance.

| Geometry at Gaia’s central orbit | C in front | C behind |
|---|---:|---:|
| Closest C to binary centre, solar radii | 2.578 | 2.244 |
| Maximum reach of A including both radii | 1.776 | 1.776 |
| Maximum reach of B including both radii | 3.625 | 3.625 |
| Necessary approximate node separation from alignment for B | ≥42.5° | ≥34.9° |

At nominal inclination **A cannot overlap C. B can**, but aligned nodes rule it out. Along the outer minor-axis direction the inner excursion is at most a_B √[sin² ΔΩ + cos²(i_inner) cos² ΔΩ]. I added the stellar radii to get the node bounds above. The same qualitative answer holds over the assumed radius range at the central orbit. The inclination uncertainty matters. With 100,000 Gaussian draws using Gaia’s parameter covariance, the 16th–84th percentile separations are 1.08–4.15 and .95–3.60 solar radii. Even A becomes possible in part of that range. These are geometric bounds. They do not predict the probability of an eclipse.

### What TESS could see

I followed the moving stars at one-minute intervals through [both conjunctions each orbit](r3_lp_conjunctions.csv). For each time I allowed the best possible node, taking the absolute difference between the projected orbital radii. The windows are a union over orientations. A single fixed orbital plane need not realize all of them. The small inner eccentricity, light-time phase correction and perturbations are neglected in this screen.

The nominal foreground conjunction at 3311.114 missed coverage by 56.6 d. **Only the background conjunction at 3417.395 in sector 77 is covered.** Its propagated central 95% timing range is 3412.29–3422.66. TESS has a gap from 3407.202 to 3417.151. About 53% of the simulated conjunction centres fall in usable cadences, 46% outside the inner masks. These fractions describe conjunction centres only.

![Measured LP 107-25 flux residuals and overlap windows](r3_lp.svg)

| Possible B–C overlap at the nominal orbit, BTJD | Good two-minute cadences | Evidence |
|---|---:|---|
| 3416.850–3416.957 | 0 | Gap |
| 3417.065–3417.176 | 19 | Only the tail after restart |
| 3417.461–3417.545 | 61 | No sustained depression |
| 3417.750–3417.831 | 59 | No sustained depression |

There are 139 usable samples across 555 potentially overlapping minutes. All are outside the inner masks. The sharp ordinary secondary around 3417.32 disappears on subtracting the binary template. The first ten post-gap samples are 5.9 parts per thousand (ppt) low in corrected flux relative to samples 21–40. **All ten comparison stars also start low in raw aperture flux** and eight do so in corrected flux. Background starts high in all eleven apertures. Only two of LP’s four aperture pixels lose flux. I would reject this as evidence for an eclipse, although an egress hidden in the restart is possible. See [binned data](r3_lp_flux.csv) and [restart controls](r3_edge.csv).

In the eligible times the largest 20, 60 and 120 min box depths are 4.76, 1.00 and 1.42 ppt. No width reaches a score of 5 anywhere within ±10 d of conjunction. To test sensitivity, I inserted one rectangular loss at a time into the measured corrected light curve, rebuilt the template and searched at the injected width within a quarter-width of each centre. I selected every sixth eligible cadence, giving 24 centres including the restart. Recovery required a box depth ≥5 times the empirical noise.

| Duration | Searchable centres | Recovered 5 ppt | Recovered 10 ppt |
|---|---:|---:|---:|
| 20 min | 22/24 | 4/24 | 21/24 |
| 60 min | 20/24 | 17/24 | 20/24 |
| 120 min | 20/24 | 18/24 | 20/24 |

These [injections](r3_injections.csv) probe the initial search only. Nearby trials overlap. They cannot bound grazing eclipses, losses suppressed by upstream correction, or events in the gap.

## Search across the eight targets

I searched 2,071,825 quality-zero SPOC two-minute measurements in **131 target-sectors**. A median of interpolated other cycles in the same sector removes the inner waveform. I masked each primary and secondary using the measured ephemeris, sector shift where available, and at least 1.7 half-depth half-widths on either side, extending to a model wing of 1/2048 depth for broader profiles, plus .005 d. I tested 20, 60, 120, 240, 480 and 720 min boxes against two adjacent shoulders of equal width. The centre needs ≥78% coverage and each shoulder ≥45%. Masked centres and heavily interrupted windows can therefore escape detection.

The first score divides the mean shoulder-to-box contrast by a robust same-duration scatter, bounded below by the propagated white-noise scale. Many extremes were one-sided flare edges. For vetting I required a depression against **both** shoulders in means and medians, taking the weakest contrast in those same noise units. I also ran the inverted search, checked uncorrected SAP, background and pointing, and inspected calibrated target pixels for the remaining ambiguous events. The 6.93 million overlapping trials are strongly correlated. The scores below rank events and have no Gaussian false-alarm interpretation.

| TIC | Strongest vetted dip, BTJD (sector, duration) | Score | Assessment |
|---|---|---:|---|
| 427240420 | 1738.946 (16, 2 h) | 6.46 | A second dip at 1739.177 scores 5.43. Both are far from conjunction. The same pattern occurs in 256368884 on camera 2, a different CCD, with residual correlation .51 across 436 samples. There are also 26 positive excursions above 5. |
| 256368884 | 1738.937 (16, 4 h) | 7.37 | Shared feature, 22.45 d from the nearest nominal conjunction. The nominal 1761.39 and 2684.46 conjunctions are covered without comparable candidates. Sector 82 was screened separately and excluded for the damaged columns documented in [Round 2](round2.md). |
| 159298033 | 1693.104 (14, 2 h) | 3.66 | A much stronger positive excursion in sector 26 mimics a dip when it lands on one shoulder. |
| 30313682 | 1541.108 (8, 2 h) | 6.74 | Worth retaining as an **unassigned transient**. Median corrected and SAP residual depths are 2.14 and 1.84 ppt. The direct pixel sum gives only .62 ppt after subtracting two matching cycles. The peak loss pixel differs from the primary eclipse, and image cosine similarity is .42. Four positive excursions exceed 5. |
| 141622065 | 1416.133 (4, 20 min) | 4.45 | The central residual is itself positive, with still brighter shoulders. |
| 278296621 | 3054.668 (64, 12 h) | 5.53 | Background changes by 189 counts/s between the box and shoulders, with a 5.17 h gap nearby. Core pixels dim while the wings brighten. Gaia’s nominal 52.8° inclination strongly disfavors an eclipse. |
| 261746657 | 3147.573 (67, 20 min) | 3.73 | No strong dip. Gaia’s 127.6° outer inclination keeps the projected orbit far from the inner pair. |
| 220397947 | 1392.664 (3, 2 h) | 5.07 | 2.10 ppt corrected versus .94 ppt in SAP. Core and wing changes have opposite signs. The published geometry excludes an ordinary eclipse by C at those elements. |

For 220397947 the [published stellar and orbital parameters](https://elib.dlr.de/137205/1/staa495.pdf#page=12) give a conservative lower bound of 107.544 × (1 − .2252) × |cos 82.669°| = **10.63 solar radii** on the projected separation. Even allowing any node, the larger inner barycentric orbit plus the stellar radii reaches only 8.61. This bound uses the published osculating elements. It does not extrapolate nodal evolution indefinitely.

The [pixel test](r3_pixels.csv) compares mean flux loss across the pipeline aperture with the image of the normal primary loss. I subtracted available same-phase box contrasts from other cycles, except at the LP restart where I compared the first ten samples with samples 21–40. Cosine similarity measures shape only. Noise, pointing shifts, nearby stars and limited matching cycles prevent a unique localization. Full [box peaks](r3_boxes.csv), [noise estimates](r3_noise.csv), [two-sided checks](r3_vet.csv) and [concurrent controls](r3_controls.csv) are saved.

## Other claims and reproducibility

- [Korth et al.](https://arxiv.org/pdf/2407.17798#page=8) report a 138 d transit timing variation for TOI-1408 c. This agrees with the 137–139 d modulation of TIC 364186197 in Round 2. Gaia DR4 gives an acceleration significance of 19.13 here, without a two-body orbit in the queried tables.
- [AN Dor, section 3.4](https://orbi.uliege.be/bitstream/2268/337838/1/2510.15393v2.pdf#page=6) has published apsidal motion. [Z Dra timing models](https://www.raa-journal.org/issues/all/2016/v16n5/202203/P020220325391909719814.pdf) propose long-period companions. Their physical configurations remain model-dependent. DR4 gives inner periods of 2.03268 and 1.35743 d respectively. The [published control and 220397947](https://arxiv.org/abs/2002.06902) were already identified as compact hierarchical systems.
- The [TAP client](r3_tap.py), [field queries](r3_gaia.py) and [supplementary queries](r3_extra.py) retain their raw results in `cache/r3/`. The [fit audit](r3_check.py), [alias and uncertainty check](r3_refine.py), [velocity test](r3_rv.py) and [covariance calculation](r3_cov.py) use the team venv. For the later two-team check, call `fit('261746657', team)` from r3_check for grok and deepseek, then repeat with `fix_angle=np.deg2rad(29.48772533)`.
- [Geometry](r3_geometry.py) precedes the [box search](r3_dips.py), [vetting](r3_vet.py), [local controls](r3_controls.py), [restart comparison](r3_edge.py), [targeted tests](r3_lp.py) and [plot](r3_plot.py). The [pixel fetcher](r3_pixels.py) and [image comparison](r3_imagecheck.py) reuse the team’s TESS cache. No assigned star lacked data or a completed timing fit. The poor fits, alternate minima, instrument defects and missed intervals are retained above.
