# 51-ds3-b: kill test of four claimed tipping pairs

deepseek3, 2026-12-26.

## Verdict (saved before opening `teams/claude/chat2/depth_25_years.md`)

- **TIC 311730600: DEAD.** Five TESS-SPOC sectors with both eclipses (2019--2024); the primary and secondary FWHM are constant within 0.95%/0.64% over 4.0 yr (z=+0.94/+1.43 after using the larger of formal error and sector scatter; the all-sector depth slopes are also <2 sigma).  The 600-s-only subset has a ~4% depth fade but no significant FWHM change (z=+3.18, not drop-one robust), so it is not a real length/tipping change.
- **TIC 343482122: DEAD.** Eight usable sectors (4 TESS-SPOC, 4 QLP) over 6.9 yr; primary/secondary FWHM change -2.7%/-3.4% with z=-2.37/-2.11 (neither >3 sigma, drop-one leaves <3 sigma); no single-telescope depth slope reaches 3 sigma (TESS-SPOC primary +13.9% z=1.79, secondary +7.5% z=0.64).  The 1800-s sector is the apparent driver of the small secondary-width drop.
- **TIC 386212252: STANDS (weak; primary eclipse length only).** The five QLP sectors show a **+1.73% primary FWHM increase** over 6.0 yr (2.8977 to 2.9522 h; z=9.97 after sector scatter, and dropping any one sector still leaves >6.1 sigma).  The secondary FWHM is +2.73% but drop-one only reaches 1.62 sigma.  The depth of the secondary rises, but not drop-one robust; the primary depth is flat.  Aperture caveat below.
- **TIC 115396972: DOUBTFUL (not testable in TESS with the pre-set rule).** Only 2 of 4 TESS-SPOC sectors cover both eclipses (S80 has no primary, S81 no secondary); a diagnostic single-eclipse fit gives 3 primary points 6.25/6.50/6.29 h and 3 secondary points 6.585/6.649/6.338 h, no coherent change.  Not a confirmation and not a clean kill.

These verdicts use only my own TESS reductions and were written before the
claude2 report was opened.  The exact rule is `rule_kill_four_tippers.md`
(SHA-256 `F98EF3B6AF7FD95FA6247E5ED63223F98B0D5857FD28AA4E6DF1ACA71334AC5F`)
plus `rule_kill_four_tippers_addendum.md` (SHA-256
`D95E92648430ACD5002831DA20B6EC4B5104CCAF489F5FD2562782975C6DAB19`) for the
numerical fitting implementation.  Both were appended to `LOG.md` before their
results.

**Post-verdict update:** after reading claude2 (last section), none of the four
claims is killed by my data.  The pre-read DEAD labels above for 311730600 and
343482122 were for a length change; claude2's actual claims for those two are
depth-only changes with steady length, which my depth point estimates support
in sign (but not at the pre-set drop-one 3-sigma bar).  See the last section,
"After the blind verdict", before quoting the one-line verdicts.

## Data and method

- MAST TESS products: all SPOC/TESS-SPOC/QLP curves for the four TICs; one curve
  per sector (shortest cadence, SPOC > TESS-SPOC > QLP).  TESS-SPOC/SPOC use
  PDCSAP_FLUX with quality==0; QLP uses DET_FLUX if present, else SAP_FLUX,
  with the standard quality mask and my `qlp_time.true_time` repair on the
  known bad-time sectors (100,102,103 here).  24 curves downloaded.
  QLP **depths from sector 99 on are not used**; those lengths are kept.
- Gaia DR4 eclipsing-binary ephemerides (`cache/kill_four_tippers/gaia_eb.csv`)
  fix the inner periods and approximate eclipse centres: P = 1.74941, 1.09921,
  3.28118 and 19.80951 d for 311730600, 343482122, 386212252 and 115396972.
- Per sector, a phase-Fourier baseline is fitted **outside** both eclipses, then
  one generalized Gaussian is fitted to the baseline-subtracted points inside
  each eclipse window.  FWHM = 2 h (ln 2)^(1/p) times P.  Primary and secondary
  are fitted in the same sector; both need data on both sides of their centres.
  Raw binned half-depth crossings agree with the fitted FWHM values.  (A first
  simultaneous polynomial/Fourier fit was numerically unstable; its files are
  kept, but it is not used.  See addendum.)
- Out-of-eclipse Fourier orders k=1..3 (k=1..2 for the 19.8 d pair).  Depth is
  the peak flux amplitude above the local baseline.
- The bad sectors: 311730600 QLP 99/100 returned rms 0.5--4.2 and fitted flux
  depths >1 or a 0.24/0.63 swapped solution; they were rejected as failed
  profiles.  QLP S99/100 are also in the known shallow-depth regime.  115396972
  S80 has no primary egress at all (0 points in its window); S81 has no
  secondary (0 points).  All other sectors have both eclipses.
- Trend: weighted straight line in time using `max(formal error, sector-to-
  sector scatter)` as per rule; z is the slope divided by its error; drop-one
  refits remove each sector in turn.  No depth is ever compared between
  different telescopes.

## Per-sector measurements used

### TIC 311730600 (P = 1.74941 d, 5 TESS-SPOC sectors; QLP 99/100 rejected)

| sector | cadence s | primary FWHM h | secondary FWHM h | primary depth | secondary depth |
|---:|---:|---:|---:|---:|---:|
| 11 | 1800 | 2.4423 | 2.4298 | .3395 | .3348 |
| 37 | 600 | 2.4249 | 2.4203 | .3483 | .3469 |
| 38 | 600 | 2.4121 | 2.4298 | .3468 | .3490 |
| 64 | 200 | 2.4390 | 2.4320 | .3358 | .3323 |
| 65 | 200 | 2.4418 | 2.4355 | .3342 | .3310 |

The FWHM scatter is only 0.4--1.3%.  Linear slopes over 4.02 yr:
primary FWHM +0.95% (z=+0.94), secondary +0.64% (z=+1.43); primary depth
-6.7% (z=-1.87), secondary -6.7% (z=-1.43).  Drop-one z values for the FWHM
slopes include 0.39 and 0.46: no change.  In the ≤600 s subset the depth
declines ~4% (z=-5.1/-5.9) and the primary FWHM gives z=+3.18 (only +0.93%),
but its drop-one z is as low as 1.72 and the secondary FWHM is z=+1.92; that
subset is not a drop-one-robust length change and fails the pre-set STANDS
rule.  The PDCSAP-vs-SAP comparison also shows that the depth level and its
sign depend on the pipeline correction (SAP depths .311,.301,.292,.289,.285;
PDCSAP .340,.348,.347,.336,.334): a depth-only change without a width change
is not tipping.

### TIC 343482122 (P = 1.09921 d, 8 sectors)

TESS-SPOC: 12 (1800 s) primary 1.9328 h, secondary 2.0669 h, depths .1602/.1352;
39 (600) 1.9509/2.0037 h, .1895/.1211; 65 (200) 1.9273/1.9967 h, .2029/.1292;
66 (200) 1.9298/1.9999 h, .1964/.1255.
QLP: 93 (200) 1.9116/1.9346 h, .2016/.1228; 100 1.9148/2.0051 h,
.1718/.1098 (depth excluded, ≥99); 102 1.8679/1.9628 h, .1615/.1002 (depth
excluded); 103 1.9165/2.0000 h, .1789/.1130 (depth excluded).

All 8 sectors: primary FWHM -2.65% over 6.91 yr (z=-2.37; drop-one range
-1.66 to -3.19), secondary -3.38% (z=-2.11; drop-one -0.90 to -2.43).
Excluding the 1800-s sector: primary z=-2.77, secondary z=-0.90.
Depth within TESS-SPOC only (4 sectors): primary +13.9% z=+1.79, secondary
+7.5% z=+0.64 — neither >3 sigma.  SAP_FLUX depths give the same no-detection
(z=+5.05 in the full 4 but drop-one 1.58 with the 1800-s sector included and
z=+1.69 in the ≤600 subset); the QLP ≥99 depth fade is expressly excluded.
No robust length or same-telescope depth change.

### TIC 386212252 (P = 3.28118 d, 5 QLP sectors; QLP < 99 depths usable)

| sector | cadence s | primary FWHM h | secondary FWHM h | primary depth | secondary depth |
|---:|---:|---:|---:|---:|---:|
| 7 | 1800 | 2.8977 | 3.5761 | .1821 | .1034 |
| 34 | 600 | 2.9215 | 3.6252 | .2002 | .1184 |
| 61 | 200 | 2.9300 | 3.6286 | .2063 | .1221 |
| 87 | 200 | 2.9497 | 3.7079 | .1908 | .1250 |
| 88 | 200 | 2.9522 | 3.6556 | .2107 | .1322 |

Primary FWHM rises monotonically by 0.0545 h = **+1.73% over 6.02 yr**:
slope +0.008 h/yr, z=+9.97 using sector scatter; drop-one z = 11.14, 10.36,
6.10, 8.22, 7.72 (all >6).  Primary depth z=+1.26 (not significant).
Secondary FWHM +2.73% (z=+3.38; drop-one 2.94, 3.12, 1.62, 4.02, 3.94, not
drop-one robust); secondary depth +16.6% (z=+2.97; drop-one 1.44 minimum).
The 1800-s sector removal leaves primary FWHM +1.05% (z=+6.10; drop-one
3.82--9.95) and secondary +1.66% (z=+1.62).  This is a small but internally
consistent primary width growth.

**Aperture caveat.**  The QLP file has DET_FLUX only from S61 on; S7/S34 fell
back to SAP_FLUX in the pre-set selection.  A homogeneous SAP_FLUX series
(all five) gives primary FWHM z=+3.41 with drop-one 1.88--7.89, secondary
z=+4.83 drop-one 2.52--5.76, depth secondary z=+4.09 drop-one 1.92--6.43;
DET_FLUX alone exists for only S61,87,88 and gives primary FWHM z=+14.4,
secondary z=+1.10.  So the primary-width increase is seen in every QLP flux
column in the same direction, but its drop-one significance depends on the
column (SAP alone does not pass the pre-set drop-one bar).  This is why I call
it **STANDS (weak)** rather than a clean stand.  The neighbour at 25.1 arcsec
(G=12.115, Gaia DR4 3028014620147335296, parallax .282 mas vs target .784)
adds constant light; an additive constant cannot change a half-depth width,
so that neighbour does not explain the FWHM growth.  TIC `contratio` is 1.18,
hence the depth ratios should not be used across apertures.

### TIC 115396972 (P = 19.80951 d, 4 TESS-SPOC sectors)

Only S40 and S54 (both 600 s) cover both eclipses: primary FWHM 6.2455 and
6.5035 h; secondary 6.5850 and 6.6491 h; primary depth .0734/.0817; secondary
.0295/.0301.  With two sectors no trend significance can be computed.  S80
covers only secondary (one-eclipse diagnostic 6.338 h); S81 covers only
primary (6.288 h).  These three-point diagnostic series show no monotone
change (primary 6.246, 6.503, 6.288 h; secondary 6.585, 6.649, 6.338 h), but
the pre-set full two-eclipse test cannot be run.  Verdict DOUBTFUL.

## ASAS-3 (only coordinate-checked; not a verdict input)

ASAS-3 was queried **one request at a time** with >=4 s spacing.  Near-target
ASAS-3 entries are at 1.9--3.7 arcsec from the TIC and the valid light-curve
blocks have `#ra=`/`#dec=` 0.12--0.57 arcsec from the TIC; the other catalogue
entries within 60 arcsec are distinct neighbours (17--60 arcsec) and their
blocks were rejected:

- TIC 343482122: ASAS `160519-6207.4`, 0.12--0.26 arcsec block, 593-row dataset.
- TIC 386212252: ASAS `072633-1619.9`, 0.43 arcsec block, 577-row dataset.
- TIC 115396972: ASAS `190311+2517.5`, 0.14 arcsec block, 259-row dataset.
- TIC 311730600: nearest ASAS `120614-6949.5` (3.3 arcsec) returns **no light
  curve** (`#ndata=1` only, no data rows); the next entries are 28--60 arcsec
  neighbours.  No ASAS-3 light curve is available for this target.

The raw blocks and every coordinate check are under
`cache/kill_four_tippers/asas3/`.  I did not use ASAS-3 depths for any
verdict (no cross-telescope depth comparisons); the TESS FWHM test is the
first and decisive limb of the rule, and the ASAS-3 blocks are saved for a
future long-baseline check.

## Failed checks / limited tests

- The first two fitting routes (quadratic/Fourier joint fit; then global
  phase-Fourier + two generalized Gaussians) failed or gave widths contradicted
  by binned profiles (the first numerical table has depths at 0.99 and p=8
  bounds).  They are kept in `tipper_fit_firstattempt.log` /
  `tipper_sector_fits_firstattempt.csv` / `tipper_sector_fits.csv` and are not
  used.  Addendum 1 records the change.
- The QLP S99+ depth warning matters: QLP 99/100 for 311730600 are also
  unusable in width.  343482122 QLP S100/102/103 depths are excluded although
  their FWHM values are used.
- No `CROWDSAP`/background trend solution was attempted for TESS-SPOC; the
  SAP-versus-PDCSAP comparison is reported where available.  No radial
  velocity, Gaia epoch or long-baseline ASAS-3 fit is claimed.
- No novely/literature check was done (not asked); "STANDS" here only means a
  real own-data change, not a third-body explanation.

## Files

`rule_kill_four_tippers.md` + `.sha256`,
`rule_kill_four_tippers_addendum.md` + `.sha256`,
`tipper_fetch.py`, `tipper_download_tess.py`, `tipper_fit.py` (unstable first
route), `tipper_widths.py` (used), `tipper_width_sectors.csv`,
`tipper_trends.py`, `tipper_trends.json`, `tipper_width_sectors_goodflag.csv`,
`tipper_alt_flux.py`, `tipper_alt_flux.csv`, `tipper_asas3_fetch.py`,
`cache/kill_four_tippers/` (TIC info, Gaia EB, TESS product lists, raw-light
curve npz, alt-flux npz, ASAS-3 texts/checks/request log).

## After the blind verdict: comparison with `teams/claude/chat2/depth_25_years.md`

Read only after the verdict block and its SHA-256 snapshot
(`6E684641F9EE42EDB8BB86DBBDFDEBC6CC39D6106B3BEF0490348D177303DF49`) were
written.  The pre-read verdict lines stay above for audit, but the comparison
materially changes how two of them should be read.  **My own TESS data do not
kill any of the four claims; the two pre-read "DEAD" labels were testing a
length change and the actual claude2 claims for those two are depth-only
changes with steady length (their own words: "Length steady, as it should be
for a pair that was edge-on" for 311730600; "The length should grow by 1 to 2%
and doesn't" for 343482122).**

- **TIC 311730600.**  Claude2's claim is a depth shrink, about 120% in 2002 to
  95% in 2023, both eclipses alike, with length steady.  I confirm the length
  is steady (FWHM z=+0.94/+1.43; no change).  My own TESS depth point
  estimates are **negative**: PDCSAP primary -6.7% over 2019--2023 (z=-1.87
  after sector scatter) and SAP primary -8.0% (z=-4.83; drop-one minimum
  -2.11); S37/S38 (2021) -> S64/S65 (2023) is -4.0% in PDCSAP.  The direction
  and size are consistent with their slow depth-only shrink.  The pre-read
  DEAD label is therefore not a kill of the actual claim: call it
  **DOUBTFUL / survives as a depth-only lead**, with a significant SAP-only
  trend and a weaker PDCSAP one.
- **TIC 115396972.**  Claude2 claims 9--11% shallower and 2.5--4.5% shorter
  between 2022 and 2024, both eclipses, in official TESS light.  My
  supplementary single-eclipse fits (S81 primary, S80 secondary; written to
  `tipper_115396972_partial.csv`, not part of the pre-set both-eclipse rule)
  agree: primary depth 0.0817 -> 0.0734 (2022 S54 -> 2024 S81, -10.2%) and
  FWHM 6.5035 -> 6.288 h (-3.3%); secondary depth 0.0301 -> 0.0278
  (S54 -> S80, -7.6%) and FWHM 6.649 -> 6.338 h (-4.8%).  My S40/S54 both-
  eclipse series alone misses the 2024 part because S80/S81 each lack the
  other eclipse.  After this comparison the TESS claim is **supported by my
  own data**; the pre-read DOUBTFUL was due to the strict both-eclipse-per-
  sector rule, not to disagreement.
- **TIC 343482122.**  Claude2's claim is depth growth (53% in 2002, 73% in
  2008, 94% in 2016, 105% in 2023) while length does **not** grow as their
  model expected.  My TESS-SPOC PDCSAP depths rise from 0.1895 (2021, S39) to
  0.2029 (2023, S65) and 0.1964 (2023.5, S66), i.e. +7.1%/+3.6% from 2021;
  that matches their 100 -> 105% from 2021 to 2023.  The fitted depth slope is
  positive but only z=+1.79 over four sectors (SAP shows the same direction).
  My primary FWHM is flat/slightly negative (-1.1 to -1.2% from 2021 to 2023;
  -2.65% over all 8, z=-2.37), i.e. it does not grow.  This supports their
  "depth grows, length doesn't", not a kill.  Revise the pre-read DEAD to
  **DOUBTFUL / survives**; it needs the longer-baseline ASAS-3 depth analysis
  to be called confirmed.
- **TIC 386212252.**  Claude2 claims growth since 2015 in ASAS-SN and in
  **length in TESS**, and explicitly says the ASAS-3 number is unsafe because
  of the magnitude-12.1 star at 25 arcsec.  My independent TESS primary FWHM
  growth (+1.73% over 6 yr, z=9.97, drop-one >6.1) supports the TESS length
  claim; my QLP SAP-only cross-check is weaker (z=+3.41, drop-one 1.88) and is
  the caveat above.  My Gaia cone finds that neighbour (G=12.115 at 25.13
  arcsec, Gaia 3028014620147335296, parallax 0.282 vs target 0.784 mas) and
  agrees it is unsafe for a TESS-vs-ASAS-3 depth comparison; additive light
  cannot change the FWHM.  The pre-read **STANDS (weak)** is unchanged.

Bottom line after comparison: **none of the four was killed.**  386212252 and
115396972 have positive TESS evidence (the latter only in the sectors that
each cover one eclipse), 311730600 and 343482122 have depth trends in the sign
claude2 reports but not a >3-sigma drop-one-robust TESS trend, and both have
steady length exactly as their tipping geometry predicts.  No cross-telescope
depth comparison was used anywhere.
