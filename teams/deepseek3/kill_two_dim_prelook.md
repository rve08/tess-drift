# 48-ds3-b: own pre-look results for the two dim third-body candidates

**Verdicts before opening `teams/deepseek/`:**
**TIC 23871462: DEAD (for the "third body too dim for its weight" reading). I find the third light TOO BRIGHT for the pair weight, not too dim.**
**TIC 146379120: DOUBTFUL (the answer depends on the pair mass; an ordinary red dwarf fits the light if M_pair ~1.4-1.6, but the light is ~3-4x too small if M_pair ~2.2).**

*deepseek3, 2026-12-26 10:5x UTC.*  Rule frozen before any data:
`rule_kill_two_dim.md`, SHA-256
`D778C139239DDE1B25DD5F25D3D9735432AC3C26D051EF2DF83A3469AA0A5D21`.
I have not opened `teams/deepseek/` or anything of theirs about these two stars.

## 1. Gaia DR4 orbit (own raw epoch astrometry)

Own download to `cache/two_dim/gaia/`: Gaia source, NSS tables, raw
`EPOCH_ASTROMETRY`, `EPOCH_PHOTOMETRY`, `EPOCH_RVS_SINGLE`.  Null model:
position+pm+parallax (5 parameters, 5-poly design of `giant_astrometry`).
Orbit: four linear Thiele-Innes terms at the NSS period/e/phase; times from
`obs_time_tcb` and `obs_time_bary_corr`; the per-source
`agis_source_excess_noise` is added once per transit (the loader had added
it per CCD; undone with the `(8/9) excess^2` correction as in job 46).
Brightness-weighted model multiplies the four TI terms by `Fc/F - 1`,
where `Fc` is the fitted reference flux.  Brightness comes from the
`EPOCH_PHOTOMETRY` row with the same `transit_id`.

| | TIC 23871462 | TIC 146379120 |
|---|---:|---:|
| after transit_id merge | 63 | 107 |
| skipped AGIS/CCD rows | 63 | 4 |
| NSS P (d) | 2035.67 +- 63.17 | 2876.42 +- 162.44 |
| NSS e | .66465 +- .00669 | .47907 +- .02954 |
| NSS i (deg) | 88.086 +- .162 | 109.176 +- .636 |
| NSS significance | 10.55 | 12.62 |
| null chi2 / dof | 75.65 / 58 | 108.61 / 102 |
| null rms (mas) | 1.04 | 0.965 |
| chi2, fixed orbit, constant light | 0.495 | 0.592 |
| chi2, fixed orbit, brightness-weighted | **0.208** | **0.346** |
| fitted Fc/F_mean | .136 | .162 |
| NSS flux_factor_cms_vim = Fcms/F | .10330 +- .00976 | .17947 +- .01626 |
| NSS a_var (mas) | 4.309 +- .133 | 3.190 +- .116 |
| own a_var from brightness fit (mas) | 4.460 | 3.192 |
| free-orbit P (d) / e / chi2 | 1875 / .660 / .197 | 3067 / .500 / .339 |
| a_var from free fit (mas) | 4.219 | 3.334 |
| inner-pair period orbit chi2 (e=0..0.2) | 65.8-66.1 | 103.8-104.8 |
| brightness-only VIM chi2 | 71.2 | 107.7 |

So both outer orbits are real in the raw epochs: chi2 falls from 75.65 to
0.21 (23871462) and from 108.6 to 0.35 (146379120), while an orbit at the
inner eclipsing period or a brightness-only VIM changes little.  The fitted
a_var reproduces the catalogue value (4.46 vs 4.31; 3.19 vs 3.19 mas).
The NSS periods are noisy (5-6%); the raw free fits give 1875 and 3067 d,
both consistent with the catalogue within 2 sigma.

## 2. The inner binaries from TESS + Gaia variability

Gaia `vari_eclipsing_binary`:
* TIC 23871462: f=2.0796965 d^-1, P_in=**0.4808394 d**; two Gaussians +
  ellipsoidal, derived primary depth 0.865 mag, secondary 0.201 mag,
  ellipsoidal amplitude 0.0237 mag.
* TIC 146379120: f=3.1711685 d^-1, P_in=**0.3153412 d**; two Gaussians +
  ellipsoidal, derived primary depth 0.728 mag, secondary 0.564 mag,
  ellipsoidal amplitude 0.128 mag.

Own TESS (TESS-SPOC PDCSAP, QLP for 146379120 sector 98): 6 sectors
(16,23,49,50,76,77; 15,775 points) for 23871462, 2 sectors (5,98; 25,037
points) for 146379120.  Folded at the Gaia EB frequency:
* 23871462: deep minimum at our phase 0.587 (folded depth ~0.75 mag) and
  shallow at 0.087 (~0.20 mag); out-of-eclipse peak-to-peak ~0.07 mag.
* 146379120: deep minimum at 0.339 (~0.49 mag), shallow at 0.839 (~0.42
  mag); out-of-eclipse peak-to-peak ~0.49 mag (large ellipsoidal).
(My phases are shifted from the Gaia EB phase by a constant per star;
only differences matter.)

A simple spherical two-star eclipse model with no limb darkening plus a
3-harmonic Fourier baseline (ellipsoidal/reflection) fitted to 200 phase
bins gives `dimtwo_lcfit.py`, `two_dim_lcfit_summary.json`:

| | TIC 23871462 | TIC 146379120 |
|---|---:|---:|
| r1=R1/a | .270 | .392 |
| r2=R2/a | .276 | .291 |
| inclination (deg) | 80.9 | 74.2 |
| surface-brightness ratio S2/S1 | .364 | .823 |
| flux ratio F2/F1 | .379 | .455 |
| sqrt(r1^2+r2^2) = R_area/a | .386 | .488 |
| rms of binned fit (mag) | .0022 | .0046 |

For 23871462 the inclination scan gives sqrt(r1^2+r2^2)=.379-.39 for
cos i=.08-.18 (chi2 380-450), so the area fraction is robust there.
For 146379120 the minimum is at cos i~.27; sqrt(r1^2+r2^2)=.45-.50 over
cos i=0-.32 (chi2 minimum .488).  Limb darkening and Roche shape are NOT
modelled, so these radii can shift by roughly +-10%.

## 3. Mass budget (`dimtwo_mass_budget.csv`)

Inputs: P_in above; R_area = sqrt(L)*(5772/T)^2 Rsun; a = R_area/(R_area/a);
M_pair = a^3/P_yr^2 (AU, yr, Msun).  Third mass solves
a_var_au = M3/(M_pair+M3) * ((M_pair+M3) P_out,yr^2)^(1/3).
Third light in Gaia G: beta_G = q2 * flux_factor_cms_vim,
q2=M3/(M_pair+M3).  For a normal main-sequence star of M3 I interpolate
the Pecaut & Mamajek EEM dwarf table (M_G and log L), and compare its
predicted G-band fraction with beta_G.

Three photometric parameter sets: A = TIC `lum`, TIC Teff, TIC E(B-V);
B = Gaia G magnitude, TIC E(B-V) (A_G=2.74 E(B-V)), Gaia XP Teff;
C = Gaia G, Gaia `ag`, Gaia XP Teff.

| TIC | set | L/Lsun | Teff | A_G | M_pair | M3 | q2 | beta_G obs | pred G frac, normal MS star | obs/pred |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 23871462 | A | .531 | 5362 | .045 | .605 | .276 | .313 | .032 | .007 | 4.9 |
| 23871462 | B | .524 | 5566 | .045 | .475 | .240 | .336 | .035 | .005 | 6.9 |
| 23871462 | C | .805 | 5566 | .511 | .904 | .349 | .278 | .029 | .007 | 3.8 |
| 146379120 | A | 1.019 | 5218 | .140 | 2.183 | .752 | .256 | .046 | .193 | 0.24 |
| 146379120 | B | 1.052 | 5689 | .140 | 1.363 | .569 | .294 | .053 | .037 | 1.42 |
| 146379120 | C | 1.503 | 5689 | .527 | 2.327 | .781 | .251 | .045 | .162 | 0.28 |

An `obs/pred` above 1 means the third light is *larger* than a normal star
of the dynamical mass (so the third body is too bright, not too dim); below
1 means too dim.  Note the EEM M_G(mass) interpolation is a rough
main-sequence calibration (scatter ~0.5 mag = factor 1.6) and I did not
include multiplicity (two unresolved dwarfs would be brighter than one).

### Extra constraint for 23871462: Gaia RVS

60 of 61 Gaia RVS single epochs at the target have finite RVs, scatter
90.6 km/s, median error 5.5 km/s.  Folding at the Gaia EB frequency
f=2.0796965 d^-1 gives a huge circular-orbit signal: K=120.5 km/s
(chi2 18003 -> 1502 for 3 parameters; residual still larger than the
quoted errors, likely line blending).  The mass function
f(M)=K^3 P/(2 pi G)=0.087 Msun.  With the light-curve inclination
sin i~.987 and q~1 (the two radii are nearly equal) this gives
M_tot~4 f/sin^3 i ~ 0.73 Msun, consistent with the low pair masses above
(.48-.90) and much lower than 1.5-2 Msun.  For 146379120 the Gaia RVS
show no coherent velocity curve at its inner period (K=37 km/s, chi2
8626 -> 8129 of 8626; scatter 108 km/s), so its RVs are not usable here.

## 4. What that means for each star

**TIC 23871462** - orbit real, third body real.  The pair is a *detached*
(two nearly equal-radius, unequal-temperature) eclipsing binary, not a
contact binary: R_area/a=.386, whereas Roche filling would need .54.  Its
weight is not measured to high accuracy: L/T/extinction systematics give
M_pair .48-.90 Msun (our light-curve geometry plus the EEM scale); the
independent Gaia RVS K=120 km/s with i~81 deg points to ~.73 Msun.  For
M_pair .48-.90 the orbit demands M3=.24-.35 Msun.  Such a star, if a
normal single main-sequence dwarf, would contribute only ~0.5-0.7 per cent
of the G light, whereas the VIMO flux factor and q2 give 2.9-3.5 per cent.
So the third light is a factor 3.8-6.9 **too large** for the weight, not
too small.  The claimed "too dim for its weight" anomaly does not survive.
The pair mass would have to be ~1.5+ Msun (with L~2x and/or T~5900) to
turn it into "too dim", which our light-curve geometry and RVs do not
support.  **Verdict DEAD for the too-dim reading.**

**TIC 146379120** - orbit real, third body real.  W UMa/contact-like light
curve.  The pair weight is much less certain: TIC L/T + geometry gives
2.18 Msun, the contact/Roche assumption with TIC L/T gives 1.6, and
Gaia XP Teff with TIC extinction gives 1.36; Gaia's own ag .527 gives
2.33-2.9.  Our geometry gives R_area/a=.488, slightly below the full
contact value (.54), so the truth is probably 1.6-2.2.  For M_pair
1.4-2.3 the orbit gives M3=.57-.78 Msun.  If M_pair~1.4-1.6 (B or
contact), a normal ~.57-.63 Msun red dwarf gives G-band light 3.7-4 per
cent, close to the observed 4.6-5.3 per cent: no anomaly within the ~0.5
mag main-sequence scatter.  If M_pair~2.2 (TIC L/T or Gaia ag), a
.75-.78 Msun star would give 16-19 per cent, so the observed 4.5-4.6 per
cent would be 3-4x too dim.  Hence whether the third body is "too dim"
turns on the pair mass/Teff/extinction; **my pre-look verdict is
DOUBTFUL**, not DEAD and not STANDS.

This is my own pre-look verdict; the comparison with `teams/deepseek/`
follows in `kill_two_dim.md`.
