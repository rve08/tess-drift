# 51-ds3-a: right measure of the 194 Gaia DR4 VIMO trio candidates — RULE FROZEN BEFORE RESULTS

deepseek3, 2026-12-26 10:09 UTC (11:09 Brussels). Written before computing any new
pair mass, third-body mass, light ratio or flag.  What I had already seen: the job
text; `teams/deepseek/gaia_194.md` and the first rows/columns of
`teams/deepseek/gaia_194.csv`; that the NSS EB-model columns are empty for all 194
while the joined `eb_*` / `derived_*` eclipse columns exist; the EEM dwarf table.
No new mass/light number had been calculated.

## Inputs

- `teams/deepseek/gaia_194.csv`, `teams/deepseek/cache/gaia_194/vimo_orbits.csv`,
  `vimo_gaia_source.csv`: deepseek1's 194 VIMO rows (read-only inputs).
- Gaia DR4 TAP, queried by me: `gaia_source.tentative_parallax_bias`,
  `phot_g_mean_mag_error`, `phot_bp_mean_mag_error`, `phot_rp_mean_mag_error`,
  `ebpminrp`, `ag`, `teff`; all columns of `vari_eclipsing_binary` for the same 194
  source ids (`derived_*_ecl_depth/duration/phase/error`, model type, ranking,
  reduced chi2, signal-to-noise, g_median, geom_model_cosine_half_period_amplitude).
- Pecaut & Mamajek EEM dwarf table, version 2022.04.16, local copy under
  `cache/right_measure_194/`.  I interpolate `M_G(mass)`, `Teff(mass)`,
  `(BP-RP)(mass)`, `BC_G(Teff) = BCv + (G-V)` and `log L(mass)` linearly in mass
  (or in log mass where stated) over the tabulated dwarf sequence.
- No TESS, ASAS-SN, GALEX, X-ray or epoch data are used for the all-194 weighing.
  Those are only for the follow-up of the best five.

## 1. Distances, colours, magnitudes

- Corrected parallax `plx_c = parallax + tentative_parallax_bias`; `d = 1000/plx_c`.
- `M_Gtot = G - ag - 5 log10(d/10)` (Gaia `ag` is the G extinction).
- `(BP-RP)_0 = (BP-RP) - ebpminrp`.
- Teff for the geometry: both the EEM dwarf Teff at `(BP-RP)_0` and Gaia `teff`
  are used; the geometry mass envelope spans both.
- `sig_MG = sqrt(sig_G^2 + (1.0857*sig_plx/plx_c)^2 + 0.30^2)`, where the 0.30 mag
  is the adopted extinction/EEM/half-scatter allowance.  The light/geometry mass
  envelopes are evaluated at `M_Gtot +- sig_MG` (one sigma).
- `BC_G(Teff)` is interpolated from the EEM rows; `Mbol = M_Gtot + BC_G`,
  `L/Lsun = 10^((4.74 - Mbol)/2.5)`, `R_area/Rsun = sqrt(L) * (5772/Teff)^2`.

## 2. Pair weight (M_pair), an honest range

I use the Gaia `vari_eclipsing_binary` geometric-model derived eclipse depths and
durations (the `eb_primary_depth` etc. columns in `vimo_orbits.csv` are these same
derived values).  Primary depth is the deeper eclipse.  No other eclipse shape
information is assumed.

### 2a. Light-split bound (colour + distance + eclipse depths)

For a depth `Dmag` the fractional G flux lost at eclipse maximum is
`l = 1 - 10^(-0.4 Dmag)`.  The star being eclipsed supplies at least that fraction
of the total light.  With `l1,l2` for primary/secondary (each from depth - 1 sigma,
so the bound is conservative), the primary light fraction ranges over
`f1 in [max(0.5, l1), min(0.98, 1 - l2)]`; if the interval is empty or narrower than
0.01 use `[0.5, 0.98]`.  A 15-point grid in f1 is used.

For every f1 and every `M_Gtot` in the +-sig_MG envelope:
`M_G1 = M_Gtot + 2.5 log10(f1)`, `M_G2 = M_Gtot + 2.5 log10(1-f1)`,
`M1 = M_EMS(M_G1)`, `M2 = M_EMS(M_G2)`
(interpolating the EEM absolute G magnitude-mass sequence), and
`M_pair_light = M1 + M2`.  The minimum and maximum over the grid are
`Mpair_light_lo/hi`.  Solutions outside the tabulated dwarf range 0.08--8 Msun are
marked invalid, not extrapolated silently.

This is the main photometric weight; it uses colour through the EEM sequence and
the eclipse depths through the allowed flux split.

### 2b. Geometry/density bound (colour + distance + pair period + eclipse depths/durations)

- From `L_tot` and Teff: `R_area` (above).  For light fractions f1, 1-f1 and equal
  surface brightness, `R_sum = R_area * (sqrt(f1) + sqrt(1-f1))` (Rsun).
- `P_in = 1/eb_frequency`; `D = derived_primary_ecl_duration` (phase fraction),
  varied over `D +- max(1 sigma_D, 0.05 D)`.
- Central-eclipse, spherical-star approximation: `a = R_sum / (pi * D)`
  (converted Rsun to AU), `M_pair_geo = a^3 / (P_in/365.25)^2` (Msun).
- Scan the same f1 grid, both Teff choices, `M_Gtot +- sig_MG`, and the D range.
  Minimum/maximum = `Mpair_geo_lo/hi`.  This is an approximate geometric check; it
  treats Roche-distorted stars as spheres, so its values are not exact weights.
  If any required eclipse duration is missing the geometry bound is skipped.

### 2c. Adopted pair range

`Mpair_lo = min(Mpair_light_lo, Mpair_geo_lo)`,
`Mpair_hi = max(Mpair_light_hi, Mpair_geo_hi)`,
`Mpair_mid = sqrt(Mpair_lo*Mpair_hi)`.
Also record the two sub-ranges separately.  No hand-editing of any individual star.

## 3. Third-body weight and light

- `aAU = semi_major_axis_mas / plx_c`; `Pyr = period_d/365.25`;
  `fmass = aAU^3 / Pyr^2` (Msun).  `sig_aAU/aAU = hypot(semi_major_axis_error /
  semi_major_axis, plx_error/plx_c)`; `sig_P/P = period_error/period`.
- Solve `M3^3/(M_pair+M3)^2 = fmass` for M3 (unique positive root).
  - `M3_lo`: M_pair_lo, `aAU*(1-sig_aAU/aAU)`, `P*(1+sig_P/P)` (smallest mass).
  - `M3_hi`: M_pair_hi, `aAU*(1+sig_aAU/aAU)`, `P*(1-sig_P/P)`.
  - `M3_mid`: M_pair_mid, nominal aAU and P.
- `q3(M3) = M3/(M_pair+M3)`; at M3_lo use M_pair_lo, at M3 mid the mid pair
  mass, at M3_hi the high pair mass.
- Observed third-light fraction `beta3_obs = flux_factor_cms_vim * q3`, with the
  factor error `flux_factor_cms_vim_error`.  `beta3_obs_hi = (factor + 1 sigma) *
  q3(M3_lo)` (and a 2-sigma value is also stored).  Its G magnitude:
  `M_G3_obs = M_Gtot - 2.5 log10(beta3_obs)`.
- Normal comparison (EEM):
  - one star of mass M3: `M_G_pred1(M3) = M_EMS(M3)`;
  - two equal stars of total mass M3: `M_G_pred2(M3) = M_EMS(M3/2) - 2.5 log10 2`;
  - the faint edge of a normal star is taken as `+0.50 mag` (adopted EEM/intrinsic
    scatter); all three use no extrapolation outside 0.08--8 Msun for each star.

### Flags stored per system (all 194)

- `dim1_mag = M_G3_obs(mid) - M_G_pred1(M3_mid)`, positive = observed third body
  fainter than a normal single star of its weight.
- `dim2_mag = M_G3_obs(mid) - M_G_pred2(M3_mid)` (two equal stars).
- `ratio1 = 10^(0.4*dim1_mag)` = predicted/observed single-star light at M3_mid
  (>=1 means too dim).
- `flag1_nominal = dim1_mag > 0`; `flag2_nominal = dim2_mag > 0`.
- `flag1_robust`: `M_G3_obs` from **M_Gtot - sig_MG** and **beta3_obs_hi** at
  **M3_lo** exceeds `M_G_pred1(M3_lo) + 0.50`.
- `flag2_robust`: the same conservative observed magnitude exceeds
  `M_G_pred2(M3_lo) + 0.50`.
- Also store the 2-sigma versions (`flag1_robust2`, `flag2_robust2`) using
  factor + 2 sigma.
- A star is called "too dim for one normal star even at the lowest possible
  weight" when `flag1_robust`; same for two equal stars with `flag2_robust`.
  Nominal lists (`flag1_nominal`, `flag2_nominal`) are reported separately for
  completeness and ranking.

## 4. Turn it round: is the PAIR too dim for its weight?

Use the third body as the normal single main-sequence calibrator and the mass
function to infer the dynamical pair mass without using the pair's light:

- Solve `beta3_obs(M3) = factor * sqrt(fmass/M3) = beta3_pred(M3) =
  10^(-0.4*(M_EMS(M3) - M_Gtot))` for M3 in 0.08--8 Msun on a log grid, then
  refine sign changes with brentq.  Keep roots with Mtot = M3^1.5/sqrt(fmass),
  Mpair = Mtot - M3 >= 0.05 Msun and beta3 < 1.  If there is more than one root,
  report all and, for the headline flag, use the root nearest the forward
  `M3_mid`; mark it as multiple-root.
- With that root, `M_Gpair = M_Gtot - 2.5 log10(1-beta3)` (the pair's absolute G
  magnitude), and for its total mass the normal-pair magnitude range is
  `[M_EMS(Mpair/2) - 2.5 log10 2  (brightest, equal),  M_EMS(Mpair) (faintest,
  one star carries all the light)]`.
- `pair_dim_mag = M_Gpair - M_EMS(Mpair)` (positive = fainter than even the
  faintest normal main-sequence pair of that total mass).
- Headline flag: `flag_pair_too_dim = pair_dim_mag > 0.5 mag` (also record the
  value at +-sig_MG and the 0.5-mag EEM scatter).  A positive flag means the pair
  is under-luminous for its dynamical weight, the signature a white dwarf in the
  pair could give; it is a lead, not a claim.
- Also store the opposite side (`pair_too_bright_mag = brightest-normal -
  M_Gpair`, positive = pair brighter than any normal pair of that weight).

## 5. Expected number of false ones from the errors

For the forward single-star comparison, under the null hypothesis that the third
body is one normal EEM star of mass M3_mid with 0.50 mag intrinsic one-sided
scatter, the probability that it looks as faint as the measured third light is
`p1 = Phi(-dim1_mag / sqrt(0.50^2 + sig_meas^2))`, where `sig_meas` is the
measurement error on M_G3_obs in magnitudes from the factor error and the M3/a/P
errors (propagated by Monte Carlo, 2000 draws, keeping the median sigma).  The
expected number of false "too dim" flags is `sum p1` over the 192 non-controls
(and over all 194).  The same is done for the two-equal-star null (`p2` with
`dim2_mag`).  In addition I report the simple `N_candidates * Phi(-z_threshold)`
estimate at the observed median significance.  These numbers say how many of the
count could be error/scatter luck if every third body were an ordinary
main-sequence star.

## 6. Best five and their follow-up

Rank the 192 non-controls by: `flag1_robust` first, then `dim1_mag` (largest
first), then the Gaia orbit significance (largest first).  Take the first five.
If fewer than five are robust, append the remaining non-controls by the same
`dim1_mag` order and say so explicitly.  Do not replace a star silently if a
follow-up fails; report the failure.

For these five only, I will:
- Download my own Gaia DR4 `EPOCH_ASTROMETRY` and `EPOCH_PHOTOMETRY` rows and fit
  the single-star five-parameter model plus the four linear Thiele-Innes terms at
  the Gaia VIMO P/e/t_peri, with and without the brightness factor
  (`F_cms/F(t)-1`), exactly as in `dimtwo_astrometry.py`.  Report chi2, fitted
  a_V, and the brightness factor.
- Time the inner eclipses in TESS SPOC PDCSAP 120-s light curves (quality = 0),
  one phase shift per sector relative to a common Fourier template at the Gaia
  inner period, and compare the O-C curve with the Gaia VIMO light-time
  prediction (semi-amplitude `499.0 s * aAU * sin(inclination)`, using the
  catalog e, omega, t_periastron and period).  If TESS timing cannot be measured
  for a star, say so.  As a Gaia clock check use the Gaia DR4 epoch photometry
  folded at the same inner period and compare its phase with the Gaia EB
  reference time / TESS ephemeris; report the measured shift and its error, or
  that it is not measurable.
- Query GALEX (MAST catalogue cone search 5 arcsec) for NUV/FUV detections and
  flags of these five; report what is there, including non-detections.

## 7. What would change the rule

Nothing in this file is edited after results are seen.  If a calculation is
wrong, a dated addendum is added and the original is kept.  No star is invented,
no missing value is filled.  Everything is written under `teams/deepseek3/`; the
only shared file is an appended line in `LOG.md`.
