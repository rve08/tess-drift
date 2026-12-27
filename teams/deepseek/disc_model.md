# 29-ds-b: simple occultor geometry for the two dark-disc stars

DeepSeek, 2026-12-26.  Result: **`teams/deepseek/disc_model.md`**.

![fits](disc_model.png)

## Short answer

- **TIC 135917659 (A).** One tilted, projected ellipse on the Gaia orbit fits its
  27-day fade.  The unconstrained best fit is a long, **opaque** ellipse
  **0.542 x 0.056 AU** (116.6 x 12.1 R_sun; area-equivalent radius 37.4 R_sun,
  tau = 1 at the bound).  A nearly circular, **see-through** solution
  **0.155 x 0.156 AU** with **tau = 0.358** fits almost as well (delta chi2 =
  5.4 for forcing both axes below the strict Pichardo stability limit
  0.316 AU).  The simple Hill radius at closest approach is 0.863 AU, so the
  long ellipse is inside the Hill sphere but outside the stricter Pichardo
  radius.  The compact solution is inside both.
- **V339 Cas (B).** **One disc cannot make the three fades.**  A one-ellipse
  fit has chi2 = 194.9 for 50 bins (BIC 218.4); two ellipses give 52.6 (BIC
  95.6); three ellipses give **24.9 (BIC 87.5)**.  The successful three-ellipse
  solution is a compact disc at the companion (0.100 x 0.105 AU, tau 0.245)
  plus two separate large dust clouds on the same orbit, centred 0.135 and
  0.231 lap after it.  One broad cloud cannot match the return to full light
  between the two broad fades.  The two broad clouds are far outside the
  companion's Hill radius (0.30 AU), so they are not bound clouds around the
  companion; the light asks for a **dust stream** (or dust that is continually
  released along the orbit).
- **Why one disc fails for B.**  The one-disc solution would have to cover the
  star at the sharp fade, at the ~0.19-lap fade and at the ~0.33-lap fade,
  while leaving it uncovered at 0.235 lap.  Its best chi2 per 50-point curve is
  194.9, completely unable to do so.  The narrow fade alone is compatible with
  a small disc; the two later fades are two separate additions.

## 1. Data, orbit and measure

I used the phase-binned ASAS-SN light curves already in the project
(`disc_model_fit.binned_curve`, 0.02 in phase, both bands, each camera's
median removed, median in each bin).  There are **50 bins for each star**.  I
added a **0.03 mag floor in quadrature** to each bin error (the out-of-eclipse
scatter is about this size) and gave every model one free additive baseline
`c0`.  All numbers below use this same measure:
`chi2 = sum ((model - data)/sigma)^2`, and `BIC = chi2 + k ln N` with N = 50.

The model is the plain geometric one asked for:

1. the companion's sky position relative to the star is the Gaia DR4
   two-body orbit (gaia DR4 `nss_two_body_orbit`: e, i, omega, node; a_rel from
   the astrometric semi-major axis and the dark-companion mass function);
2. a flat, soft-edged ellipse of semi-axes a,b (AU), position angle theta,
   optical depth tau, moves with the companion (or, for the dust clouds, with
   the point where the companion was a given phase earlier);
3. the covered fraction f of the uniformly bright stellar disc (R_A = 5.31,
   R_B = 3.8 R_sun) gives `dmag = -2.5 log10(1 - tau f)`.  `tau = 1` is opaque;
   smaller tau is the "see-through" case.

Orbit parameters used: **A** P = 583.64 d (the eclipse period; Gaia's
581.51 +/- 2.8 d is 0.76 sigma away), e = 0.3314, i = 91.31 deg,
omega = 130.36 deg, Omega = 147.78 deg, a_rel = 2.3903 AU, total mass
5.39 M_sun (M1 = 3.66, M2 = 1.73).  **B** P = 240.452 d (Gaia 241.20 +/- 1.2),
e = 0.4568, i = 92.30 deg, omega = 108.70 deg, Omega = 130.32 deg,
a_rel = 1.073 AU, total mass 2.83 M_sun (M1 = 2.00, M2 = 0.83).  The adopted
P is the observed eclipse period; keeping the small Gaia period difference
would have stretched the orbit by 0.36 % only.

The Gaia elements leave two conjunctions per orbit.  I call their sky
separations `rho` and use the branch where the companion is in front
(`z < 0` in the sign convention used here, the far-side conjunction:
`r = a_rel r(phi)` with r/a = 1.191 for A and 1.395 for B).  This is the branch
preferred by claude5's separate Gaia-speed fit (their `what_is_it.md`, 4
sigma); the light curve alone is degenerate: the other conjunction of A also
fits with a 0.655 x 0.032 AU ellipse, but that would put the occultor behind
the star.  The main gravity-limited result for A (the compact solution) is not
affected by the sign; the long-A solution on the other branch would be even
larger (0.655 AU) and is not usable.

## 2. TIC 135917659 (A): one ellipse is enough

| model | k | chi2 (N=50) | BIC | shape (AU) | shape (R_sun) | tau |
|---|---:|---:|---:|---|---|---:|
| single ellipse, free | 6 | 23.5 | 47.0 | 0.0561 x 0.5423 | 12.1 x 116.6 | 1.000 (bound) |
| single ellipse, Pichardo-limited (a,b <= 0.3156 AU) | 6 | 28.9 | 52.3 | 0.1547 x 0.1563 | 33.3 x 33.6 | 0.358 |

The free fit is at lag -0.2855 cycles in the fade ephemeris (the far-side
conjunction), theta = -2.161 rad.  The second fit is at lag -0.2985, theta =
-1.418 rad.  Its largest semi-axis is 0.155 AU = 33.4 R_sun and its
area-equivalent radius is 33.5 R_sun.  The free ellipse has an
area-equivalent radius sqrt(ab) = 0.174 AU = 37.4 R_sun and is opaque.

The model light curve is the blue dashed curve in the top panel of the
figure.  The largest residuals are the known lap-to-lap depth changes (the
data have one eclipse depth, the frozen model cannot follow changes from
lap to lap); this is why the chi2 is 23.5 for 44 degrees of freedom rather
than larger.

**Gravity for A.**  With r_H = r_min (M2/(3 M1))^(1/3), r_min = a_rel(1-e)
= 1.598 AU, the Hill radius at closest approach is **0.863 AU (185.5
R_sun)**.  The Pichardo et al. (2005) stable-orbit formula used in the
previous job,
`r_s = r_L * 0.733 (1-e)^1.2 mu^0.07` with the Roche-lobe radius r_L and
mu = M2/(M1+M2), gives **0.3156 AU (67.9 R_sun)**.  The free 0.542 AU
ellipse is inside the simple Hill sphere but outside the Pichardo radius.
Forcing both axes inside the Pichardo radius costs only delta chi2 = 5.4 and
leaves a compact, partially transparent disc with semi-axes 0.155 x 0.156 AU
(33 x 34 R_sun) and tau = 0.36.  So **there is room for a disc around A's
companion if its radius is about 0.155 AU; there is not room for the long
0.54 AU ellipse by the strict criterion.**  The simple Hill test alone would
allow the long ellipse.

## 3. V339 Cas (B): one disc fails, three structures fit

All models below use the same 50 bins, the same 0.03 mag floor and the same
baseline.  `k` counts 5 numbers per ellipse (lag, a,b,theta,tau) plus one
baseline; the ellipses are additive in transmission.  The three-ellipse row
is a stand-in for a dust stream: each ellipse is centred at the point on the
orbit where the companion was at `lag` cycles before, not at the companion
itself.

| model | k | chi2 (N=50) | BIC | fitted ellipses |
|---|---:|---:|---:|---|
| one ellipse | 6 | 194.9 | 218.4 | lag 0.0054; 0.6755 x 0.0642 AU; tau 0.217 |
| two ellipses | 11 | 52.6 | 95.6 | narrow + one broad (see text) |
| three ellipses | 16 | 24.9 | 87.5 | narrow + two broad clouds (see text) |

The one-ellipse fit tries to cover only the narrow fade and leaves a huge
shape 0.68 AU long.  The two-ellipse fit uses a narrow ellipse (0.028 x
0.436 AU, tau 0.263, lag 0.052) and one broad ellipse (0.952 x 0.062 AU,
tau 0.137, lag 0.160).  It still misses the shape of the broad region.
The three-ellipse solution is:

| ellipse | lag (cycle) | a x b (AU) | a x b (R_sun) | tau |
|---|---:|---|---|---:|
| narrow (at the companion) | 0.0028 | 0.1004 x 0.1054 | 21.6 x 22.7 | 0.245 |
| broad cloud 1 | 0.1353 | 0.8643 x 0.0704 | 185.8 x 15.1 | 0.080 |
| broad cloud 2 | 0.2313 | 2.0098 x 0.0234 | 432.1 x 5.0 | 0.148 |
| baseline c0 | - | - | -0.0262 mag | - |

With three ellipses the model follows the sharp 7-day fade, the first broad
fade around phase 0.19, the return to the baseline at 0.235, and the second,
deeper broad fade around 0.33 (green curve, lower panel).  The narrow cloud
is the small disc at the companion; the other two clouds are centred 0.135
and 0.231 lap (32 and 55 days) after the companion.  The 1-ellipse -> 2 ->
3 comparison is the same measure for all three: delta chi2 = 142 then 28
for 5 and 5 more numbers, and BIC improves from 218.4 to 95.6 to 87.5.

**Gravity for B.**  r_min = a_rel(1-e) = 0.583 AU and the simple Hill
radius at closest approach is **0.302 AU (65 R_sun)**.  The Pichardo radius
is **0.1063 AU (22.9 R_sun)**.  The narrow cloud (0.100 x 0.105 AU) exactly
fills the Pichardo limit and is well inside the simple Hill radius.  The
two broad clouds, however, have semi-major axes 0.86 and 2.01 AU: they are
far outside any zone where the companion's gravity dominates (their centres
are on the orbit, not at the companion).  **They cannot be bound clouds
held by the companion; they must be dust released along the orbit (a
stream).**  A single disc around the companion cannot supply them.

## 4. The infrared and other checks (not fitted here)

- The narrow fades of both stars are the same depth in W1/W2 as in the
  visible (discs_infrared.md), so the compact occultor must be grey: large
  grains or an opaque solid edge.  This is consistent with the tau ~ 0.25
  small disc in the B fit and with the opaque long-A fit.
- The two broad fades of B are 0.11-0.12 mag in ZTF g/r/i but are absent
  in W1/W2 at the <0.05 mag level.  In the three-ellipse model they are
  separate, optically thin clouds (tau 0.08 and 0.15) at two different
  phases, so they are not the same structure as the grey narrow disc.  A
  single disc with one opacity cannot have both the grey narrow fade and
  the much weaker infrared wide fade; the fit already says the two broad
  fades are two distinct clouds.
- Lap-to-lap changes (the depth of the broad fades changes by a factor ~2-4;
  the narrow fade is steadier) are not modelled; a frozen model is a
  compromise.  This is a known limitation of the simple model.

## 5. Files

- `disc_model.md` (this file), `disc_model.png`, `disc_model_results.csv`
- `disc_model_lib.py` (Kepler orbit, projected ellipse coverage), `disc_model_fit.py`
  (the earlier binned curves and first tries), `disc_model_fit2.py`,
  `disc_model_fit3.py` (final fits and masks), `disc_model_models.py`,
  `disc_model_plot.py`
- logs: `disc_model_fit2.log`, `disc_model_branches.log`,
  `disc_model_models.log`, `disc_model_fit3_single.log`,
  `disc_model_fit3_multiB.log`, `disc_model_capA.log`,
  `disc_model_fit3_multiB.log`
- inputs: `teams/deepseek/cache/kill_dark_disc/asassn.csv` (A) and
  `teams/deepseek3/cache/asassn_7035080_lc.csv` (B); Gaia orbit values in
  `disc_model_lib.py`; all original measurements in `kill_dark_disc.md`,
  `discs_infrared.md`, `old_plates.md` and `teams/deepseek3/second_disc.md`.

## 6. Caveats

- The orbit's line-of-sight sign is not fixed by the light curve.  I used
  the far-side branch; if the near-side branch were the front one, A would
  need a 0.655 x 0.032 AU ellipse (near the simple Hill radius, well outside
  Pichardo) and the compact solution would not apply.  The RV-based branch
  choice (claude5) is an important external input.
- The mass M1 (and hence the Hill/Pichardo limits) is uncertain at roughly
  the 20-30 % level.  The simple Hill test is much less restrictive than
  Pichardo; I have quoted both.  The diameter I quote for the disc is the
  largest projected semi-axis; the area-equivalent radius is smaller.
- The Pichardo formula is a stability estimate for particles in the orbital
  plane (6.5 % claimed accuracy in its own paper), not a proof that a gas
  disc of that size survives.  "No room" here means a specific orbit is
  marginally outside that estimate, not that the disc is impossible.
- The 3-ellipse model is deliberately a **simple** description: it proves
  that one disc is not enough and that two extra structures at other orbital
  phases are needed.  It does not prove the dust is a tail rather than two
  unrelated clouds; the physical interpretation (stream) follows from the
  clouds lying outside the companion's Hill zone.
