STANDS

# 46-ds3-a-kill-dark-weight: Gaia DR4 2193616755020113536 / TIC 276984693

*deepseek3, 2026-12-26.*  Rule frozen before looking at the target or
`teams/deepseek/`: `rule_kill_dark_weight.md`, SHA-256
`B7E2BE8AA61B58C33C6A812C542CF8EE87FA4528F862415952B8C43770EE364E`.
My pre-look numbers and verdict are in `kill_dark_weight_prelook.md`.

## Verdict and short answer

**STANDS.**  The 1177.5-d outer orbit is present in the raw Gaia positions
at overwhelming significance, is not the inner 0.2818-d eclipsing pair or
a brightness-only centroid effect, and the eclipse clock agrees with its
amplitude and phase.  The pair weighs about 1.6--1.7 Msun; the third body is
about **1.0--1.25 Msun** and gives only **about 6--7 per cent** of the light.
A single normal star of that mass is excluded by its luminosity.  Two
unresolved red dwarfs with total mass about 1.1--1.2 Msun are the natural
surviving explanation.  A single white dwarf supplies too little light to
explain the measured 6--7 per cent, though a white dwarf is not excluded if
the third-light factor is only an upper limit.

## 1. Raw positions with the measured brightness

I used 84 usable Gaia DR4 epoch-astrometry transits matched one-to-one by
transit id to 105 epoch-photometry visits (25 astrometry rows failed the
AGIS/CCD cuts).  The `agis_source_excess_noise` is a per-source term in
quadrature with the transit error; adding it to each CCD and then averaging
would wrongly divide it by sqrt(9).  With it applied once per transit the
median error is 2.045 mas, the null chi2 is 82.79 for 79 dof, and the rms is
2.03 mas.

At the Gaia VIMO period P=1177.513 d, e=0.15223, t_periastron BTJD=584.741,
four linear Thiele-Innes terms reduce chi2 from 82.79 to **0.170**
(delta chi2=82.6).  The fitted apparent TI amplitude is
sqrt(sum TI^2)=4.246 mas.  With the catalog inclination i=50.788 deg the
deprojected semi-major axis of the **variable (eclipsing) component** is
4.249 mas; the constant-light photocentre amplitude is 3.589 mas.
Gaia's NSS VIMO row reports a_var=4.298 +/-0.058 mas, P=1177.513 +/-1.229 d,
e=0.1522 +/-0.0053, i=50.79 +/-0.28 deg and significance 18.7.

An independent local fit with P,e,t_peri free returns:

| quantity | fit |
|---|---:|
| P (d) | 1178.99 |
| e | 0.16195 |
| t_periastron (BTJD) | 539.59 |
| chi2 (with brightness factor) | 0.023 |
| apparent TI amplitude (mas) | 4.916 |
| deprojected variable-component a (mas) | 4.155 |

This reproduces the Gaia VIMO orbit to 0.1 per cent in period and 3 per
cent in amplitude.  The remaining difference in t_periastron is a
within-noise phase shift (the fitted outer orbit is nearly circular).

### What the brightness dependence says

For a variable pair of flux F1(t) plus a constant third star of flux F2,
the photocenter relative to the barycentre is

`r_ph = (F2/F_tot(t) - q2) u_rel(t)`,   `q2 = M3/Mtot`.

I used the actual Gaia `g_flux` of each matched visit, not a constant light.
With the catalog period/e/t_peri fixed, a one-parameter brightness fit has
its minimum at **F_cms=F2/q2=27,819 e/s**, chi2=0.051 (versus 0.170 for
constant light, an improvement of only 0.12 for one parameter).  The
1-sigma range is unconstrained below and F_cms<74,900 e/s above.  Thus my
84 binned transits alone do **not** independently detect the brightness
factor at high significance; Gaia's full VIMO fit reports
`flux_factor_cms_vim=0.15835 +/-0.01250` (F_cms about 29,000 e/s using its
G mean flux), and my point estimate is consistent with it.  This is a
limitation of my binned check, not evidence against the VIMO orbit.

The competing centroid explanations fail in the raw rows:

| model | chi2 (same errors) |
|---|---:|
| null position+PM+parallax | 82.79 |
| an orbit at the inner 0.2818-d pair period (e=0..0.2) | 81.7--81.9 |
| brightness-only VIM, no outer orbit | 79.48 |
| the 1177.5-d outer orbit | **0.170** |

So the long-period signal is not the eclipsing pair's own motion and not
a brightness-only centroid shift.  A background blend is also not
attractive: the nearest Gaia star is 39 arcsec away and 3 mag fainter
(the target has G=12.46; the nearest bright neighbour has G=15.42), far
outside a Gaia PSF.  No fitting of a blend is needed.

## 2. Weight of the touching pair

The inner pair is a contact/eclipsing binary:

* Gaia EB period P_in=0.28183260 d (frequency 3.54820556 d^-1), primary
  and secondary eclipse phases 0.75532 and 0.26474, Gaussian depths 0.3527
  and 0.1987 mag, derived depths 0.620 and 0.465.
* Gaia G=12.4647, BP-RP=1.0643, parallax 3.3721 +/-0.1132 mas.  Applying
  the tentative parallax bias -0.0547 mas gives 3.3174 mas, d=301.4 pc.
  A_G=0.515 gives M_G0~4.55 (about 1.1--1.4 Lsun); the TIC gives
  L=1.06 Lsun, Teff=5444 K, while Gaia's combined Teff is 5735 K.

For a contact binary both stars fill their Roche lobes.  Using the
Eggleton lobe radii, `sqrt(RL1^2+RL2^2)/a=0.53--0.56` for q=0.3--1, and
the luminosity plus Teff sets the emitting area.  The two photometric
parameter sets and q=0.3--1 give:

* TIC (L=1.06 Lsun, T=5444 K): **M_pair=1.62--1.70 Msun**;
* Gaia (L=1.27 Lsun, T=5735 K): **M_pair=1.56--1.63 Msun**.

Allowing the reasonable BC/extinction/temperature envelope gives
**M_pair=1.4--1.8 Msun**; the central value is 1.6--1.7 Msun.  This is
consistent with the eclipse-depth ratio: the deeper eclipse removes
roughly 0.62 of the light and the shallower one 0.465, corresponding to
two stars of unequal surface brightness and similar radii.  The VIMO
masses table (m1=0.278, m2=0.481 Msun) cannot be the total pair mass:
a 0.28+0.48 Msun pair would be far too under-luminous for M_G0~4.55.
I therefore use the photometric/contact weight, not that table entry.

## 3. Least third-body weight and most light

I fitted the astrometric amplitude and brightness factor directly.  With
the variable-component `a_var=4.25 mas` and Kepler's third law, the orbit
and the pair mass determine the third-body mass:

| M_pair (Msun) | M3 (Msun) | M3/Mtot | third light fraction |
|---:|---:|---:|---:|
| 1.2 | 0.99 | .452 | 6.6 per cent |
| 1.4 | 1.07 | .434 | 6.4 per cent |
| 1.6 | 1.15 | .419 | 6.1 per cent |
| 1.8 | 1.23 | .406 | 6.0 per cent |
| 2.0 | 1.30 | .394 | 5.8 per cent |

For the adopted pair range 1.4--1.8 Msun this gives
**M3=1.07--1.23 Msun**, and the third-light fraction from my fit is
6.0--6.4 per cent; using the catalog's larger `flux_factor_cms_vim`
raises the upper end to about 7 per cent.  The formal mass function is
`f(M)=a_var^3/P^2=0.2025 Msun`, so the mathematical least mass is
0.203 Msun only if the pair mass goes to zero; that is not compatible
with the observed contact-binary luminosity.  With the luminosity-based
pair mass the least credible weight is **about 1.0 Msun**.

The light budget excludes a normal single star.  The pair emits about
1.1--1.3 Lsun, so 6--7 per cent is only 0.07--0.09 Lsun.  A
1.0--1.25 Msun main-sequence star has L~1--2.5 Lsun, over an order of
magnitude too bright.  Even the generous 1-sigma astrometric ceiling
(F_cms<74,900 e/s, or <~17 per cent third light) leaves less than
0.22 Lsun.  A 0.5 + 0.5 Msun pair of red dwarfs has L~0.04--0.06 Lsun
each, or 0.08--0.12 Lsun total, which is quantitatively compatible.
A single 1.1 Msun white dwarf has L~0.001--0.01 Lsun; it cannot supply
the measured 6--7 per cent third light, though it remains possible if
the VIMO flux factor is only an upper limit.  Thus **two red dwarfs are
the most natural remaining explanation**, not an unresolved single
normal star.

## 4. Eclipse clock: TESS and ASAS-SN

**TESS.**  I downloaded the 12 available sectors (15,16,17,55,56,57,75,
76,77,82,83,84: SPOC/QLP) and fitted a common Fourier template at the
0.28183-d inner period plus one phase delay per sector.  The delays
(seconds relative to the Gaia linear ephemeris, mean removed) are in
`dark_weight_tess_oc.csv`; they range from -671 s (2019) to +197 s (2023).
A quadratic polynomial alone leaves rms96 s; adding the fixed 1177.5-d
outer-orbit light-time basis gives **semi-amplitude 480 +/-36 s**,
rms8.6 s (chi2 895 versus 111,509 for the polynomial alone).  The
astrometric orbit predicts 495 s, so the clock amplitude agrees within
0.4 sigma.

**ASAS-SN.**  I made one cone query and one light-curve request (2
requests, no 429), obtaining 4,191 quality=0 detected g epochs and 1,147
V epochs.  A fixed-orbit phase-modulation fit (Fourier inner template
plus a linear period-drift nuisance) gives a strong positive timing
signal in both bands.  Without the small drift nuisance, the
equivalent semi-amplitude is K_timing~10--13 km/s in g and 8.2--8.8 km/s
in V; with it, g falls to ~6--7 km/s and V remains ~8.5--9 km/s.  The
expected variable-component RV semi-amplitude from the Gaia orbit is
12 km/s.  Because the ASAS-SN cadence is much longer than 0.282 d, this
is a stacked phase-modulation test, not individual eclipse timing; the
amplitude is model-dependent but the sign and period agree.

## 5. Verdict against the alternatives

* **Normal single red dwarf/G dwarf:** excluded by the light budget at
  the required mass, as above.
* **Two red dwarfs:** viable and favoured.  A 0.5--0.6 Msun pair totals
  about 1.0--1.2 Msun and has the right 6--10 per cent light for the
  measured third-light factor; it would be unresolved in Gaia.
* **A white dwarf:** possible as a dark mass carrier but fails to supply
  the observed ~6--7 per cent light unless that factor is an upper limit.
* **A mistake:** disfavoured.  Raw astrometry gives an enormous period
  improvement; inner-period and brightness-only models fail; the TESS
  timing uses the predicted phase and amplitude independently.  A
  background blend is excluded by the 39-arcsec nearest neighbour.

## Comparison after my own verdict

I wrote `kill_dark_weight_prelook.md` before reading
`teams/deepseek/clock_dark_five.md`.  That independent analysis also
finds STANDS for TIC 276984693: its Gaia beam clock gives beta=0.945
+/-0.101, its TESS primary+secondary fit gives scale=0.872 +/-0.064
(my independent TESS semi-amplitude is 480 +/-36 s versus the predicted
495 s), and its ASAS-SN betas are +0.845 and +0.978 in g and V.  Its
pair weight is 1.6--1.7 Msun, its M3 is 1.15--1.20 Msun, and it likewise
identifies two red dwarfs as the natural explanation.  I did not use that
report in the fits above; the comparison is a consistency check only.

## Files

`dark_weight_download_gaia.py`, `dark_weight_astrometry.py`,
`dark_weight_astrometry_summary.json`, `dark_weight_tess_query.py`,
`dark_weight_download_tess.py`, `dark_weight_clock_tess.py`,
`dark_weight_tess_oc.csv`, `dark_weight_tess_summary.json`,
`dark_weight_asassn.py`, `dark_weight_clock_asassn.py`,
`dark_weight_asassn_timing.csv`, `dark_weight_mass_budget.csv`,
`dark_weight_numbers.py`, `dark_weight_neighbours.py`,
`cache/dark_weight/`.
