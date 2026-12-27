# 28-ds2-a-disc-spectra: what kind of stars are the two dark-disc candidates?

**Short answer.** Both are ordinary-looking, reddened, intermediate-age A/F stars near the
Galactic plane.  Neither shows glowing hydrogen: Gaia's H-alpha pseudo-equivalent widths
are +2.67 +/- 0.78 A (TIC 135917659 = A) and +2.90 +/- 0.85 A (V339 Cas = B), matching
the synthetic photospheric values, with emission probabilities only 0.048 and 0.046.
IPHAS/VPHAS H-alpha colours show no excess either.  Neither is a Gaia YSO or emission-line
star, both have isochrone ages 0.7-1.0 Gyr, and no catalogued young cluster matches their
position, distance and motion.  This does **not** support a young star with its own hot
inner disc (UXOR) or a glowing gas stream.  The SED is a normal reddened photosphere from
blue to 4.5 um; only B has a clear 12 um excess (W3, 0.65 mag, 45% of the W3 flux), i.e.
warm/cool dust, not hot inner-disc dust.  A disc around the companion (opaque, dark, dusty)
remains the best explanation for both fades; B's warm dust is probably part of the dust
reservoir in the system (or surrounding ISM), but the SED alone cannot localise it.
H_self (a young star with its own disc) and H_transfer (gas flowing between stars) are not
supported by the new data.

The rule was fixed and hashed before opening any target spectra, H-alpha values, IR
photometry or age data: `RULE_disc_spectra.md`, SHA-256
`5634caa9adc5b88e13f829cfe7fc6f3ecc2ca31f46874d13c15215efda45b709`.
The hash was appended to `LOG.md` at claim time.

## 1. Targets and new data

| | A = TIC 135917659 | B = V339 Cas / TIC 284435532 |
|---|---|---|
| Gaia DR4 source_id | 5404908173836312448 | 427087807010098048 |
| RA, Dec (J2000) | 150.6916509, -52.3027762 | 9.4907176, +60.3732012 |
| Galactic l, b | 278.67, +2.44 | 121.27, -2.45 |
| Gaia G / BP / RP (mag) | 13.3662 / 13.7923 / 12.7477 | 13.6267 / 14.0473 / 13.0069 |
| Parallax (mas) | 0.48379 +/- 0.00833 | 0.47701 +/- 0.01013 |
| pmRA, pmDec (mas/yr) | -9.3193 +/- 0.0046, +6.1377 +/- 0.0051 | +0.0945 +/- 0.0047, -0.9738 +/- 0.0055 |
| Gaia DR4 Teff, logg | 7612.8 K, 3.5515 | 8302.2 K, 3.6727 |
| Gaia GSP-Phot A_V (mag) | 1.691 (A_G 1.491) | 1.985 (A_G 1.7655) |

The data were obtained with the official Gaia DR4 archive (TAP + DataLink), VizieR's
CFA mirror, IRSA TAP, Gaia DR4 auxiliary data, and the Cantat-Gaudin & Anders (2020)
open-cluster catalogue.  The Gaia DR4 mean XP spectrum (`MEAN_SPECTRUM_XP`, 55 BP + 55
RP basis coefficients) and the epoch XP spectra (`EPOCH_SPECTRUM_XP`, 101 and 109
transits) were downloaded for both stars.  `xp_summary` confirms 87/102 BP transits
with 98,004/212,205 chi-square and 11/13 relevant RP bases.  The epoch spectra are only
partially calibrated (bias/background and geometric), which limits their use for absolute
spectrophotometry; the calibrated mean-spectrum H-alpha pEW from ESP-ELS is the primary
number below.

## 2. Is there glowing hydrogen?

### 2.1 Gaia DR4 mean XP spectra and the H-alpha numbers

From `gaiadr4.ap_xp` (both have `flags_espels_halpha = 0`; H-alpha measured on RP):

| star | `ew_espels_halpha` (nm) | error (nm) | synthetic photosphere (nm) | P(H-alpha emission) | ESP-ELS spectral type |
|---|---:|---:|---:|---:|---|
| A | **+0.26698** = +2.670 A | 0.0785 = 0.785 A | +0.26889 = +2.689 A | **0.048** | F (flag 4) |
| B | **+0.28951** = +2.895 A | 0.0848 = 0.848 A | +0.35914 = +3.591 A | **0.046** | A (flag 1) |

The measured pseudo-equivalent widths are positive (absorption), almost exactly the
photospheric values for A and somewhat weaker absorption than the model for B.  The
Gaia random-forest classifier gives only 4.6-4.8% probability of H-alpha in emission.
There is no evidence for glowing hydrogen in either star.

As an independent check I stacked the normalized, partially calibrated epoch RP spectra
(RP sample coordinate mapped to wavelength with the Gaia DR4 auxiliary sampling table;
H-alpha lies at RP pseudo-wavelength ~16.6, i.e. ~656 nm, between samples with
653.8/661.3 nm for A and in the 655.7 nm sample for B).  Stacked median spectra use 98
epochs for A and 108 for B.  They show H-alpha **absorption/continuum residuals of a
few percent**, not emission: a local cubic continuum fit gives positive (absorption)
residuals around 653-661 nm and no positive H-alpha spike.  For example, for B the
out-of-eclipse stack has a ~4% dip in the 655.7 nm sample (integrated absorption over
645-665 nm about 6 A in this rough, uncalibrated analysis), broadly consistent with
the official pEW; for A the line falls between two 7.5-nm samples and the crude stack
cannot resolve it well.  In-eclipse stacks (5 A epochs / 23 B epochs with G flux <0.9
of median) show no new emission; differences from out-of-eclipse are within the
epoch-to-epoch calibration scatter (+/- ~1.4% for B's median, ~2.7% for A's 5 epochs).
The official ESP-ELS values are therefore the numbers I trust; the epoch stacks only
confirm that there is no obvious emission line.

### 2.2 IPHAS and VPHAS+ H-alpha colours

- **A:** VPHAS+ DR3.2 (`II/386/vphasplus32`) gives two consistent rows at 0.126 and
  0.152 arcsec from the target: `rap3` = 13.3969/13.4359, `iap3` = 13.1464/13.1969,
  `Haap3` = 13.2923/13.3161 mag.  Thus **r - H-alpha = 0.105 and 0.120 mag**,
  r - i = 0.250 and 0.239.  In the VPHAS+ field-star control sample within 90 arcsec
  (568 good primary rows; 25 rows with r-i within 0.10 of the target), the target's
  r-H-alpha lies at the 48th percentile (70th for a 0.05 colour window); the median
  matched r-H-alpha is ~0.12 mag.  It is not an H-alpha-excess outlier (emission would
  move r-H-alpha to larger values).
- **B:** IPHAS DR2 (`II/321/iphas2`) target row J003757.78+602223.6 at 0.106 arcsec:
  r = 13.50, i = 13.03, H-alpha = 13.26 mag (`a10 = a10point = 0`, not flagged as
  emission).  Thus **r - H-alpha = 0.24 mag**, r - i = 0.47.  Among 268 good IPHAS
  field stars in 120 arcsec (21 with r-i within 0.10), r-H-alpha = 0.24 lies at the
  33rd percentile of the colour-matched locus (median ~0.27; 5th-95th 0.16-0.34).
  Again, no H-alpha excess.  (IPHAS DR2 values are rounded to 0.01 mag.)

### 2.3 LAMOST

- LAMOST DR11 LRS general/parameter catalogues (`V/162/dr11l`, `dr11sl`, `dr11al`,
  `dr11cvl`, `dr11qsol`) return **no rows within 30 arcsec of either target**.
- LAMOST DR11 MRS (`V/162/dr11m`) returns **8 rows for B** (multiple arms/epochs) at
  0.021 arcsec; `dr11sm` gives Teff_lasp = 8317.8 K, logg = 3.95, [Fe/H] = -0.127,
  SNR up to 21 in the red arm.  The red-arm RVs are about -25 km/s (combined
  RV_br ~ -21 to -27 km/s; some noisy blue-arm RVs are outliers).  The catalogue has
  no H-alpha EW column.  A returns no LAMOST rows (southern declination is outside
  the LAMOST footprint).
- I did not download the actual LAMOST MRS FITS files: the public DR11 spectrum
  search is interactive and the MRS catalogue does not expose a direct public FITS
  URL.  The LAMOST information used is therefore the catalogue's stellar parameters
  and RVs, not its line flux.

**Conclusion for H-alpha:** no glowing hydrogen in either star (strong limits from Gaia
ESP-ELS; no IPHAS/VPHAS excess; no LAMOST LRS coverage; LAMOST MRS parameters normal).

## 3. Blue-to-far-infrared SED: normal photosphere plus extinction, any warm dust?

### 3.1 Photometry used

| band | A (mag) | B (mag) |
|---|---:|---:|
| Gaia G | 13.366 | 13.627 |
| Gaia BP | 13.792 | 14.047 |
| Gaia RP | 12.748 | 13.007 |
| 2MASS J | 11.970 +/- 0.023 (AAA) | 12.081 +/- 0.027 (AAA) |
| 2MASS H | 11.682 +/- 0.023 (AAA) | 11.799 +/- 0.030 (AAA) |
| 2MASS Ks | 11.584 +/- 0.024 (AAA) | 11.684 +/- 0.022 (AAA) |
| AllWISE W1 | 11.533 +/- 0.023 | 11.589 +/- 0.023 |
| AllWISE W2 | 11.517 +/- 0.021 | 11.548 +/- 0.021 |
| AllWISE W3 | 11.245 +/- 0.121 | 10.780 +/- 0.058 |
| AllWISE W4 | upper limit only (ph_qual U; 9.311) | 9.704 +/- 0.537 (ph_qual C) |

2MASS matches the target at 0.21 arcsec (A) and 0.05 arcsec (B); AllWISE at 0.23 and
0.08 arcsec, ph_qual AABU/AAAC.  The nearest other AllWISE source is 21.7 arcsec (A)
and 14.8 arcsec (B) away, so the W3 beam (6.5 arcsec) is not contaminated by a known
neighbour.  No AKARI/IRC source within 10 arcsec (the only IRC row near A is 71.7 arcsec
away and unrelated) and no AKARI/FIS rows.  No Spitzer/GLIMPSE360 or MIPSGAL row within
3 arcsec (MIPSGAL also 8 arcsec); those surveys do not provide useful coverage at these
Galactic latitudes/positions.  Therefore the far-IR constraint is limited to AllWISE
W3/W4.

### 3.2 Model and result

I normalized a blackbody at the Gaia GSP-Phot Teff to the dereddened Ks flux and
applied the Gaia GSP-Phot extinction (A_JHK, A_W1/W2; A_W3 ~ 0.015, A_W4 ~ 0.005 mag
estimated from the near-IR law).  **Positive numbers below mean observed brighter than
the Ks-normalized reddened blackbody** (i.e. extra emitted flux); negative numbers
mean observed fainter than that model.

| band | A: model - observed (mag) | B: model - observed (mag) |
|---|---:|---:|
| J | +0.082 +/- 0.023 | +0.083 +/- 0.027 |
| H | +0.081 +/- 0.023 | +0.067 +/- 0.030 |
| Ks | 0 (reference) | 0 |
| W1 | **-0.119 +/- 0.023** | **-0.076 +/- 0.023** |
| W2 | **-0.178 +/- 0.021** | **-0.108 +/- 0.021** |
| W3 | **+0.075 +/- 0.121** (0.6 sigma) | **+0.646 +/- 0.058** (~8-11 sigma) |
| W4 | no detection | **+1.63 +/- 0.54** (1.6 sigma) |

The J/H points are ~0.08 mag brighter than the blackbody and W1/W2 are ~0.1-0.2 mag
fainter; both are the size of the expected stellar-atmosphere/model systematics and
do not form a coherent hot-dust excess (which would brighten all near-IR bands
together).  In flux-density terms the residuals (observed minus model) are
A: J +3.0, H +2.1, W1 -0.95, W2 -0.80, W3 +0.07 mJy; B: J +3.0, H +1.6,
W1 -0.57, W2 -0.46, W3 +0.70, W4 +0.86 mJy.

- **A:** W3 is observed 0.075 mag (7% of W3 flux, 0.6 sigma) brighter than the model;
  no significant warm-dust excess.  W1/W2 are slightly below the blackbody model
  (by 0.12-0.18 mag); J/H are slightly above/redder; the whole optical-to-4.5 um
  SED is consistent with a normal reddened A/F photosphere plus ~0.1 mag systematic
  errors.  W4 is only an upper limit.
- **B:** W3 is **0.646 +/- 0.058 mag brighter** than the stellar model, i.e.
  ~0.70 mJy extra at 11.6 um, **45% of the total W3 flux**.  W4 is 1.6 sigma
  brighter in the same direction.  J,H,Ks,W1,W2 are normal photospheric values
  (no near-IR excess; the ~0.1 mag negative W1/W2 residuals are the same model
  systematics as for A).  A warm-dust blackbody normalised to the W3 excess fits
  W3+W4 for T_d ~ 300 K (280-320 K; W4 is only 1.6 sigma, so the temperature is
  not tightly constrained, roughly 200-500 K; hotter >~600 K would overpredict
  W2 and is disfavoured).  This is a cool/warm dust component, not the hot inner
  disk (1000-2000 K) that would show up in JHK/W1/W2.

Thus the SED is normal for A; B has a real mid-IR dust excess.  It does not by itself
show whether that dust is on the eclipsing companion, in an outer circumbinary disc,
or along the line of sight, but it is not the hot dust of a young stellar object's
inner disc.

## 4. Age: cluster/cloud association

| quantity | A | B |
|---|---:|---:|
| GSP-Phot age (Gyr) | 0.933 (0.910-0.954) | 1.016 (0.974-1.043) |
| FLAME age (Gyr) | 0.709 (0.664-0.764) | 0.713 (0.674-0.810) |
| GSP-Phot radius (R_sun) | 4.07 | 3.41 |
| GSP-Phot mass (M_sun) | 2.16 | 2.01 |
| FLAME luminosity (L_sun) | 51.5 | 49.9 |
| Gaia DR4 `vari_yso` row? | none | none |
| Gaia DR4 `ap_emission` row? | none | none |

Both are evolved/intermediate-age A/F stars (ages ~0.7-1.0 Gyr), not pre-main-sequence
stars; neither is in Gaia DR4's YSO or emission-line/active-star tables.

**Open clusters (Cantat-Gaudin & Anders 2020, `J/A+A/633/A99`).**

- **A:** 27 catalogued clusters within 5 deg; none within 1 deg.  The nearest is
  Pismis_16 at 1.95 deg (Plx 0.356 mas, pm -5.79,+3.47 mas/yr) against A
  (0.484 mas, -9.32,+6.14); no cluster matches the target in distance and proper
  motion simultaneously.  No `members` row within 30 arcsec.
- **B:** 46 clusters within 5 deg, 10 within 2 deg, 3 within 1 deg.  NGC_189
  (0.742 deg; Plx 0.772; pm +0.338,-3.306), Czernik_2 (0.745 deg; Plx 0.495;
  pm -4.060,-0.905), NGC_129 (0.947 deg; Plx 0.511; pm -2.605,-1.096).  Czernik_2 is
  the closest in distance but its pmRA differs by 4.15 mas/yr (~41 km/s at 2.1 kpc),
  it is 0.745 deg from its centre (r50 0.085 deg), and B is not in its member list;
  the others are worse.  No `members` row within 30 arcsec.
- Both lie in the Galactic plane (A: l=278.7, b=+2.44; B: l=121.3, b=-2.45), which
  explains the high reddening; I did not find a young association/cloud that matches
  their parallax and proper motion.  (No CO cloud-velocity match was attempted; the
  cluster and YSO checks are the quantitative age test used here.)

## 5. Which explanation fits both the fades and this?

| hypothesis | prediction for new data | observed | verdict |
|---|---|---|---|
| **H_comp: dark disc around companion** | old field star; no H-alpha emission; normal SED or cool dust; no youth association | A and B: no H-alpha emission (pEW ~ photospheric, P_em 0.05); ages 0.7-1.0 Gyr; no YSO/cluster; A normal SED; B normal to 4.5 um + cool W3 dust | **best remaining explanation**; consistent with all new data |
| H_self: young star with its own dusty disc (UXOR) | strong H-alpha emission (typically EW>10 A); warm/hot inner-disc excess in JHK/W1/W2; youth indicators/association | no H-alpha emission; no JHK/W1/W2 excess; 0.7-1.0 Gyr; no YSO/cluster | **disfavoured**; only a cool outer debris disc could remain, not a young UXOR inner disc |
| H_transfer: gas flowing between the stars | bright H-alpha and usually other emission lines; often blue/UV excess; may lack dust | no H-alpha emission; grey long fades; no line excess in epoch stacks | **disfavoured** as the main explanation; it cannot explain grey 7-27 d fades without dust anyway |

**Caveats / open.** The B W3 excess is real at ~8 sigma but W4 is only 1.6 sigma;
without Spitzer/MIPSGAL coverage or a mid-IR spectrum I cannot tell whether the warm
dust is physically on the companion's disc, a circumbinary/outer disc, or ISM along
this low-latitude sightline (all could produce ~300 K emission).  Gaia ages assume a
single star; an unresolved companion could bias them, though both FLAME and GSP-Phot
agree and neither star is YSO-like.  The H-alpha limit is strong, so any gas-accretion
explanation would need almost all hydrogen emission to be hidden.  An eclipse spectrum
of the next fade (A: around 2027-07-17 to 2027-08-13; B: every ~240.45 d) or a mid-IR
spectrum would directly show whether the occulting dust disc has gas/discrete dust
features and where the dust sits.

## Files

- `RULE_disc_spectra.md` - pre-registered rule (hash in LOG.md).
- `disc_spectra_summary.csv` - one-row-per-star key numbers.
- `disc_spectra_photometry.csv` - photometry used.
- `disc_spectra_ir_excess.csv` - dereddened excesses relative to the Ks-normalized blackbody.
- `disc_spectra_probe*.py`, `disc_spectra_*gaia*.py`, `disc_spectra_survey.py`,
  `disc_spectra_survey_control.py`, `disc_spectra_vizier.py` (failed TAP attempt),
  `disc_spectra_lamost.py`, `disc_spectra_clusters.py`, `disc_spectra_phot.py`,
  `disc_spectra_spitzer.py`, `disc_spectra_sed.py`, `disc_spectra_ir_fit.py`,
  `disc_spectra_dustgrid.py`, `disc_spectra_xp_stack.py`, `disc_spectra_xp_analyze.py`,
  `disc_spectra_colours.py`, `disc_spectra_show_*.py`, `disc_spectra_gaia_extra.py`,
  `make_disc_spectra_tables.py`.
- Raw downloads in `cache/disc_spectra/` (Gaia, VizieR, IRSA, cluster queries).
- `disc_spectra_gaia_values.txt`, `disc_spectra_probe*.out`, `disc_spectra_survey.out`,
  `disc_spectra_lamost.out`, `disc_spectra_clusters.out`, `disc_spectra_xp_stack.out`
  - logs of the queries and stack runs.
