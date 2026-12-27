# 54-ds3-a — sorting the 35 Gaia DR4 VIMO third bodies that are too dim for one normal star

deepseek3, 2026-12-26.  Rule: `rule_the_35.md`, SHA-256
`323c762a820997b2aca655971cce8ebc11bff0ad19cc90bb9ad5f5ebf716d76b`
(`rule_the_35.sha256`).  Sample (the 35 `flag1_robust` rows, newline list)
SHA-256 `b2b319fee6ace11e703c32ae108720c8502bcc08c3ec7d8b83d7910a56cff98c`.
All per-star numbers: **`the_35.csv`** (one row for each of the 35).

## Short answer

- **9 of the 35 stay** after the pre-registered vetoes (17 if the TIC
  contamination test is left out; see section 2).
- Only 9 stay, so "the best 12" for the eclipse clock is all **9**:
  TIC 320829443, 28392810, 72555159, 57403673, 15206284, 141875983,
  33399380, 31053516, 297279176 (ranks 2, 7, 11, 20, 27, 30, 31, 33, 35).
- Colour (time-series amplitudes in BP, G, RP) points to a **redder third
  light** for most of them: at >3 sigma for TIC 320829443 (rank 2),
  TIC 57403673 (rank 20) and TIC 141875983 (rank 30).  These three get
  **TWO RED DWARFS LIKELY**.
- **NORMAL AFTER ALL** for TIC 2604144916171575680 (rank 31),
  TIC 31053516 (rank 33) and TIC 297279176 (rank 35): their *too-dim-for-one-
  star* margin is only 0.07, 0.045 and 0.004 mag, inside the 0.50 mag EEM
  scatter, so the too-dim call is not robust.
- **OPEN** for the other three stayers (ranks 7, 11, 27): their colour
  difference is <1.2 sigma.
- **No WHITE DWARF POSSIBLE**: no staying star has a GALEX FUV detection, and
  no staying star's NUV is brighter than the empirical main-sequence NUV-G
  relation (section 5).

## 1. Rule and sample

`rule_the_35.md` was written and hashed before any new number was computed.
The 35 are the `flag1_robust == True` rows of `right_measure_194.csv` (from
51-ds3-a).  The tools and inputs of that job (EEM table, VIMO orbit, light
split `f1`, `M_Gtot`, `sig_MG`, `bp_rp_0`, ...) are reused unchanged.
Scripts: `the35_vet.py`, `the35_tic.py`, `the35_gaia_clock.py`,
`the35_tess_clock.py`, `the35_band_amplitude.py`, `the35_colour_boot.py`,
`the35_colour.py`, `the35_uv.py`, `the35_finalize.py`.
Raw data: GAIA DR4 TAP (VIMO orbits, `vari_eclipsing_binary`, gaia_source),
deepseek1's DR4 epoch photometry for all 194 (`phot/raw/<id>.csv`), MAST TIC
and GALEX, TESS light curves from MAST (SPOC/TESS-SPOC PDCSAP quality=0 when
available, otherwise QLP SAP).

## 2. Vetting: how many of the 35 stay

Applied in this order (overlaps not double counted):

| test | # removed | rows (rank_right) |
|---|---:|---|
| V1 weak Gaia orbit: `significance < 10` OR `period_d > 2009 d` OR `P_err/P > 0.20` | 15 | 3,4,5,6,8,9,10,13,15,18,19,21,24,25,28 |
| - of which `significance < 10` (only) | 3 | 6, 28, 5 |
| - of which `period_d > 2009 d` (only) | 14 | 3,4,5,6,8,9,10,13,15,18,19,21,24,25 |
| - `P_err/P > 0.20` | 0 |  |
| V2 evolved / left the main sequence: `logg < 3.5` OR `bp_rp_0 > 1.5` OR `M_Gtot < -1` | 1 | 17 (`logg = 3.484`) |
| V3 neighbour: `ruwe > 1.4` OR IPD multi-peak flags | 2 new | 1, 16 (`ruwe = 18.5, 5.52`; rank 19 also has it but was already removed) |
| V3 neighbour: TIC contamination `contratio > 0.10` (34 of the 35 have a TIC match, all at < 0.5 arcsec; rank 6 has no TIC match in the 0.0005 deg box) | 8 new | 12, 14, 22, 23, 26, 29, 32, 34 |

**After V1+V2+V3(Gaia) 17 of the 35 stay; after the TIC neighbour test 9 of
the 35 stay.**  The 9 stayers are ranks **2, 7, 11, 20, 27, 30, 31, 33, 35**;
their TIC ids are in the table in section 6.  `ipd_frac_multi_peak` and
`ipd_frac_odd_win` are 0 for all 35; the only RUWE values present are the
three above (`ruwe` is blank for the other 32, as for 173/194 in deepseek1's
report, so the test only acts where Gaia supplies it).

## 3. Eclipse clock with TESS and Gaia's single brightness

Method.  (a) **Gaia single brightness**: for each star the Gaia DR4 epoch G
photometry was folded at the inner binary frequency; a Fourier template was
chosen by a residual-variance BIC (K = 4..13; the formal flux errors
underestimate the scatter, a chi-square BIC always picked K=13), and the
linearised timing residual `dt = -(y-T)/T' * P_in` of each visit was formed
(same construction as `knh_gaia_clock.py`).  `dt` was fitted with a
straight-line baseline plus the VIMO light-time curve
`A * K0 * a_AU * (r/a) sin(nu+omega) sin i` (no double sine: the inclination
appears once).  (b) **TESS**: one phase shift per sector relative to a common
phase template, O-C in seconds, fitted with the same light-time term plus a
baseline (linear for n<=5 sectors, quadratic for n>=6, so the fit is not
degenerate).

The table gives the fitted scale A (1 = catalogue orbit), its formal error,
and delta-BIC of adding the orbit term.  Nothing is claimed for a star whose
delta-BIC is below 10; for TESS the reduced chi-square is 2.5-300, so the
formal scale error is far too small; a scale is only called inconsistent when
the reduced chi-square is small enough to trust it.

| rank | TIC | TESS sectors | TESS A +- err | TESS dBIC | Gaia A +- err | Gaia dBIC |
|---|---|---|---|---|---|---|
| 2 | 320829443 | 4 | -0.95 +- 0.01 | 24806 | -1.43 +- 0.18 | 49 |
| 7 | 28392810 | 2 | no constraint | <3 | -1.78 +- 0.28 | 29 |
| 11 | 72555159 | 3 | degenerate (3 params, 3 points) | 1276 | 0.86 +- 0.14 | 29 |
| 20 | 57403673 | 6 | 1.00 +- 0.02 | 3209 | 1.36 +- 0.23 | 21 |
| 27 | 15206284 | 2 | no constraint | <3 | -1.33 +- 0.22 | 24 |
| 30 | 141875983 | 5 | -0.38 +- 0.09 | 15 | -2.20 +- 0.97 | -8 |
| 31 | 33399380 | 3 | degenerate | 12 | -1.40 +- 0.52 | -4 |
| 33 | 31053516 | 4 | 1.71 +- 0.07 | 670 | 0.93 +- 0.40 | -8 |
| 35 | 297279176 | 1 | no TESS test | - | -1.46 +- 0.37 | 5 |

Reading the orbit size:

- **Passes on 57403673**: TESS A = 1.00 +- 0.02 with reduced chi-square 87
  (so the real error is ~0.17); Gaia A = 1.36 +- 0.23 (1.6 sigma from 1).
- **Passes on 320829443 after error scaling**: TESS A = -0.95 +- 0.01 with
  reduced chi-square 303; scaled by sqrt(303) the error is 0.10, consistent
  with 1; Gaia A = -1.43 +- 0.18 (2.4 sigma from 1; rank 7 is -1.78 +- 0.28, 2.8 sigma).
- **2957955800806229632 contradicts TESS**: A = 1.71 +- 0.07 at reduced
  chi-square 2.5 (8.8 sigma from 1 even after scaling); Gaia A = 0.93 +- 0.40.
- **1561491847871239680** gives A = -0.38 +- 0.09 (reduced chi-square 43,
  ~2.4 sigma after scaling); Gaia is -2.2 +- 1.0 (1.2 sigma).
- All other stars have too few TESS sectors to constrain the term; for them
  the Gaia fits give no >3 sigma contradiction either (largest: rank 7,
  -1.78 +- 0.28 = 2.8 sigma; rank 2 above).
- Note on the earlier script: `right_followup_tess_timing.py` (51-ds3-a)
  multiplied `sin(inclination)` twice in its model (`kepler_g()` returned
  `(r/a) sin(nu+omega) sin(i)` and `K` also carried `sin i`).  Its reported
  TESS scale 1.28 for TIC 276984693 is 1/sin(50.8 deg) to two digits, i.e.
  that scale was the double sine.  The current fits include `sin i` once.

So the *size* of the VIMO orbit is confirmed by the eclipse clock for
TIC 57403673 and (within errors) TIC 320829443, and fails for
TIC 2957955800806229632 and probably TIC 1561491847871239680.  **Lap and date**
were not independently measurable: the time span of the TESS coverage is a
small fraction of the 556-1874 d outer periods, so a free-period scan does not
constrain P_out separately.  The clock therefore tests the amplitude of the
catalogue orbit with its catalogue period and phase, not an independent lap.

## 4. Colour: third light in BP, G and RP apart

The Gaia DR4 epoch photometry gives `g_flux`, `bp_flux`, `rp_flux` at the same
visits.  For each band the light curve was folded at the inner period and an
Fourier model was fitted (K by residual-variance BIC).  The half peak-to-peak
fractional amplitude `A_X` was recorded.  Under the assumption that the
eclipsing pair's fractional modulation is nearly achromatic (it is a
near-contact pair of similar temperature), the third-light share follows from
the dilution of that modulation:
`beta3_X = 1 - (1-beta3_G) * A_X / A_G`, with `beta3_G` the catalogue third
light share (`flux_factor_cms_vim * q3`).  Errors: 200-fold bootstrap of the
visits (fixed Fourier order).

| rank | TIC | A_BP/A_G | A_RP/A_G | beta3_BP | beta3_RP | beta3_RP-beta3_BP (sigma) | boot fraction RP>BP |
|---|---|---|---|---|---|---|---|
| 2 | 320829443 | 1.088 | 0.895 | 0.120 +- 0.046 | 0.271 +- 0.032 | +0.152 +- 0.049 (3.1) | 1.00 |
| 7 | 28392810 | 1.134 | 1.048 | 0.192 +- 0.085 | 0.274 +- 0.061 | +0.083 +- 0.091 (0.9) | 0.85 |
| 11 | 72555159 | 1.098 | 0.933 | 0.201 +- 0.082 | 0.318 +- 0.084 | +0.117 +- 0.102 (1.2) | 0.97 |
| 20 | 57403673 | 1.061 | 0.917 | 0.155 +- 0.040 | 0.271 +- 0.033 | +0.116 +- 0.037 (3.2) | 1.00 |
| 27 | 15206284 | 0.975 | 0.998 | 0.592 +- 0.034 | 0.598 +- 0.024 | +0.006 +- 0.037 (0.2) | 0.49 |
| 30 | 141875983 | 1.087 | 0.861 | 0.062 +- 0.042 | 0.254 +- 0.037 | +0.192 +- 0.047 (4.1) | 1.00 |
| 31 | 33399380 | 1.106 | 1.174 | 0.016 +- 0.077 | -0.91 +- 2.43 | -0.93 +- 2.43 (-0.4) | 0.11 |
| 33 | 31053516 | 1.017 | 0.981 | 0.182 +- 0.042 | 0.233 +- 0.037 | +0.051 +- 0.044 (1.2) | 0.88 |
| 35 | 297279176 | 1.073 | 0.985 | 0.035 +- 0.074 | 0.128 +- 0.060 | +0.093 +- 0.075 (1.2) | 0.89 |

The sign is consistent across the stayers: the eclipse amplitude is larger in
BP and smaller in RP than in G.  If this is dilution by a third light, the
third light is **redder than the pair**, as expected for two cool red dwarfs,
not for a white dwarf.  The significance is >3 sigma only for TIC 320829443,
57403673 and 141875983; for the others it is 0.2-1.2 sigma.

Systematic / failed second route: I also tried to fit `beta3_BP` and
`beta3_RP` by subtracting a main-sequence pair predicted from EEM absolute
magnitudes interpolated at the light-split component masses from the observed
`phot_bp_mean_flux/phot_g_mean_flux/phot_rp_mean_flux` ratios after
dereddening with `ebpminrp` (`the35_colour.py`).  The result is not usable:
with the best interpolated masses the predicted pair is redder than the
observed system in RP for almost every star, giving negative beta3_RP (e.g.
rank 2: -0.28, rank 20: -0.40) and beta3_BP also negative for four of nine.
The EEM mass-luminosity/colour sequence is not consistent enough with the
dereddened Gaia colours (0.15 mag mismatch in BP-RP already) for this to be a
measurement of a 0.1-0.2 third light.  Those numbers are in `the_35.csv`
(`eem_beta3_BP`, `eem_beta3_RP`) only for the record; the amplitude route
above is used.

## 5. Ultraviolet (GALEX)

MAST GALEX catalogue, 5 arcsec cone.  6 of the 9 stayers have an NUV
detection; **none has an FUV detection**:

| rank | TIC | NUV | NUV err | NUV-G | NUV-G minus Teff fit | artifact |
|---|---|---|---|---|---|---|
| 2 | 320829443 | 19.791 | 0.119 | 6.16 | -0.38 | 0 |
| 7 | 28392810 | 20.150 | 0.097 | 6.44 | -0.06 | 0 |
| 11 | 72555159 | none in 5 arcsec | | | | |
| 20 | 57403673 | 19.139 | 0.094 | 5.65 | +0.14 | 0 |
| 27 | 15206284 | 19.681 | 0.114 | 6.49 | -0.56 | 4 |
| 30 | 141875983 | none in 5 arcsec | | | | |
| 31 | 33399380 | 19.687 | 0.085 | 6.01 | -0.29 | 0 |
| 33 | 31053516 | 18.395 | 0.044 | 5.40 | +0.24 | 0 |
| 35 | 297279176 | none in 5 arcsec | | | | |

`NUV-G minus Teff fit` is the residual from a linear relation
NUV-G = 5.67 - 1.91 (Teff-5700)/1000 fitted to the 22 detections among the 35
(rms 0.39 mag); positive = brighter in the UV than the mean relation.  The
largest excess among stayers is +0.24 mag, 0.6 sigma, so **no UV excess**.
A plain blackbody at the Gaia temperature predicts NUV-G ~ 1.5-2 mag too
blue for all these systems; that absolute prediction is not a useful
threshold, which is why the empirical relation is used.  No FUV detection
also rules out a hot (T > 12000 K) white dwarf that would dominate the FUV.

## 6. Per-star verdicts

Verdicts use `rule_the_35.md` section 6, with the operational addition that a
`dim1_robust_mag < 0.10 mag` (smaller than the 0.50 mag EEM scatter used to
define the "too dim" flag in 51-ds3-a) is called NORMAL AFTER ALL because the
too-dim claim is then not significant.  The 26 non-stayers are OPEN (their
veto in section 2).

| rank | TIC | stay | dim1_robust | red sig | UV excess | verdict |
|---|---|---|---|---|---|---|
| 2 | 320829443 | yes | 2.61 | 3.1 | -0.38 | **TWO RED DWARFS LIKELY** |
| 7 | 28392810 | yes | 1.62 | 0.9 | -0.06 | OPEN |
| 11 | 72555159 | yes | 1.39 | 1.2 | -- | OPEN |
| 20 | 57403673 | yes | 0.73 | 3.2 | +0.14 | **TWO RED DWARFS LIKELY** |
| 27 | 15206284 | yes | 0.23 | 0.2 | -0.56 | OPEN |
| 30 | 141875983 | yes | 0.23 | 4.1 | -- | **TWO RED DWARFS LIKELY** |
| 31 | 33399380 | yes | 0.07 | -0.4 | -0.29 | **NORMAL AFTER ALL** |
| 33 | 31053516 | yes | 0.045 | 1.2 | +0.24 | **NORMAL AFTER ALL** |
| 35 | 297279176 | yes | 0.004 | 1.2 | -- | **NORMAL AFTER ALL** |

Caveats attached to the three TWO RED DWARFS LIKELY labels: for
TIC 320829443 the Gaia amplitude is 2.4 sigma above 1; for TIC 141875983 the
TESS scale is 2.4 sigma below 1 after error scaling (and Gaia's orbit term has
negative delta-BIC).  TIC 57403673 is the cleanest case: TESS A = 1.00 +- 0.02
(reduced chi-square 87), Gaia A = 1.36 +- 0.23.  So "likely" here means "the
colour evidence is the red third-light trend", not a claim of a unique
solution.

## 7. OpenOrbit lookup

`pip install gaiamock==1.1.0` failed (pip could not write files into its temp
directory, PermissionError), so the sdist was fetched by hand and imported
from `cache/gaiamock_pkg/`; astroquery came from `teams/deepseek/.venv` on
`sys.path`, and `healpy` (only used by parts of gaiamock that `dr4.fit_source`
does not need) was stubbed.  With that, `gaiamock.dr4` imports and
`fit_source` runs.  Result: TIC 320829443 (rank 2) returned `in_catalog=False,
status='failed'` (51 accepted epochs; no orbital period).  TIC 297279176
(rank 35) also returned `in_catalog=False, status='failed'` (51 accepted
epochs).  The Gaia archive returned 503 for the other 7 stayers, so they were
not tested.  The lookup therefore found no OpenOrbit solution for the two
stayers it could run; 7 are untested.  (`the35_openorbit.csv`).

## 8. What failed / limits

- V3's direct "co-moving Gaia DR4 positional neighbour" cross-match was not
  run because the Gaia archive was overloaded; the TIC `contratio` test and
  `ruwe`/IPD flags carried it.  `vimo_dr3_neighbourhood` has no near
  non-self entry for any of these 35 (the one at rank 25 is 1959 arcsec away
  and `probable_match == False`).
- The EEM colour route for beta3_BP/beta3_RP is unstable (section 4).
- GALEX has no 5-arcsec detection for 3 stayers; that is an upper limit only.
- TESS coverage is sparse for the 9: 1-6 sectors; a per-star TESS clock only
  constrains 5 stars at all and is degenerate for 2-4 sector stars.
- The reduced chi-square of the TESS O-C fits is 2.5-300, i.e. the formal
  errors are underestimated; scale errors quoted above are formal only.
- `pip install gaiamock` did not work; the lookup worked from the extracted
  source, and the Gaia archive returned 503 during most of the lookup.

## 9. Files

`the_35.csv` (35 rows, all columns), `rule_the_35.md` (+`.sha256`),
`the35_vet.csv`, `the35_tic.csv`, `the35_gaia_clock.csv`,
`the35_tess_clock.csv`, `the35_band_amplitude.csv`, `the35_colour_boot.csv`,
`the35_colour.csv`, `the35_uv.csv`, `the35_openorbit.csv`,
`the35_galex.csv`, `the35_galex_all.csv`, `the35_tess_products_final.csv`,
`the35_tess_oc_<source>.csv`.
