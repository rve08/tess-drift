**TIC 23871462: DEAD (not too dim - an ordinary red dwarf of the required mass is fainter than, or comparable to, the observed third light). TIC 146379120: DOUBTFUL (an ordinary red dwarf fits the light for the lower-to-middle pair masses; only a high pair mass makes it too dim).**

# 48-ds3-b-kill-two-dim-ones: Gaia DR4 1498298211635183744 / TIC 23871462 and 2976702439697559040 / TIC 146379120

*deepseek3, 2026-12-26.*  Rule frozen before looking at the targets or
`teams/deepseek/`: `rule_kill_two_dim.md`, SHA-256
`D778C139239DDE1B25DD5F25D3D9735432AC3C26D051EF2DF83A3469AA0A5D21`.
My pre-look numbers and verdicts, written before opening
`teams/deepseek/`, are in `kill_two_dim_prelook.md`.  No ASAS-SN requests
were made for this job.  I downloaded Gaia DR4 epoch data and tables and
8 TESS light curves; see Files.

## The claim that these two are too dim for their weight

`teams/deepseek/gaia_194.md` (job 40-ds-0) derived a pair weight from
the total dereddened G luminosity with a "main-sequence envelope"
(`M_pair_lo = L_G^(1/4.5)*10^(-0.16/4.5)`,
`M_pair_hi = 2^(1-1/3)*L_G^(1/3)*10^(0.16/3)`), then solved
`M3^3/(M_pair+M3)^2 = a_V^3/P^2`.  For the two targets:

| | TIC 23871462 (#2) | TIC 146379120 (#6) |
|---|---:|---:|
| P_out (d) | 2035.7 +- 63.2 | 2876.4 +- 162.4 |
| e | .665 | .479 |
| i (deg) | 88.1 | 109.2 |
| a_V (mas) | 4.309 +- .133 | 3.190 +- .116 |
| Gaia `ag` used | .511 | .527 |
| M_pair mid (range) | 1.20 (.87-1.65) | 1.42 (1.00-2.02) |
| M3 mid (range) | .406 (.315-.524) | .562 (.416-.758) |
| mass share q2 = M3/Mtot | .253 | .283 |
| flux_factor_cms_vim | .1033 +- .0098 | .1795 +- .0163 |
| implied third light beta_G = q2*factor | .0261 (.0205-.0329) | .0508 (.0389-.0656) |
| deepseek class | dark_for_weight | underluminous |

Their `flux_factor_cms_vim` is `Fcms/F_G`.  Using Arenou et al.
(2026, arXiv 2612.04623), the rule notes
`Fcms = (Mtot/MC)*(FC/Ftot) = (FC/Ftot)/(MC/Mtot)`: the factor is the
third star's light share divided by its mass share.  Their classes are
**descriptive** and define dark_for_weight as `factor + 2 sigma < 0.2`.

## 1. Both outer orbits are real in my own raw fits

Own raw Gaia DR4 `EPOCH_ASTROMETRY` + `EPOCH_PHOTOMETRY` joined by
`transit_id`; errors include `agis_source_excess_noise` once per transit.
Null = position + proper motion + parallax (5 params); orbit = four
linear Thiele-Innes terms at the NSS period/e/phase; brightness-weighted
version multiplies them by `Fc/F - 1`.

| | TIC 23871462 | TIC 146379120 |
|---|---:|---:|
| usable transits (skipped) | 63 (63) | 107 (4) |
| null chi2 / dof | 75.65 / 58 | 108.61 / 102 |
| fixed orbit, constant light chi2 | 0.495 | 0.592 |
| fixed orbit, brightness-weighted chi2 | **0.208** | **0.346** |
| free-orbit P / e / chi2 | 1875 d / .660 / .197 | 3067 d / .500 / .339 |
| own a_var (mas), fixed / free | 4.460 / 4.219 | 3.192 / 3.334 |
| Gaia a_var (mas) | 4.309 +- .133 | 3.190 +- .116 |
| inner-pair-period orbit chi2 | 65.8-66.1 | 103.8-104.8 |
| brightness-only VIM chi2 | 71.2 | 107.7 |

The orbit is not the inner eclipsing period and not a brightness-only
centroid: the raw chi2 falls from 75.65 to 0.21 and from 108.6 to 0.35.
So the third-body orbit is real in both.  The NSS periods have 5-6
per cent errors; my free fits give 1875 d (2.5 sigma from the catalogue)
for 23871462 and 3067 d (1.2 sigma) for 146379120, and the a_var values
reproduce the catalogue.  This part of deepseek's work holds.

## 2. How sure is the pair weight?

Deepseek's M_pair comes only from the *total brightness* and a rough
normal-star mass-luminosity envelope.  It ignores the eclipse geometry,
the binary nature of the light, and the extinction/Teff choice.  I made
an independent estimate from the TESS light curve and the radii.

`dimtwo_lcfit.py`: a simple spherical two-star eclipse model (uniform
disks, no limb darkening) plus a 3-harmonic Fourier baseline, fitted to
200 phase bins of the TESS-SPOC PDCSAP light curve folded at the Gaia EB
frequency (6 sectors, 15,775 points for 23871462; 2 sectors, 25,037
points for 146379120; QLP for its sector 98).

| | TIC 23871462 | TIC 146379120 |
|---|---:|---:|
| P_in (d) | .4808394 | .3153412 |
| r1=R1/a | .270 | .392 |
| r2=R2/a | .276 | .291 |
| i (deg) | 80.9 | 74.2 |
| surface-brightness ratio S2/S1 | .364 | .823 |
| sqrt(r1^2+r2^2)=R_area/a | .386 | .488 |
| binned fit rms (mag) | .0022 | .0046 |

For 23871462, sqrt(r1^2+r2^2) is .379-.390 for cos i=.08-.18
(chi2 380-450): the area fraction is robust.  It is **not** a contact
binary: R_area/a=.386 whereas Roche filling needs .54.  For 146379120
the minimum is at cos i~.27 and sqrt(r1^2+r2^2)=.45-.50 over cos i=0-.32;
it is a W UMa/contact-like system (large ellipsoidal amplitude).

Then `a = R_area/(R_area/a)`, `M_pair=a^3/P_in^2`.  Three published
photometric parameter sets:
A = TIC `lum`, TIC Teff, TIC E(B-V); B = Gaia G, TIC E(B-V)
(`A_G=2.74 E(B-V)`), Gaia XP Teff; C = Gaia G, Gaia `ag`, Gaia XP Teff.
(`A_G` differences are the dominant systematic: TIC E(B-V) is .016 and
.051, Gaia `ag` is .511 and .527.)

| TIC | set | L/Lsun | Teff | A_G | M_pair | M3 | q2 | beta_G obs | pred G frac, normal MS star of M3 | obs/pred |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 23871462 | A | .531 | 5362 | .045 | .605 | .276 | .313 | .032 | .007 | 4.9 |
| 23871462 | B | .524 | 5566 | .045 | .475 | .240 | .336 | .035 | .005 | 6.9 |
| 23871462 | C | .805 | 5566 | .511 | .904 | .349 | .278 | .029 | .007 | 3.8 |
| 146379120 | A | 1.019 | 5218 | .140 | 2.18 | .752 | .256 | .046 | .193 | 0.24 |
| 146379120 | B | 1.052 | 5689 | .140 | 1.36 | .569 | .294 | .053 | .037 | 1.42 |
| 146379120 | C | 1.503 | 5689 | .527 | 2.33 | .781 | .251 | .045 | .162 | 0.28 |

`dimtwo_mass_budget.py`, `two_dim_mass_budget.csv`.  The last column
compares the observed beta_G with the G-band fraction of a main-sequence
star of mass M3, interpolated in the Pecaut & Mamajek EEM dwarf table
(M_G(mass) and log L).  Above 1 means the third light is *larger* than a
normal star of that mass (too bright); below 1 means too dim.

**TIC 23871462 - the pair weight is NOT securely 1.2 Msun.**  The
light-curve geometry with the three photometric sets gives
**M_pair = 0.48-0.90 Msun**, at or below the bottom of deepseek's
0.87-1.65 brightness envelope.  An independent Gaia RVS check supports
the low mass: 60 of 61 Gaia RVS single epochs have finite RVs (scatter
90.6 km/s, median error 5.5 km/s); folded at the inner period they give
K=120.5 km/s (chi2 18003 -> 1502, though residual scatter exceeds the
quoted errors, likely line blending).  The mass function is
f(M)=0.087 Msun; with the light-curve i=81 deg and q~1 (the two radii
are nearly equal) M_total ~ 4f/sin^3 i = **0.73 Msun**, within my
0.48-0.90.  The pair components are two nearly equal-radius
(~0.6 R_sun) stars with very different surface brightness
(S2/S1=.364), i.e. a detached unequal-temperature binary, not a
standard equal-mass contact pair.

**TIC 146379120 - the pair weight is genuinely uncertain.**  With TIC
values the geometry gives M_pair=2.18 and TIC-L/TIC-Teff contact gives
1.6; with Gaia XP Teff and TIC extinction it is 1.36; with Gaia `ag`
it is 2.33.  So the allowed range is roughly **1.4-2.3 Msun**, and
deepseek's 1.42 midpoint is at its low edge.  Gaia RVS are not usable
here (scatter 108 km/s; folding at the inner period only drops chi2
8626 -> 8129; K=37 km/s), and TESS has only 2 sectors so there is no
timing-based mass check.

## 3. Is an ordinary red dwarf enough?  (the main test)

Deepseek's dark_for_weight threshold compares the factor only with
1 (or 0.2), i.e. with an equal light/mass share.  But a normal
main-sequence star has L ~ M^3-4: a 0.4-0.5 Msun red dwarf naturally
carries far less than its mass share of the light (factor << 1).  Their
own criterion would call a normal red dwarf "dark for its weight".  The
right comparison is with the luminosity of a normal star at the
dynamical mass M3 they already derived.  Using *deepseek's own*
M3 range, their own M_G0 and the EEM dwarf table:

| TIC | M3 (deepseek) | mass share | observed factor | predicted factor, normal MS star | obs/pred |
|---|---:|---:|---:|---:|---:|
| 23871462 | .315 (lo) | .219 | .103 | .027 | 3.8 |
| 23871462 | .406 (mid) | .253 | .103 | .054 | 1.9 |
| 23871462 | .524 (hi) | .291 | .103 | .118 | 0.87 |
| 146379120 | .416 (lo) | .239 | .179 | .034 | 5.3 |
| 146379120 | .562 (mid) | .283 | .179 | .092 | 1.95 |
| 146379120 | .758 (hi) | .335 | .179 | .447 | 0.40 |

(`two_dim_reddwarf_check.csv`; predicted factor = predicted G-band
fraction / mass share.  The EEM M_G-mass relation has ~0.5 mag scatter,
i.e. a factor ~1.6.)

* **TIC 23871462:** across deepseek's whole M3 range the predicted
  normal-dwarf factor is .027-.118, against the observed .103.  At their
  own mid mass the observed third light is about **twice as large** as a
  normal .41 Msun red dwarf would supply, and at the high end
  (.52 Msun) the factor is exactly normal (.118 vs .103).  With *my*
  lower pair mass (.48-.90) the predicted light is smaller still and
  the observed light is 3.8-6.9x **too bright** for the weight.
  Nothing here is "too dim".  **DEAD for the too-dim reading.**
* **TIC 146379120:** at the mid mass (.56 Msun) a normal red dwarf
  predicts factor .092, only ~2x below the observed .179 - comparable
  to the 0.5-mag EEM scatter; at the high mass (.76 Msun) it predicts
  .447, 2.5x *above* the observed (too dim); at the low mass it is
  ~5x too faint in the prediction (observed too bright).  So whether
  the third body is too dim turns on the pair mass: for M_pair~1.4-1.6
  (deepseek's midpoint, my set B or contact) an ordinary ~.56-.63 Msun
  red dwarf accounts for the observed light within the MS scatter; for
  M_pair~2.2-2.3 (my geometric set A/C with Gaia `ag`) an ordinary
  ~.75 Msun star would be 3-4x too bright and the observed third light
  would be too small.  **DOUBTFUL**, not STANDS and not a clean DEAD.

The direction of the deepseek #2 flag is thus an artefact of comparing
with mass share.  The #6 "underluminous" flag is not robust against the
pair-mass/extinction ambiguity.  For both, the honest statement is that
a normal low-mass star is a viable explanation of the third light
within the allowed mass range; no exotic compact/dark companion is
required by this evidence.

## What remains open

* A limb-darkened / Roche-shape light-curve fit and a full SED fit
  (especially Teff and extinction for TIC 146379120) would narrow the
  pair mass.  I did not do that.
* The Gaia RVS K=120 km/s for TIC 23871462 has excess scatter and is
  not an independent SB1 solution; line blending is likely.  It was
  used only as a consistency check.
* No literature/novelty search was done; no claim of a new object.
* No new ASAS-SN requests; the ASAS-SN clock claims were not re-tested.

## Files

`rule_kill_two_dim.md`/`.sha256`, `kill_two_dim_prelook.md`,
`dimtwo_download_gaia.py`, `dimtwo_tic_tess.py`, `dimtwo_download_tess.py`,
`dimtwo_astrometry.py`, `two_dim_astrometry_summary.json`,
`dimtwo_tess_fold.py`, `two_dim_tess_fold_*.csv`,
`dimtwo_lcfit.py`, `two_dim_lcfit_summary.json`,
`dimtwo_mass_budget.py`, `two_dim_mass_budget.csv`,
`two_dim_reddwarf_check.csv`, `dimtwo_tap_cols.py`,
`cache/two_dim/` (Gaia tables/epoch data, TIC info, TESS caches).
