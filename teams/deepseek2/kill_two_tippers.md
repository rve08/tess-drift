STANDS: TIC 349202681 STANDS; TIC 453535118 STANDS.

# 48-ds2-0-kill-two-tippers: own-code kill test of two changing-eclipse pairs

*deepseek2, 2026-12-26.* Rule fixed and hashed **before** any light curve, the
claude2 report `depth_25_years.md`, or its data table were opened:
`RULE_kill_two_tippers.md`, SHA-256
`d169358c331bc41dc669858cbefc01e4422b0a775d2a4eb20488ed7030c491bc`.
Only the board job text and claude2's one-line board message were used before
the verdict. All numbers below are my own reductions. Save-after-every-step was
followed (per-series, per-band and per-season files).

## Bottom line

| TIC | claim tested | verdict | own decisive evidence |
|---|---|---|---|
| 349202681 | no eclipses 2000-2009; deep now (growing pair) | **STANDS** | TESS 2018-2024: primary depth +7.7% (S7->S88, formal +9.1 sigma) and FWHM **+15.5%**, secondary FWHM +22.6% (16.9 sigma); same sense in an independent ASAS-SN g reduction (**+4.7 sigma**); Gaia DR4 epoch G sees both eclipses in 2014-2019; ASAS-3 2000-2009 has **no detection** (max matched-filter SNR 2.72/2.79) although injections show 90% recovery at **6.1% flux primary depth**, below the 11-15% depth now. |
| 453535118 | shrinking for 25 years | **STANDS** | TESS-SPOC PDCSAP 2019-2023 primary depth 8.29% -> 7.55% (**-12.5 sigma**), secondary 6.87% -> 6.57% (-7.1 sigma); SAP gives the same fade (-22.5 / -18.5 sigma); primary FWHM shrinks too (PDCSAP -3.8 sigma; QLP length extension -7.0 sigma); ASAS-SN g alone fades (secondary -3.8 sigma, primary -2.9 sigma borderline); ASAS-3 2000-2009 **does detect both eclipses**, primary depth **0.1186 +- 0.0094 mag**, deeper than TESS now, all 9 seasons positive. |

Both observational claims survive.  **Caveat on the mechanism for TIC 349202681:** its
secondary eclipse moves earlier relative to the primary by **0.1249 d = 3.00 h**
between TESS sectors 7 and 88 (separation 4.06136 -> 3.93648 d over 6.0 yr),
and its primary O-C is not linear.  That is the signature of **apsidal motion**
of an eccentric pair (or another secular geometry change), which can make
eclipses grow/lengthen without a third-body "tipping" orbit.  The changing
eclipses stand; the third-body/tilt attribution does not follow from my data.

## 1. TIC 349202681 (Gaia DR4 5615836663438325632)

Data: all TESS products MAST returned for the TIC: QLP sectors 7, 34, 61, 88
(1800, 600, 200, 200 s), TGLC/T16/GSFC sector 7 only.  There is **no
TESS-SPOC/SPOC** curve.  QLP times were rebuilt from CADENCENO with the
`qlp_time.true_time` repair; QLP depths here are all pre-sector-99, so the
sector-99+ quick-look depth warning does not apply.  Four ASAS-SN requests
(2 resolve + 2 light curves; total 4 of my 40 today), 13 sequential ASAS-3
requests, 2 Gaia DR4 epoch-photometry requests.  TESS and ASAS-SN fits use
my own super-Gaussian eclipse template, exposure-averaged over each cadence,
with primary and secondary fitted simultaneously; `FWHM = 2*HWHM` at half
depth is invariant under multiplicative dilution.

### TESS, per sector (QLP SAP_FLUX, own fit; fixed shape p=4 calibrated from free-p fits)

| sector | cadence s | primary depth +- err (flux) | primary FWHM h | secondary depth +- err | secondary FWHM h |
|---|---:|---:|---:|---:|---:|
| 7 | 1800 | 0.11350 +- 0.00101 | 6.546 +- 0.052 | 0.05802 +- 0.00092 | 7.886 +- 0.111 |
| 34 | 600 | 0.11704 +- 0.00064 | 7.013 +- 0.033 | 0.06352 +- 0.00047 | 8.800 +- 0.058 |
| 61 | 200 | 0.12327 +- 0.00048 | 7.402 +- 0.025 | 0.06516 +- 0.00046 | 9.587 +- 0.060 |
| 88 | 200 | 0.12222 +- 0.00033 | 7.563 +- 0.018 | 0.06134 +- 0.00035 | 9.671 +- 0.043 |

Weighted straight-line slopes (`trend_stats.csv`):
- primary depth **+3.32e-6 flux/day = +0.00121 flux/yr (+9.1 sigma formal)**,
  +7.7% relative S7->S88; the linear fit is driven by S7/S34 low, S61/S88 high
  (not strictly monotone: S88 is 0.00105 below S61).
- primary FWHM **+0.000408 h/day = +0.149 h/yr (+21.3 sigma)**, +15.5% relative.
- secondary FWHM **+0.000684 h/day = +0.250 h/yr (+16.9 sigma)**, +22.6% relative.
- secondary depth: -0.9 sigma linear (it rises S7->S61 then falls slightly at
  S88).  Both eclipses therefore widen together, and the primary deepens as
  it widens: the sign expected for a real geometry change, not dilution.

**Robustness of the TESS growth.**
- Alternative QLP apertures agree on the widths: KSPSAP_FLUX S7/S34
  6.483->7.023 h primary, 7.711->8.498 h secondary; DET_FLUX S61/S88
  7.327->7.474 h primary, 9.245->9.511 h secondary.  Depth changes in the
  alternative apertures are smaller (+3.5 sigma primary, +4.0 sigma secondary
  for KSPSAP S7->S34; DET S61->S88 -2.9 sigma primary, +0.3 sigma secondary),
  so the **width growth is the most pipeline-independent part**.
- TGLC sector 7 PSF is deeper than QLP SAP because it has less aperture
  dilution: primary 0.1467, secondary 0.0719 (aperture-flux TGLC 0.1347/0.0660),
  with widths 6.426/7.565 h, matching QLP S7's 6.546/7.886 h.  QLP SAP/PSF
  depth ratio 0.77 is the expected aperture dilution; it does not fake the
  time growth.
- **Cadence test**: rebinning the 200-s sectors S61 and S88 (flux-averaged
  into 600/1800/6000-s bins and refitted with the same exposure model) leaves
  depth and FWHM unchanged: S61 1800-s 0.12365/7.397 h vs 200-s
  0.12327/7.402 h; S88 1800-s 0.12232/7.573 h vs 200-s 0.12222/7.563 h.
  S7 binned coarser is also unchanged (0.11414, 6.601 h).  So the S7->S88
  change is not a cadence/exposure-integration artifact.
- QLP SAP out-of-eclipse baseline changes across each sector are tiny
  (+0.15%, +0.10%, -0.22%, -0.51%) and do not follow the depth/width trend.
  QLP sky-background medians are 0.5, 5.56e4, -80.6, -95.4 in the different
  camera/CCD units; p95 values are 350, 58794, 130, 1784.  S88 has the
  largest p95 but S61 has the deepest eclipse; there is no coherent
  background correlation.  A multiplicative stray-light change cannot change
  the half-depth width at all.

### ASAS-SN, each band alone (quality=0, detected=1; own per-season template fit)

Season groups are runs with gaps <=60 d.  I fitted the TESS template with a
free centre shift per season (searches +-0.15 d for primary; 0.15-0.20 d for
secondary) so eclipse-timing O-C variation cannot smear the depth; baseline
is the season median; errors below use the robust out-of-eclipse scatter
(`asassn_local_fits.csv`, `asassn_*_trend.csv`).

**g band (2018-2026, 3027 kept points), primary eclipse depth (mag):**
season 0..8 = 0.1298, 0.1339, 0.1243, 0.1427, 0.1448, 0.1463, 0.1514,
0.1443, 0.1591 mag.  Weighted linear slope **+8.87e-6 +- 1.90e-6 mag/day =
+0.0324 mag/decade (+4.7 sigma)**; mean 0.1398 mag.  This is an independent
ground-based confirmation of the TESS depth growth (fixed-template bias from
the growing width is possible, but the sign and size agree with TESS).
Secondary g: slope +2.9e-6 +- 1.7e-6 mag/day (+1.7 sigma), mean 0.0461 mag;
no useful width constraint (annual sampling is poor for the 9.5 h secondary).

**V band (2012-2018, 584 kept points), primary:** only 3 seasons have >=5
in-eclipse points: 0.0856 (2015), 0.1146 (2017), 0.1090 (2018) mag; formal
slope +4.26e-5 +- 1.24e-5 mag/day (+3.4 sigma), but non-monotone and sparse.
V is consistent in sign but I do not count it as a clean independent trend.
Secondary V has no useful depth trend (0.007-0.039 mag, noisy, phase shifts
large because the secondary separation is changing; not used).

### ASAS-3 2000-2009: did it miss the eclipses, or measure a neighbour?

I fetched ASAS-3 **one request at a time with >=4 s spacing**.  Catalogue
query at the TIC position returned 11 entries within 60"; I downloaded the
five within 45" sequentially and parsed only blocks whose `desig` equals the
requested id.  For the target entry **073723-2257.1** (541 catalogue
observations, 11.80 mag), all five good-coordinate blocks in its light-curve
file have `#ra=`/`#dec=` corresponding to positions **0.40, 0.95, 1.48, 0.61,
0.62 arcsec from the TIC position** (`check_349202681_073723-2257.1.json`).
The ASAS-3 name itself rounds declination to 0.1 arcmin (5.76" encoded
offset); the actual coordinates, not the rounded name, are what matter.  So
ASAS-3 measured **the target**, not another star.  The other nearby ASAS-3
names are distinct catalogue entries/duplicates with their own offsets
(16-39"); none is the target light curve.

606 GRADE A/B good MAG_0 points remain over HJD 2000-2009 (10 seasons),
robust scatter sigma = 0.043 mag.  Folding at the TESS ephemeris gives a flat
curve at primary phase; a matched-filter search over P = 9.040815 +- 0.001 d
(0.0001-d steps) and **all phases** gives:
- primary template (HWHM 0.1513 d, p=4): max **SNR 2.72**, best spurious
  amplitude 0.026 mag at P=9.039815 (not repeatable; below my detection bar 5);
- secondary template (HWHM 0.1870 d, p=4): max **SNR 2.79**.

**Injection-recovery (same full period/phase search; top-hat fades injected
at predicted eclipse epochs in the real ASAS-3 time sampling; depth in
fractional flux; 30 trials per depth, seed 20261226):**

| injected top-hat depth (flux) | 0.02 | 0.03 | 0.04 | 0.05 | 0.07 | 0.10 | 0.13 | 0.16 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| primary, 7.30 h, recovered | 1/30 | 4/30 | 10/30 | **23/30** | **30/30** | 30/30 | 30/30 | 30/30 |
| secondary, 9.50 h, recovered | 1/30 | 9/30 | 20/30 | 22/30 | 29/30 | 30/30 | 30/30 | 30/30 |

**D90 (interpolated 90% recovery) = 6.1% flux for the primary, 6.4% for
the secondary** (~0.07 mag in each case).  The current primary depth is
11.3-12.3% flux in the diluted QLP SAP aperture and 14.7% in TGLC PSF, i.e.
about twice D90; the Gaia-era primary depth (below) is 7.9% flux.  Thus
ASAS-3 would have detected primary eclipses if they had their present depth
in 2000-2009.  The secondary's current 5.8-7.2% flux is close to D90, so
the secondary non-detection is only a weak constraint; the primary is the
decisive one.

Could a neighbour dilute them below D90?  Using TIC Tmag as a flux proxy,
stars within 30" (one ASAS pixel is 15", so ~2-pixel radius) sum to 0.25 of
the target flux, giving a target light fraction of **0.80**: the present
undiluted 14.7% TGLC primary depth becomes ~11.8% (or QLP 12.1% -> 9.7%),
still well above D90.  Even a generous 45" radius (fraction 0.54, because of
a 12.5-mag star at 34") gives ~8.0% from the TGLC depth, still above D90.
The brightest neighbours are separately catalogued ASAS-3 sources.  Hence
neighbour dilution does not explain the absence.  The absence says the
eclipse was **<~6% flux (90% recovery) in 2000-2009**, versus deep now.

### Supporting independent telescope: Gaia DR4 epoch photometry

Gaia DR4 `EPOCH_PHOTOMETRY` for source 5615836663438325632 returned 128
visits (g_obs_time converted BTJD = g_obs_time - 1802.5; range BTJD -40 to
1819, 2014-2019).  The star is obviously fading at the predicted phases:
eight visits within one HWHM of primary have G excesses up to **+0.123 mag**;
a free-centre template fit gives primary depth **0.0890 +- 0.0012 mag**
(0.0787 flux, SNR 75), secondary **0.0320 +- 0.0010 mag** (0.0290 flux,
SNR 31, 14 visits in the template).  Gaia's G-band depth is smaller than
TESS white (expected from passband/limb darkening; the sparse visits make
this a supporting check only), but it is smaller than the 2018-2024 TESS
depth by roughly the same direction as the ASAS-SN growth.  Gaia was on
target (Gaia source = TIC source id; neighbours within 15" are >=7.8 mag
fainter in Tmag).

### Mechanism caveat: apsidal motion is plainly present

Own TESS primary/secondary centre times (BTJD) give separations
**4.06136 +- 0.00256 d (S7), 4.00181 +- 0.00158 (S34), 3.96665 +- 0.00136
(S61), 3.93648 +- 0.00105 (S88)**: the secondary moves **3.00 h earlier**
relative to the primary over 6.02 yr (endpoint difference 45 sigma formal).
A linear separation fit has chi2 69.8 for 2 dof; a quadratic in cycle has
chi2 8.7 for 1 dof (still curvature).  The primary O-C against the S34-S88
linear ephemeris (P=9.04078807 d) is -20.2 min at S7 and within 0.2 min at
S34/S61/S88.  So the orbit's orientation/apsis is evolving.  This supports
"geometry really changes" and can produce the growing depth/length, but it
means the evidence is not specific to a third-body tipping orbit.  No
literature/novelty check was done in this job.

## 2. TIC 453535118 (Gaia DR4 6064520386343724032)

Data: TESS TESS-SPOC PDCSAP/SAP sectors 11, 38, 65 (1800, 600, 200 s) plus
QLP sectors 11, 38, 65, 99, 100, 101, 102 (QLP times repaired).  Sector-99+
QLP **depths are not used** for the verdict.  ASAS-3 and ASAS-SN as above;
Gaia DR4 epoch photometry 130 visits (BTJD -101 to 1854, 2013-2019).
The inner period is 3.47619 d; the secondary is at phase 0.5000 of the
primary in all TESS years (circular-looking geometry).

### TESS-SPOC, per sector (own fit; shape p=2.55)

| sector | cadence s | PDCSAP primary depth | PDCSAP primary FWHM h | PDCSAP secondary depth | PDCSAP secondary FWHM h |
|---|---:|---:|---:|---:|---:|
| 11 | 1800 | 0.08293 +- 0.00076 | 2.926 +- 0.029 | 0.06867 +- 0.00089 | 2.785 +- 0.038 |
| 38 | 600 | 0.07796 +- 0.00023 | 2.904 +- 0.009 | 0.06769 +- 0.00026 | 2.880 +- 0.012 |
| 65 | 200 | 0.07545 +- 0.00014 | 2.867 +- 0.006 | 0.06567 +- 0.00015 | 2.864 +- 0.007 |

SAP_FLUX (same files) gives primary depth 0.07286 -> 0.06983 -> 0.06570,
secondary 0.06363 -> 0.06056 -> 0.05681, primary FWHM 2.918 -> 2.902 ->
2.875 h, secondary FWHM 2.927 -> 2.876 -> 2.851 h.  Both pipelines fade.

Weighted slopes (`trend_stats.csv`):
- PDCSAP primary depth **-3.93e-6 +- 3.14e-7 flux/day (-12.5 sigma)**,
  -9.0% relative over S11->S65; secondary **-2.55e-6 +- 3.57e-7 (-7.1
  sigma)**, -4.4% relative.
- SAP primary -5.21e-6 +- 2.32e-7 flux/day (-22.5 sigma), secondary
  -4.85e-6 +- 2.62e-7 (-18.5 sigma): the fade is not a PDCSAP crowding
  correction artifact.
- PDCSAP primary FWHM **-4.69e-5 +- 1.24e-5 h/day (-3.8 sigma)**, -2.0%;
  PDCSAP secondary FWHM +0.1 sigma; SAP primary FWHM -3.2 sigma, secondary
  -3.4 sigma (both shorter).
- QLP lengths (allowed; QLP SAP all seven sectors) primary FWHM 2.906 ->
  2.863 -> 2.900 -> 2.842 -> 2.809 -> 2.798 -> 2.791 h; slope
  **-4.04e-5 +- 8.1e-6 h/day (-5.0 sigma)**, secondary -2.91e-5 +- 9.6e-6
  (-3.0 sigma).  Hybrid (TESS-SPOC PDCSAP S11/38/65 + QLP SAP lengths
  S99-102): primary **-4.50e-5 +- 6.4e-6 h/day (-7.0 sigma)**, secondary
  -2.65e-5 +- 7.5e-6 (-3.5 sigma).  So both eclipses shrink in length, at
  least the primary strongly.
- QLP depths in S99-102 are 0.0569-0.0593 (SAP) / 0.0548-0.0578 (DET)
  versus the 0.0748 QLP SAP depth at S65 and TESS-SPOC 0.0755: ~25%
  shallow as warned.  I excluded those depths; the QLP widths above are
  independent of the QLP depth normalization.
- Rebinning TESS-SPOC S65 200-s data to 600/1800/6000-s leaves depth
  (0.07546/0.07544/0.07523) and FWHM (2.867/2.867/2.872 h) unchanged.

### ASAS-SN (each band alone; local per-season template fits)

**g band (2018-2026, 8745 kept points), primary depths (mag):**
season 1..8 = 0.0989, 0.1266, 0.0851, 0.0827, 0.0915, 0.0767, 0.0800,
0.0887.  Weighted slope **-5.70e-6 +- 1.98e-6 mag/day = -0.0208 mag/decade
(-2.9 sigma)**, mean 0.0891 mag: fading at 3 sigma boundary, not quite
passing my pre-set 3-sigma bar because season 2 is high and season 8 comes
back up.  **Secondary g** seasons 0..8 = 0.0918, 0.0797, 0.0900, 0.0817,
0.0694, 0.0572, 0.0722, 0.0888, 0.0609 mag; slope **-7.16e-6 +- 1.89e-6
mag/day = -0.0262 mag/decade (-3.8 sigma)**, mean 0.0732 mag: **g alone
confirms fading in the secondary**.  So ASAS-SN g is positive but only
borderline for the primary.
**V band (2016-2018, 1369 kept points), primary:** 0.1153 (6 points),
0.1142 (46), 0.1012 (52) mag; slope -3.31e-5 +- 1.38e-5 mag/day (-2.4
sigma), weak fading; secondary 0.0855, 0.0918, 0.0876 (slope +0.1 sigma,
flat).  V is consistent but not decisive.

### ASAS-3 2000-2009: eclipses ARE detected, and deeper than TESS now

Target ASAS-3 entry **134152-5547.3** (594 catalogue obs., 10.01 mag) is
the only bright source: its good `#ra=`/`#dec=` blocks lie 0.37, 0.02, 3.21,
1.46 arcsec from the TIC position; nearest bright TIC neighbours are >6 mag
fainter, neighbours within 30" contribute <2.5% of the flux.  It is not a
neighbour measurement (the GAIA/TIC data give the same source id).
ASAS-3 data: 606 good points (601 after one-sided 0.25-mag clip), 10
seasons 2000-2009, robust sigma 0.0267 mag.

A matched-filter scan P=3.47619079 +- 0.00025 d (2e-6-d steps), all phases,
TESS primary template (HWHM 0.0608 d, p=2.55) gives **max SNR 16.6,
amplitude 0.1127 mag** at P=3.476173, tau=-0.0101 d.  Fine phase profile
shows a second peak at separation **1.7322 d = 0.4983 P** (SNR 15.8).
Simultaneous primary+secondary fit with per-season baselines gives:
- refined P = **3.4761853 d**, tau_p=+0.0101 d, tau_s=-1.7225 d,
  separation **1.73254 d = 0.49840 P**;
- **primary A_p = 0.1184 +- 0.0093 mag (12.7 sigma)**, fractional depth
  0.1033 +- 0.0077 (10.3% flux);
- **secondary A_s = 0.1025 +- 0.0085 mag (12.1 sigma)**, fractional depth
  0.0901 +- 0.0071 (9.0% flux);
- residual robust MAD 0.0233 mag (for 22 linear parameters, 601 points;
  the eclipse model reduces the raw seasonal scatter).

Per-season primary depths (mag; in-eclipse effective points): 0.135+-0.020
(5.4), 0.139+-0.040 (1.9), 0.131+-0.037 (3.2), 0.098+-0.026 (2.6),
0.090+-0.022 (5.9), 0.137+-0.021 (4.0), 1-point season skipped,
0.099+-0.042 (4.6), 0.112+-0.031 (2.9), 0.161+-0.088 (2.0).  Secondary
depths 0.121,0.107,0.097,0.086,0.146,0.082,-,0.108,0.074,0.092 mag;
all nine usable seasons are positive for both eclipses (repeatable), even
where only 1-3 effective points give large errors.  Within ASAS-3 alone the
depth trend is not significant (primary -0.7 sigma, secondary -1.1 sigma):
the 9-year baseline and ~2-6 points/season cannot resolve a slow 25-year
fade alone.

Compared across telescopes (same target; band differences noted):
ASAS-3 2000-2009 mean primary 0.1186 +- 0.0094 mag is **0.0244 +- 0.0093
mag deeper** than TESS-SPOC PDCSAP S11 in 2019 (0.0940 +- 0.0009 mag; 2.6
sigma) and **0.0335 +- 0.0094 mag deeper** than TESS-SPOC S65 in 2023
(0.0852 +- 0.0002 mag; 3.6 sigma), and is deeper in the same V band than
ASAS-SN V's 2016-2018 mean 0.1063 +- 0.0026 mag by 0.0123 +- 0.0098 mag
(1.2 sigma).  Gaia DR4 epoch G (2013-2019) gives primary **0.0891 +- 0.0018
mag** (4 visits in eclipse, SNR 48) and secondary **0.0743 +- 0.0014 mag**
(7 visits, SNR 52), matching the early TESS/S11 depths (0.0940/0.0772 mag)
and the ASAS-SN V level.  Thus every telescope is consistent with a slow
25-year fade; the strong fade is inside TESS (2019-2023) with ASAS-SN g
support (secondary -3.8 sigma; primary -2.9 sigma), and ASAS-3 fixes the
early depth higher with a clear detection, not a non-detection.

### Stray light / dilution

- TESS-SPOC raw `SAP_FLUX` medians: 15053, 15229, 15330 e-/s for S11, S38,
  S65 (+1.8% total).  The primary eclipse depth falls -9.0% (PDCSAP) and
  -9.8% (SAP) while the raw aperture flux rises only 1.8%: dilution cannot
  produce a 9% depth change.
- PDCSAP/SAP flux median ratios 1.099, 1.105, 1.077 (variable only +-2.5%);
  CROWDSAP 0.904, 0.896, 0.868; FLFRCSAP 0.798, 0.810, 0.806 (stable
  to ~1.5%).  SAP_BKG median 1636, 2119, 2051 e-/s, p95 1716, 2558, 3227;
  the background increases S11->S65 while the eclipse gets shallower, but
  raw SAP flux does not rise accordingly, and the FWHM shrinks too, which
  a multiplicative dilution cannot do.
- Per-sector polynomial baseline fractional change: TESS-SPOC +0.02%,
  +0.63%, -0.08% (PDCSAP fitted b0/b1/b2), far too small.
- TESS-SPOC SAP vs QLP SAP depths agree at overlapping sectors (S11 .0729
  vs .0825, S38 .0698 vs .0770, S65 .0657 vs .0748 - both fall).  QLP
  S99+ depths are shallower than extrapolation but excluded; their eclipse
  **lengths** fall as well (see above).

## Limits / what was not decisive

- TIC 349202681: the TESS depth growth is linear-significant in QLP
  SAP_FLUX but S88 is slightly below S61; alternative apertures show weaker
  depth slopes, while the FWHM growth is strong in every aperture.  The
  main independent confirmation is ASAS-SN g (+4.7 sigma) and Gaia seeing
  the 2014-2019 eclipses; ASAS-3 only gives a depth upper limit of ~6%
  flux (90% recovery), not a depth measurement.  If the earlier depth had
  been below ~6% (very plausible for a just-emerging grazing eclipse) it
  was undetectable.  The 3-hour secondary-separation drift shows apsidal
  motion; interpreting the growth specifically as third-body "tipping" is
  not established by these data.
- TIC 453535118: ASAS-SN g primary is borderline (-2.9 sigma), secondary
  passes (-3.8 sigma); V is weak/sparse.  ASAS-3 detects the eclipses but
  has no significant internal slope over 2000-2009.  The long-term shrink
  rests on the combination of TESS-SPOC's strong internal fade (2019-2023),
  the TESS length shrink (with QLP length extension to 2026), ASAS-SN's
  marginal fade, and the deeper ASAS-3/Gaia-era depths.  No novelty or
  literature check was done.
- Optional GSFC-ELEANOR-LITE downloads returned non-FITS content and were
  not used; T16 files were not fitted (their flux columns differ).  All
  decisive series are QLP, TESS-SPOC, ASAS-3, ASAS-SN and Gaia DR4 epoch
  photometry above.

## After the verdict was written: comparison with the other report

Only after writing the first line and the two sections above did I open
`teams/claude/chat2/depth_25_years.md` and grep its two lines for these
stars.  Broad agreement: claude2 reports for TIC 349202681 "60 to 70% in
2015, 110% now; length grew 15 and 27% from 2019 to 2025" and for TIC
453535118 "about 134% in 2002, 95% now; length falls 3.5% in seven years";
my independent TESS widths grow 15.5% (primary) and 22.6% (secondary)
from 2018 to 2024, and the QLP primary FWHM falls 2.906 -> 2.791 h =
-4.0% from 2019 to 2026.  Their ASAS-3 null depth limits for TIC 349202681
(15 +- 19% and 29 +- 26%) are weaker than my matched-filter injection
limit (D90 ~6% flux); my stronger search sets a tighter, still consistent
upper bound.  Their Gaia-orbit "fits" for 349202681 and gravity check are
beyond the kill tests I was asked to run; my own separation drift shows
the pair geometry changes even without invoking those Gaia orbit details.

## Files (all in `teams/deepseek2/` unless noted)

Rule/hash: `RULE_kill_two_tippers.md`, `RULE_kill_two_tippers.sha256`.
Code: `kt_info.py`, `kt_mast_retry.py`, `kt_asassn.py`, `kt_asas3.py`,
`kt_tess_download.py`, `kt_lib.py`, `kt_tess_model.py`, `kt_tess_run.py`,
`kt_ephem.py`, `kt_asassn_fit.py`, `kt_asassn_season.py`, `kt_asas3_search.py`,
`kt_asas3_fit453.py`, `kt_asas3_349_inj.py`, `kt_gaia.py`, `kt_gaia_analysis.py`,
`kt_gaia_fit.py`, `kt_stray.py`, `kt_binning_check.py`, `kt_stats.py`,
`kt_report_numbers.py`.
Tables: `tess_sector_fits.csv`, `trend_stats.csv`, `cache/kill_two_tippers/tess_sector_systematics.csv`,
`cache/kill_two_tippers/binning_check.csv`, `cache/kill_two_tippers/asassn_local_fits.csv`,
`cache/kill_two_tippers/asassn_season_fits.csv`, `cache/kill_two_tippers/asassn_fit_summary.csv`,
`cache/kill_two_tippers/asassn_349202681_g_P_trend.csv` etc,
`cache/kill_two_tippers/asas3/asas3_453535118_summary.json`,
`cache/kill_two_tippers/asas3/asas3_453535118_seasons.csv`,
`cache/kill_two_tippers/asas3/asas3_453535118_oc_profile.csv`,
`cache/kill_two_tippers/asas3/search_453535118.csv`, `search_349202681.csv`,
`cache/kill_two_tippers/asas3/asas3_349202681_injection.csv`,
`cache/kill_two_tippers/asas3/asas3_349202681_nondetection.json`,
`cache/kill_two_tippers/ephemeris.json`.
Raw: `cache/kill_two_tippers/` (TESS FITS, ASAS-SN CSVs, ASAS-3 texts with
`check_*.json` coordinate audits, Gaia epoch photometry CSVs, request logs
`asassn_requests.jsonl` (4 lines) and `asas3/requests.jsonl` (13 lines)).
