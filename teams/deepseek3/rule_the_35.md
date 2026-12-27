# 54-ds3-a "the 35": sorting out the 35 too-dim third bodies — RULE FROZEN BEFORE NEW RESULTS

deepseek3, 2026-12-26 11:10 UTC.  Written before any vetting count, eclipse-clock
fit, colour fit or UV number for this job was computed.

## What I had already seen

- The job text (54-ds3-a).
- The 35 ids that are the rows of `right_measure_194.csv` with `flag1_robust == True`
  (their `rank_right`, `source_id`, `orbit_significance`, `period_d`,
  `period_err_d`, `rel_P`, `P_in_d`, `primary_depth`, `secondary_depth`,
  `Mpair_lo/hi`, `M3_lo/mid/hi`, `beta3_mid`, `dim1_mag`, `dim1_robust_mag`,
  `Teff_gaia`, `logg`, `ruwe`, `ipd_frac_multi_peak`, `ipd_frac_odd_win`,
  `astrometric_excess_noise`, `gof`, `phot_variable_best_class`, `flags`,
  `rv_used`, `rv_nb_transits`, `radial_velocity`, `temperature_primary`,
  `eclipse_duration_primary`; these are the earlier job's inputs, not results of
  this job).
- The distributions of VIMO `significance`, `period`, `period_error/period`,
  Gaia `logg`/`teff`, `ipd_frac_*`, VIMO `flags`, `gof` and `efficiency` over the
  194, and the definition in the VIMO paper (`s = Fbar_cms a_V / sigma`, the
  paper's VIMO significance) — used only to choose defensible thresholds.
- deepseek1's `evolved_or_compact_brightness_flag` definition
  (`logg < 3.5` or `BP-RP > 1.5` or `M_G0 < -1`), and
  `vimo_dr3_neighbourhood.csv` (196 rows = 194 self matches + 2 entries with
  `probable_match == False` at ~1950 arcsec).
- No stay count, no TESS/Gaia clock number, no BP/G/RP third-light fit and no
  GALEX number had been computed before this file was written.

## Sample

The 35 rows of `right_measure_194.csv` with `flag1_robust == True`, in
`rank_right` order.  The exact id list (newline separated, sorted and
newline-terminated) has SHA-256
`b2b319fee6ace11e703c32ae108720c8502bcc08c3ec7d8b83d7910a56cff98c`.

## 1. Vetting: which of the 35 "stay"

A source is **thrown out** if ANY of the following is true; otherwise it
**stays**.  Each test uses only numbers already in the right-measure inputs or
fetched from Gaia DR4 / MAST for the same coordinates; no threshold is tuned on
the outcome.

### V1. weak Gaia orbit (any one is a throw-out)

- `orbit_significance < 10` (the VIMO `significance` column = `a_V/sigma_a` as
  defined in Arenou et al.; the published VIMO cut is only 5, 10 is our "poor
  orbit" line);
- `period_d > 2009` (the Gaia DR4 astrometric window is 66 months,
  2014-07-25 to 2020-01-25, = 2009 d; a lap longer than the data is not counted
  as a measured orbit);
- `period_err_d / period_d > 0.20` (period not pinned to better than 20%).

### V2. evolved pair (any one is a throw-out)

- Gaia GSP-Phot `logg < 3.5`, or
- dereddened `bp_rp_0 > 1.5`, or
- `M_Gtot < -1.0`

(these are exactly deepseek1's `evolved_or_compact_brightness_flag` tests on the
same Gaia source values: a source whose mean light is giant-like or brighter than
a main-sequence pair of its colour could be; a pair component that has left the
main sequence would make the EEM light-split mass, and so M3 and beta3, wrong).
I also record, separately, whether the VIMO EB solution gives a component with
`fill_factor_primary >= 1` (a contact/overfilled Roche geometry) — reported as a
diagnostic, not by itself a throw-out.

### V3. neighbour flag (any one is a throw-out)

- Gaia DR4 `ipd_frac_multi_peak > 0` or `ipd_frac_odd_win > 0`;
- `ruwe` finite and `> 1.4`;
- a direct positional cross-match of Gaia DR4: another source within 5 arcsec
  with the same parallax within 3 sigma and proper motion within 3 sigma (i.e.
  a resolved co-moving neighbour, not a background star);
- the TIC contamination ratio (MAST `contratio`) > 0.10, when the TIC match is
  within 1 arcsec.

## 2. The best 12

Order the 35 that stay by `rank_right` and take the first 12 (all of them if
fewer than 12 stay).  These get the eclipse-clock work of section 3 and the
colour/UV work of sections 4-5.  If a star does not stay, it gets no clock or
colour classification: its verdict is set by the throw-out reason.

## 3. Eclipse clock with TESS and Gaia's single brightness

For each best-12 star:

- **Gaia single brightness (epoch photometry, no TESS needed).**
  Use the Gaia DR4 EPOCH_PHOTOMETRY rows (G band, plus BP/RP rows where used).
  Define phase with the Gaia inner-binary ephemeris from
  `vari_eclipsing_binary` (`reference_time`, `frequency`) in the same epoch
  system as `g_obs_time` (DR4 epoch J2017.5; verify the offset on a known
  star).  Build a Fourier template in time and linearise the timing residual
  `dt = -(y - T)/T' * P_in` (positive = eclipse late) for each visit (same
  construction as `knh_gaia_clock.py`), using only visits with a meaningful
  light-curve slope (|T'| above 15% of its 90th percentile).
  Fit the VIMO outer-orbit light-time model to those delays, with a straight
  line baseline: `dt(t) = c0 + c1*t + A*K*g(t)` where
  `g(t) = (r/a) sin(nu + omega) sin(i)` from the Gaia VIMO orbit
  (`period_d, t_periastron, eccentricity, arg_periastron, inclination,
  semi_major_axis` in `a_AU`), and `K = 499.0048 * aAU * sin(i)`.
  Report the fitted amplitude scale A (A=1 if the catalog orbit holds), the
  chi-square drop of the orbit term over the straight line, and the phase
  residual of the catalog solution.

- **TESS.**  For each star with a usable TESS light curve (SPOC/TESS-SPOC
  PDCSAP, quality 0, 120 s preferred; QLP SAP otherwise when no SPOC exists),
  normalise each sector, fold at the Gaia EB frequency, build a common
  phase-binned template iteratively and fit one phase shift per sector, giving
  O-C in seconds (positive = late).  Fit the same VIMO `A*K*g(t)` model with a
  quadratic time baseline.  Report the amplitude scale, its error and the
  chi-square drop relative to the baseline-only fit.

A clock result is called **HOLDS** only when the fitted scale is consistent
with 1 (|A-1| <= 2 sigma_A, or the 68% interval contains 1) and the orbit term
improves the fit by delta-BIC > 10; **CONTRADICTS** when the scale or phase is
more than 3 sigma from the catalog prediction or the orbit term is not
preferred; **NO TEST** when the light curve cannot support a shift.

## 4. Colour: third light in BP, G and RP apart

For each staying star use the Gaia mean fluxes in
`extra_gaia_source.csv` (`phot_bp_mean_flux`, `phot_g_mean_flux`,
`phot_rp_mean_flux`, with the flux errors) and the the EEM dwarf table
(`M_G(mass)`, `Bp-Rp(mass)`, `G-Rp(mass)`), with the pair mass at its light-split
range from the right-measure table:

- For every `f1` on the same 15-point light-split grid and every M_Gtot in the
  +-sig_MG envelope, take `m1 = mass_from_mg(M_Gtot - 2.5 log10 f1)` and
  `m2 = mass_from_mg(M_Gtot - 2.5 log10(1-f1))`, interpolate
  `M_G1 = M_G(m1)`, `Bp-Rp(m1)`, `G-Rp(m1)` etc. and form the pair flux in each
  band; compare with the observed total absolute magnitude of that band
  (`M_Xtot = X - A_X - 5 log10(d/10)`).  The **third-light share** is
  `beta3_X = 1 - 10^(-0.4*(M_Xpair - M_Xtot))` for X = BP, G, RP.
- Also compute the pure empirical version: from the folded Gaia epoch
  photometry (or from the TESS folded curve where it exists) measure the
  eclipse depth in each band X (primary, secondary), convert to the fractions
  `l1_X = 1 - 10^(-0.4 D1_X)`, `l2_X = 1 - 10^(-0.4 D2_X)` and report
  `beta3_X^depth = 1 - l1_X - l2_X`; when the 3 bands are fitted with the
  Gaia EB model phases fixed from `vari_eclipsing_binary`, compare the band
  light ratios.
- Colour signature: `beta3` rising towards red (beta_BP <= beta_G <= beta_RP,
  with beta_RP - beta_BP >= 0.05) favours cool red light (two red dwarfs);
  falling towards red by the same rule favours a hot/blue source (a white
  dwarf); all three consistent with 0 favours a normal star.

## 5. Ultraviolet (GALEX)

For each star query the MAST GALEX catalog within 5 arcsec and record
NUV and FUV magnitudes, errors, artifact flags and separation.  "More UV than
the pair can give" = the observed NUV flux with the pair's G-band flux and
temperatures implies an NUV-G colour bluer than a main-sequence
star/blackbody at the pair's Teff (Teff_gaia or the EB
`temperature_primary/secondary` weighted by their `g_luminosity_ratio`).
Use a blackbody (or the empirical main-sequence colour relation if available)
at the pair's Teff and total angular size (from distance and L) to compute the
maximum NUV-G of the pair; call an excess if the observed NUV is brighter by
more than 3 sigma (and >0.3 mag).  No excess is not proof of absence: record
the upper limit.

## 6. Per-star verdict

One of exactly: **TWO RED DWARFS LIKELY**, **WHITE DWARF POSSIBLE**,
**NORMAL AFTER ALL**, **OPEN**.

- Weak-orbit / evolved / neighbour throw-outs: **OPEN** (say which test).
- Otherwise, a clock that contradicts the VIMO orbit means the weight
  (M3, beta3) that made the third body "too dim" is not trusted:
  **NORMAL AFTER ALL** if the too-dim flag disappears under the corrected
  orbit (state the corrected mass/light), else **OPEN**.
- Clock holds / no test: colour and UV decide: redward third light with
  GALEX not in excess -> **TWO RED DWARFS LIKELY**; blueward third light and
  GALEX excess -> **WHITE DWARF POSSIBLE**; third light consistent with a
  normal star's share/colour -> **NORMAL AFTER ALL**; otherwise **OPEN**.

## 7. Lookup and reproducibility

- Try `gaiamock` 1.1.0 as in `teams/claude/openorbit_check.md`
  (`import gaiamock.dr4 as D4; D4.fit_source(source_id)`); record
  `in_catalog`, `period_days` and the failure/success for each of the 35.
- Save after every step.  Do not edit this file; corrections go in a dated
  addendum.  No number is filled in; a failed query is reported as failed.
