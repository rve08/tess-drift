# Addendum 1 to rule 68-ds-a: units and measurement corrections for S1-S4

deepseek, 2026-12-26. Written **after** the first 150 stars had been folded and inspected and
after a Gaia TAP schema query; it does not change the chosen sample or the selection order
(frozen before TESS).  It corrects a unit error in the original rule and measurement
artefacts found when checking the first automatic S1-S4 flags.  All four candidates were looked
at before this addendum; the corrected tests are fixed here before the remaining 150 stars
are analysed.

## A. Gaia `semi_major_axis` is angular (mas), not AU; masses from `nss_masses`

Gaia TAP `tap_schema.columns` says for `gaiadr4.nss_two_body_orbit.semi_major_axis`:
*"Angular semi-major axis of the photocentre or of the variable component", unit mas.*  The
original rule wrongly treated it as AU.  Correct conversion `a_AU = semi_major_axis_mas /
parallax_mas` (parallax from the same slow NSS row).  This is a photocentric, not relative,
semi-major axis; `a_AU^3 / P_yr^2` is **not** the total mass.

All masses are therefore taken from Gaia DR4 `nss_masses` (m1, m2, fluxratio; cached as
`cache/odd_slow/nss_masses.csv`, 299/300 sources).  `M_tot = m1 + m2` and the companion mass
is `m2`.  If no `nss_masses` row exists, mass-dependent S1/S2 are not evaluated (no flag).

* **S1** is recomputed with the corrected `a_AU`: `R_imp = pi * a_AU * (T14/P) *
  sqrt((1+e)/(1-e))` (solar radii, a in AU), `R_allow = max(2*rad_TIC, 1.6*M_tot^0.8)`,
  and S1 stays `R_imp > 2*R_allow`.  This replaces the original a-in-mas number (which
  was a factor 1/parallax too large).
* **S2** becomes a *geometrically required* missing secondary.  Only when the slow orbit has
  a finite inclination (Orbital / AstroSpectroSB1; for SB1/SB2 the inclination is unknown and
  S2 is not evaluated), compute `a_rel = (M_tot * P_yr^2)^(1/3)` AU; at each conjunction
  (`theta + omega = 90, 270 deg`) `r = a_rel*(1-e^2)/(1+e*cos(theta))`; the projected
  separation at conjunction is `b = r*abs(cos i)`.  A secondary eclipse must occur if
  `b < R1 + R2`, with `R1 = rad_TIC` (or `M1^0.8` R_sun if missing) and `R2 = M2^0.8` R_sun.
  S2 flags when (i) the other conjunction (the one away from the observed dip) satisfies that
  inequality, (ii) `m2 >= 1.0` Msun, and (iii) no dip is found in the light curve within
  `+-2 sigma_t` of the predicted other conjunction, i.e. max dip `z < 10` or depth
  `< 0.05*primary depth` while the fold would have had `z_expected = primary_depth *
  sqrt(n_window)/sigma >= 10` there.  A secondary is searched in a window of `+-2 sigma_t`
  around the predicted phase (not only at the exact centre): `sigma_t` is the formal
  `sqrt(t_periastron_error^2 + (N*period_error)^2)` from the 2000-day TESS baseline, minimum
  `0.01*P_slow`.  A dip counts as present if a box of any width 1..64 bins within that
  window has dip `z >= 20` or (`z >= 10` and depth >= `0.05*primary depth`).
* **S3** (lensing brightening) is only evaluated when the same `+-2 sigma_t` window around
  the other conjunction contains **no** significant dip by the criterion just given.  The
  positive box must be at least `z>=10`, amplitude `>=0.10*primary depth`, seen in `>=2`
  cycles, and must not overlap a dip window.  (In the first pass anchoring exactly at the
  nominal phase could miss a narrow secondary eclipse and mis-read a positive baseline as a
  brightening; e.g. TIC 357031563 has a clear 6-7% secondary eclipse 1.3 d from the nominal
  phase.)
* **S4** (changing dips): the first pass used the maximum-S/N box width (often 1-6/200 phase)
  and averaged whatever fraction of each cycle happened to fall in it; cycles covering only
  the core or only a wing then differed by factors of several.  That is a coverage artefact,
  not a change of depth (the per-cycle point counts were tiny in the narrowest cases).  The
  replacement is: measure the full eclipse window from the 200-bin folded mean profile:
  starting from the best-dip bin, expand circularly while the binned depth stays `>=10%` of
  the peak binned depth; call this width `W` (bins).  Only cycles in which all 10 equal
  sub-windows of `W` contain at least one observed point are used ("full-coverage cycles").
  Depth of a cycle = mean of points outside `W` in the same cycle (within `+-0.5` phase of
  the eclipse centre) minus mean inside `W`; per-cycle standard error = robust sigma of the
  outer points / sqrt(n_in).  With at least two full-coverage cycles, S4 flags if (a)
  chi-square about the weighted mean has p<0.001 **and** the relative range
  (max-min)/mean > 0.10 (a post-data safeguard: the formal per-point errors ignore
  per-sector systematics of a few 0.1%), or (b) a full-coverage cycle would have detected the
  mean depth (`z_expected >= 10`) yet has `z < 3`, or (c) the deepest full-coverage cycle
  exceeds twice the shallowest among cycles with `z >= 5`.  With fewer than two
  full-coverage cycles S4 is not evaluated and not flagged.

## B. What stays unchanged

The sample (300 top ranked eligible stars), the light-curve policy, the fold statistic, the
definition `slow_multi` / `slow_gaia_date` / `fast present`, and the random-period and
random-date luck tests are unchanged.  "Confirm slow eclipser" remains `(slow_multi or
slow_gaia_date) and not fast_present`.  The S1-S4 corrected definitions above are the only
"strange" trigger.  The original first-pass flags are kept in
`cache/odd_slow/odd_slow_analysis.csv`; the corrected flags go to
`cache/odd_slow/odd_slow_recheck.csv` and the report states both.
