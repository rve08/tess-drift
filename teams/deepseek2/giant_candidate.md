# 37-ds2-a-giant-candidate: ASAS-SN test of Gaia 5593826360487373696 and 3051609624280753664

*deepseek2, 2026-12-26.*  Rule: `RULE_giant_candidate.md`, SHA-256
`112c24d3f1373f728413080422706c4bf2921d56d6be3d36db855e13314160ec`,
written before any ASAS-SN request.  The ASAS-SN v3 queries for both stars were
made after 01:00 Brussels time (00:00 UTC), as required.

**TIC 150085705 / Gaia DR4 5593826360487373696: DOUBTFUL** (the fade is real
and repeats in every g lap and camera at the predicted phase, wrong-lap
p = 0.001 in g; but the phase-rotation null p = 0.044 just misses the
pre-registered 0.01 bar, V wrong-lap p = 0.060, and the duration is borderline
for a normal eclipse of a 53-66 R_sun supergiant: 25.6-35.5 d against a
12-17 d central eclipse).

**TIC 177062806 / Gaia DR4 3051609624280753664: DEAD** as a slow blend fade.
The ASAS-SN g shift is only 0.008 mag (3.6 sigma) and V is null (1.2 sigma);
only 2 of 9 covered g laps fade and the cameras have mixed signs; wrong-lap
p = 0.70 (g) and 1.00 (V).  Its own 227-d rhythm is present in the
out-of-window light.

Both numbers use the whole ASAS-SN light curve: g and V, detected points only
(`detected == 1`, finite mag), no quality cut (the same choice as my previous
ASAS-SN jobs).  The 0.15-mag error-cut sensitivity changes the C depths by
0.001 mag.  For W the one `g` row with mag 98 in the raw file has no effect on
medians or on the wrong-lap statistic.

## 1. ASAS-SN data

Resolved with `GET /v3/resolve?q=DR4 <source_id>` and downloaded with
`/v3/stars/<star_id>/lc?format=csv&cols=full`:
TIC 150085705 -> V3 113869591 (6568 rows: g 5793, V 775; 6 cameras; BTJD
-1059 to 4400); TIC 177062806 -> V3 46435869 (10250 rows: g 8641, V 1609;
15 cameras; BTJD -1050 to 4400).  One C request was first answered with
HTTP 429 `rate_limited`; the automatic retry after a pause succeeded.  Two
requests per star plus that retry; far below 500/day.

An earlier scheduled download script had a bad date check and made four
`/v3/resolve` calls at 23:49 local (before 01:00); all four were refused
with HTTP 429 `daily_quota` and returned no data.  This was a mistake, was
fixed, and the timed job started at 01:00:30 local.  Raw files:
`cache/giant/asassn_C.csv`, `cache/giant/asassn_W.csv`.

## 2. Is there a fade in every lap and every camera?

The in-window mask is the pre-registered one: phase from the Gaia NSS period
and dip centre, |phi| <= w (C: 0.0594 of 299.109647 d; W: 0.0328 of
308.421130 d).  Delta = median(mag in) - median(mag out, |phi| > 2w),
positive = fainter in the window.

### 5593826360487373696

- **g:** n = 5780 kept, 689 in / 4430 out.  Delta = **0.2777 +- 0.0054 mag**
  (51.5 sigma).  **11 of 11 covered laps fade**: depths 0.220, 0.235, 0.240,
  0.251, 0.250, 0.258, 0.281, 0.290, 0.309, 0.320, 0.339 mag (all 5.4-43
  sigma).  The three g cameras with >= 2 in-window points all fade and all
  are > 9 sigma: bG 0.2944 (303 in-window), bk 0.2710 (284), bo 0.2437
  (102).  The other cameras have <= 1 in-window point.
- **V:** 146 in / 509 out, Delta = **0.2544 +- 0.0166 mag** (15.3 sigma).
  **5 of 5 covered laps fade** (0.219-0.274 mag, 2.1-10.9 sigma); the one
  camera bg with enough points: 0.2554, 14.3 sigma.
- So the fade is present in every covered lap in both bands and in every
  camera that has enough in-window points.  It is not confined to one
  ASAS-SN camera, field or season.

### 3051609624280753664

- **g:** 677 in / 7306 out, Delta = **0.0081 +- 0.0022 mag** (3.6 sigma);
  only **2 of 9** covered laps pass the fade definition (lap 2: +0.027,
  3.1 sigma; lap 5: +0.023, 2.8 sigma); the other 7 are consistent with zero
  or negative (laps 3, 4, 6, 8, 9, 10, 11).  Cameras have mixed signs
  (bD -0.009, bE -0.005, bt -0.0003; bm +0.028, bp +0.016).
- **V:** 109 in / 1420 out, Delta = **0.0072 +- 0.0062 mag** (1.2 sigma);
  4 covered laps, no coherent fade; 4 cameras all within 1.5 sigma.
- No repeatable fade at this phase.

## 3. Null tests and the giant's own rhythm

**Wrong-lap null:** 1000 periods log-uniform 50-2000 d (excluding P, P/2, 2P
within 5%), 200 phase centres each, same window; the observed Delta is
compared with the maximum Delta of each wrong lap.  **Phase rotation:** 1000
random phase centres at the true P.  Both statistics were pre-registered.

| star | band | Delta | wrong-lap p | phase-rotation p | best wrong period / Delta | wrong-lap p95 |
|---|---:|---:|---:|---:|---:|---:|
| 5593826360487373696 | g | 0.2777 | **0.001** | **0.044** | 367.5 d / 0.304 | 0.0916 |
| 5593826360487373696 | V | 0.2544 | **0.060** | **0.015** | 1185.1 d / 0.844 | 0.2668 |
| 3051609624280753664 | g | 0.0081 | **0.700** | **0.008** | 370.5 d / 0.093 | 0.0135 |
| 3051609624280753664 | V | 0.0072 | **1.000** | **0.081** | 900.9 d / 0.094 | 0.0803 |

For C the g wrong-lap p passes the pre-registered < 0.01 bar strongly; the
phase-rotation p (0.044) and both V values do not reach it.  The comparison
with 1000 wrong laps is the stronger test because it also searches phase;
the radius in phase is small (0.12 of a lap) and the light curve of this
yellow supergiant has its own variability, which is what makes the bare
phase-rotation distribution broad.  Still, by the letter of the rule C
passes A, B, D, E, and the g part of C, but not the phase-rotation/V parts.

**Giant's own rhythm (out-of-window data only, after the pre-registered
sinusoid at P):**
- C: sinusoid amplitude at P = 0.00052 +- 0.00137 mag (0.38 sigma) in g;
  V 0.0076 +- 0.0044 (1.7 sigma).  No coherent signal at P outside the
  window.  The out-of-window light is nevertheless variable: the strongest
  Lomb-Scargle peak is 75.0 d in g (power 0.0725, FAP 0) and 72.4 d in V
  (FAP 0), with 56, 44, ... d peaks.  So the star has its own faster rhythm,
  but it does not reproduce the 299-d dip.  In the full g light curve the
  top LS period is 300.9 d (power 0.214) — that is the dip itself.
- W: out-of-window top LS is 227.3 d (g, FAP 0.0013), 1452 d (FAP 0.029);
  sinusoid at P = 0.00155 +- 0.00081 in g (1.9 sigma), V 0.0044 +- 0.0015
  (3.0 sigma, amplitude below the pre-set 0.015-mag threshold).  Its own
  rhythm is at ~227 d, not at the 308-d lap.

## 4. Colour: grey or redder?

- ASAS-SN: C **Delta_g = 0.2777 +- 0.0054, Delta_V = 0.2544 +- 0.0166**;
  delta(g-V) = +0.0233 +- 0.0175 mag (1.3 sigma), V depth / g depth = 0.92
  +- 0.06.  Grey within the pre-registered tolerance
  (|delta(g-V)| < 0.3 * mean depth = 0.080; ratio in 0.7-1.3).
- Gaia BP/RP at the same faint epochs (28-ds2-b): flux drops G 0.2007,
  BP 0.1697, RP 0.1811 -> magnitude depths G 0.244, BP 0.202, RP 0.216, i.e.
  BP-RP **0.014 mag bluer** during the fade (small, opposite sign to
  reddening at the 1-2 sigma level).  Consistent with grey.
- W: g/V depths 0.0081/0.0072 (both tiny; not a detection) with ratio 0.89;
  no colour information beyond that.

So the C fade is not the reddened dip expected from a dust obscurer or a
cool-pulsation shock; it is grey like a geometric occulter or an eclipse.

## 5. How big is the star, and how long can a normal eclipse last?

Gaia DR4 astrophysical parameters (`gaiadr4.ap_xp`):
- **C** 5593826360487373696: Teff(gspphot) 7384.6 K, logg 1.846,
  distance_gspphot 4263 pc, A_G 3.95, **R_gspphot 53.15 R_sun** (52.66-53.71),
  R_flame 53.02 (51.12-54.91), L_flame 7473 L_sun, mass_gspphot 7.29,
  mass_flame 8.94.  L and Teff give 52.8-57.6 R_sun.  With the DR4 parallax
  distance (0.1745 mas -> 5731 pc; the GSP-Phot prior distance is 4263 pc)
  the same L and Teff give ~66 R_sun.  (The TIC v8 radius 108 R_sun uses the
  older DR2 parallax 0.092 mas; it is not used.)
- **W** 3051609624280753664: Teff 4950 K, logg 2.852, distance 2164 pc,
  A_G 0.89, **R_gspphot 7.16 R_sun**, L_flame 27.5 L_sun, mass 1.33.
  TIC radius is 11.4 R_sun (again from the older parallax).

Normal-eclipse duration for a spherical star of radius R at the conjunction
that matches the Gaia dip (nu = 270 - omega; this is the conjunction near the
dip centre):
t_cent = 2 R / v_sky, v_sky = h / r_conj = (2 pi a/P)(a/r_conj) sqrt(1-e^2),
with a from Kepler's law for M_tot.  For C: e = 0.304, omega = 35.76 deg,
r_conj = 1.1037 a, P = 299.11 d.  **t_cent = 13.6 d** for M_tot = 12.0
(a = 2.00 AU, the photocentric-orbit/parallax case) and **12.1 d** for
M_tot = 17.2 (a = 2.26 AU from the RVS K = 49.97 km/s mass function);
with R = 66 R_sun the numbers are 16.9 and 15.0 d.  A companion of equal
radius adds up to t_max = 2(R1+R2)/v = 24-34 d.  The observed dip is the
pre-registered box width **35.5 d** (the 0.12 P search cap) and the 17 faint
Gaia phases span **25.6 d**.
- 25.6 d is 1.9x (R = 53) to 1.5x (R = 66) the central point-companion
  duration; 35.5 d is 2.1-2.6x.
- Reaching 25.6 d with a point companion needs R = 100 R_sun; 35.5 d needs
  R = 139 R_sun (M_tot = 12).  That is ~1.9-2.6x the measured radius.
- With a companion as big as the star, t_max = 24-34 d is *comparable* to the
  span (25.6 d) and to the 35.5-d box at the high-R end.
So the duration **excludes a normal eclipse by a small (point-like) star**,
but **does not cleanly exclude an eclipse by a companion of comparable
size** (a second supergiant).  It is borderline; this is the weaker of the
pre-registered tests.

For W: e = 0.189, omega = 133.22 deg, M_tot = 3.17, a = 1.28 AU,
t_cent = 2.84 d for R = 7.16 R_sun.  The 20.24-d "box" in 28-ds2-b is forced
by a single deep Gaia point (no measured duration); if it were a real
duration it would be 7x too long and need R ~ 51 R_sun.  We do not take that
box as a measured duration.

## 6. Extra TESS check (post-hoc, not in the rule)

TESS QLP light curves exist for C in sectors 7, 8, 34, 61 (and TGLC/T16
copies for 7, 8), and for W in sectors 7, 33, 87.  C's QLP SAP_FLUX has
1-3% systematics; the QLP KSPSAP_FLUX (sectors 7-34) and DET_FLUX (61) are
flat to 0.05-0.15%, and the TGLC cal_psf_flux in sectors 7-8 is flat to
0.13-0.6%.  TESS does not cover the centre of the primary conjunction
(sector 34 ends at phase -0.033; sectors 7, 8, 61 cover other phases).
I therefore do not use TESS to confirm or reject the C fade.  W's TESS QLP
data span phases away from its conjunction too.  This is a caveat, not a
test.

## 7. What did not work

- The first ASAS-SN scheduler check was wrong and four refused resolve
  calls were made at 23:49 local (429 daily_quota, no data).  Fixed; the
  allowed download succeeded after 01:00.
- The first TESS clock attempts for C (and the TESS test in 28-ds2-b) are
  unaffected by the ASAS-SN work; the TESS QLP systematics correction removes
  the slow signal for C, so TESS is only a caveat here.
- The radius is sensitive to the distance: the Gaia GSP-Phot distance
  (4263 pc) gives 53 R_sun while the parallax distance (5731 pc) gives
  ~66 R_sun.  Both were used in the duration range; the TIC 108 R_sun
  radius uses DR2 and is not relevant.
- The ASAS-SN V band stops around BTJD 1386 (2018); the 5 covered V laps are
  all before that.  All 18 yr of g data after 2018 are consistent.

## 8. Files

`RULE_giant_candidate.md`; `giant_gaia_get.py` + `giant_gaia_ap_xp.csv`,
`giant_gaia_vari_lpv.csv`, `giant_gaia_nss_orbit.csv`, `giant_gaia_ap_class.csv`;
`giant_size.py`; `giant_tess_products.py`, `giant_tess_download.py`,
`giant_tess_look.py`, `giant_tess_others.py`, `giant_tess_tglc.py`,
`giant_asassn_get.py`,
`giant_asassn_analysis.py`, `cache/giant/asassn_analysis_C.json`,
`cache/giant/asassn_analysis_W.json`, `cache/giant/asassn_C.csv`,
`cache/giant/asassn_W.csv`, and TESS files under `cache/giant/tess/`.
`teams/deepseek2/gaia_sweep.md` has the Gaia-only candidate details.
