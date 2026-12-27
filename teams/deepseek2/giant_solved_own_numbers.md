# 43-ds2-a giant: own numbers before opening Claude's SPOILER

> **CORRECTION (see giant_solved.md):** the first version below used
> `obs_time_rv` raw (days since J2010.0) as BTJD.  BTJD = obs_time_rv - 1802.5.
> P/e/omega/K/f(m) are unchanged; the in-fade set is 7 visits (not 6) and the
> final conjunctions are t_front = 1079.38 +- 2.18 (all) / 1072.61 +- 2.50
> (out) BTJD, t_back = 1160.91 / 1162.62; T - t_front = -12.45 / -5.68 d.
> The final report uses the corrected times.

Written 2026-12-26 ~02:05 local, after all fits below and before reading
`teams/claude/SPOILER_giant_150085705.md` or any GPT giant note.

## RV fit (Gaia DR4 EPOCH_PARAMETERS_RVS_SINGLE, 48 visits, 1765-3567 BTJD)

| model | n | P (d) | e | omega (deg) | K (km/s) | gamma | jitter s | chi2 | RMS | f(m) Msun | a1 sin i (AU) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 48 | 298.676 [298.234,299.120] | 0.3694 [0.3499,0.3919] | 189.61 [186.11,193.02] | 57.72 [56.51,59.23] | 68.27 | 5.67 | 48.15 | 5.89 | 4.776 [4.506,5.097] | 1.473 |
| out (6 in-fade visits removed) | 42 | 299.141 [298.821,299.485] | 0.3289 [0.3121,0.3476] | 200.63 [197.45,203.74] | 56.68 [55.87,57.65] | 66.20 | 3.86 | 42.10 | 4.15 | 4.752 [4.565,4.983] | 1.472 |

Brackets are 16-84% residual-bootstrap.  Leave-one-out K = 57.47-58.30
(2.5-97.5%).  `all` chi2=48.15 for 42 dof + jitter; `out` 42.10 for 36 dof.
The six in-fade visits (1964.68, 2272.84, 2556.33, 2556.40, 2864.21,
3160.55) have mean residual +8.2 km/s to the `all` fit (mean 4.7x their formal
error; the jitter is 5.7 km/s, the giant's own extra scatter).
The `out` fit predicts v(T)-gamma = -5.1 km/s at the old box centre T; the
`all` fit +3.7 km/s.  Which one is right depends on the in-fade points, which
are colour/phase correlated with the giant's own ripple.

Who is in front (RV omega decides): front conjunction nu+omega=90 deg:
- `all`: t_front = 1089.83 +- 3.35 BTJD (2017-12-02 07:52 UTC), t_back =
  1171.36 +- 3.00; old T = 1066.93, so T-t_front = -22.90 d (0.0766 P),
  T-t_back = -104.42 d.
- `out`: t_front = 1079.06 +- 3.17 BTJD (2017-11-21 13:22 UTC), t_back =
  1170.56 +- 2.33; T-t_front = -12.13 d, T-t_back = -103.63 d.
- ASAS-SN dip centre from a box-centre scan: 1074.11 (g), 1075.31 (V).
  Distances to `all` t_front: 15.7 / 14.5 d; to `out` t_front: 4.8 / 3.8 d.
  The pre-set front-match window (0.07 P = 20.9 d) is met by `out` and by both
  ASAS-SN centres, but the `all` fit against the old coarse Gaia-box T lands
  22.9 d, 2.0 d outside.  The back conjunction is 60-105 d farther in every
  case; the branch is `front`, not `back`.

## Masses from f(m) = 4.776 (sin i = 0.99975 from Gaia i=88.730 deg)

| M1 (Msun) | 0.5 | 1 | 3 | 7 | 9 |
|---|---:|---:|---:|---:|---:|
| M2 (Msun) | 5.65 | 6.38 | 8.65 | 11.98 | 13.36 |
| 16-84% (all fit) | 5.38-5.98 | 6.10-6.72 | 8.33-9.04 | 11.59-12.44 | 12.94-13.86 |
| M_tot | 6.15 | 7.38 | 11.65 | 18.98 | 22.36 |

For M1=7.29 (GSP-Phot): M2=12.19, Mtot=19.48; for M1=8.94 (FLAME): M2=13.33,
Mtot=22.27.  Floor over M1 >= 0 is f(m) ~4.8 Msun.  So the companion must be
at least ~5.6 Msun for any M1>=0.5 (M2 >= f(m) in the M1->0 limit is 4.8).

## Size of the thing in front

Using the RV `all` elements and M1=7.29/M2=12.19 (Mtot=19.48): a_rel=2.353 AU,
r_conj=2.166 AU, v_sky=86.5 km/s.  (`out`: v_sky=80.2 km/s; M1=8.94:
Mtot=22.27, v_sky=90.5 km/s.)

- point-companion central duration t_cent = 2 R1/v_sky = 9.89 d (R1=53.15)
  or 12.28 d (R1=66, scaling); equal-size companion t_max = 2(R1+R2)/v =
  19.8 d (53.15+53.15) or 24.6 d (66+66).
- observed durations: 25.6 d = span of the 17 faint Gaia phases; 35.5 d = old
  pre-registered box; ~35 d = FWHM from the new ASAS-SN trapezoid fit
  (35.2 g, 31.7 V).
- R2_min = max(0, v_sky D/2 - R1) [R_sun], `all` / `out`:
  - D=25.6 d: 84.4 / 74.3 (R1=53.15), 71.6 / 61.4 (R1=66)
  - D=35.5 d: 137.6 / 123.5 (R1=53.15), 124.8 / 110.7 (R1=66)
  - D=35.2 d: 136.0 / 122.0 (R1=53.15), 123.2 / 109.2 (R1=66)
  - with M1=8.94 the numbers increase by ~5-6%.
So the object in front needs R2 >= ~61-91 R_sun even for the shortest 25.6-d
duration, and >= ~110-146 R_sun for the 35-d duration.  A normal 12 Msun
dwarf/blue star is far smaller and would not be dark; a 12 Msun red
supergiant of that size would be luminous.  This is a serious physical
tension for a *dark* companion eclipse and points to a large opaque
disc/cloud or a non-eclipse origin, not to a compact object alone.

## Light budget: RV reflex path vs light-centre path

Gaia NSS semi_major_axis = 0.349226 +- 0.009178 mas (photocentre).  Our RV
a1 = 1.473 AU (sin i ~1).  Distance ceiling for a dark companion (a_phot <=
a1): d <= 4225 pc, bootstrap 16-84 4136-4311, 95% 4043-4407.
- d=4263 pc (GSP-Phot): a_phot=1.489 AU, r=1.011 (0.976-1.043), inferred
  L=F2/F1 = -0.007 (-0.026,+0.015) -> consistent with L=0 (dark).
- d=5731 pc (Gaia parallax 0.17448+-0.00777 mas): a_phot=2.001 AU,
  r=1.357 (1.312-1.403), L=-0.183 (-0.200,-0.165) -> needs *negative*
  companion light at ~8 sigma; dark companion excluded at this distance.
- d=4000: r=0.947, L=+0.034; d=4500: r=1.064, L=-0.038; d=5000: r=1.184;
  d=6500: r=1.537.
So a dark companion passes only if the distance is the GSP-Phot value
(4263 pc, which is also the value that gives R=53 R_sun); the direct parallax
distance would require the light centre to move more than the giant itself,
which no non-negative companion light can explain in a pure two-body orbit
(with identical bandpass weights).  This discrepancy is not resolved here.

## ASAS-SN fade shape (g n=5780, V n=774 detected finite)

- depth at old T: g 0.2777+-0.0053 (51.5 sigma), V 0.2544+-0.0161 (15.3);
  box centre scan best at BTJD 1074.11 (g, depth 0.2912), 1075.31 (V,
  0.2609).
- symmetric trapezoid (g): D=0.3308, centre offset 0.099 phase (hit the
  c-bound!), h->0.005 (min), tau=0.1077, FWHM=35.2 d, chi2=14960 (red 6.8);
  `c=0.099` is an artefact of the broad/uneven wings and the star's own
  0.07 mag per-lap offsets.  asymmetric: D=0.3423, c=0.0157, h=0.00651,
  tau_in=0.1213, tau_out=0.0815, FWHM=34.2 d, lopsided=+0.39; d-BIC
  asym-sym = -847 (g) but V lopsided = -0.26 (opposite sign).
  V sym: D=0.2694, c=0.000, h=0.0259, tau=0.0543, FWHM=31.7 d, chi2=2232
  (red 6.0); asym FWHM=32.9 d, lopsided=-0.265.
  The symmetry/asymmetry sign is not consistent between g and V, so no fixed
  lopsided eclipse shape is claimed.
- pure sinusoid at P on local data: R2=0.438 (g), 0.545 (V) but d-BIC
  trapezoid - sinusoid = -13463 (g), -4535 (V) -> strongly prefers a
  localized box/dip over a sinusoid.  Full-cycle sinusoid R2=0.241 (g),
  0.246 (V), amplitude 0.067/0.075 mag.  Out-of-window LS peaks at 75.0/72.4 d
  (prior work), not at P.  So at least part of the g variation is the giant's
  own faster rhythm.
- second dip at phase 0.5: g Delta = -0.0431+-0.0030 mag (i.e. phase 0.5 is
  *brighter* by 4.3%, 14 sigma), V Delta=-0.0766+-0.0081 (9.4 sigma brighter).
  No secondary dip; opposite side is brighter than the baseline.
- per-lap depths at fixed T (from 37-ds2-a): g 0.220, 0.235, 0.240, 0.251,
  0.250, 0.258, 0.281, 0.290, 0.309, 0.320, 0.339 mag (11 laps, all >5 sigma);
  V 5 laps 0.219-0.274.  With centre-optimised per lap (new CSV): g
  depths 0.220-0.339, scatter 0.042 mag, chi2/dof=116.5/8=14.6 (constant-depth
  rejected); V scatter 0.026, chi2/dof=1.28 (constant).  Widths from half-depth
  crossings scatter 9-41 d (g) and 12-27 d (V); not a stable width or sign of
  lopsidedness.  So the dip recurs with roughly the same depth in every lap,
  but the g depth is not constant at the quoted errors; V is consistent.
  The dip is real and repeated in both bands and every covered lap/camera.

## TESS sector 34 (only sector covering the ingress; QLP s34, phase -0.113..-0.033)

- QLP KSPSAP_FLUX rms 0.00089, slope +3.1e-6 +/- 2.3e-6 per day; flat, no
  ingress.  KSPSAP_FLUX_SML rms 0.00074; KSPSAP_FLUX_LAG rms 0.00106; all flat.
- QLP SAP_FLUX rms 0.0230: high at start 1.046, decline to ~0.994 mid,
  jump back to 1.02 at 2244, falls to 0.952 in the final bin (2251-2253.4,
  phase -0.037): last-10d slope -7.56e-3 +/- 7.6e-5 /day.  Even this is only
  a ~4-5% change, while ASAS-SN g lap 4 (the same dates 2229.6-2253.4) runs
  13.79 -> 14.05 mag (~0.25 mag = 20% flux) over this phase interval (per-lap
  medians), and the pre-existing Gaia epoch dip is 0.24 mag in G.  The SAP
  variation is systematics-dominated (2.3% rms wiggles).
- No TESS-SPOC or other reduction exists for sector 34 in MAST for this
  target (checked all products).  TGLC/T16/ELEANOR only cover s7,s8 (phases
  +0.42..-0.41, outside the dip).  So TESS s34 does **not** show the expected
  ingress in the detrended QLP product; the raw SAP has a late downturn of
  the right sign but far too small and with larger systematics.  We cannot
  tell whether the QLP spline removed a 35-d dip.  TESS is not a clean test.
- Gaia neighbours within 60": nearest other star is 6.7" away at G=20.6;
  next are G=17.8 (9.3"), 19.0 (12"), 21.2 (14.8"), 18.7 (17.8"), ...; the
  brightest neighbour is G=13.58 at 47.2", i.e. outside a 20" TESS aperture.
  No bright contaminant can dilute the TESS dip by a factor ~50.

## Other usual suspects

- 2MASS J=9.079, H=8.481, Ks=8.126; ALLWISE W1=7.773, W2=7.609, W3=7.248,
  W4=6.458 (ph_qual AAAA, cc_flags 0000).  GaSP-Phot synthetic photosphere at
  7385 K, R=53.15 R_sun, d=4263 pc, with GSP-Phot A_lambda, predicts apparent
  J/H/Ks/W1/W2 = 9.132/8.505/8.143/7.819/7.706: observed-minus-predicted
  = -0.05/-0.02/-0.02/-0.05/-0.10 mag.  No near/mid-IR excess through W2.
  A simple blackbody gives W3-pred 7.51 and W4-pred 7.32: observed are 0.26
  and 0.86 mag brighter, i.e. a weak W3/W4 excess (could be cool dust or
  WISE systematics/confusion; not a normal stellar companion's photosphere).
- Gaia ESP-ELS: ew_espels_halpha = -0.254+-0.118 (2.2 sigma), model 0.205,
  emission probability 0.387; not significant.  Gaia RVS single visits:
  emission_lines False for all 48; max els_probability 0.00617 (126 values,
  median 7e-6).  No H-alpha emission signature.
- Gaia GSP-Phot: Teff 7385 K, logg 1.846, R=53.15 R_sun, L=7473 L_sun,
  M=7.29, A_G=3.95, distance 4263 (4224-4310).  DR4 parallax 0.17448+-0.00777
  mas = 5731 pc.
- ASAS-3 (V, 2000-2009, n=607 good A/B, 90 in |phi|<=0.0594): depth
  -0.016+-0.018 mag (0.9 sigma) -> no 0.28-mag dip at the modern ephemeris.
  The neighbouring ASAS-3 blends give the same.  ASAS-3 coverage ended 2009,
  ASAS-SN starts 2012/2014: the fade may be new after ~2009 (or period
  changed; ASAS-3 shows no dip at any of the scanned phases).
- DASCH DR7: 202 good plates (1890-1988), 18 in window: depth
  0.079+-0.064 mag (1.2 sigma); no significant dip, but low coverage.
- arXiv API: zero hits for "150085705", Gaia DR4 id, and "TIC 150085705".
  SIMBAD/VizieR TAP endpoints timed out/HTTP 404; VSX not checked.

## Provisional verdict

The Keplerian orbit is certain: P~299 d, e~0.33-0.37, K~58 km/s; a >=5 Msun
companion is required for any normal giant mass.  The RV-determined omega
puts the dark-companion-in-front conjunction within ~5-16 d of the ASAS-SN
dip centre (and 12-23 d of the old coarse box), not the back conjunction.
But two serious caveats: (1) the required occulter radius R2 >= ~70-90 R_sun
for the shortest observed duration (~110-145 R_sun for 35 d) is too large for
a normal dark stellar companion, so an opaque disc/cloud or non-Keplerian
origin is needed; (2) a_phot/a1 is consistent with dark only at the
GSP-Phot distance (~4263 pc); the direct parallax distance (~5731 pc)
requires a_phot > a1 by 36% (8 sigma) -> negative L, unexplained.  TESS s34
QLP is flat where ASAS-SN/Gaia show ingress; the QLP SAP shows only a 4-5%
late drop; this is not a confirmation, and nearby-star dilution is excluded.
ASAS-3 (2000-2009) shows no dip; DASCH plates neither confirm nor exclude.
