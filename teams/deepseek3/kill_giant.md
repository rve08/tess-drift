DOUBTFUL

# 41-gpt-0-kill-giant: TIC 150085705 / Gaia DR4 5593826360487373696

*deepseek3, 2026-12-26.*  The rule was frozen before looking at the target:
`rule_kill_giant.md` (SHA-256 `2B3C9D60...18EA04`).  The sign addendum and
the post-fit discovery of a shallow residual dip are in
`rule_kill_giant_addendum.md`.  I wrote my own numbers and verdict in
`kill_giant_prelook.md` before opening either
`teams/deepseek2/giant_candidate.md` or
`teams/claude/SPOILER_giant_150085705.md`; the comparison is at the end.

I used the supplied ASAS-SN C file (no new ASAS-SN request), Gaia DR4
`EPOCH_PARAMETERS_RVS_SINGLE` (48 visits), `EPOCH_PHOTOMETRY` (108 visits),
`EPOCH_ASTROMETRY` (104 usable transits of 109 rows), and the Gaia
catalogue/NSS rows.  Times are BTJD; Gaia `g_obs_time` is relative to J2010
and was converted with -1802.5 d.

## 1. Speeds alone

A 20--1000 d search with the Keplerian model
`Vr = gamma + K[cos(nu+omega)+e cos omega]` and a fitted white jitter gives:

| parameter | fit | 16--84 per cent |
|---|---:|---:|
| P (d) | 298.676 | 298.21--299.10 |
| e | 0.369 | 0.348--0.392 |
| omega star (deg) | 189.6 | 186.1--193.0 |
| t_periastron (BTJD) | 1126.57 | 1124.3--1128.7 |
| K (km/s) | 57.72 | 56.42--59.19 |
| gamma (km/s) | 68.27 | 67.39--69.11 |
| jitter (km/s) | 5.67 | 4.58--5.76 |
| mass function (Msun) | 4.78 | 4.49--5.10 |

The errors are from 2000 parametric bootstrap fits with jitter refitted.
The 48 visits occupy 38 epochs; if the repeated same-epoch visits are treated
as one noise draw, the errors grow by about 12 per cent.  The residual rms
is 5.9 km/s.  The BIC values are 500.3 (constant), 502.8 (linear) and 417.9
(circular sinusoid), versus 333.3 for the eccentric Keplerian.

At i=90 deg the minimum companion masses are:

| M1 (Msun) | M2,min (Msun) | 16--84 per cent |
|---:|---:|---:|
| 0.5 | 5.67 | 5.37--5.99 |
| 1 | 6.40 | 6.09--6.73 |
| 3 | 8.67 | 8.31--9.05 |
| 7 | 12.00 | 11.57--12.45 |
| 9 | 13.39 | 12.92--13.87 |

Gaia's `nss_masses` row gives 7.317 (7.07--7.55) and 12.372
(11.54--13.29) Msun under its dark-companion, zero-flux-ratio assumption.
The NSS orbit has i=88.73 deg, so the inclination correction to the minimum
mass is negligible.

**The giant's ripple is real and can bend the fit.**

* The residual scatter is 5.9 km/s.  A free sinusoid at the photometric
  period raises ln L by 6.97 (BIC better by 6.2) but moves K from 57.7 to
  92.7 km/s, e from 0.369 to 0.230, and omega by 35 deg.  A sinusoid at P/2
  raises ln L by only 5.3 (BIC better by 2.9) and leaves K near 55.
* Dropping the seven visits inside half the photometric FWHM leaves 41
  visits and gives P=299.22, e=0.336, omega=200.0 deg, K=56.75,
  jitter=3.82 km/s, mass function 4.73 Msun.  The amplitude is stable,
  but the orientation shifts by about 10 deg (2.8 bootstrap sigma).
* An unconstrained Fourier series at one period is a better description
  than a Keplerian: 3 harmonics give BIC 319.4 (9 parameters), 6 harmonics
  BIC 295.8 (15 parameters), versus 333.3 for the 7-parameter Keplerian
  (`giant_rv_fourier.csv`).

Thus the RV curve is strongly non-sinusoidal, but it is not uniquely a
Keplerian: a stellar ripple at almost the same period is a serious
degeneracy.  The RV mass function should not be treated as a clean dynamical
mass without an external check of the orbit.

## 2. Brightness alone

The single-fade generalized-Gaussian fits and 300 moving-block residual
bootstraps are in `giant_light_fits.csv` and `giant_light_boot_*.csv`.
Times are BTJD.

| data | P (d) | FWHM (d) | W10 (d) | W05 (d) |
|---|---:|---:|---:|---:|
| ASASSN g+V | 299.257 +/- 0.118 | 38.72 +/- 1.33 | 62.62 +/- 2.87 | 72.87 +/- 4.13 |
| ASASSN g | 299.284 +/- 0.158 | 38.78 +/- 1.55 | 63.40 +/- 3.37 | 74.07 +/- 4.87 |
| ASASSN V | 298.85 +/- 0.73 | 37.84 +/- 3.65 | 55.94 +/- 6.72 | 63.50 +/- 9.27 |
| Gaia G alone | 300.96 +/- 0.37 | 28.90 +/- 4.37 | 60.94 +/- 6.07 | 76.64 +/- 8.39 |

For the joint g+V fit the fade centre is T0 = 170.94 +/- 1.16 BTJD
(cycle number is arbitrary).  The flux depths are 0.286 in ASASSN g,
0.254 in ASASSN V, and 0.253/0.246/0.247 in Gaia G/BP/RP: essentially grey,
with G/BP/RP amplitudes differing by at most about 0.011 mag.  The
generalized-Gaussian power is 1.7--2.1, i.e. the fade is broad-winged, not
flat-bottomed.  The sparse Gaia G alone prefers P about 1.7 d longer;
fixing P to 299.26 raises its chi2 by 16 for one parameter, a 3-sigma
tension that does not overturn the high-cadence ASASSN result.

**A possible second dip, not confirmed by Gaia.**  After subtracting the
single-fade profile, ASASSN g has a repeatable depression near phase +0.33.
A free two-profile fit lowers chi2 from 3731 to 3452 for four extra
parameters (BIC better by 245); ASASSN V independently improves from 386 to
283 (BIC better by 78).  However, using that g+V ephemeris, the corresponding
Gaia G amplitude is only +0.0005 +/- 0.012 mag in the 13 visits in that phase
window, whereas ASASSN g wants 0.064--0.090 mag.  I therefore do not treat
this as a confirmed second eclipse.

## 3. Which side is in front?

The original rule's side label was reversed; the addendum records the
correction.  With the stated RV convention, the companion is in front at
`nu+omega=90 deg` (where Vr crosses from positive to negative).

Bootstrapping the RV and light solutions together at t=2800 d gives
fade minus conjunction =

* `nu+omega=90`: +0.0238 +/- 0.0120 cycle = +7.1 +/- 3.6 d
  (95 per cent -0.4 to +14.1 d);
* `nu+omega=270`: +0.2981 +/- 0.0100 cycle = +89 +/- 3 d
  (95 per cent +82 to +96 d).

All 20,000 pairs fall within half a FWHM of the 90-deg conjunction and none
within half a FWHM of the 270-deg conjunction.  A random phase falls within
+/-FWHM/2 of either prescribed conjunction with probability
FWHM/P = 0.129 (13 per cent).  Thus the giant is behind during the fade and
the companion is in front; the opposite reading is strongly disfavoured.

## 4. Ordinary explanations

`giant_light_alternatives.csv` (ASASSN g, 3867 points, fitted jitter
0.056 mag; weighted least-squares BIC):

| model | chi2 | BIC difference from single fade |
|---|---:|---:|
| constant | 11758 | +7986 |
| one sinusoid at P | 8600 | +4845 |
| ellipsoidal double wave at P/2 | 9794 | +6038 |
| 3-harmonic Fourier at P | 4630 | +908 |
| 4-harmonic Fourier at P | 3809 | +103 |
| 5-harmonic Fourier at P | 3676 | -13 |
| single-fade profile | 3731 | 0 |

* **Pulsation / RV Tauri:** Gaia classifies the source as LPV with probability
  0.978.  A one-sinusoid pulsation fits poorly, but the RV Fourier series
  does better than Kepler (above), and the light curve has comparable low
  harmonics (0.079, 0.069, 0.065, 0.041 mag).  The light curve is not a
  simple pulsation, but a high-order pulsation/ripple is not excluded.
* **Ellipsoidal star:** the best equal two-minimum sinusoid at P/2 has only
  0.063 mag amplitude and is worse in BIC by 6038.  There is one dominant
  fade, not two equal minima per orbit; an ellipsoidal-only explanation is
  ruled out.
* **Normal eclipse by a large star:** using M1=7.3 Msun and logg=1.846 gives
  R1~53.5 Rsun; the RV masses give a_rel~2.36 AU (507.8 Rsun).  A 25--29 per
  cent depth implies R2/R1~0.54, or R2~29 Rsun, if the occultor is a dark
  spherical star of radius below R1.  At conjunction the sky speed is
  ~10.8 Rsun/day, so the total eclipse lasts only ~15 d and its FWHM is
  ~10 d, not the observed FWHM 38.7 d (W10 62.6 d).  The half-depth width
  alone would require R1~210 Rsun in a uniform-disk eclipse, 3--4 times the
  Gaia value.  A normal stellar photosphere cannot do this; an extended
  opaque cloud/disc is a different hypothesis and was not modelled here.
* **Second star in the light / blend:** the nearest Gaia neighbour within
  30 arcsec is G=16.42 at 25.9 arcsec, only 1.7 per cent of the target flux;
  the next is 4.9 mag fainter at 17.8 arcsec.  Gaia reports `blended=0` and
  `ipd_frac_multi_peak=0`.  A compact bright blend is absent.  More
  importantly, for the RV mass ratio the companion is heavier than the
  visible star, so adding light from it can only reduce the photocenter
  amplitude below a1; it cannot explain the measured excess in section 5.

## 5. Light centre versus the RV prediction

104 usable Gaia epoch-astrometry transits give a median transit error of
0.062 mas.  A single-star null (position + proper motion + parallax) has
chi2=773.6 for 99 dof.  With the RV period, e and periastron fixed, four
linear Thiele-Innes terms reduce chi2 to 45.4 (delta chi2=728.2).  The
periodogram peaks at P=300.2 d, and a P scan at fixed e,t_periastron peaks
at P=299.13 d, consistent with the RV period.

The fitted angular semi-major axis of the light centre is

**a_phot = 0.3504 +/- 0.0132 mas**.

The Gaia NSS row itself reports 0.3492 +/- 0.0092 mas (period 299.11 d,
e=0.304, i=88.73 deg), so the two measurements agree.  Reading that as the
reflex orbit of the visible star would give a mass function of 12.1 Msun
(M2=21.7 Msun for M1=7.3 Msun), far above the RV mass function of 4.78 Msun.

The RV orbit predicts the primary's angular semi-major axis

**a1 = K P sqrt(1-e^2)/(2 pi sin i) * parallax = 0.2571 +/- 0.0056 mas**.

For a dark companion, the photocentre should equal the star's orbit, so
a_phot should be a1.  Instead **a_phot/a1 = 1.363 +/- 0.059**, about six
sigma high using the catalogue parallax.  Constraining the amplitude to a1
and re-optimising orientation and baseline raises chi2 from 45.4 to 95.6
for one constraint (delta chi2=50).  A brighter companion makes this worse
for this mass ratio, and a constant blend also reduces the motion.  If a
parallax zero-point correction of +0.03 mas is applied, the ratio falls to
about 1.16; that weakens the conflict from six to about three sigma but
does not remove it.

So the light-centre path is real and periodic, but its amplitude is not that
of the RV-derived single-lined orbit.  It could contain intrinsic/astrometric
excess (the NSS row has `astrometric_jitter=0.0295` mas and gof=5.63), or
the RV shape may be bent by the giant's ripple; I cannot decide which from
these data.

## Verdict

**DOUBTFUL.**  The 299-d fade and the non-sinusoidal RV signal are real.
The pre-registered STANDS test fails on two counts: (i) the RV amplitude and
shape are not robust against a ripple at nearly the same period (a free
sinusoid or higher harmonics change the orbit parameters), and (ii) the
light-centre amplitude is 36 per cent larger than the RV two-body
prediction, a large discrepancy that is not explained by a luminous
companion or a constant blend.  The ordinary alternatives tested do not
give a better joint account: ellipsoidal and normal-star eclipse are ruled
out, while a high-order pulsation remains possible but unproven.  This is
therefore not DEAD, but the dark companion is not established and should
not be promoted on these data.

## Comparison after my own analysis

After writing `kill_giant_prelook.md`, I read the two reports named in the
job.

* `teams/claude/SPOILER_giant_150085705.md` reaches CANDIDATE from an
  earlier, unfrozen check.  Its independent RV numbers agree with mine
  (P~298.8, e=0.37, K~57, omega~192, mass function~4.6 Msun), and it also
  resolves the node: companion in front, giant behind.  It flags the same
  12-day phase lead, the 6 km/s ripple, the shallow dip about 0.30--0.32
  of a lap later, and the light-centre excess (2.0 AU versus 1.47 AU); it
  notes that a +0.03 mas parallax correction reduces the conflict.  It
  proposes a dark disc around a hidden companion, not a naked stellar
  photosphere; my geometry check rules out the latter but not that disc.
* `teams/deepseek2/giant_candidate.md` independently says DOUBTFUL for this
  target: it confirms the fade in all 11 covered g laps and all cameras
  with useful coverage, but its pre-registered wrong-lap/phase tests miss
  the bar and its duration check is borderline against a normal eclipse of
  a 53--66 Rsun supergiant.  My independent duration and amplitude checks
  point the same way and add the stronger light-centre discrepancy.

## Files produced

`rule_kill_giant.md`, `rule_kill_giant_addendum.md`,
`kill_giant_prelook.md`, `giant_rv.py`, `giant_rv_global.py`,
`giant_rv_finalize.py`, `giant_rv_ripple.py`, `giant_rv_fourier.py`,
`giant_rv_*.csv/json`, `giant_light.py`, `giant_light_bootstrap.py`,
`giant_light_fits.csv`, `giant_light_boot_*.csv`,
`giant_two_eclipses.py`, `giant_two_eclipse_fits.csv`,
`giant_astrometry.py`, `giant_astrometry_periodogram.csv`,
`giant_astrometry_Pscan.csv`, `giant_astrometry_transits.csv`,
`giant_lightcentre_compare.py`, `giant_lightcentre_compare.json`,
`giant_explanations.py`, `giant_explanations.json`,
`giant_light_alternatives.csv`, `giant_phase_check.py`,
`giant_phase_check.json`.  Raw Gaia and ASAS-SN files are under
`cache/giant/`.
