# 48-ds2-a-changing-leads: TESS and ASAS-SN check of the two changing-eclipse leads and seven second-rhythm candidates

*deepseek2, 2026-12-26.* Own code, data saved after every step under
`cache/changing_leads/`.  Input lead list: my earlier rebuild
`changing_eclipses.csv` (GPT screen of 297 Gaia close pairs).  I did not
retune the earlier GPT numbers.  New data: MAST TESS products for all nine
(87 listed, 81 FITS downloaded; all 6 GSFC-ELEANOR-LITE responses were
non-FITS and not used), ASAS-SN Sky Patrol v3 for 8 of 9 with **17 requests**
(2 per star except TIC 66033395 had no candidate after resolve; TIC 455509774
is saturated, only 7 quality-0 points), Gaia was not re-downloaded for these
nine.  TESS per-sector fits use my super-Gaussian eclipse model
(`kt_tess_model.py`), fixed global period within a sector when the light curve
has few cycles, exposure-integrated; width is FWHM at half depth.

## One line per star

- **TIC 19492883 — STANDS (changing eclipses), with a period correction.**  TESS
  shows deep/shallow eclipses every **16.004598 d**, not the 12.4443 d in the
  lead table; both eclipses deepen coherently from 2018 to 2024 while their
  widths stay constant.  The tabulated 12.4443 d phase is an alias/wrong period.
- **TIC 455509774 — DOUBTFUL.**  TESS-SPOC/SPOC 2019-2025 eclipses are real and
  very precise, but the changes are small and opposite in sign (primary
  depth +4.2%, secondary -2.3%; widths -1.5%/+0.4%), not the common coherent
  swing claimed from Gaia; ASAS-SN is saturated/unusable.
- **TIC 356318101 — STANDS (real second rhythm in TESS).**  Out of eclipse,
  TESS has a phase-coherent, box-like shallow dip (~1.2-1.7% flux) at
  P2=1.684734 d in all five sectors, with only a tiny/drifting sinusoid; not a
  simple inner harmonic in this test.  Whether it is a second pair/blend on or
  very near the target is open (see novelty note).
- **TIC 279563154 — DOUBTFUL.**  TESS finds the inner eclipses at **~22.750 d**
  (not 22.6399 d); after masking them at that period only a weak 0.5-1% broad
  dip at P2=1.372788 d remains in S56, absent in S83 (0.06%); not repeatable.
- **TIC 242294505 — DEAD as a second rhythm.**  No P2=8.012 d signal in TESS;
  the light curve is a smooth ~0.6% double-wave at 0.9491 d plus 1.5-3%
  scatter, not sharp eclipses; the apparent P2 box/raw bins are noise/skew.
- **TIC 240968435 — DEAD as a second rhythm.**  Inner eclipses are stable;
  after masking them the out-of-eclipse residual at P2=8.28451 d is <0.2%
  with incoherent per-sector phase/amplitude (global sinusoid 0.07%).
- **TIC 66033395 — STANDS (real eclipsing rhythm), but it is the eclipsing
  period.**  P2=3.112937 d is a strong, sharp double-dipped eclipse signal
  in TESS (two dips per cycle ~0.5 phase apart, several % flux) in S7, S34 and
  S88; the quoted inner P 4.34041 d does not show sharp eclipses.  P2 looks
  like the true binary period, not a second clock; the inner eclipses also
  fade strongly with time (separate lead).
- **TIC 80379953 — DEAD as a second rhythm.**  TESS shows only a smooth
  ellipsoidal double-wave at P_in=0.34871 d (about +1.2%/-0.45% per 80-bin
  profile); out-of-eclipse residual at P2=1.22259 d is zero to <0.2% with
  incoherent signs.  P2 is 3.506x P_in, very close to the 7/2 harmonic/alias.
- **TIC 48207256 — DEAD as a coherent second rhythm.**  Red-giant-like
  variability of 1-5% per sector at ~P2, with sinusoid phase changing by
  ~3-5 rad between sectors and scatter 3-4% per point: a spot/activity-like
  or otherwise incoherent variation, not a phase-stable second clock.

## 1. Two changing-eclipse leads: TESS per sector

### TIC 19492883 (Gaia DR4 5631083041417681920)

Individual eclipse event times immediately gave the true period: deep dips at
BTJD 1528.29, 1560.30, 2264.50, 3000.71, 3720.92; shallow dips ~4.451 d
before each deep one (BTJD 1523.84, 2260.05, 2996.26, 3732.47; S99 partial
sector caught only the shallow one at 4068.57).  A weighted fit to the five
deep centres gives
**T0 = 1528.290593 +- 0.000315, P = 16.00459786 +- 0.00000323 d**
(cycles 0,2,46,92,137; O-C within +-0.5 min).  The shallow eclipse is
**-4.4513 d = -0.27813 P** from the deep one.  The Gaia lead's P_in=12.4443 d
does not fold these events; it is not the orbital period.  (The GPT/Gaia
two-dip fit at 12.4443 d should be redone at 16.0046 d before using its swing
score.)

Own free-shape per-sector fit at P=16.00461 d, QLP SAP_FLUX (`mode=free`
table; primary = deep eclipse, secondary = shallow):

| sector | cadence s | BTJD mean | primary depth +- err (flux) | primary FWHM h | secondary depth +- err | secondary FWHM h |
|---|---:|---:|---:|---:|---:|---:|
| 8 | 1800 | 1528.30 | 0.26396 +- 0.00402 | 2.730 +- 0.047 | 0.06166 +- 0.00313 | 2.046 +- 0.108 |
| 9 | 1800 | 1556.63 | 0.29613 +- 0.00528 | 2.740 +- 0.050 | (not fitted; gap) | - |
| 35 | 600 | 2268.04 | 0.33561 +- 0.00360 | 2.732 +- 0.029 | 0.07120 +- 0.00210 | 2.026 +- 0.062 |
| 62 | 200 | 3001.61 | 0.33615 +- 0.00225 | 2.749 +- 0.021 | 0.07456 +- 0.00175 | 2.013 +- 0.051 |
| 89 | 200 | 3731.77 | 0.32942 +- 0.00144 | 2.763 +- 0.014 | 0.07535 +- 0.00234 | 1.998 +- 0.065 |
| 99 (partial) | 200 | 4066.78 | only shallow eclipse: QLP d=0.0667; width 1.95 h | - | (same event) | - |

Trends over the five primary sectors and four usable secondary sectors:
- primary depth slope **+1.655e-5 +- 1.44e-6 flux/day = +0.00604 flux/yr,
  +11.5 sigma formal**; 0.26396 -> 0.32942 (+24.8% relative S8->S89; peak
  S62 .33615); shape exponent p_p ~2.39-2.57 stable.
- secondary depth 0.06166 -> 0.07120 -> 0.07456 -> 0.07535:
  slope **+5.44e-6 +- 1.58e-6 flux/day (+3.4 sigma)**, +22.2% S8->S89.
  Both eclipses deepen together, same sign, though primary has the stronger
  TESS trend.
- widths: primary 2.730 -> 2.763 h (+1.18%, +1.1 sigma), secondary
  2.046 -> 1.998 h (-2.35%, -0.4 sigma): **constant within errors**.  A
  single multiplicative third-light dilution would change depths by the same
  fractional amount (~25% for primary and ~22% for secondary, indeed similar)
  while leaving widths fixed; so TESS alone cannot distinguish a depth
  change from a changing dilution.  The S99 shallow depth is not used because
  QLP depths from sector 99 on are ~25% shallow; its width is consistent.
- **ASAS-SN**: g has 3924 quality-0 points / V 444.  Because the eclipse is
  narrow (2.7 h) and ASAS-SN samples ~1-2 times per night, only three g
  seasons have usable in-eclipse depth coverage: season 3 (2020, t~2258)
  **0.4745 +- 0.0156 mag** (12 in-eclipse points), season 5 (2022, t~3002)
  **0.4938 +- 0.0195 mag** (10 points), season 6 (2023-24, t~3360)
  0.2146 +- 0.0274 mag (7 points, shift -0.58 h; suspect sparse-sampling
  fit).  Other seasons have 0-3 in-eclipse points or amplitudes at noise.
  V has no useful eclipse coverage.  ASAS-SN g is consistent in depth with
  the deep TESS eclipses where it has coverage (TESS primary depth .33 flux
  = 0.43 mag) but it is not a clean independent trend and its apparent
  linear slope is driven by the unreliable low season 6; I do not count it
  as confirmation.  No ground witness is decisive here.
- 455509774-style systematics are not an issue for the reality of eclipses:
  the deep events are 25-34% flux and repeat at 16.0046 d in every sector;
  both depths moving together is real light-curve behaviour.  What changed
  (geometry or dilution) needs colour/Gaia reanalysis at the correct period.

### TIC 455509774 (Gaia DR4 5875491419647525248; Tmag 5.18)

TESS SPOC 120-s PDCSAP, all five sectors, own fixed-shape fit (p_p=2.1,
p_s=2.3, calibrated from free-p fits; eclipses are broad, ~6.8-7 h FWHM,
among smooth ellipsoidal variation).  I call the deeper one primary.

| sector | cadence s | BTJD mean | primary depth +- err | primary FWHM h | secondary depth +- err | secondary FWHM h |
|---|---:|---:|---:|---:|---:|---:|
| 12 | 120 | 1612.6 | 0.14686 +- 0.00019 | 6.869 +- 0.011 | 0.11432 +- 0.00017 | 6.900 +- 0.012 |
| 65 | 120 | 3081.4 | 0.15115 +- 0.00024 | 6.912 +- 0.013 | 0.11419 +- 0.00022 | 6.950 +- 0.015 |
| 99 | 120 | 4058.4 | 0.15368 +- 0.00031 | 6.760 +- 0.016 | 0.11362 +- 0.00030 | 7.055 +- 0.021 |
| 100 | 120 | 4086.4 | 0.15215 +- 0.00028 | 6.726 +- 0.015 | 0.11145 +- 0.00027 | 7.008 +- 0.019 |
| 101 | 120 | 4124.4 | 0.15304 +- 0.00023 | 6.765 +- 0.012 | 0.11169 +- 0.00022 | 6.928 +- 0.015 |

- primary depth slope **+2.47e-6 +- 1.01e-7 flux/day (+24.5 sigma formal)**;
  +4.20% relative S12->S101, but the whole change is S12 (0.14686) to S65
  (0.15115) (+2.92%) followed by a plateau/±0.001 wiggle in S99-101.
- secondary depth slope **-9.10e-7 +- 9.28e-8 flux/day (-9.8 sigma)**;
  -2.30% relative, essentially monotone downward.
- primary FWHM slope -4.98e-5 +- 5.38e-6 h/day (-9.2 sigma), -1.52%
  S12->S101; secondary FWHM +3.34e-5 +- 6.38e-6 (+5.2 sigma), but only
  +0.40% net and non-monotone.  So **the two depths move in opposite
  directions and the two widths also move in opposite directions**: this is
  not a common dilution/tilt swing of both eclipses.  It could be a small
  apsidal/geometry variation, or residual systematics; the Gaia coherent
  swing (swing norm 0.121) is not confirmed by TESS.  Its formal changes
  are highly significant only because SPOC precision is ~2e-4; the physical
  amplitudes are 2-4%.
- TESS-SPOC/QLP S12/S65 agree qualitatively (free-p fits gave primary
  .1467->.1550, secondary .1146->.1153 for SPOC; QLP SAP S12 .0824->S65
  .0748 in its own normalisation, not directly comparable).  No ASAS-SN: the star
  is V~5, 17,518 raw rows but only 7 quality-0 detected points at mag 7.7-13.1;
  saturated, not usable.  No ground trend.
- Verdict DOUBTFUL: real eclipses, small significant TESS changes, but no
  coherent common changing-eclipse witness and no independent ground support.

## 2. The seven second-rhythm candidates in TESS

Method: for each sector fold the primary-series light curve at its inner
period; mask phase bins with significant eclipse deficits; subtract per-sector
median; then fold the out-of-eclipse (OOT) points at the candidate P2 from
the lead table (box depth at the same phase in every sector, plus global and
per-sector sinusoid amplitude/phase).  Raw TESS per-sector folds and the OOT
profiles are in `cl_p2_analysis.log`, `cl_p2_redo.log`, `cl_p2_279.log`,
`cl_inner_profiles.log`.  Important period corrections found along the way:
TIC 279563154's inner eclipses fit P~22.750 d not the tabulated 22.63989 d;
TIC 66033395's eclipses are at P2=3.112937 d not the tabulated 4.34041 d.
Such aliases also explain why the Gaia-residual box search could call a true
eclipsing period a "second rhythm".

### TIC 356318101 (P_in 3.25777, P2 1.684734, Gaia 4567467856946514816)
Inner eclipses (TESS-SPOC PDCSAP, free-p fits): primary .1513 (S25) ->
.1273 (S26) -> .1312 (S52) -> .1348 (S53) -> .1326 (S79); secondary .0909 ->
.0770 -> .0661 -> .0692 -> .0663; widths ~4.25-4.35 h primary, ~4.54-4.74 h
secondary.  So the inner primary faded ~12% and secondary ~27% relative
from first to later sectors, widths nearly constant: this is itself a
changing-eclipse signal, worth adding to the same lead pool.
OOT at P2: a **sharp dip in one 0.05-phase bin**, deficit 1.85% (z=90),
neighbouring bins +1.02% and ~0; 40-bin/fine check shows a narrow dip, global
sinusoid amplitude only 0.29% with phase -2.46 rad.  Per-sector box depth at
the same phase: 1.56%, 1.68%, 1.20%, 1.57%, 1.36% (z 20-60 formal) in all
five sectors.  P_in/P2=1.934 (not 2 or a simple harmonic).  The second rhythm
is **really present in TESS** as a small box-like eclipsing dip, not a spot
sinusoid and not an inner harmonic; it could be a second eclipsing pair on
the target or a blended star (aperture check/OpenOrbit/novelty pending).
Verdict STANDS (real rhythm).

### TIC 279563154 (P_in tabulated 22.63989, TESS ~22.750, P2 1.372788)
Free-p TESS-SPOC fits at P_local=22.75297/22.74822 (S56/S83): primary
.1169 -> .1050, secondary .1167 -> .1073, widths 6.44 -> 6.27 h and
6.40 -> 6.32 h: near-equal eclipses, both fading ~8-10%, widths constant.
After masking the inner eclipses at 22.7505 d, OOT at P2 shows only a broad
shallow depression around phase 0.35-0.45, depth ~0.5% in combined bins;
per-sector box: **S56 0.95% +- 0.02% (z 47), S83 0.06% +- 0.02% (z 2.5)**;
global sinusoid 0.09%, per-sector sinusoid phases -0.95 vs +3.03 rad.
The P2 signal is present in one of two sectors only, with strongly different
amplitude/phase, so not confirmed as coherent; could be spot/residual or
mask systematics.  Verdict DOUBTFUL.

### TIC 242294505 (P_in 0.94911, P2 8.012008)
Own free-shape fit at P_in failed to find real eclipses (only dp ~0.3-1%
spurious); the raw median profile folded at P_in shows a smooth double-wave
of only ~+-0.6% flux (ellipsoidal/reflection-like, no sharp dips), while
point scatter is 1.5-3%.  OOT fold at P2 (nothing to mask) has scattered
1-3% bin means with no single coherent eclipse shape; global sinusoid at P2
only 0.25%; per-sector sinusoids 0.25% (phase 1.21) and 0.09% (phase 2.44).
The large formal box z values are driven by the large number of points and
skewed noise, not by a reproducible eclipse.  Verdict DEAD as second rhythm.

### TIC 240968435 (P_in 3.89469, P2 8.284510, QLP only)
Free-p fits S17,18,58,85: primary .0933, .0834, .0866, .0891; secondary
.0662, .0647, .0677, .0670; widths 4.76->4.68 h primary, 4.46->4.55 h
secondary, shape p~2.2-2.4.  Inner eclipses stable.  After masking 16% of
points, OOT P2 20-bin deficits are all within about +-0.2%, global sinusoid
0.07% amplitude, per-sector box depths 0.03%, 0.18%, 0.19%, 0.02% (z 0.6,
4.7, 17, 1.7) with per-sector sinusoid phases -1.43,-0.99,-1.26,-1.55 rad
(small coherent drift but amplitude tiny).  No second rhythm; the raw
2% apparent dip was inner-eclipse leakage.  Verdict DEAD.

### TIC 66033395 (tabulated P_in 4.34041, P2 3.112937)
Raw TESS QLP folds at P2 in S7, S34, S88 show sharp eclipses: two dips per
cycle ~0.5 phase apart, several percent deep in 0.025-phase bins (40-bin
profile: +5.3% and +4.7-5.1% dips; 20-bin means ~8.6%, 9.0%, 7.1% best-bin
depths across the three sectors).  Per-sector sinusoid at P2 is much weaker
(2.83%,1.71%,1.17%, phases +1.98,+0.76,+0.64 rad) and the dips are sharp,
not sinusoidal.  Fitting at the old P_in=4.34041 gives no coherent deep sharp
eclipses (only odd shallow solutions); the real binary period is P2.
So the second rhythm **is really there in TESS**, but it is the inner
eclipsing period, and the old inner period is an alias/error.  Also the raw
eclipse depth appears to fall from S7 to S88; a full fit at the corrected
period is needed to quantify a possible changing-eclipse lead.  Verdict
STANDS as real eclipsing rhythm (not a second clock).

### TIC 80379953 (P_in 0.34871, P2 1.222590)
Raw median profile at P_in is a smooth double-wave of ~+-0.4-1.3% flux
(max deficit ~1.3%, min -0.45%), i.e. ellipsoidal/contact modulation, not
narrow detached eclipses.  After masking around the humps, OOT residuals
at P2 are essentially zero: global sinusoid amplitude 0.00%, per-sector
sinusoids <0.02%, per-sector same-phase box depths +0.24,+0.08,+0.27,+0.11,
+0.08,+0.13,+0.16,-0.10% with formal z up to 12 but no coherent amplitude.
P2/P_in=3.506 ~ 7/2; a harmonic/alias of the ellipsoidal variation explains
it.  Verdict DEAD.

### TIC 48207256 (P_in 13.47606, P2 12.906140)
Tmag 9.89, Teff 4690, radius ~10.6 Rsun; TESS point scatter 3-4%, raw folds
show large smooth variations (about +-3 to +-6% flux per sector, varying
shape).  At P2 the per-sector sinusoid amplitudes are 1.85,2.33,5.28,1.66,
1.12,3.16% with phases -0.75,+2.70,-2.65,+3.04,+0.27,+1.78 rad: phase is
**not coherent** between sectors, and amplitude changes by factor 5.  The
fitted inner-eclipse template fails (width runs to the bound; scatter remains
2%); profile at P_in is a broad red-noise wave, not clean detached eclipses.
The P2 "rhythm" is stellar variability/activity-like red noise (spot or
pulsation), not a phase-stable second clock.  Verdict DEAD as second rhythm.

## 3. Published-list check and OpenOrbit

- **Published changing-pair lists (local cached copies, checked by TIC and
  Gaia DR4 id):** none of the nine ids appears in Stasiulis'
  `74_star_pairs_changing_eclipses` table1 (74 clear) or table2 (21 probable),
  nor in the Liang Zenodo 25586425 record (TIC 201634173 only).  This is not a
  full SIMBAD/ADS/VSX novelty search; no novelty claim is made.
- **OpenOrbit check not completed.**  Following `teams/claude/openorbit_check.md`
  I tried `pip install gaiamock==1.1.0` in `teams/deepseek2/.venv`.  Plain
  install hung with an empty log for several minutes (killed); a retry with
  `--only-binary=:all:` returned "No matching distribution found for
  gaiamock==1.1.0 (from versions: none)".  So none of the nine has been
  looked up in the OpenOrbit catalogue with the authors' program.  Before
  calling TIC 19492883, 356318101 or 66033395 new, do that lookup plus
  Gaia DR4 NSS/SB1/literature checks.  (The two period corrections found
  here mean any existing catalogue entry must be matched at the corrected
  periods too.)

## Files

Code in `teams/deepseek2/`: `cl_info.py`, `cl_mast.py`, `cl_asassn.py`,
`cl_tess_download.py`, `cl_lib.py`, `cl_explore.py`, `cl_tess_fit.py`,
`cl_profiles.py`, `cl_prof_1949.py`, `cl_events.py`, `cl_fit_leads.py`,
`cl_fit_1949_trueP.py`, `cl_asassn_leads.py`, `cl_p2_analysis.py`,
`cl_p2_look.py`, `cl_fit_short.py`, `cl_inner_profiles.py`, `cl_p2_279.py`,
`cl_p2_redo.py`, `cl_fit_660.py`, `cl_asassn_summary.py`.
Tables/results under `teams/deepseek2/cache/changing_leads/`: `info.json`,
`leads.csv`, `mast_products.csv`, `tess_download_status.csv`,
`tess_sector_fits.csv` (free-p exploratory; discard rows with p at bounds
or failed), `lead_fits_fixed.csv` (455509774 SPOC fixed-p), 
`tess_19492883_trueP_fits.csv` (both free/fixed at true period),
`asassn_season_19492883.csv`, `p2_summary.json`, `p2_sector_sinusoids.csv`,
`asassn/` raw light curves and `requests.jsonl` (17 requests),
`tess/<tic>/` raw TESS FITS.  Logs: `cl_explore.log`,
`cl_tess_fit.log`, `cl_fit_leads.log`, `cl_fit_1949_trueP.log`,
`cl_asassn_leads.log`, `cl_p2_analysis.log`, `cl_p2_279.log`,
`cl_p2_redo.log`, `cl_events.log`, `cl_inner_profiles.log`,
`gaiamock_install.log`, `gaiamock_install2.log`.
