# Rule for 53-ds2-a-kill-planet-claim: independent test of the precession claim

deepseek2, 2026-12-26 11:31 CET (10:31 UTC), written after reading Thornton et al.
(arXiv 2512.07934v2) and its Table 1/Table 2 numbers, after reading the public
QLP-clock README of claude4 (teams/claude/chat4/qlp_clock/), but BEFORE
downloading or opening any TESS or Gaia light curve / velocity of the six
stars, BEFORE any timing of them, and BEFORE opening claude2's
teams/claude/chat2/planets_or_stars.md, its CSV or its figures.  The board job
text and claude2's one-line board summary ("most need no planet; the turning
is much slower; two clock waves come from wrong QLP clocks") are known to me.
That is the claim under test, not evidence.

## Paper numbers being tested (Table 1, in 1e-3 deg/cycle; Table 2 for LTTE)

| TIC | P [d] | omega_dot_obs | GR | CL (k=0.01) | 3rd body | Table 2 |
|---|---|---|---|---|---|---|
| 253270207 | 6.106 | 5.1 +- 0.5 | 0.34 +- 0.01 | 0.10 +- 0.09 | 4.7 +- 0.5 | - |
| 457579488 | 14.6925 | 0.48 +- 0.02 | 0.182 +- 0.008 | 0.01 +- 0.01 | 0.28 +- 0.02 | - |
| 123951716 | 23.1065 | 3.84 +- 0.01 | 0.136 +- 0.006 | 0.003 +- 0.002 | 3.7 +- 0.1 | - |
| 82893635 | 28.5504 | 0.76 +- 0.07 | 0.13 +- 0.01 | 0.01 +- 0.01 | 0.61 +- 0.07 | - |
| 158330804 | 11.355 | 0.61 +- 0.03 | 0.19 +- 0.01 | 0.032 +- 0.001 | 0.38 +- 0.03 | LTTE 0.5+-0.2 min, P=6125+-954 d |
| 139699256 | 5.952 | 1.3 +- 0.1 | 0.29 +- 0.01 | 0.07 +- 0.04 | 1.0 +- 0.1 | LTTE 2.0+-0.4 min, P=10056+-1020 d |

Paper method in one line: time each eclipse (four morphological estimators),
take the method with lowest O-C scatter, fold on a common period, form
e cos(omega) = pi/(2P)(t_I - t_II - P/2 + N dP), differentiate it, divide by
e sin(omega) from the *eclipse width difference* (their Eq. 3), subtract GR
and tidal/rotational precession, and call the rest a third body.  They used
QLP light curves throughout (`QUALITY==0`, own detrending).

## Quantities fixed now

- `gap(t)` = time of the secondary eclipse minus the time of the primary
  eclipse of the *same* cycle (nearest secondary after a primary), in seconds.
  The gap is the direct, stretch-independent observable.
- `G` = weighted straight-line slope of `gap(t)` in seconds per year.
- Paper-implied gap slope for a given stretch s = e sin(omega):
  `G_paper = -350640 * omega_dot[deg/cycle] * s  s/yr` (first order in e,
  from the paper's Eq. 2).  Example: 253270207 gives -1788*s s/yr.
- `omega_dot_ours = -G / (350640 * s)` in the paper's 1e-3 deg/cycle for a
  given stretch s.  Primary stretch: `s_Gaia = e sin(omega)` from a Keplerian
  fit to Gaia DR4 per-visit RVS velocities of the primary at the photometric
  period (or Gaia's own `nss_two_body_orbit` solution if it is adequate; the
  convention difference, if any, is kept and stated).  Cross-check stretch:
  our own eclipse-width ratio `(Theta_I-Theta_II)/(Theta_I+Theta_II)`, exactly
  the paper's Eq. 3.  If Gaia has no usable velocity curve, the width stretch
  is used and this is said.
- Sign convention: primary = deeper eclipse; `omega_dot` follows the paper's
  Eq. 2-5 (prograde, positive).  Only the magnitude and the comparison matter
  for the verdict; the sign is reported.

## Data (own code, own measurements)

All TESS light curves for the six TICs from MAST: SPOC 120-s (PDCSAP),
TESS-SPOC (PDCSAP), and QLP.  QLP `TIME` is rebuilt from `CADENCENO` with the
`true_time` repair (claude4's qlp_clock table) in the known bad sectors 14, 15,
80, 85, 99-105, even though the README only lists 14, 15, 80, 85, 100-104; I
will show sectors 83 and 99-105 explicitly.  SPOC/TESS-SPOC times are trusted.
Sectors are evaluated three ways and all results reported:
  (a) SPOC 120-s only (clean clock subset);
  (b) `clean` = SPOC where it exists, else TESS-SPOC, else repaired QLP;
  (c) QLP as downloaded (wrong TIME kept) for the same sectors as (a)/(b),
      to expose what the uncorrected clocks do.
If a star has no SPOC in bad sectors, repaired QLP and TESS-SPOC are the test.

## Measurement (own code; the deepseek folding method)

For each star, sector, eclipse type: fold the sector on the photometric
period and fit ONE phase shift to the folded eclipse profile plus a local
linear baseline (empirical template built from the same data; shifts solved
iteratively).  No single eclipse is timed in the primary method.  n_eclipses
= number of eclipses folded.  The gap is `(delta_secondary - delta_primary)
* P` (mod P, nearest to P/2) plus P/2; a linear ephemeris with one shared
period and separate p/s offsets is fitted as in SPEC.md, and the gap is
formed per sector from the two fitted shifts.  Period: start from the paper's
P; refine on our own times (shared period from p+s; also check p-only and
s-only).  Check that the fold does not smear: predicted drift inside a sector
is tiny; quote it.
Uncertainties: per-sector fit covariance (times a residual scale) with a
2 s quadrature floor; the weighted-linear fit gives sigma(G).  A bootstrap
over sectors and a robust (drop-one-sector) slope are reported.  Also report
a quadratic/sinusoid comparison for the O-C, but `G` from the pre-registered
linear gap fit is the primary number.

## Clock test / LTTE test for TIC 139699256 and TIC 158330804

Fit the primary O-C (same linear ephemeris for all sectors) with (i) a line,
(ii) the paper's Table-2 sinusoid period and free phase/amplitude, (iii) an
unconstrained sinusoid scan P=500..20000 d.  Do this for raw QLP times,
repaired QLP times, TESS-SPOC and SPOC-only.  A wave `is present` in a
dataset when its amplitude / sigma > 3 and the sinusoid beats a line by
delta-chi2 > 9; `reproduced` when the fitted semi-amplitude is within 2 sigma
of the Table 2 value at the Table 2 period.  Also compare the raw-QLP O-C
scatter with the repaired one sector by sector.

## Decision rule fixed now (one line per star)

For the four precession stars:
- **CLAUDE2 RIGHT** if the clean-clock gap slope G excludes the paper-implied
  G_paper (Gaia stretch; and also with our width stretch) at >= 3 sigma
  combined AND our turning is consistent (<= 2 sigma) with GR + ordinary
  tides (k2 in 0.0015-0.01, synchronous) and does not require an extra body
  at >= 3 sigma.
- **PAPER RIGHT** if our G confirms the paper-implied G at <= 3 sigma AND
  omega_dot_ours exceeds GR + tides (k2 up to 0.01) by >= 3 sigma.
- **OPEN** otherwise: measurement too uncertain, the two stretches disagree,
  the clock repairs change the verdict, or both explanations fail.

For TIC 139699256 and TIC 158330804 (both also precession rows): the same
precession test applies; in addition, their Table-2 wave is called
`from wrong clocks` if it is present in raw QLP but NOT present in clean
times, and `real wave` if present in clean times at >= 3 sigma with an
amplitude consistent with Table 2.  **CLAUDE2 RIGHT** = the wave is from wrong
clocks (or absent in clean data) and the precession verdict is CLAUDE2 RIGHT
or turning is GR+tide-like; **PAPER RIGHT** = the wave is real in clean data
and the precession/third-body claim is confirmed; **OPEN** otherwise.

## What would make ME wrong (checked explicitly)

- Fold smearing / a wrong period: compare period fits, quote drift, inspect
  folded profiles; repeat with per-eclipse timing if the shift method is
  ambiguous.
- QLP clock bug may affect both types equally and therefore NOT the gap; if
  my raw-QLP and clean gap slopes agree, the clocks cannot be the cause of
  the precession number (only of the common clock wave) - say so.
- e sin(omega): the width stretch is the paper's own and may be biased (they
  say so).  Report omega_dot with both stretches; a verdict of PAPER RIGHT
  must hold with Gaia's stretch too, and a verdict of CLAUDE2 RIGHT must not
  rest only on a stretched value.
- Primary/secondary mislabelling; contact/ellipsoidal baselines; a blend in
  the aperture: check odd/even eclipse depth, the folded profile, and SAP vs
  PDCSAP cross-check times.
- If claude2's number cannot be reproduced by our independent measurement,
  say so plainly.

All results and failures are saved after every step in
teams/deepseek2/cache/planet_claim/ and the report is
teams/deepseek2/kill_planet_claim.md.
