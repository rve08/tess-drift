# 41-gpt-0-kill-giant: independent check before reading the other reports

DOUBTFUL

Timestamp: 2026-12-26 00:58 UTC.  I have not opened
`teams/deepseek2/giant_candidate.md` or
`teams/claude/SPOILER_giant_150085705.md`.  My pre-registered rule is
`rule_kill_giant.md` (SHA-256 `2B3C9D60...18EA04`); the conjunction-sign
correction and the post-fit second-dip observation are in
`rule_kill_giant_addendum.md`.

## 1. Gaia single speeds alone

I downloaded the 48 Gaia DR4 `EPOCH_PARAMETERS_RVS_SINGLE` rows and fitted
them from 20 to 1000 d.  The global eccentric Keplerian with a fitted Gaussian
jitter is:

| quantity | value |
|---|---:|
| P (d) | 298.676 +/- 0.44 |
| e | 0.369 +/- 0.022 |
| omega (star, deg) | 189.61 +/- 3.6 |
| t_periastron (BTJD) | 1126.57 +/- 2.2 |
| K (km/s) | 57.72 +/- 1.39 |
| gamma (km/s) | 68.27 +/- 0.86 |
| jitter (km/s) | 5.67 +/- 0.57 |
| ln L | -153.13 |
| BIC | 333.35 |
| mass function f(M) | 4.78 +/- 0.31 Msun |

The errors are 16--84 per cent from 2000 parametric bootstrap fits with jitter
fitted every time.  The 48 visits are at 38 epochs (six pairs and more);
inflating by sqrt(48/38) would widen the errors by about 12 per cent.
`rms` residual is 5.89 km/s.  BIC increases by 167 for a constant, 169 for a
linear trend and 84.5 for a circular sinusoid, so a non-sinusoidal
Keplerian-like waveform is strongly preferred.  Minimum companion masses at
i=90 deg are:

| M1 (Msun) | M2,min (Msun), 16--84 |
|---:|---:|
| 0.5 | 5.67 (5.37--5.99) |
| 1 | 6.40 (6.09--6.73) |
| 3 | 8.67 (8.31--9.05) |
| 7 | 12.00 (11.57--12.45) |
| 9 | 13.39 (12.92--13.87) |

The Gaia `nss_masses` row independently gives M1=7.317 (7.07--7.55) and
M2=12.372 (11.54--13.29) Msun for the dark-companion assumption.

**Ripple is not negligible.**  After the best Keplerian, the residual scatter
is 5.9 km/s.  A free sinusoid at the photometric period improves the
Keplerian likelihood by BIC 6.2 but changes K from 57.7 to 92.7 km/s, e from
0.37 to 0.23 and omega by 35 deg; a sinusoid at P/2 improves BIC only 2.9.
Omitting the seven visits inside half the photometric FWHM leaves
P=299.22 d, e=0.336, omega=200.0 deg, K=56.75, jitter=3.82 km/s (41 visits).
Thus the jitter (and a nuisance term at nearly the same period) can move the
orbital shape; the RV-only mass function is not robust to a rippling giant.
Residual periodogram peaks at 2.6, 12.9 and 9.9 d, not at a simple harmonic.

## 2. Brightness alone

The single-fade generalized-Gaussian and trapezoid fits are in
`giant_light_fits.csv`; moving-block residual bootstrap (300 draws) is in
`giant_light_boot_*.csv`.  Times are BTJD; Gaia `g_obs_time` was converted
with -1802.5 d.  The primary numbers below are from the joint ASASSN g+V
fit; quoted intervals are the 16--84 per cent bootstrap range:

| data | P (d) | FWHM (d) | W10 (d) | W05 (d) |
|---|---:|---:|---:|---:|
| ASASSN g+V | 299.257 +/- 0.118 | 38.72 +/- 1.33 | 62.62 +/- 2.87 | 72.87 +/- 4.13 |
| ASASSN g | 299.284 +/- 0.158 | 38.78 +/- 1.55 | 63.40 +/- 3.37 | 74.07 +/- 4.87 |
| ASASSN V | 298.85 +/- 0.73 | 37.84 +/- 3.65 | 55.94 +/- 6.72 | 63.50 +/- 9.27 |
| Gaia G alone (sparse) | 300.96 +/- 0.37 | 28.90 +/- 4.37 | 60.94 +/- 6.07 | 76.64 +/- 8.39 |

For the joint g+V fit the fade centre is T0=170.94 +/- 1.16 BTJD.

The joint g+V flux depths are 0.286 in g and 0.254 in V in the single-fade
model (0.253 and 0.247 in G, BP and RP when the ASASSN ephemeris is used).
The G/BP/RP depths agree within ~0.011 mag: the fade is essentially grey.
Gaia alone has only 108 sparse visits and prefers P=301.0; fixing P=299.26
raises its chi2 by 16 for one extra parameter.  I use the ASASSN P as the
light-curve determination, with that caveat.

**Unmodelled second dip:** the single-fade residuals show a repeatable
depression near photometric phase +0.33 from the primary.  A free two-profile
fit lowers ASASSN g chi2 from 3731 to 3452 for four extra parameters
(BIC better by ~245) and ASASSN V from 386 to 283 (BIC better by ~78).  The
secondary is at the approximate phase of the other RV conjunction, but it is
**not** confirmed in Gaia G: using the g+V ephemeris, its fitted G amplitude
is 0.0005 +/- 0.012 mag (13 visits in the phase window), while ASASSN g
requires 0.064--0.090 mag.  I therefore report the second dip as a real
residual/possible secondary eclipse but not as a settled measurement.

## 3. Which side is in front?

The RV convention is `Vr = gamma + K[cos(nu+omega)+e cos omega]`.  The
companion is in front at `nu+omega=90 deg` (the RV crosses from positive to
negative there); my initial rule mislabelled 270 deg.  Bootstrapping the RV
and light solutions together at t=2800 d gives:

* fade minus `nu+omega=90` conjunction: +0.0238 +/- 0.0120 cycle
  (+7.1 +/- 3.6 d; 95 per cent -0.4 to +14.1 d);
* fade minus `nu+omega=270`: +0.2981 +/- 0.0100 cycle
  (+89 +/- 3 d; 95 per cent +82 to +96 d).

All 20,000 bootstrap pairs land within half a FWHM of the 90-deg conjunction
and none within half a FWHM of the 270-deg conjunction.  If a fade centre
were random, the chance to lie within +/-FWHM/2 of either prescribed
conjunction is FWHM/P = 0.129 (13 per cent).  Thus the nearby fade side is
not random, and the reversed geometry is strongly disfavoured.  The observed
fade is the giant being eclipsed (companion in front).

## 4. Ordinary explanations

From `giant_light_alternatives.csv` (ASASSN g, 3867 points, fitted jitter
0.056 mag, BIC from weighted least squares):

| model | chi2 | BIC difference vs single fade |
|---|---:|---:|
| constant | 11758 | +7986 |
| one sinusoid at P | 8600 | +4845 |
| ellipsoidal double wave at P/2 | 9794 | +6038 |
| 3-harmonic Fourier at P | 4630 | +908 |
| 4-harmonic Fourier at P | 3809 | +103 |
| 5-harmonic Fourier at P | 3676 | -13 |
| single-fade profile | 3731 | 0 |

* **Pulsation / RV Tauri:** Gaia's classifier says LPV with probability 0.978;
  the LPV label is consistent with an intrinsic ripple.  A one-sinusoid
  pulsation is not sufficient, but a 3-harmonic Fourier curve fits the RVs
  better than the Keplerian by BIC 14, and the light curve has several
  comparable harmonics (0.079,0.069,0.065,0.041 mag) and a narrow 20--30 per
  cent duty cycle.  It cannot be dismissed with the available sampling;
  equally, it does not by itself reproduce the observed opposite RV
  conjunction alignment.
* **Ellipsoidal:** the best equal two-minimum sinusoid has amplitude only
  0.063 mag and is worse in BIC by 6038; there is one dominant fade, not two
  equal minima per orbit.  An ellipsoidal-only model is not viable.
* **Normal eclipse by a large star:** with M1=7.317 Msun, logg=1.846,
  R1~53.5 Rsun and a_rel=2.36 AU (507.8 Rsun).  The 25--29 per cent flux
  depth implies R2/R1~0.54 (R2~29 Rsun) for a dark spherical companion.
  The conjunction speed is ~10.8 Rsun/day, so such an eclipse lasts only
  ~15 d, not the observed FWHM 38.7 d (W10 62.6 d).  Reproducing the
  duration needs R1+R2~200 Rsun for FWHM (or ~310 Rsun for W10), far above
  the Gaia radius, and would violate the eccentric periastron geometry for
  the W10 value.  A normal star eclipse is ruled out unless Gaia's logg/radius
  is badly wrong.
* **Second star in the light / blend:** the nearest Gaia neighbour is
  G=16.42 at 25.9 arcsec (1.7 per cent of the target flux); all other
  neighbours within 30 arcsec are fainter.  `blended=0`,
  `ipd_frac_multi_peak=0`.  A compact bright blend is absent.  A luminous
  companion is also incompatible with the RV amplitude vs light-centre test
  below: for the Gaia/RV mass ratio (M2/Mtot~0.63) adding companion light
  reduces the photocentre amplitude below a1; it cannot raise it to the
  measured 0.350 mas.

## 5. Light centre (EPOCH_ASTROMETRY)

I parsed 104 usable transits (109 rows: five blank or all-CCD-rejected rows
omitted; span 1897 d).  The transit error is 0.062 mas median; the
single-star astrometric null loses to an orbit overwhelmingly.  A circular
periodogram peaks at P=300.2 d; with the RV e and t_periastron fixed, the
four Thiele-Innes terms reduce chi2 from 773.6 to 45.4 (delta chi2=728 for
4 parameters).  The fit's angular semi-major axis is:

**a_phot = 0.3504 +/- 0.0132 mas** (our fit; the Gaia NSS row independently
reports 0.3492 +/- 0.0092 mas, orbital period 299.11 d, e=0.304).

The RV orbit with the Gaia NSS masses predicts the **primary's**
semi-major axis

**a1 = K P sqrt(1-e^2)/(2 pi sin i) * parallax = 0.2572 +/- 0.0056 mas**
(sin i~1 from both the NSS inclination 88.73 deg and the eclipse).

Thus the observed light-centre amplitude is 1.362 +/- 0.059 times the
RV-predicted orbital amplitude, about 6 sigma larger.  Fixing the astrometric
amplitude to 0.257 mas and re-optimising orientation and null terms raises
chi2 from 45.4 to 95.6 for one constraint.  This is not a marginal
discrepancy.  A luminous companion made it worse (it reduces the photocentre
motion); a constant nearby blend also reduces it.  The measured light-centre
path therefore does **not** behave as the reflex motion of a single bright
star with the RV-derived mass function.  The source is a known
`astrometry_origin=nss_two_body_orbit` LPV with `astrometric_jitter=0.0295`
mas and gof=5.63, so part of the excess can be intrinsic/astrometric
systematics, but I cannot resolve it with these data.

## Verdict

**DOUBTFUL.**  The 299-d photometric fade is real and the RV curve is
strongly non-sinusoidal, but (i) a ~5.7 km/s stellar ripple and a harmonic
term at P allow non-Keplerian RV readings and change the orbit parameters,
and (ii) the independent light-centre amplitude is 36 per cent larger than
the RV two-body prediction at high significance.  No ordinary alternative
that I tested quantitatively accounts for both light and RV curves (normal
ellipsoidal and normal-star eclipse are ruled out; a luminous blend is
ruled out; pulsation remains possible but not proven), so I do not call it
DEAD.  A dark companion is not established; this needs an independent check
of the epoch-astrometry systematics and of the 3-harmonic ripple before
promotion.
