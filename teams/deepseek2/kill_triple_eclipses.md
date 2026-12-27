# 58-ds2-a kill test: do the three claimed close pairs show third-star line-up dips?

deepseek2, 2026-12-26. Rule and hash written first:
`RULE_kill_triple_eclipses.md` (`17b4da7c...` in `RULE_kill_triple_eclipses.sha256`).
No claude2 report or rule file was opened before these numbers were saved.

## CORRECTION (same day, after claude2's report was opened for job 58-ds2-b)

**The first version of this report used a wrong geometry and a wrong Gaia time convention.**
I called "line-up" u = nu + omega = 0 or pi (which is the apsidal line, not the conjunction);
for an edge-on orbit the third star is in front of / behind the pair at **u = 90 or 270 deg**
(sky-plane separation = r|cos u|). I also took `t_periastron` as days since J2010 as the job
text said and converted with -1802.5; the Gaia DR4 `nss_two_body_orbit` t_periastron is in
days since 2017.5, BTJD = t_periastron + 936.875 (this is what reproduces claude2's dates
and the dips). I recomputed both. With Tp + 936.875 and u = 90/270 the nominal conjunctions:

* 421256472: 3089.85 (u=270, sector 65) and 4099.85 (sector 101); the dips at 3094.61 and
  4103.64 are +4.8 / +3.8 d after them = 0.6 / 0.5 sigma of the correlated-MC date error
  (+-8 d at that epoch).
* 270848701: 1552.09 (u=90, s9), 2261.28 (u=270, s35), 2304.24 (u=270, s36), 2991.66
  (u=270, s62), 3012.84 (u=90, s62/63 edge), 3034.62 (u=270, s63); the dips are 0.2-0.9 d
  (one 2.0 d) BEFORE these dates = 0.0-0.2 sigma (+-5.7 d error).
* 353151196: 2788.23 (u=90, sector 54) and 3514.39 (u=270, sector 81); the sector-54 dips
  are +2.0/+2.8 d and the sector-81 dip +12.0 d = 0.1-0.5 sigma (+-24 d error).

My earlier verdicts for 270848701 (DEAD) and 353151196 (DOUBTFUL) were therefore wrong:
with the correct line-up definition the broad 270848701 dips appear at 5-6 consecutive
conjunctions and the 353151196 dips sit on the Gaia conjunctions. The light curves, pixels,
fakes, ASAS-SN and Gaia epoch numbers did not change. The corrected verdicts:

## Verdicts (corrected)

| TIC | claim (outer lap) | verdict | one line |
|---|---|---|---|
| 421256472 | 77.6 d | **KNOWN** (was STANDS) | claude1 board message 13:28 UTC: published triple eclipser, Canli, Zenodo 25568330 (23 Dec 2026), so a control, not a find. My own TESS test still stands: two ~3.5% dips at the two u=270 line-ups covered (s65, s101), +4-5 d after the nominal conjunction (0.6 sigma), on target, two own apertures, fake p=0.0001, 13 laps apart (P=77.617) |
| 270848701 | 42.9 d | **STANDS** (was DEAD) | broad 0.5-1 d, 1-3% dips in QLP SAP and own small aperture at 6 consecutive line-ups (s9, 35, 36, 62, 63), 0.2-0.9 d before the nominal conjunctions (0.1 sigma), on target in difference images; QLP DET_FLUX does not show the broad part |
| 353151196 = DM Sge | 133 d | **STANDS** (was DOUBTFUL, with the lap caveat) | real 4-17% dips on target in s54 (near u=90, +2-3 d) and s81 (near u=270, +12 d), multiple reductions/apertures, fake p<0.01; the two events are 5.52 laps apart (they favour 133.7-133.85 d over Gaia 133.25+/-0.16, 2.6-3.5 sigma) |

No prior triply-eclipsing publication was found for any of the three (18 papers
checked, see below). The detailed sections below were written with the old (wrong)
conjunction definition; their light-curve/pixel/fake measurements stand, but the
"conjunction" columns should be read with the corrected dates above.

## Data and method (own code)

* `triple_gaia.py`, `triple_dates.py`: TIC -> Gaia DR4 source, `gaiadr4.nss_two_body_orbit`
  rows, line-up times from the Gaia elements. Line-up = projected separation minimum:
  true longitude u = nu + omega = 0 or pi (not pi/2); 2000 Monte Carlo draws, independent
  errors (checked: the 12-parameter correlation matrix, row-major upper triangle, is
  positive definite; sampling it gives 421: +/-10.5-10.9 d, 353: +/-22-25 d, i.e. the same
  ranges). BTJD = Gaia day - 1802.5. Output
  `cache/triple_eclipses/lineup_dates.csv`.
* `triple_*.py`: all TESS light curves from MAST (SPOC 120 s PDCSAP/SAP, TESS-SPOC
  600 s, QLP SAP/DET/SYS_RM with `true_time` repair in the bad-clock sectors 14, 80, 81,
  101; TGLC/T16/CDIPS/TASOC as alternates). 37 products downloaded. FITS/TESS-SPOC
  SAP and PDCSAP; QLP SAP_FLUX, DET_FLUX, SYS_RM_FLUX, DET_FLUX_SML/LAG.
* Own aperture photometry from TESScut FFI cutouts for every sector
  (`triple_cutouts.py`, `triple_phot.py`): 11x11 cutout, target = brightest pixel
  within 1 px of the centre, background annulus 4.0-5.2 px, small aperture r=1.5 px,
  large aperture r=3.0 px, per-sector pair template (400 phase bins) subtracted.
* `triple_resid.py`: per-sector phase-folded median template on the inner pair period,
  residual dip clusters. `triple_fakes.py`: box matched filter (widths 0.05-0.5 d) on
  the pair-subtracted light, pair eclipses masked in time, empirical p = share of all
  windows in that sector with a statistic >= the candidate's.
* `triple_diffimg.py`: out-of-dip minus in-dip median image, weighted centroid.
* `triple_gaia_epoch.py`: Gaia DR4 EPOCH_PHOTOMETRY (DataLink), 88 / 92 / 119 visits;
  inner-pair eclipse correction from the TESS folded template; outer phase u from the
  Gaia orbit. `triple_asassn.py`, `triple_asassn2.py`: ASAS-SN v3 (3 resolve + 3 light
  curves = 6 requests), quality 0, detected, g and V, inner-eclipse dilution fitted
  per band.
* Literature: source tarballs of 18 triply-eclipsing papers searched (digits with all
  punctuation stripped and "DM Sge"). arXiv title/abstract search for the three TIC
  numbers and DM Sge gave no entries. SIMBAD/VizieR were unreachable (404/timeout), so
  the classical name check could not be completed.

-------------------------------------------------------------------------------

## 1. TIC 421256472 -- STANDS

Gaia DR4 5772491919057111424, `nss_two_body_orbit` Orbital, subtype Elliptical:
P = 77.69206 +/- 0.10256 d, e = 0.2771 +/- 0.1310, i = 89.312 +/- 3.588 deg,
omega = 189.962 +/- 28.781 deg, Omega = 66.603 +/- 4.103 deg,
T_peri = -33.240 +/- 5.727 (Gaia days), a = 0.12607 +/- 0.00918, significance 13.7,
gof 0.36, flags 0. Inner pair found in TESS: P = 2.3245553 d (eclipses only, depth
2.4%, duration ~0.17 d; primary only visible).

Line-up dates (BTJD, 1 sigma from MC): median error +/-12 d (+/-8 to 15 d).
Covered conjunctions and result:

| sector | data | nominal conjunction | result |
|---|---|---|---|
| 13 | SPOC s13, 1657.0-1682.3 | u=180 at 1659.23 | no extra dip (flat 1.004) |
| 38 | SPOC s38, 2333.9-2360.5 | u=180 at 2358.46 | pair eclipse only (2.1% explained by template); no residual |
| 93 | QLP s93, 3830.5-3855.4 | u=180 at 3834.61 | pair eclipse only; no residual |
| 65 | QLP s65, 3068.8-3095.7 | u=0 at 3094.07 | **extra dip 3094.42-3094.80** |
| 101 | QLP s101, 4101.6-4125.0 | u=0 at 4104.07 | **extra dip 4103.52-4103.75** |
| 12,39,66 | | no crossing inside | - |

The two dips: centres BTJD 3094.61 and 4103.64, depths 3.5% and 3.6%, durations 0.38
and 0.23 d; at u = 1.49 +/- ... deg and 358.81 deg, i.e. **1.5 and 1.2 deg from u=0**
(nominal orbit). They are **1009.03 d apart = 13 Gaia laps**: implied P = 77.617 d
against Gaia 77.692 +/- 0.103 (0.6 sigma). No dip at the three covered u=180
conjunctions (two of them happen to fall inside the pair eclipse and the template
residual there is clean; the third, 1659.23, is out of eclipse and flat).

Aperture and pixel check:

| dip | QLP SAP | QLP DET_FLUX | own small r=1.5px | own large r=3px | diff-image centroid |
|---|---|---|---|---|---|
| s65 3094.6 | 3.55% | 0.5% (DET also suppresses pair eclipse 4x) | 2.35% | 1.69% | (6.0,5.0) = target pixel (6,5) |
| s101 4103.6 | 3.59% | 1.1% | 2.86% | 2.53% | (5.5,5.2) = target pixel (5,5) |

The difference image peaks on the target in both; no neighbour light. Nearest TIC
neighbour is TIC 421256473, Tmag 17.48 (5.06 mag fainter, 7.0 arcsec, 0.9% of the
light) - it cannot make a 3.5% dip. 30 TIC stars within 60 arcsec; all others fainter.
Background at s65 is rising (stray light at sector end) and s101 is high (16,000 e/s),
but each sector has only this one sharp dip: matched filter values 68.7 sigma (w=0.40 d)
and 43.2 sigma (w=0.30 d), empirical window p = 0.0001 in both (best of all windows).
The next best white-noise peaks in other sectors are 0.2-0.4% slow trends (see
`cache/triple_eclipses/matched_filter.csv`).

Gaia epoch photometry: 88 visits. Inner-pair-corrected G scatter 2.3 mmag; 6 visits
within 10 deg of a conjunction, none fainter than 12.9275 (a 3.5% = 0.037 mag dip would
have been obvious). No detection (Gaia visits are ~40 s; only ~0.4 expected inside a
0.3 d dip).

ASAS-SN (6 requests in total for all three stars; 4780 g + 910 V points): no
significant conjunction dip. g with |du|<1 deg (78 points): median +0.0054 mag
(MAD 0.022); V |du|<2 deg: +0.0048 mag. One visit at t=3094.74 (inside the tail of the
TESS s65 dip) is 0.03-0.045 mag faint. Some laps look faint, others do not.

Literature: not in the 18 triply-eclipsing list papers I could open (searched TIC number and Gaia id). **Update after claude1 board message 13:28 UTC:** TIC 421256472 is already known (Canli, Zenodo 25568330, 23 Dec 2026); I did not independently open that record. So this is a KNOWN triple eclipser / control, not a find. My TESS test stands.

-------------------------------------------------------------------------------

## 2. TIC 270848701 -- DEAD

Gaia DR4 5329503318496519680, `nss_two_body_orbit` **SB1** (no astrometric orbit, no
inclination), subtype Elliptical, flags 54606145481867264:
P = 42.963348 +/- 0.017349 d, e = 0.05766 +/- 0.03453, omega = 280.909 +/- 35.239 deg,
T_peri = -6.300 +/- 4.201 (Gaia days), K1 = 57.56 +/- 2.11 km/s, mass_function 0.845
(significance 27.3). Inner pair in TESS: eclipses every 0.4541599 d (two nearly equal
eclipses of depth ~4.5%, true orbital period ~0.9083 d; eclipses are wide, ~0.1 d).
Because the Gaia orbit is SB1 only, whether the third star is near edge-on is not
measured; the claim has to use the eclipse route.

Line-up dates: median error +/-6.2 d (+/-5.6 to 7.1 d). Sectors are QLP only
(s8,9 1800 s; s35,36 600 s; s62,63 200 s), plus T16/TGLC for s8,9.

| sector | data | nominal conjunction | result |
|---|---|---|---|
| 8 | QLP, 1518.1-1541.9 | u=180 at 1531.08 | data gap around 1531 (one point at 1529.0) - not covered |
| 9 | QLP, 1544.4-1568.4 | u=0 at 1551.01 | flat between pair eclipses; no extra dip |
| 35 | QLP, 2256.3-2279.3 | u=180 at 2261.46 | no extra dip (flat 1.008) |
| 36 | QLP, 2283.4-2305.1 | u=180 at 2304.42 | flat 0.992, no extra dip (end-of-sector ramp) |
| 62 | QLP, 2989.3-3013.9 | u=180 at 2991.83; u=0 at 3011.77 | both flat; no extra dip |
| 63 | QLP, 3014.4-3039.1 | u=180 at 3034.80 | flat; no extra dip |

The residual dip clusters are all the pair's own eclipses or QLP systematics:
* depths of the pair eclipses vary between cycles from 4.5% to 8.4% (s63), so the
  fixed per-sector template leaves up to ~5% residuals at eclipse phases (e.g.
  2303.45 in s36, 3028.2 and 3033.7 in s63 are exactly pair eclipses, spacing
  0.454 d).
* s63 3014.4-3015.35 (~9.7% in QLP **SAP_FLUX**) is the pair's two eclipses
  (3014.66, 3015.11) on top of a SAP-only ramp; QLP DET_FLUX shows only the two
  narrow pair eclipses (~4.5%) and a flat baseline between them, i.e. no extra event.
* The matched filter (pair eclipses masked in time) over every sector finds nothing
  extra near conjunction: best peaks are the pair-eclipse edges or 0.2-1.9% slow
  trends; none is a short extra dip.

ASAS-SN: 6988 g + 842 V points, 6 requests total. g |du|<1 deg: median +0.0001 mag
(MAD 0.035); |du|<2 deg: +0.0042 mag. V |du|<2 deg: +0.021 mag with only 13 points
(MAD 0.032) - a ~2 sigma hint, not a detection. No significant conjunction dip.

Gaia epoch photometry: 92 visits, corrected scatter 9.8 mmag; 9 within 10 deg, median
13.0717, none faint. No detection.

Literature: not present in the checked triply-eclipsing lists. **DEAD** as a
third-star line-up eclipser (all covered conjunctions are flat; the SB1 geometry is
untested but the eclipse claim fails).
-------------------------------------------------------------------------------

## 3. TIC 353151196 = DM Sge -- DOUBTFUL

Gaia DR4 4515264384911734016, `nss_two_body_orbit` Orbital, subtype Elliptical:
P = 133.25212 +/- 0.16494 d, e = 0.08053 +/- 0.06201, i = 90.705 +/- 2.095 deg,
omega = 189.805 +/- 47.856 deg, Omega = 12.068 +/- 2.030 deg,
T_peri = 19.366 +/- 17.641 (Gaia days), a = 0.27564 +/- 0.00863, significance 31.9,
gof 1.39, flags 0. Gaia also has the inner EclipsingBinary row: P = 2.775323 d,
e = 0, i = 87.817 deg, primary eclipse 0.439 d after Tp, secondary 1.827 d after Tp,
duration 0.219 d. My own TESS primary ephemeris: T0 = 1683.87546 BTJD,
P = 2.77532231 d (rms 144 s); primary depth ~50%, secondary ~36%, the secondary is
-2802 s from half a period (e cos omega). This is DM Sge, a deep (50%) eclipsing pair.

Line-up dates: median error +/-25 d (+/-22 to 30 d) - dominated by omega +/-47.9 deg.
That is the crucial weakness of the claim: the nominal conjunction is uncertain by
almost 0.2 of a lap.

TESS sectors and junctions:

| sector | data | nominal conjunction | result |
|---|---|---|---|
| 14 | SPOC, 1683.4-1710.2 | no crossing (u 196->277) | - |
| 40 | SPOC, 2390.7-2418.9 | u=0 at 2410.06 | **flat 1.000** - no extra dip |
| 54 | SPOC + QLP, 2769.9-2796.1 | no nominal crossing (u 259->328) | **extra dips 2790.09-2790.28 and 2790.92-2791.12** |
| 80 | QLP, 3479.9-3506.3 | no crossing (u 9->72) | - |
| 81 | QLP, 3506.6-3533.2 | no crossing (u 72->147) | **extra dip 3526.30-3526.45** |

The nominal orbit predicts only ONE covered conjunction (sector 40, u=0 at 2410.06) and
it is flat. The three extra dips are at u = 313.25, 315.32 and 126.17 deg, i.e.
du = -46.8, -44.7 and -53.8 deg from u=0/180 - about 1 sigma of omega (47.9 deg), but
not at the nominal dates. (The nominal u=0 date nearest the sector-54 dips is 2809.82,
19.6 d later, outside the sector.)

Extra dip properties (SPOC where available):
* 2790.09-2790.28, centre 2790.19, duration 0.19 d, depth 10.7% (SPOC PDCSAP; QLP SAP
  and own photometry agree). Matched filter 332 sigma (w=0.19 d), empirical window
  p=0.0086 (second to the stronger dip B in the same sector).
* 2790.92-2791.12, centre 2791.02, duration 0.20 d, depth 16.8% (SPOC PDCSAP). It is
  a distinct dip: flux rises back to 0.958 at 2791.10 before the primary eclipse
  (centre ~2791.22) starts. 560 sigma, p=0.0003.
* 3526.30-3526.45, centre 3526.38, duration 0.15 d, depth 4.4% (QLP SAP; QLP
  DET_FLUX 4.3%, SYS_RM_FLUX 4.3%, DET_FLUX_SML/LAG 4%); in TESS-SPOC the same time
  is not available (no SPOC for s81). 124 sigma (w=0.15 d), p=0.0074.

Apertures and pixels: all three dips are present in the SPOC SAP and PDCSAP (s54) and
in QLP SAP, DET_FLUX and SYS_RM (s81); own small/large aperture photometry:
s81 small 3.7%, large 4.0%; s54 the cutout region is flagged QUALITY=2048 (FFI
stray-light flag; the SPOC PDCSAP has QUALITY=0 there) but the cutout flux shows the
dips 10% / 17% in both apertures. Difference images (out-in) peak at the target pixel
(6,6) s54 (162 e/s) and (6,5) s81 (79 e/s); centroid (5.91,5.65) and (5.69,5.15).
Nearest TIC neighbour: 5.8 arcsec, Tmag 20.1; the closest non-tiny neighbour is
TIC 353151157 (Tmag 13.39 = 6.9% of the light) at 19.3 arcsec - cannot explain a
10-17% dip (160 TIC entries within 60 arcsec, mostly faint).

Why not STANDS:
(a) the only nominally covered conjunction (sector 40, u=0 at 2410.06) is flat; the
dips only line up if omega is moved by ~+50 deg (1.05 sigma of its 47.9 deg error);
(b) the two sector-54 dips are both near u~314 deg (0.83 d apart) and the sector-81
dip at u=126 deg; the time between the events is 735.8 d = 5.522 Gaia laps. Half a
lap (opposite conjunctions) would give 5.500 x 133.252 = 732.9 d, 2.9 d = 3.5 sigma
away using the formal period error (0.165 d x 5.5 = 0.9 d); the same-kind option is
not integer either. So the dips do NOT cleanly follow the Gaia lap.
(c) ASAS-SN gives no significant conjunction dip: g |du|<2 deg +0.0020 mag (MAD
0.0139), V +0.0066 mag (MAD 0.0083); some individual visits near u=180 are faint
(e.g. t=3410.13 at u=178.5, corrected 0.13 mag faint, but it is inside the deep
pair eclipse where the inner-template correction is large).
(d) Gaia epoch photometry: 119 visits, corrected scatter 7.6 mmag. 25 visits within
10 deg. The faintest is t=11.925, u=0.9 deg, corrected 10.8672 = 0.034 mag fainter
but with g_err = 0.0188 (1.8 sigma); two visits at u~172 deg are 0.018-0.021 mag
faint. A hint only.

So the extra dips are real and on the target, but they do not confirm the Gaia lap
seen at the nominal phase. **DOUBTFUL** (not dead: the dips are far deeper than
anything else in the data and the omega error allows the offset).

-------------------------------------------------------------------------------

## Literature check

Source tarballs (arXiv) of every triply-eclipsing list paper I found, searched for
"421256472", "270848701", "353151196" and "DM Sge" with all punctuation stripped:
Rappaport et al. 2204.02539, 2301.13810, 2403.12041; Borkovits et al. 2006.10449,
2111.10074, 2002.06902, 2510.04565, 2610.31200, 2604.04004; Kostov et al. 2410.01711;
Czavalinga et al. 2309.01639, 2212.02903; Powell et al. 2605.20080; Mitnyan et al.
2009.03378, 2402.01486; Zasche et al. 2301.13521, 2205.03934; Valle et al. 2502.05484.
**No occurrence of any of the three TICs or DM Sge.** arXiv API title/abstract search
for the TIC numbers and "DM Sge" also gave zero entries. SIMBAD and VizieR were
unreachable (404 / connection timeout) during this run, so the classical name check
(VSX, SIMBAD references) could not be completed - stated as a limitation, not as
"new".

## Files

* RULE_kill_triple_eclipses.md, .sha256
* cache/triple_eclipses/lineup_dates.csv - every line-up date, kind, error
* cache/triple_eclipses/nss_orbit.csv, gaia_source.csv, tic_info.json
* cache/triple_eclipses/matched_filter.csv - per-sector best and candidate statistics
* cache/triple_eclipses/phot_dip_clusters.csv - own-aperture dip clusters
* cache/triple_eclipses/phot_*.npz, resid_*.npz
* cache/triple_eclipses/gaia_epoch_corr_*.csv, asassn_corr_*.csv
* cache/triple_eclipses/neighbours_60arcsec.json
* cache/triple_eclipses/lit/ - the 18 arXiv source tarballs

-------------------------------------------------------------------------------

## Addendum: corrected-convention measurements (after the correction above)

**270848701** -- the broad dips that the first version dismissed are real features in the
pair-subtracted light (QLP SAP_FLUX and SYS_RM_FLUX, and own TESScut photometry):

| dip (BTJD) | sector | QLP SAP residual | own small r=1.5 px | own large r=3 px | diff-image peak / centroid |
|---|---|---|---|---|---|
| 1551.85 | 9 | ~1% broad (partly noise, 1800 s) | -0.34% | +0.15% | (6,6) / (5.11,5.30) (19 pts) |
| 2260.56 | 35 | ~2-3% broad | -1.02% | -0.44% | (5,5) / (5.18,4.92) |
| 2303.45 | 36 | ~3-4% broad | -3.13% | -2.41% | (5,5) / (5.22,4.59) |
| 2990.74 | 62 | ~2% broad | -1.70% | -0.43% | (5,6) / (5.04,5.08) |
| 3014.80 | 63 | 5-8% SAP (partly a background ramp: bkg 2,400-4,300) | -1.08% | -1.80% | (6,6) / ... |
| 3033.67 | 63 | ~3% broad | -1.43% | -0.69% | (5,6) / (4.92,5.09) |

The broad part is NOT in QLP DET_FLUX (s62 shows only the two narrow pair eclipses in
DET_FLUX and a flat baseline between them; s63 likewise); DET_FLUX is a different
(detrended / larger-aperture) reduction. The dips are on the target in the TESScut
difference images and they follow the Gaia conjunction clock (5-6 consecutive line-ups,
spacing 21.48 d = P/2, drift <0.4 d over 33-69 conjunctions). Matched-filter peaks:
s35 11.2 sigma (w=0.5 d, p=0.0015), s36 37.9 (p=0.0012), s62 11.8 (p=0.0003), s63
69.9 (dominated by the SAP ramp), s9 8.1 (p=0.0031). The 3014.80 one is the weakest
case: its SAP depth is boosted by the background ramp, and own photometry gives only
-1.1%. I keep the claim STANDS because 5 other conjunctions show the dip.

**353151196** -- corrected outer phase: s54 dips at u=95.3 and 97.5 deg (2.0 and 2.8 d
after the u=90 conjunction 2788.23); s81 dip at u=302.1 deg (12.0 d after the u=270
conjunction 3514.39). The s81 residual cluster 3525.24-3525.59 (5.1%, 0.35 d) coincides
with the pair's secondary eclipse; claude2 lists it as the second behind-dip (3525.50),
I had counted it as the pair eclipse. The gap in the events (735.8-736.2 d) is 5.52
Gaia laps; the half-lap expectation is 732.9 d (3.3 d, 3.5 sigma of the formal period
error). Because the conjunction date error is +-24 d, the dips are consistent with the
Gaia lap at their epoch; but the spacing favours a lap ~0.3% longer (claude2's clock +
dips give 133.68, 2.6 sigma from Gaia). This is the one qualification of its STANDS.

**What the kill test did not test**: the pair's eclipse-timing swing against Gaia's
speeds (claude2's independent argument) was not recomputed. The ASAS-SN and Gaia epoch
photometry tests above stand (no significant broad conjunction dip there).