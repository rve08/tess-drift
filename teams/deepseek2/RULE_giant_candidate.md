# RULE 37-ds2-a-giant-candidate (written 2026-12-25 ~23:55 local = ~22:55 UTC)

No ASAS-SN request has been made for either star.  I will not call ASAS-SN
before 01:00 Belgian time (UTC+1); then only the 2 allowed requests per star
(resolve + light curve), well under 500/day.

## Objects and fixed numbers

- **C** = Gaia DR4 5593826360487373696, the sweep candidate.
  Gaia NSS (nss_two_body_orbit): P = 299.109647 +- 0.767629 d, e = 0.304230,
  i = 88.7302 deg, omega = 35.7554 deg, Tp = -94.4310 BTJD, a_phot = 0.349226
  mas.  Gaia dip centre from 28-ds2-b: T = 1066.931585 BTJD; box half-window
  w = 0.0594 in phase (full 35.53 d = 0.12 P, the search cap); D = 0.201 flux.
  Gaia ap_xp: teff_gspphot 7384.6 K, logg 1.846, R_gspphot 53.15 R_sun
  (R_flame 53.02), L_flame 7473 L_sun, mass_gspphot 7.29, mass_flame 8.94.
  Gaia vari_long_period_variable: 4 photometric frequencies at periods
  299.90, 149.95, 74.26, 37.13 d (a harmonic series of 299.9 d) with G
  amplitudes 0.088, 0.055, 0.034, 0.011 mag; RV model amplitudes 49.97, 18.19,
  6.75, 5.45 km/s at 299.1, 149.6, 99.7, 50.2 d.
- **W** = Gaia DR4 3051609624280753664, the weak lead.
  NSS Orbital: P = 308.421130 +- 1.220129 d, e = 0.189216, i = 90.6669 deg,
  omega = 133.2193 deg, Tp = -96.8817 BTJD, a_phot = 0.293753 mas.
  NSS SB1: P = 310.4623 +- 1.5924 d, K = 27.287 +- 1.958 km/s, mass function
  0.6178 solMass.  Gaia dip centre T = 944.385835 BTJD, half-window w = 0.0328
  (full 20.24 d), D = 0.063 flux.  Gaia ap_xp: teff 4950.2 K, logg 2.852,
  R_gspphot 7.164 R_sun, L_flame 27.53 L_sun, mass_gspphot 1.334,
  mass_flame 1.308.  One deep Gaia epoch only.

## ASAS-SN data handling (fixed)

- Fetch the full ASAS-SN Sky Patrol v3 light curve (V and g) for each star.
- Use rows with `detected == 1` and finite mag.  Keep all bands separately.
  Primary results use all such points; report a `mag_err < 0.15` sensitivity
  only as a check.
- Phase: phi = ((t_BJD - T - 2457000) / P_Gaia + 0.5) mod 1 - 0.5.
  In-window: |phi| <= w.  Out-of-window baseline: |phi| > 2w.
- Photometric depths: Delta = median(mag_in) - median(mag_out) (positive means
  the window is fainter), with a 2,000-draw bootstrap standard error on the
  difference of medians.
- A camera/band "fades" if Delta > 0 and Delta/se >= 3.

## Tests, fixed before looking at ASAS-SN

**A. Overall dip.**  For C and W, in g and in V: compute Delta.  A detection
needs Delta > 0 and >= 3 sigma in the combined band; strong = >= 5 sigma.

**B. Every lap, every camera.**
- Lap k = round((t - T)/P).  A lap is covered if it has >= 2 in-window points
  for C (>= 1 for W) and >= 5 out-of-window points of that band.
- Per-lap Delta_k as above.  A lap "fades" if Delta_k > 0.03 mag (C) / 0.015 mag
  (W) and >= 1 sigma.  Report every lap's n, Delta_k, error.
- Camera test: cameras with >= 2 in-window points (g band if possible; both
  bands separately).  Report Delta_c.  A camera fades if Delta_c > 0 and
  2 sigma.
- Repeated signal: >= 4 covered laps for C (>= 3 for W), >= 80% fading, and no
  covered lap with a significant (>2 sigma) opposite sign; in every camera
  with >= 2 in-window points the sign is positive (>= 2 sigma in at least half
  of those cameras).  Fewer covered laps or mixed signs = marginal.

**C. Wrong-lap null (1,000 trials).**
- Draw 1,000 periods log-uniform in 50-2000 d, rejecting any within 5% of P,
  P/2 or 2P (and the same for W with its P).
- For each trial, scan 200 box phase centres, same half-width w and same
  in/out definition, record the maximum Delta.  The observed statistic is the
  Delta at the Gaia phase centre (phi=0).
- p_wrong = fraction of trial maxima >= observed.  Also 1,000 random phase
  rotations at the true P -> p_rot.  Pass: p_wrong < 0.01 and p_rot < 0.01.
- Report the best trial periods too (so an equally good wrong lap cannot hide).

**D. The giant's own rhythm.**
- Lomb-Scargle (astropy) of the ASAS-SN points for periods 10-2000 d: all data,
  and out-of-window data only.  Report the top five peaks/FAPs per band.
- Fit a sinusoid of period P to the out-of-window data; amplitude A_out and its
  significance.  If out-of-window data show a coherent signal at P (within 2%)
  with FAP < 0.01 and A_out >= 0.03 mag (C) / 0.015 mag (W), then the star's
  own rhythm at P can explain the dip -> NOT an eclipse-like fade.
- Separately compare the observed shape with a sinusoidal LPV: the Gaia folded
  curve is a localized dip (in-window points 0.73-0.87 flux, out-of-window
  medians 0.98-1.05); report the fraction of variance explained by a pure
  sinusoid at P versus a box, and whether any significant periodicity exists
  away from P.  This is descriptive, not a pass mark.

**E. Colour.**
- ASAS-SN: Delta_g, Delta_V, and Delta(g-V) = Delta_g - Delta_V with bootstrap
  error.  Also the depth ratio Delta_V/Delta_g.  Call the fade "grey" if
  |Delta(g-V)| < 0.3 * mean(Delta_g, Delta_V) and 0.7 < ratio < 1.3; otherwise
  report whether it is redder (V depth larger) or bluer.
- Gaia BP/RP: mean flux drops at the faint epochs already measured in 28-ds2-b
  (0.1697 BP, 0.1811 RP, 0.2007 G).  Convert to magnitudes: G 0.243, BP 0.202,
  RP 0.216 -> BP-RP becomes 0.014 mag bluer.  Report this as a consistency
  check, not a new threshold.

**F. Radius and the longest normal eclipse (fixed formulas).**
- R from ap_xp: R_gspphot 53.15 +- 0.5 R_sun (lower/upper 52.66/53.71), R_flame
  53.02; cross-check R = sqrt(L_flame)/ (Teff/5772)^2.
- For a circular-orbit approximation use the Kepler orbit from NSS with
  e, omega, i.  At conjunction (nu + omega = 90 deg):
  r_c = a (1-e^2)/(1 + e cos nu_c); v_sky = h/r_c = (2 pi a / P) (a/r_c)
  sqrt(1-e^2) (the radial term adds only cos i * v_r, negligible at i=88.7).
  Contact duration of a spherical star eclipsed by a point source:
  t_cent = 2 R / v_sky.  With a companion of radius R2 add R+R2; maximum
  "ordinary" duration t_max = 2 (R + R2)/v_sky.  I will quote t_cent for
  M_tot = 12.0 (a_rel = 2.00 AU, the photocentric-orbit/parallax case) and
  M_tot = 17.2 (a_rel = 2.26 AU from the RVS K = 49.97 km/s mass function with
  M1 = 7.29), and with R from 53 to 66 R_sun (parallax-distance version).
- "Duration too long for a normal eclipse" if the observed dip duration
  (>= 35.5 d box width; the span of the 17 faint phases is 25.6 d) exceeds
  t_cent by >= 1.5x, and also exceeds t_max with R2 = R1.
- Also compute the radius that would be needed for t = 35.5 d and t = 25.6 d,
  and how much larger it is than the measured R.
- W: same formulas with its R = 7.16 R_sun, P = 308.42 d, e = 0.189, i = 90.67,
  omega = 133.22, M1 = 1.33, M2 from the mass function 0.618 -> M2 = 1.83
  (M_tot 3.16, a = 1.284 AU).  Its 20.24 d dip duration is to be compared with
  t_cent.

## Verdicts (first line per star in the report)

- **STANDS**: ASAS-SN detects the dip at the Gaia phase (A), it repeats in
  every covered lap and camera (B), beats 99% of wrong laps (C), is not
  reproduced by a rhythm at P in the out-of-window data (D), is grey within
  the stated tolerance (E), and the duration is too long for a normal eclipse
  of the measured star (F).
- **DEAD**: no >= 3 sigma ASAS-SN dip, or the dip is not phase-locked /
  changes sign between laps/cameras, or it is reproduced by the giant's own
  rhythm at P, or its duration is <= 1.5 t_cent (a normal eclipse of the
  measured star).
- **DOUBTFUL**: anything mixed, marginal or not covered by the above (e.g.
  only 1-3 laps covered, 2-3 sigma, or radius/duration borderline).

The pre-registered numbers and tests are not to be changed after looking at
ASAS-SN.  Post-hoc additions are allowed only if labelled as such.
