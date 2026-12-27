# 62-ds-a: weighing DM Sge (TIC 353151196 = Gaia DR4 4515264384911734016)

deepseek, 2026-12-26. Rule fixed and hashed before any fit: `rule_weigh_dm_sge.md`
(sha256 `8fc819a4a46a4ff5d2c9a5c642749453f41d9bf499e7847fa32c1b1909425847`) and data-quality
addendum `rule_weigh_dm_sge_addendum.md` (`96e9ce48…b0999d5`). The claude2 code was not opened;
only their public report and DeepSeek2's report were read. All numbers below are from my own
downloads/code: `teams/deepseek/dm_sge_*.py`.

## Verdict in one paragraph

**DOUBTFUL as a completely self-consistent three-star weighing, not DEAD**: the third-star
eclipses are real and my own three-body sky geometry reproduces all four of them (two in
sector 54 in front, two in sector 81 behind) and predicts zero eclipse depth in the flat
sectors 14, 40 and 80. But my own numbers do not remove either weak point. (i) The own
eclipse clock + the two geometric dip conjunction times give an outer lap
**P_out = 133.755 ± 0.095 d** (stat; best fit), while Gaia DR4 gives 133.252 ± 0.165 d —
2.6 sigma apart. (ii) The third star's mass still disagrees between independent routes:
0.85 Msun from the pair's centre-of-mass speed (Gaia double RVs), 1.10 Msun from Gaia's light
path with the measured 4.9% third light, and 1.26–1.32 Msun from the eclipse-clock amplitude.
No slow, physically allowed precession fixes this. The eclipsing triple itself (two close
stars + one occulting third star) stands; what fails is a single standard orbit/mass solution.

My pre-registered rule (`rule_weigh_dm_sge.md`) required for **STANDS**: outer P within 2 sigma
of Gaia, third mass consistent at <2 sigma between light path + speeds and the dips/isochrone,
and no flat-sector contradiction. The first two fail; the third passes (s14/s40/s80 are dark).

## 1. Own data and light curve

* **Images**: my own TESScut 11×11 FFI cutouts of all five sectors (14, 40, 54, 80, 81);
  own aperture photometry, r = 1.5 px (`f1`) and 3.0 px (`f2`), local background annulus
  4.0–5.2 px, target = brightest median pixel in the central 3×3 box, QUALITY in {0, 2048}
  (addendum). Raw FITS: `cache/dm_sge/cutouts/`; photometry `cache/dm_sge/phot_s*.npz`.
  MAST has no SPOC 120 s product for this TIC; cadences are 1800 s (s14), 600 s (s40, s54),
  200 s (s80, s81).
* **Pipeline cross-check**: TESS-SPOC PDCSAP/SAP (s14, 40, 54) and QLP SAP (all sectors)
  downloaded but used only for sanity checks. The dips are present in both apertures and in
  the pipeline light.
* **Gaia DR4**: own TAP query for `gaia_source`, both `nss_two_body_orbit` rows (inner
  EclipsingBinary and outer Orbital), `nss_masses`, and DataLink products
  `EPOCH_PARAMETERS_RVS_DOUBLE` (10 pairs of speeds), `RVS_SINGLE`, `EPOCH_PHOTOMETRY`
  (119 visits) and `EPOCH_ASTROMETRY`.
* **Caveat — blending**: a TIC neighbour at 19.3 arcsec has Tmag 13.39 (~6.9% of the target
  flux in TIC) and sits inside the 3 px aperture; fainter neighbours are also in the cutout.
  I did not deblend them. This is a few-percent systematic on the constant light and on the
  flux ratio; it is covered only partly by the aperture spread below. The eclipse radii and
  the RV masses are much less sensitive to a constant blend.

### Inner pair geometry from own phased light

Limb-darkened circular-disc light-curve fit to `f2`, masked third-star dips and cadence-matched
phase bins (main result), with aperture/mask/LD variants:

| quantity | main `f2` (0/2048) | range over `f2 Q0`, `f1`, LD variants |
|---|---|---|
| P_in (d) | 2.7753235 (from timing) | 2.775323 |
| T0 primary (BTJD) | 1683.8755 | |
| k = R2/R1 | 0.918 ± 0.005 (stat) | 0.913–0.951 |
| R1/a | 0.13002 ± 0.00015 (stat) | 0.1290–0.1304 |
| (R1+R2)/a | 0.2494 | 0.2493–0.2517 |
| inclination i_in (deg) | 89.25 ± 0.06 (stat) | 89.25–89.42 |
| flux ratio L2/L1 | 0.621 ± 0.006 | 0.611–0.666 |
| constant light (third + blend) | 0.060 ± 0.005 | 0.059–0.097 |
| reduced chi2 | 4.4 | 2.9–4.4 |

The Gaia EB row gives (R1+R2)/a = 0.24912 (exact agreement) but i_in = 87.817 ± 0.232 deg,
in ~6 sigma tension with my light-curve inclination. The radii from durations are unaffected
(only cos i enters quadratically); this is a warning that the published EB temperatures
(5303/4934 K) and the light-curve inclination are model-dependent (see age line).

### Pair masses from Gaia `EPOCH_PARAMETERS_RVS_DOUBLE` (own fit)

The 10 double-speed epochs (BTJD 1760.7–3620.1, i.e. 2014–2020) fit a circular inner orbit
with an outer common-mode motion. The two RVS templates have identical Teff (8000 K), so the
primary/secondary labels are arbitrary epoch by epoch: two epochs (2 and 6, 0-based) are
swapped. Treating each pair as unordered, the best assignment reduces formal chi2 from 3890
to 76.2; the next-best assignment is 0.5x worse or more only if it flips all labels (exact
symmetry), otherwise 3890. The fit includes a white jitter of 5.63 km/s (chi2 14.0/14 dof):

* K_low = 105.6 ± 2.6 km/s (the heavier component), K_high = 130.2 ± 2.5 km/s,
  K_pair(out) = 12.77 ± 2.15 km/s (both components share the outer motion).
* Phase difference of the two inner curves = 0.984 pi (circular, as the light curve says).
* **M_pair sin3 i = 3.785 ± 0.168 Msun**; **M_heavy = 2.088 ± 0.093**, **M_light = 1.696 ±
  0.085 Msun** (using i = 87.817 ± 0.232 deg; with my i the masses change by <0.5%).
  Mass ratio M_heavy/M_light = 1.23 ± 0.03, close to Gaia EB `mass_ratio` = 1.295 (the
  template labels do not say which star is the hotter light-curve primary; I pair the
  larger/hotter A with the heavier mass because that is the only normal orientation).
* With a_in = 12.95 Rsun, my light-curve radii are **R_A = 1.68 ± 0.03 Rsun**,
  **R_B = 1.55 ± 0.04 Rsun** (R_A = 1.68, R_B = 1.55 for the main fit; the aperture spread
  gives R_B = 1.54–1.59). These agree with claude2's R_A = 1.68 ± 0.03, R_B = 1.52 ± 0.02
  within the stated systematics.

## 2. The third star from the dips: radius and geometry

I fitted the two s54 residual dips directly with two limb-darkened discs: star A/B moving on
their 2.7753235 d orbit (radii 1.68/1.55, light fractions 0.580/0.360 of the observed total),
a dark third disc of radius R3 moving across them at a constant projected speed and impact
parameter. Variables: R3, v, b, angle phi between the inner node line and the third-star path,
and the conjunction time tc. This fits all 102 points in the two windows at chi2 180 for 97
dof (reduced 1.86 with sigma = per-point out-of-eclipse MAD; `dm_sge_dipgeom.py`):

| variant | R3 (Rsun) | b (Rsun) | v (Rsun/d) | phi (deg) | tc (BTJD) |
|---|---|---|---|---|---|
| `f2` main | **0.953 ± 0.021** | 0.35 ± 0.02 | 8.84 ± 0.01 | −17.2 ± 0.8 | 2790.731 |
| `f1` | 0.890 ± 0.011 | 0.92 ± 0.02 | 8.79 | +0.9 | 2790.739 |

The formal errors are tiny; the aperture systematic is ~0.06 Rsun. **Adopted R3 = 0.92 ±
0.04 Rsun** (stat + aperture). The velocity 8.8 Rsun/day is just the Keplerian outer speed
2 pi a_out/P = 8.7 Rsun/day, and b = 0.35 Rsun means the outer orbit is almost exactly
edge-on: i_out ~ 89.9 deg (formal b/a_out = 0.0019). Fixing Gaia's nominal i_out = 90.705
(b = 2.2 Rsun) forces R3 ~1.6–1.7 Rsun and fits badly (chi2 ~1000); the dip shapes prefer
the near-edge-on branch. That is within Gaia's 2.1 deg inclination error, but it means
**R3 = 1.25 ± 0.03 Rsun is not required by my light curve**.

Fitting the two s81 behind dips with the same R3 gives a third-star light fraction
**c = 0.049 ± 0.002** (f2; 0.044 in f1) and b = 0.34, v = 8.68 Rsun/day, consistent with
the s54 geometry (`dm_sge_dipgeom81.py`). With R3 = 0.953 and this c, my coherent model
predicts s54 front depths 10.1% and 14.4% (observed 10.0%, 15.3%) and s81 behind depths
3.7% and 4.9% (observed ~4.4–5.0%).

## 3. The outer lap from dips + eclipse clock, and the flat sectors

**Own eclipse clock.** Mean eclipse times for 95 pair eclipses (47 primary, 48 secondary)
were measured against the smooth disc model (`dm_sge_timing2.py`; per-event scatter
15–45 s). A joint fit of a linear inner ephemeris, the 95 O−C values and the Gaia-shaped
light-time term gives an outer **light-time semi-amplitude 109.1 ± 3.8 s** (stat) and
P_in = 2.77532349 d. The sector-mean O−C is −41, +23, +83, +26, −71 s in s14/40/54/80/81:
a coherent wave with phase exactly that of Gaia's orbit, but with amplitude larger than the
RV-predicted 78 ± 13 s (from K_pair = 12.77 ± 2.15 km/s: 2.3 sigma discrepancy).

**Geometric dip conjunction times.** The dip model gives the time the third star crosses the
pair barycentre: tc54 = 2790.731/2790.739, tc81 = 3525.842 (BTJD; f2/f1). The s54 pair is
in front, the s81 pair behind (opposite nodes). Their interval is 735.107 d = 5.5 outer laps,
so **P_dip = 133.656 ± 0.02 d**. This uses both dips at each epoch, not one midpoint.

**Joint clock + geometric conjunction + Gaia prior.** Fitting P_out, e, omega, Tp, light-time
amplitude, P_in, T0 and the two conjunction times, with the full 4-parameter Gaia covariance
(P, Tp, e, omega) as prior (`dm_sge_outerfit5.py`):

* **P_out = 133.755 ± 0.095 d**, e = 0.036 ± 0.020, omega = 280.4 ± 4.2 deg,
  Tp = 921.76 BTJD, amplitude = −109.1 ± 3.8 s (the sign is convention; omega+180 flips it).
* chi2 = 119.3 for 92 dof (clock plus two tc points plus prior); Gaia prior chi2 = 15.3.
* Compared with Gaia P = 133.252 ± 0.165: difference 0.503 d, combined sigma 0.19 d →
  **2.6 sigma**; the own clock+dips therefore confirm claude2's period tension rather than
  remove it.

**Which laps in 132.5–134.5 survive every sector?** I refitted the orbit at fixed trial P
and simulated the third-star eclipse depth over every TESS sector (`dm_sge_timing2.py` /
geometry scripts). The flat sectors s14 and s80 are dark for all acceptable trials. Sector 40
is the decisive one: for P ≤ 133.65 the refitted orbit puts a conjunction inside sector 40
that would make a 5–14% third-star dip, not present in the data. For P = 133.70–134.10
the refitted model predicts zero third-star depth in s14/s40/s80 and reproduces the s54/s81
dips. Combining with the chi2 profile (±0.095 d at 1 sigma), the laps that survive
**every sector** are approximately **133.68–133.85 d at 1 sigma** and **133.68–133.94 d at
2 sigma** (best 133.755). The lower edge 133.68 is set by the missing sector-40 dip, not by
chi2; the upper edge is set by the clock/dip fit. Laps 132.5–133.6 are excluded (chi2 rises
steeply and/or s40 would dip); laps above ~134.0 are excluded by the timing fit. The Gaia lap
133.252 is outside.

## 4. Slowly precessing outer orbit

The quadrupole apsidal rate of the outer orbit from the inner pair is
(3/4) n_out (a_in/a_out)^2 (M_A M_B/(M_A+M_B)^2) /(1-e_out^2)^2 = 4.3e-5 rad/d =
**+0.90 deg/yr**. Letting omega vary linearly, omega(t)=omega0+wdot(t−2017.5):

* free wdot: **−1.92e-4 rad/d = −4.0 deg/yr**, chi2 falls 119.3 → 111.0 and P moves to
  133.375 d (within 0.7 sigma of Gaia) — but this is 4.4 times the quadrupole prediction,
  with the opposite sign, so it is not the three-body pull.
* fixed at the physical +0.90 deg/yr: chi2 123.3 (worse than no precession), P = 133.84 d —
  the P tension remains.
* fixing wdot = −0.90 deg/yr gives chi2 116.0 and P = 133.67 d; even that leaves the
  light-time amplitude unchanged (~109 s), so the clock/RV K_pair discrepancy and the
  third-mass disagreement are untouched.

**Answer: no.** A physically allowed slow turn does not remove either weak point.

## 5. Angle between the two orbits

Inner: i_in = 87.817 ± 0.232 deg (Gaia EB) or 89.25 ± 0.06 deg (my light curve), node
Omega_in unmeasured by Gaia (NaN). Outer: i_out = 90.705 ± 2.095 deg from Gaia, but the
dip shape prefers i_out ~89.9 deg (b = 0.35 Rsun). The dip geometry measures the angle
between the inner node line and the outer sky path: phi = −17.2 deg (s54) and −9.3 deg
(s81), i.e. node difference Delta Omega = −13 ± 4 deg. Then
cos i_mut = cos i_in cos i_out + sin i_in sin i_out cos DeltaOmega.
Monte Carlo gives **i_mut = 13 ± 4 deg (median), 95% upper limit ≈ 21 deg** (1 sigma range
9–18 deg), using either the Gaia EB or my light-curve inclination. So the two planes are
close but not strictly coplanar. Without the dip-timing node constraint Gaia's EB has no
Omega_in and i_out has a 2.1 deg error, so the angle would be much less constrained; the
dips are what make the ~13 deg statement possible.

## 6. One age line?

Using my masses and radii, and MIST v1.2 isochrones at three metallicities
(`dm_sge_isochrone.py`, `dm_sge_isochrone.csv`; mass errors included):

| [Fe/H] | best log age (yr) | age (Gyr) | chi2 (3 stars, R3=0.95) |
|---|---|---|---|
| 0.0 | 8.7 | 0.50 | 15.6 (bad) |
| −0.3 | 8.6 | 0.40 | 3.6 (acceptable) |
| −0.5 | 8.6 | 0.40 | 2.9 (best) |

With claude2's R3 = 1.25 the best is still [Fe/H] = −0.3, age 0.40 Gyr, chi2 ~5.7.
**They can lie on one age line only if the metallicity is low (~−0.3 to −0.5) and the age is
~0.4 Gyr** — consistent with Gaia's GSP-Phot mh = −0.33 for the blend. At solar metallicity
they do not. Caveat: Gaia's EB temperatures (5303/4934 K) are far below the MIST Teff
(≈8000–10000 K) implied by these masses/radii; I therefore used only masses and radii for
the age line. Either the EB temperatures are not reliable for this blended source, or no
single standard isochrone fits; the low-metallicity age line is plausible, not proven.

## 7. Own dates for 2027

From the best joint model (P_out = 133.755 d; 1000 covariance draws; times UTC, TDB→UTC),
`dm_sge_forecast_2027.csv`:

| node | date (UTC) | error (1 sigma) | expected |
|---|---|---|---|
| in front | **2027-05-04 01:08** | −1.01 / +1.46 d | two dips, ~10% and ~15% |
| in front | **2027-09-14 19:15** | −1.09 / +1.56 d | two dips |
| behind | **2027-02-25 15:00** | −0.61 / +0.66 d | two dips, ~4–5% |
| behind | **2027-07-09 09:07** | −0.69 / +0.76 d | two dips |
| behind | **2027-11-20 03:14** | −0.77 / +0.87 d | two dips |

These agree with claude2's dates within ~1 day (their smallest error was ±8–13 h; mine are
statistical only and exclude the period-systematic of the two-orbit solution, so treat the
dates as ±1.5 d for planning). The next in-front event after my last data (2024) is therefore
2027 May 4, not 2027 May 3; the difference is inside the quoted uncertainty.

## Where the weaknesses stand

* **Confirmed/strengthened**: real third-star eclipses (front and behind) in s54/s81 with
  consistent geometry, no hidden eclipses in s14/s40/s80, and a coherent eclipse-clock wave
  at Gaia's phase. The outer orbit is nearly edge-on (i_out ≈ 90 deg) and nearly coplanar
  with the inner orbit (mutual ~13 deg).
* **Not removed**: outer period Gaia 133.252 ± 0.165 vs own 133.755 ± 0.095 (2.6 sigma);
  third-star mass from RV K_pair ~0.85 Msun vs light path 1.10 Msun vs clock amplitude
  1.26–1.32 Msun vs R3=0.95→~1 Msun; own clock amplitude 109 s vs RV-predicted 78 ± 13 s
  (2.3 sigma). A slow precession at the physical quadrupole rate does not help.
* **Changed from claude2**: my own dip geometry gives R3 = 0.92 ± 0.04 Rsun (not 1.25) on
  the nearly edge-on branch; if one insists on Gaia's nominal i_out = 90.705 the dips prefer
  R3 ~1.6–1.7 but fit much worse. The light-curve inclination also disagrees with the
  Gaia EB value, and the Gaia EB temperatures do not fit the MIST age line.
* **Overall**: a real eclipsing triple, but **DOUBTFUL** if presented as a fully closed
  three-star weighing; "candidate third star in a close pair" stands.

## Files (all in `teams/deepseek/` unless a cache path is given)

* rule: `rule_weigh_dm_sge.md`, `rule_weigh_dm_sge_addendum.md` + `.sha256`
* photometry: `dm_sge_data.py`, `dm_sge_phot.py`, `dm_sge_pipeline_download.py`,
  `dm_sge_fold.py`, `dm_sge_residual.py`; cache `cache/dm_sge/`
* inner light-curve fit: `dm_sge_shapefit.py`, `cache/dm_sge/dm_sge_shape_fit_*.npy`
* eclipse times / clock: `dm_sge_timing2.py`, `dm_sge_timing2_f2_02048.csv`,
  `dm_sge_timing2_f2_0.csv`, `dm_sge_timing2_f1_02048.csv`
* dips: `dm_sge_dips.py`, `dm_sge_dip_fits.csv`, `dm_sge_dipgeom.py`,
  `dm_sge_dipgeom81.py`, `dm_sge_dipgeom_main.npy`
* outer orbit: `dm_sge_outerfit3.py`, `dm_sge_outerfit4.py`, `dm_sge_outerfit5.py`,
  `dm_sge_profileP*.csv`, `dm_sge_precession.py`, `dm_sge_forecast.py`,
  `dm_sge_forecast_2027.csv`
* masses: `dm_sge_rv.py`, `dm_sge_rv_mass_draws.csv`
* geometry/limit: `dm_sge_geometry.py`, `dm_sge_geomfit.py`
* age line: `dm_sge_isochrone.py`, `dm_sge_isochrone.csv`, MIST files under
  `cache/dm_sge/MIST_iso*.iso`
