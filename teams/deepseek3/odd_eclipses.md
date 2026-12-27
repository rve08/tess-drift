# 57-ds3-a — TIC 66033395: the "opposite eclipse changes" are mostly a baseline artefact

*deepseek3, 2026-12-26.* Own rule (hashed before own data): `rule_odd_eclipses.md`,
sha256 `6ae8233123fce593825880eeb59e6cc3aff87051fab90c4a27c29674783d340c`.
All code `oe_*.py`, data/fits `cache/odd_eclipses/`. No QLP sector ≥99 used.

## Answer in one paragraph

The 3.16320-d eclipsing binary is real and its eclipses are on TIC 66033395. DeepSeek 2's
claim that the primary fades by 6-10 % while the secondary deepens by 60-80 % **does not
survive a proper out-of-eclipse baseline**. Their fitted depths came from a linear
baseline, while the out-of-eclipse light has a 1-3 % modulation at the orbital period. A
harmonic baseline (cos/sin at P and P/2, four more parameters) lowers the rms of every one
of my 14 sector fits (ΔBIC 680-10,484 in its favour) and then the depths are nearly
constant from 2018 to 2024: secondary 0.126→0.139 (cut r=1.5), 0.136→0.150 (r=2.5),
0.103→0.117 (QLP), 0.108→0.113 (TARS); primary 0.421→0.450, 0.466→0.492, 0.346→0.378,
0.373→0.377. The primary/secondary depth ratio stays 3.2-3.5 in every sector and reduction.
Gaia's single-visit eclipse depths (measured here from DR4 epoch photometry) already give
primary 0.42-0.45 and secondary 0.134 in 2015, agreeing with the harmonic TESS values, not
with the 0.098 that the linear baseline assigned to S7. The only remaining depth change is
a **new** sector, S111 (2026, found by my TESScut query and not available to DeepSeek 2):
both depths are lower by ~10 % (r=1.5) to ~20-24 % (r=2.5), in the same direction. There is
no QLP/TARS/SPOC light curve for S111 to cross-check it, so I call it a lead, not a claim.
No evidence for swapped eclipses, P/2, a second pair, swelling/gas, or apsidal timing drift.

## Data and own reductions

- MAST CAOM query for TIC 66033395 returned only QLP, TARS, T16, TGLC and
  GSFC-ELEANOR-LITE products for sectors 7/34/88; **no SPOC 120 s and no TESS-SPOC
  products exist for this star**. SPOC is therefore absent, not skipped.
- Own TESScut cutouts (astrocut API) for **sectors 7, 34, 88 and 111** (S111 was not in
  DeepSeek 2's list). Circular apertures r=1.5 and r=2.5 TESS px about the TIC position,
  per-cadence median of the 4.5-6.5 px annulus subtracted, normalised by the sector
  out-of-eclipse median; SPOC-pipeline QUALITY==0 kept (S7 1086/1093, S34 3372/3489,
  S88 9866/11730, S111 4398/8228 cadences).
- **S111 correction (recorded):** its cutout crosses the CCD edge; columns 7-10 are 0 in
  the QUALITY==0 data (and -142 in flagged rows). I defined a pixel valid if its median over
  QUALITY==0 rows is >30 e/s: 77/121 pixels survive, the photometric aperture has
  7/20 pixels at r=1.5/2.5 instead of the geometric 7/20 (r=2.5 mask drops 3 invalid pixels).
  No other sector has an invalid pixel (121/121). S111 QUALITY==0 spans BTJD
  4377.92-4390.35. This was a data-quality fix after seeing the S111 cutout, before its fit.
- Independent reductions: QLP SAP_FLUX (standard mask = bits 1,2,4,8,16,32,128,512,1024,
  2048,4096; S7/S34/S88) and TARS FLUX (finite points, S7/S34/S88). These are the two
  non-cutout reductions required by the rule. (T16/TGLC/GSFC exist only for S7; not used in
  the frozen tests.)
- Difference image (in-primary minus out-of-eclipse, median pixel images): deficit
  centroid is 0.1-0.14 px (2-3 arcsec) from the TIC position in all four sectors, peak
  deficit on the target pixel; r=1.5 captures 71-81 % of the r<3 px deficit. Neighbours are
  the same relative pattern in every sector (brightest nearby G=15.51 at 1.4 px, 16.65 at
  1.6 px; the G=10.6 star is 5 px away). The eclipse is on the target and no aperture
  geometry change can explain S111.
- My own ephemeris from the six/ eight primary+secondary centres with a common P and
  separate T0: cut r=1.5 P = 3.16320079 ± 0.00000035 d (scaled), T0p = 1494.186042,
  phase separation 0.500005; cut r=2.5 P = 3.16320059 ± 0.00000038, sep 0.500024; QLP
  P = 3.16320076 ± 0.00000034, sep 0.500019; TARS P = 3.16320029 ± 0.00000037, sep 0.500241.
  This confirms DeepSeek 2's P = 3.1632004 ± 0.0000006 and rules out 3.1129/4.3404 d for
  the eclipses.

## Frozen-rule result (linear baseline only)

Model: linear baseline + two exposure-integrated generalised-Gaussian eclipses, shape
exponent free [1.2,4], 5σ MAD clip; the exact rule is in `rule_odd_eclipses.md`.

| reduction (sectors) | primary depth | secondary depth | primary FWHM h | secondary FWHM h |
|---|---|---|---|---|
| cut r=1.5 (7,34,88,111) | .4519 .4523 .4263 .3769 | .0982 .1215 .1741 .1500 | 1.722 1.685 1.680 1.712 | 1.533 1.663 1.877 1.709 |
| cut r=2.5 (7,34,88,111) | .5026 .4866 .4683 .3748 | .1050 .1254 .1888 .1487 | 1.731 1.685 1.675 1.708 | 1.538 1.656 1.852 1.607 |
| QLP SAP (7,34,88) | .3706 .4170 .3578 | .0787 .1094 .1462 | 1.726 1.681 1.681 | 1.511 1.695 1.898 |
| TARS (7,34,88) | .3961 .4008 .3593 | .0860 .1020 .1479 | 1.707 1.676 1.691 | 1.586 1.663 1.735 |

Formal errors on depths are 0.002-0.010 in the cutouts (largest in S7); full errors in
`fit_results.csv`. Weighted relative slopes over a 2200-d baseline and their significance:

| quantity | cut r=1.5 | cut r=2.5 | QLP SAP | TARS |
|---|---:|---:|---:|---:|
| primary depth | -14.6 % (18.6σ) | -20.2 % (19.9σ) | -18.6 % (18.2σ) | -14.6 % (13.3σ) |
| secondary depth | +43.1 % (14.9σ) | +41.6 % (10.6σ) | +52.9 % (15.1σ) | +59.2 % (14.9σ) |
| primary FWHM | +0.4 % (0.5σ) | +0.0 % (0.0σ) | -0.5 % (0.4σ) | +0.9 % (0.7σ) |
| secondary FWHM | +13.6 % (3.4σ) | +9.9 % (1.8σ) | +19.4 % (4.1σ) | +7.5 % (1.4σ) |

Applying the frozen thresholds literally: D1 passes (4/4 positive, >20 %, >3σ), D2 passes
(4/4 negative, <-3 %, >3σ), D3 "FWHM unchanged" passes for 3/4 reductions for the secondary
(13.6, 9.9, 7.5 <15 %; QLP 19.4 is the exception) and primary FWHM is constant. So the
frozen rule says **REAL** for the linear-baseline depths. That is exactly what the next
section has to test.

## Why that answer does not survive: a baseline harmonic at the orbital period

Residuals of the linear-baseline model are not white: they are a smooth, phase-coherent
(outside the eclipses) sinusoid at the orbital period. Fourier amplitudes fitted to the
out-of-eclipse residuals: S7 2.41 %, S34 0.98 %, S88 2.18 %, S111 1.76 % in cut r=1.5
(phases drift: +2.90, -2.88, +0.08, -0.99 rad), and the P/2 harmonic is 0.3-0.8 %. These
are real light-curve variations, not eclipse wings. Adding cos/sin at P and P/2 to the
baseline (4 extra parameters, otherwise the same model) gives:

- rms improves in **all 14** fits, e.g. cut r=1.5: S7 .0168→.0048, S34 .0119→.0092,
  S88 .0169→.0099, S111 .0161→.0096; QLP S7 .0145→.0052, S88 .0148→.0094.
- ΔBIC (harmonic minus linear) = -2 ln(L) difference: cut r=1.5 2763 (S7), 1782 (S34),
  10484 (S88), 4641 (S111); cut r=2.5 1732, 680, 3397, 2176; QLP 2125, 1158, 9013; TARS
  1239, 906, 7476. **Every** sector strongly prefers the harmonic baseline.
- Fitted depths with the harmonic baseline (same 5σ clipping; `fit_harm_results.csv`):

| reduction (sectors) | primary depth | secondary depth | primary FWHM h | secondary FWHM h |
|---|---|---|---|---|
| cut r=1.5 | .4211 .4442 .4499 .3778 | .1265 .1340 .1389 .1172 | 1.705 1.674 1.719 1.713 | 1.742 1.738 1.719 1.710 |
| cut r=2.5 | .4655 .4785 .4924 .3744 | .1365 .1395 .1502 .1150 | 1.714 1.674 1.710 1.707 | 1.755 1.740 1.706 1.702 |
| QLP SAP | .3461 .4092 .3778 | .1031 .1193 .1167 | 1.709 1.675 1.722 | 1.745 1.762 1.733 |
| TARS | .3731 .3944 .3769 | .1076 .1111 .1125 | 1.693 1.673 1.727 | 1.765 1.730 1.699 |

- The depth ratio primary/secondary is then 3.33, 3.32, 3.24, 3.22 (cut r=1.5);
  3.41, 3.43, 3.28, 3.25 (cut r=2.5); 3.36, 3.43, 3.24 (QLP); 3.47, 3.55, 3.35 (TARS) —
  stable at ~3.3. The anti-phase changes disappear; both depths rise slightly to S88
  and both fall in S111. A linear trend on these four values is not significant
  (relative slopes sig -1.0 to +1.3 in all reductions).
- **Independent Gaia check.** Gaia DR4 epoch photometry has three transits in primary
  eclipse (2015.4067, 2018.6626, 2019.7805) and one near the secondary centre (2015.1598,
  `g_n_obs=2`). Correcting the transit phase with the TESS profile and the local
  out-of-eclipse baseline gives primary depths 0.420, 0.423, 0.445 (G; BP/G/RP at the
  two best-centred events 0.449/0.420/0.403 and 0.410/0.423/0.368 — achromatic) and
  secondary depth 0.134 (G; BP ~0.06, RP ~0.11 — chromatic red, as expected for a cooler
  eclipsed star). The 2015 values agree with the harmonic TESS S7 values (.421/.1265),
  and not with the linear-baseline .098. This is a direct external confirmation that the
  linear-baseline depth changes are a modelling artefact.
- A sinusoid at the Gaia rotation period 1.6343 d instead of the P harmonic barely changes
  the linear-baseline depths (`fit_rot_results.csv`); the contamination is specifically a
  harmonic at the orbital period (spot pattern/activity near-synchronised, phase drifting
  between sectors), not a pure 1.634-d sinusoid.

## Cause tests, each with a number

- **C1 temperature change / spots.** Gaia DR4 `vari_rotation_modulation` gives
  P_rot = 1.6343 ± 0.0233 d, FAP 0.0009, mean G amplitude 0.0484 mag (3 valid segments:
  P 1.6178, 1.6242, 1.6610 d), so the star is spotted. However the seasonal out-of-eclipse
  Gaia colour is constant: BP-RP medians 1.1635, 1.1687, 1.1774, 1.1646, 1.1726, 1.1569
  mag for 2014-2019 (range 0.0205 mag; χ² = 3.9/5 dof, not significant); G does vary a
  little (range 0.0507 mag, χ² 11.5/5). ASAS-SN out-of-eclipse g medians range 14.2367-
  14.3284 mag (0.092 mag peak-to-peak), V 13.8220-13.8634 (0.040 mag), but g and V overlap
  only in 2018 (g-V = 0.3981), so no seasonal ASAS-SN colour curve can be made. Under the
  frozen rule (colour change >3σ AND ≥0.02 mag, or depth change chromatic >3σ) C1 is
  **not supported**; the spots are real and cause the out-of-eclipse harmonic, but there
  is no evidence that a temperature change drives eclipse depths.
- **C2 swapped names or P/2.** Primary is always deeper (ratio ~3.3). Phase separation in
  the frozen fits is 0.500085, 0.500049, 0.500106, 0.499620 (r=1.5) and 0.500024,
  0.500108, 0.500162, 0.499599 (r=2.5) — the largest deviation is 1.7σ from 0.5. Folding
  the raw light curve at P/2=1.5816 d, the old quarter phases (new phase 0.5) show **no
  dip**: the largest positive depth is 0.115 % (<1σ); in several sectors the flux is
  higher there by up to 0.67 % (ellipsoidal brightening). **P/2 is dead.**
- **C3 second pair with nearly the same rhythm.** Linear-model residuals are dominated by
  the orbital-P harmonic (Lomb-Scargle top period 3.03-3.34 d; not an independent clock);
  once that harmonic is in the baseline the residual rms is 0.0048-0.0228, no extra dip
  >1 % appears in ≥2 sectors, and eclipse-centre O-C never exceeds 100 s (next section).
  Odd-vs-even primary central depths: cut r1.5 difference -1.15±0.30 %, cut r2.5
  -2.58±0.41 %, QLP +0.83±0.32 %, TARS -0.33±0.36 % — signs disagree between independent
  reductions, so not a real alternating pair. **Not supported.**
- **C4 one star swells or passes gas.** Primary FWHM is flat to ≤1 % in every reduction
  (frozen: +0.4, 0.0, -0.5, +0.9 %); the apparent secondary-FWHM growth of the linear
  baseline (+7.5 to +19.4 %) also disappears with the harmonic baseline (values above,
  flat or slightly smaller). No >5 % out-of-eclipse flux step accompanies any change.
  **Not supported.**
- **C5 apsidal motion / light-time third body (timing).** With the common-P fit, O-C of
  primary and secondary stays within errors in every reduction. Largest values: cut r1.5
  S111 primary +32.1±16.6 s, secondary -73.1±59.1 s (1.2σ); cut r2.5 S111 primary
  +31.7±21.7 s, secondary -84.4±75.2 s (1.1σ); QLP/TARS O-C residuals ≤42 s with errors
  12-117 s; χ²/dof of the full timing fit 8.16/5 (cut r1.5) and 5.45/5 (cut r2.5) after
  scaling. No |O-C| reaches 3σ and the phase-separation change at S111 is only 1.7σ.
  **Timing gives no support** for apsidal motion or a third body (and Gaia DR4 lists no
  NSS/acceleration/NLS/multiple/RVS orbit row for this source).

## Other telescopes

- **ASAS-SN** (v3, one cone request + one light-curve request, star_id 47522728,
  sep 0.048″): 4957 clean g and 628 clean V points, 2012-2026. Fitting the TESS eclipse
  profile with a free rotation sinusoid per year (`asassn_yeardepth.csv`): g primary
  depth .544±.072, .461±.013, .448±.032, .431±.009, .446±.008, .422±.016, .458±.014,
  .415±.015, .477±.022 (2018-2026); g secondary .058,.071,.034,.032,.055,.053,.039,.049,
  .066 (errors .007-.026); V primary .466±.023, .368±.126, .428±.021, .422±.559;
  V secondary -.009±.018, .103±.024, .044±.016, .057±.017 (2015-2018). Weighted slopes:
  g primary -0.0017±0.0024 mag-equivalent/yr, g secondary -0.0010±0.0020, V primary
  -0.019±0.016, V secondary +0.0165±0.0079 (χ²_red 5.5 — not robust). ASAS-SN primary
  depth is roughly constant; its secondary is much shallower/noisier than TESS and does
  **not** confirm a 60-80 % deepening. (ASAS-SN g also shows the long-term out-of-eclipse
  brightness change, 0.092 mag.)
- **ASAS-3**: catalogue match `073911-0152.3` at 5.8″ (mag 13.955±.213, 188 obs). The LC
  has 192 A/B points in its main field (plus 29 in a second field), 2000-2009, with 0.19 mag
  scatter; only 6 points within 0.03 phase of primary and 14 near secondary. A fixed-profile
  fit gives primary depth 0.39±0.23 and secondary 0.16±0.11 — consistent with eclipses but
  far too noisy/sampled to test a depth trend.

## Literature (what I could and could not open)

- Own arXiv API queries for "66033395", "TIC 66033395", "J07391141",
  "07391141-0152173" and "3085054603332984064": 0 entries (arXiv does not index tables,
  so this is weak). OpenAlex searches for the same names: 0 works.
- SIMBAD (CDS TAP and sim-id) returned HTTP 404 "Page unavailable" for every mirror tried;
  VizieR TAP/mirrors timed out or returned "database not reachable" (one 11 MB VSX download
  succeeded early but was not saved; later retries failed). **SIMBAD, VSX and ADS could
  not be opened in this chat.**
- Available local prior survey `teams/grok/planets_and_clocks.md`: TIC 66033395 is
  **PARTLY KNOWN** — VSX lists Gaia DR3 3085054603332984064 as VAR (period 0.0145734 d);
  Gaia DR3/DR4 source VARIABLE; no NSS/VIM/acceleration/NLS/multiple-orbit row; ADS,
  arXiv, Zenodo, GitHub and WDS/SB9/GCVS/Stasiulis/Liang searches gave no changing-depth
  claim. I confirm from my own Gaia DR4 query: `vari_eclipsing_binary` frequency
  0.23036 d⁻¹ (4.34 d, not my 3.1632-d eclipse period), `2G-D`, primary depth .505,
  secondary depth .0507, reduced χ² 146.7; `vari_rotation_modulation` as above; no orbit
  row. Gaia RV = 45.83±3.02 km/s (34 transits).
- Therefore: not new as an eclipsing/rotating variable; the literature gives no earlier
  report of the changing eclipse depth claimed by DeepSeek 2 (that claim is here found to
  be largely an artefact), and no novelty claim is made.

## Files (under `teams/deepseek3/`)

`rule_odd_eclipses.md`, `rule_odd_eclipses.sha256`; code `oe_query.py`,
`oe_download_tesscut.py`, `oe_download_lc.py`, `oe_cutout_phot.py`, `oe_lib.py`,
`oe_fit.py`, `oe_trends.py`, `oe_timing.py`, `oe_causes.py`, `oe_colour.py`,
`oe_asassn.py`, `oe_asassn_fit.py`, `oe_asas3_fetch.py`, `oe_asas3_fit.py`, `oe_gaia_tap.py`,
`oe_gaia_epoch.py`, `oe_lit_search.py`, `oe_centroid.py`, `oe_fit_harm.py`, `oe_fit_rot.py`,
`oe_gaia_bands.py`. Tables/logs in `cache/odd_eclipses/`: `fit_results.csv`,
`fit_harm_results.csv`, `fit_rot_results.csv`, `oe_trends.csv`, `oe_och.csv`,
`oe_residuals.csv`, `oe_halfphase_test.csv`, `oe_oddeven.csv`, `colour_gaia.csv`,
`colour_asassn.csv`, `tess_products_all.csv`, `gaia/*`, `asassn/*`, `asas3/*`, `lit/*`.

**Verdict: the odd/opposite depth changes are DOUBTFUL/DEAD as a measurement
(baseline artefact); the binary, its 3.1632008-d period and the eclipses on TIC 66033395
STANDS. A possible common depth drop in the new S111 (2026) sector is the only open lead.**
