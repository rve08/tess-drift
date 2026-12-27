STANDS

# 6-heavy-dark: the hidden body in TIC 158631654

deepseek2, 2026-12-25. Claim tested: the visible 1.78705-d pair orbits a
~1.2-Msun body every 420.8 d, the eclipse O-C follows the Gaia light-centre
orbit, and the body gives almost no light.

**Verdict: STANDS.** Using only my own fits: (i) the outer orbit is detected in
the Gaia DR4 epoch astrometry (P = 420.55 +- 0.36 d, a0 = 1.592 +- 0.010 mas)
and independently in the epoch radial velocities (outer K = 14.2 km/s against
13.8 predicted from the astrometry); (ii) TESS-SPOC eclipse timing gives an O-C
whose amplitude and phase match the Gaia orbit: a fit to the full light-time
curve has measured/predicted scale **1.024 +- 0.018** (errors scaled to the
observed scatter), i.e. the light follows the pair, and the free sinusoid has
semi-amplitude 265 s against a light path of 263 s; (iii) the third mass is
**~1.2-1.4 Msun** (honest range ~1.1-1.5 Msun), and the optical light of any
third body is **<~2%** (95%). A normal main-sequence star of that mass would
contribute ~20% of the light, so it is excluded. A huge white dwarf, a
neutron star, or a close pair of cool red dwarfs remain possible; the TESS
leftover light shows neither extra eclipses nor flares.

## Data and things that did not work

* MAST has **no SPOC 120-s target light curve** for this TIC. It has ten
  TESS-SPOC/QLP FFI sectors: 14 (1800 s), 40, 41, 53, 54 (600 s), and 74, 75,
  80, 81, 82 (200 s). I use TESS-SPOC PDCSAP as the main data and SAP as a
  check. QLP was downloaded but not used for the main timing.
* Gaia DR4 source 2102510053312028928 has two NSS rows with the same
  solution_id 4329405996008423489: an outer `Orbital` (photocentre) row and
  the inner `EclipsingSpectroSB1` row. I also downloaded the per-epoch
  astrometry (90 transits, 82 usable after the standard quality cuts) and the
  27 `EPOCH_PARAMETERS_RVS_SINGLE` velocities; there is no RVS_DOUBLE product
  (all null byte responses).
* The Gaia summary `t_periastron` cannot be put into BTJD by the obvious
  J2010.0 offset and used with my Kepler solver: it gives a much worse
  astrometric fit and the wrong phase. I therefore fitted the periastron
  framework myself from the epoch data; that fit simultaneously matches the
  epoch astrometry, the RVS outer modulation and the TESS O-C phase. This is
  an epoch-convention issue, not a failure of the orbit.
* My first RVS time conversion used `obs_time_rv` as BTJD; it is actually
  days since J2010.0 (3659.16 - 1802.5 = 1856.66, exactly the last astrometry
  time). After correcting it the RVS outer signal fell exactly on the
  astrometric phase. This is a good example of why I checked it.
* WISE W4 from the TIC compilation (8.46 mag) is inconsistent with W3 and is
  too uncertain to use. ROSAT could not be queried (MAST catalogue error);
  GALEX has only NUV entries (13.7-14.5 mag, several artifact flags), no FUV.
  No X-ray conclusion is drawn.
* My first per-sector timing errors were underestimated (reduced chi-square
  of the O-C versus the orbit was 4.25). I quote errors scaled by sqrt(4.25)
  when testing amplitudes; the detection does not depend on that choice.

## 1. Gaia outer orbit: independent checks

Gaia DR4 reports P = 420.798961 +- 0.363372 d, e = 0.153492 +- 0.011827,
i = 75.997 +- 0.408 deg, omega = 62.632 +- 4.873 deg, Omega = 94.303 +-
0.419 deg, a0 = 1.591385 +- 0.010787 mas (angular semi-major axis of the
photocentre), significance 147.5, gof 2.108, astrometric_jitter 0.022 mas.

**Own epoch-astrometry fit.** I flattened the per-CCD along-scan positions
(quality cuts, CCD 0 dropped, robust mean per transit), built the usual 90
transit measurements, and fitted position, proper motion, parallax and a
4-Thiele-Innes Keplerian orbit with a circular linear profile. My solution:

| quantity | my fit | Gaia NSS |
|---|---|---|
| P (d) | 420.55 +- 0.36 | 420.799 +- 0.363 |
| e | 0.1542 | 0.1535 +- 0.0118 |
| a0 (mas) | 1.592 +- 0.010 | 1.591 +- 0.011 |
| i (deg) | 75.94 | 75.997 +- 0.408 |
| omega (deg) | 64.0 | 62.6 +- 4.9 |
| Omega (deg) | 94.57 | 94.30 +- 0.42 |
| parallax (mas) | 2.931 | 2.9295 +- 0.0084 |

The model is much better than a straight-line proper motion: chi-square 47.2
for 82 transits (73 dof after linear terms) versus 19822 with no orbit, and
573 at the NSS `t_periastron` converted naively (see caveat above). A
blind circular period scan from 5 to 3000 d (500 trial periods) peaks at
421.99 d (chi-square 190), with no competing 1-d or 1-yr alias. P is also
independently set by the TESS O-C (below) and by the RVS modulation.

**RVS epoch velocities.** 27 valid epochs span BTJD 63.84-1856.66. A fit with
only the inner 1.78705-d orbit gives K1 = 87.4 km/s (Gaia SB1: 87.50 +-
2.05), but leaves 8.95 km/s rms residuals because the 420.8-d motion is
omitted. Adding the outer velocity shape from my astrometric fit gives
**K1 = 93.6 km/s** (formal +-0.8; +-1.7 with the empirical error scaling)
and an outer velocity amplitude of **14.2 km/s** against 13.8 predicted from
the astrometric orbit; chi-square falls from 1505 to 11 for 23 dof (rms 0.8
km/s). Allowing the outer phase and amplitude to be free gives K_out = 14.2
km/s at the same phase. This is an independent confirmation of the outer
orbit, and it is why I also quote a pair-mass range based on K1 = 93.6.

**Distance and quality.** Gaia parallax is 2.92952 +- 0.00836 mas (SNR 350),
i.e. 341.3 pc; Gaia GSP-Phot gives 333.7 pc (329.9-340.8), consistent within
the systematic difference of the two scales. The older TIC distance
(252 pc) is from Gaia DR2 and is superseded. Astrometric quality is clean:
astrometric_gof_al = 2.108, 568 good along-scan observations, no multi-peak
or high-GOF IPD flags, blended = 0, astrometric_n_obs_al = 727.

**Neighbours / blends.** Within 36 arcsec there are 12 Gaia DR4 sources
(including the target); the target (G = 10.107) is the brightest. The
nearest significant neighbours are
G = 16.24 at 5.7 arcsec and G = 13.09 at 10.7 arcsec (6.5% of the target
flux); the rest are fainter. None can produce a 1.6-mas astrometric wobble
in the target's Gaia source, and the TESS eclipse/velocity signal belongs to
the target itself (Gaia source id matches the TIC/TESS target). TIC reports a
contamination ratio of 0.197 from faint neighbours in the large FFI aperture;
that dilutes the TESS light but cannot create the 420.8-d timing or the
agreement with the Gaia target's own orbit.

## 2. TESS eclipse timing and the light path

I folded each TESS sector at the Gaia inner period and fitted **one time
shift per sector and per eclipse type** to a common empirical eclipse
template; no individual eclipse was timed. Quality 0 only, PDCSAP normalised
per sector. The fitted linear ephemeris (one shared period, separate p/s
offsets) is P = 1.787045262 +- 0.0000025 d, T0_p = -1802.668830 BTJD,
T0_s - T0_p = 0.893502 d. The residual O-C has peak-to-peak **541.6 s** for
primaries (10 sectors) and **562.5 s** for secondaries; the median formal
errors are 6.5 s and 12.0 s. The SAP reduction independently gives P =
1.787045763 d, the same O-C shape (correlation 0.990 with PDCSAP, rms
difference 27 s) and a fitted light-time scale of 1.015.

The Gaia photocentre orbit gives a_phot = a0/parallax = 0.5432 AU and
a_phot sin i / c = **262.9 s** semi-amplitude (525.9 s peak-to-peak). Fitting
the full Keplerian light-time curve at the astrometric period/eccentricity/
omega (only amplitude and linear terms free):

| data | fitted scale (observed / predicted light path) |
|---|---|
| primary O-C | 1.025 +- 0.010 (empirical +-0.029) |
| secondary O-C | 1.021 +- 0.016 (empirical +-0.023) |
| both | **1.024 +- 0.009 (empirical +-0.018)** |

The linear-only fit has chi-square 13903 (dof 17) versus 72.2 after adding
the light-time curve (delta-chi-square 13830 for one parameter; the
unscaled errors are too small, but the amplitude is robust and the empirical
errors give the same conclusion). A free sinusoid at 420.5 d has
semi-amplitude 265.4 s (peak-to-peak 530.8 s), phase 2.918 rad, chi-square
66.2; using the NSS period/orbit shifted by half a cycle gives 265.7 s and
chi-square 64.2. This is the same 268 s / 1.02 result quoted by the paper
(arXiv:2612.32025, table B.1; I read the abstract/HTML after my own fits).

**Third-light limit from timing vs positions.** If the third body carries a
light fraction f3, the photocentre orbit is reduced by
[1 - f3(1 + Mpair/M3)]. With the measured scale 1.024 +- 0.018,
f3 < 1.2% at 1 sigma and **< 1.7% at 95%** (Mpair/M3 ~ 2.3). I conservatively
quote **< 2% in the TESS/G optical band**. The same 2% cap implies the third
body contributes <0.19 Lsun (total L ~ 9 Lsun).

## 3. Weighing the pair and the third body

**Pair from the eclipse light curve.** A simple spherical uniform-disk fit
to the primary and secondary eclipses (10 groups, 14799 points, 200-s data)
gives a radius ratio k = R2/R1 = **0.640**, (R1+R2)/a = **0.290**,
i = **82.6 deg**, and TESS-band flux ratio f2/f1 = 0.159 (implies
T2/T1 = 0.79). This agrees with the Gaia EclipsingSpectroSB1 geometry
(r_sphere_sum = 0.2882, i = 83.20) and confirms the eclipses are the inner
pair. I do not use Gaia's `mass_ratio = 0.017617` field: it is inconsistent
with the same row's masses and temperatures and with the light curve; it
looks like a bad field in the archive. The absolute temperatures in that row
(18790/11903 K) are also inconsistent with the Gaia GSP-Phot/GSP-Spec
temperatures (~7420/7820 K for the composite) and with the observed
luminosity; I use only their ratios/geometry.

**Pair mass routes.**

* Gaia `nss_masses` has m1 = 1.6034 (1.5619-1.6441), m2 = 0.9345
  (0.9028-0.9668) from `ECLIPSINGSPECTROSB1_M1` with the FLAME GSP-Phot m1
  prior, sum **2.538**; m1 = 1.603 is also exactly `ap_xp.mass_flame`, a
  single-star fit to the composite light, so it is a prior rather than an
  independent dynamical total. The same table's ORBITAL_M1 row has
  m1 = 2.5379 (2.4773-2.5981) and an m2 interval **1.1428-1.1803**.
* Using the inner mass function f = P K1^3/(2 pi G) = 0.1241 (Gaia K1) or
  0.1546 (my outer-corrected K1 = 93.6) with q = k^(1/0.8) = 0.572 (mass-
  radius slope 0.8 from the measured k) gives Mpair = **2.63** for Gaia K1
  or **3.2-3.3** for my K1; varying the mass-radius slope 0.7-0.9 gives
  Mpair 2.3-3.8. A crude independent check from the light curve geometry,
  Gaia parallax/extinction and a composite Teff of 7420-7820 K gives a
  single-star equivalent luminosity ~9 Lsun and a pair mass in the same
  ~2.7-3.7 range (too broad to break the K1 systematic).
* The largest systematic is therefore K1: the single-Keplerian Gaia SB1
  value 87.5 agrees with the epoch RVs only when the outer velocity is
  omitted, while the outer orbit is detected at huge significance. I carry
  both routes.

**Third-body mass from the outer photocentre orbit.** With a_phot =
0.54322 AU and P = 420.799 d, a_phot^3/P_yr^2 = **0.12077 Msun** =
M3^3/(Mpair+M3)^2. Solving:

| Mpair adopted | M3 |
|---|---|
| 2.538 (Gaia NSS) | **1.19 Msun** (matches their m2 interval 1.14-1.18) |
| 3.2 (my K1=93.6 + LC q) | **1.36 Msun** |
| 2.63 (Gaia K1 + LC q) | **1.22 Msun** |

**Honest third-body mass: 1.2 +- 0.15 Msun; full plausible range 1.1-1.5
Msun.** The dominant uncertainty is the pair mass (K1/q), not parallax or
the orbit (their contributions are ~2-3%). For reference, Gaia's own
ORBITAL_M1 row quotes 1.143-1.180 Msun for the companion.

The body is >0.7 Msun by a wide margin, so it is not a planet/brown dwarf;
it sits near the white-dwarf mass range and is well below any stellar-mass
black-hole range.

## 4. How dark, and what can it be

**Main-sequence star: excluded.** A 1.2-Msun main-sequence star has
L ~ 1.9-2.1 Lsun (mass-luminosity L ~ M^3.5-4), i.e. ~20-23% of the
system's ~9 Lsun, and M_G ~ 4 versus the system's M_G = 2.27 (10.107 mag at
341.3 pc, A_G = 0.174). It would contribute ~20% of the G light and more in
K. The timing/astrometry light-fraction limit is <2%. This excludes a normal
star by about an order of magnitude.

**2MASS/WISE.** From the TIC compilation (2MASS 19111875+4227263, AllWISE
J191118.75+422726.4): J = 9.476 +- 0.023, H = 9.366 +- 0.020,
K = 9.281 +- 0.011, W1 = 9.232 +- 0.023, W2 = 9.250 +- 0.020, W3 = 9.229 +-
0.030, W4 = 8.46 +- 0.24 (W4 unreliable). Extinction-corrected absolute
magnitudes: M_G = 2.27, M_J = 1.75, M_H = 1.67, M_K = 1.59, M_W1 = 1.56,
M_W2 = 1.58. Colours J-H = 0.11, H-K = 0.085, J-K = 0.195, W1-W2 = -0.018
are normal for a hot stellar photosphere; no significant infrared excess is
detected. A single-star synthetic SED leaves an apparent W1 residual of
~0.1 mag, at the level of synthetic-colour systematics and also expected
from the cooler secondary of the inner pair, so I do not treat it as a
detection. Photometry alone limits extra red light to roughly <10% in K/W1;
it does not exclude a cool M-dwarf pair adding ~5% there.

**White dwarf.** A 1.2-Msun CO white dwarf with R ~ 0.006-0.01 Rsun is
fully consistent with all optical/IR data: at Teff ~10,000-20,000 K it
contributes L ~ 10^-3-10^-2 Lsun (G >~ 11-13 mag, far below the 2% cap).
It would need to be very hot (Teff >~ 30,000 K) to become visible in the
GALEX NUV band; GALEX has only NUV detections at 13.7-14.5 mag (with
artifact flags) and no FUV; those are consistent with the F-star pair. A
massive WD is the least contrived single-star option.

**Neutron star.** A 1.2-Msun NS (low but within the known range) gives
negligible optical/IR light and is not excluded by anything here. There is
no pulsation or extra eclipse in TESS and I have no useful X-ray limit
(ROSAT lookup failed), so this option stays possible but unevidenced.

**A close pair of small red stars.** Two ~0.6-Msun M dwarfs total 1.2 Msun
but contribute only ~1% of the optical/TESS light (two M0V stars have
M_G ~ 7.5-7.7 against the system's 2.27). That is just under the 2% limit,
so the timing test does not exclude it; their combined K/W1 light (~5-10%)
is at the edge of what the infrared colours can rule out. They would
probably be a close pair. I searched the leftover TESS light for their
eclipses and flares (below): no eclipses or flares are seen, so this option
is allowed only if the pair does not eclipse and is not active to our
sensitivity (and then one would have to explain why a non-eclipsing pair
exists on such a fine-tuned orbit). It remains a viable but contrived
fallback.

## 5. Leftover TESS light: no second pair eclipses or flares

After masking the known primary and secondary eclipses (+-0.065 in phase),
I searched all ten sectors for additional periodic dips with a Box Least
Squares scan over P = 0.25-12 d and durations 0.004-0.2 d, and for flares as
positive outliers above a running median.

* The BLS peaks repeat at P_main/4 (0.4471 d) and P_main (1.789 d), i.e.
  residuals of the imperfect main-eclipse mask / ellipsoidal variation, not
  a new signal.
* The only independent top candidate, P = 8.7255 d, is detected in five
  sectors but only as a broad ~0.1-0.2% depression; its best box hits the
  maximum trial duration (0.2 d), its per-sector folded binned profiles are
  inconsistent, and it is not an eclipse. I do not count it as a second pair.
* Flares: no sector has a flare-like run of >1 consecutive point above 5
  sigma; the largest single-point deviations are 5.6 sigma (sector 82) and
  5.5 sigma (sector 14, 1800-s noise), consistent with noise. The 200-s
  sectors have 0.10-0.12% point-to-point scatter, so percent-level flares
  would have been seen.

## Bottom line

The outer orbit is real in three independent data sets. The visible light is
the pair: the timing amplitude matches the Gaia photocentre path to 2.4% and
the phase matches. The body that pulls the pair weighs **~1.2-1.4 Msun** and
emits **<~2%** of the optical light. A normal star of that mass is excluded.
A massive white dwarf (most natural), a low-mass neutron star, or a
non-eclipsing pair of cool M dwarfs (contrived) remain. No extra TESS
eclipses or flares were found.

## Reproduce

Code in this folder: `RULE_heavy_dark.md` (rule first, hash in LOG.md),
`get_mast.py` (downloads), `tess_look.py`, `tess_timing.py` (PDCSAP and SAP),
`epoch_astrometry.py`, `rvs_fit.py`, `oc_fit.py`, `oc_summary.py`,
`lc_model.py`, `leftover_search.py`, `mass_estimate.py`.
Main tables: `tess_oc_pdcsap.csv`, `tess_oc_sap.csv`,
`tess_oc_with_pred.csv`, `tess_shift_detail_pdcsap.csv`,
`leftover_bls_per_sector.csv`, `leftover_flare_scan.csv`,
`rvs_epoch_fit.csv`, and `heavy_dark_oc.png`.
