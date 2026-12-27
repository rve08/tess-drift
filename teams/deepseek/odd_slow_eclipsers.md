# 68-ds-a: odd slow eclipsers hidden behind a false Gaia EB lap

deepseek, 2026-12-26.  Owners: deepseek.  Rule fixed and hashed before the sample or any TESS
light curve was opened: `rule_odd_slow_eclipsers.md`
(sha256 `d3afb253b4401d5f8aa18582d72a8f2bb457dbd8de2b5120ffd917cdafe88188`); addendum 1
(units / geometry / S4 coverage) `rule_odd_slow_eclipsers_addendum.md`
(`194ebb457f2a3e79904838538cfbdf43e14615923c9257f036d83be57107f3ed`); addendum 2 (uniform SAP
post-check and inclination-error check) `rule_odd_slow_eclipsers_addendum2.md`
(`b820ac8db6c699cf0ee99e6904448e0cfaa20c9ed8c9d4bc0c3489caeeb9e9f7`).  The sample and its
order did not change after the rule was hashed.

## Answer in one paragraph

I took the 300 highest-`g_skewness` eligible "other"-lap Gaia DR4 eclipsing-binary + NSS sources
with 15-700 d slow laps and G<13. TESS light curves exist for 297 of the 300; **114 really do
eclipse on the Gaia slow lap** (95 repeat in >=2 cycles, 109 match a Gaia conjunction within
2 errors; 19 match only by the Gaia date). **After the checks no star survives as a confident
"what normal stars can't do" object.** S1 (eclipse too long for the stars' weight): 0 of 114.
S2 (heavy companion, no secondary where one must be): one weak lead, **TIC 76764109** (P=45.56 d;
M1=1.52, M2=1.24 Suns from `nss_masses`; no secondary at 0.03% although the nominal orbit says
the sum of radii is 2.8 times the projected separation), but its Gaia inclination error is
8.2 deg, so a missing secondary is not geometrically guaranteed. S3 (brightening at the other
conjunction): the one hit, TIC 258973039, disappears on raw SAP flux (z=12.5 -> 4.7) and is
**retracted**. S4 (dips changing from lap to lap): 70 literal flags (65 on uniform SAP); 55 of
the 58 flagged with >=2 measured events have eclipse-centre shifts >0.1 d, and **none** has a
clean depth change after centring - S4 is dominated by timing drift and by QLP's flux-column
mix (`KSPSAP_FLUX` in old sectors vs `DET_FLUX` in new ones), not by changing depths. Four
timing-drift leads (TIC 150398573, 43823321, 380501281, and TIC 76764109's missing secondary)
are the best five table below.  Pixel checks put every primary dip on the target (difference-
image centroid 0.6-7.2 arcsec = 0.03-0.34 px from the target).

## 1. Sample (frozen before TESS)

* Universe: the 13,842 rows with `row_class == "other"` in
  `cache/wrong_laps/slow_rows_all_g145.csv` (65-ds-a).
* Filters: 15 <= P_slow <= 700 d, `g_median < 13`, and near side-on or with speeds
  (`inclination >= 60` or `rv_n_obs_primary/secondary >= 1` or SB/ScanAngle type): 2,017 stars.
* Excluded any source already treated: union of `source_id`/`gaia_dr4` columns of the
  top-level `teams/deepseek/*.csv` tables (4,407 ids) and TIC columns (2,979 TICs, including
  `teams/deepseek4/full_check.csv`) -> 1,570 eligible.
* Ranked by `g_skewness` descending (ties: |cos i| ascending, RV n descending, P ascending,
  source_id) and took the top 300 after TIC matching.  (TIC match: MAST TIC within 21.6 arcsec
  and |Tmag - G| < 1.7 mag, nearest; all 300 matched, typical offset <0.2 arcsec.)
* Selection is saved in `cache/odd_slow/odd_slow_sample300.csv`; pre-TIC eligible list in
  `cache/odd_slow/eligible_pre_tics_coords.csv`.

## 2. TESS light and detection

Policy is 65-ds-a addendum 2: one best product per (TIC, sector), SPOC > TESS-SPOC > QLP;
QUALITY=0; PDCSAP_FLUX for SPOC/TESS-SPOC; QLP uses DET_FLUX > KSPSAP_FLUX > SAP_FLUX and the
shared `true_time` repair; per-sector median normalisation; positive outliers `>max(0.05,8
sigma)` dropped, negative dips kept.  Downloads: 3 threads; 940 files for the top 150 first
(per the "stop after 150" rule), then the rest because the automatic first-batch checks flagged
S2/S3/S4.  Final: 1,785 chosen files, 297/300 TICs with usable light (no light: TIC 65516946,
371073500, 157409853).

At `P_slow` the 200-bin box statistic is `z = -mean*sqrt(n)/robust_sigma`; significant =
`z>=20` and depth >= 0.20 Gaia EB depth (or 0.5% if that is missing).  Slow present =
significant with >=2 distinct cycles, or a significant dip whose phase is within 2 `sigma_t`
of a Gaia conjunction (same `t_periastron/omega/e` geometry), `sigma_t = sqrt(tperi_err^2 +
(N*period_err)^2)`, minimum 1% of P.  The `P_eb` fold is the fast control (present if
significant with >=3 cycles).

| status | n |
|---|---:|
| confirmed slow eclipser | **114** |
| both laps (fast pair present too) | 33 |
| fast only | 19 |
| slow dip only, not dated by Gaia | 4 |
| neither lap | 127 |
| no light | 3 |
| **total** | **300** |

Of the 114 slow: 95 pass `slow_multi`, 109 pass `slow_gaia_date` (107 by dip phase, 43 by an
anchored box at a conjunction, overlapping); 19 are dated only by Gaia.  Median folded depth is 9.4%, median
slow `z` 832, median cycles 4 (max 49), P_slow range 15.1-455.0 d.  The 33 "both laps" are
ordinary triples/inner eclipsers with an unrelated slow NSS orbit and are not counted as false
EB laps (consistent with 65-ds-a sample A/B).

## 3. The "strange" tests, corrected and checked

* **S1 long eclipse / disc: 0.**  With the corrected `a_AU = semi_major_axis_mas/parallax_mas`,
  `R_imp = pi*a_AU*(T14/P)*sqrt((1+e)/(1-e))` (in R_sun), `R_allow=max(2*rad_TIC,
  1.6*(m1+m2)^0.8)`.  Max `R_imp/R_allow=1.31` (TIC 431556839, rank 3); all 114 below the
  S1 threshold of 2.  (The initial a-in-mas bug gave ratios 1/parallax too large; see
  addendum 2.)
* **S2 heavy dark companion: one weak lead, TIC 76764109 (rank 141).**  Primary eclipse is
  solid (SAP fold depth 3.74%, z=321, 5 cycles, phase 0.440).  At the other conjunction the
  best dip in +-2 sigma_t is 0.032% (z=2.27); a much deeper secondary is expected if the
  nominal geometry holds: `M1=1.524, M2=1.242`, `fluxratio=0.283`, `a=0.0846 AU`,
  `e=0.709`, `i=91.67 deg`, `b_other=1.39 R_sun < R1+R2=3.93 R_sun`.  **Caveat:**
  `inclination_error=8.21 deg`; the observed primary eclipse allows |i-90| < 7.3 deg and the
  secondary requires |i-90| < 4.7 deg, so about 65% of orientations consistent with the
  primary should also show a secondary -> lead, not proof.
* **S3 brightening at the other conjunction: one hit, retracted.**  TIC 258973039 (rank 65,
  P=26.517 d) had a positive bump z=12.5, 0.51% on the mixed detrended QLP flux; on raw
  SAP_FLUX the same test is z=4.7, 0.32%, below the pre-fixed z>=10, and its primary fold
  phase shifts to width 16 bins.  A 0.59 Msun companion on a 1.43 Rsun star gives at most
  ~0.02% lensing, far below the claimed bump; the brightening is not robust.  Retracted.
* **S4 changing dips: literal 70 flags (65 on SAP), scrutinised and not counted as strange.**
  The first pass (best box width per cycle) gave 52/62 flags in the top 150 alone because the
  full eclipse is wider than the max-S/N box and cycles cover only part of it.  Addendum 1
  replaced that by a full eclipse window and required 10/10 sub-bins plus edge/continuity
  coverage.  That still gave 70 flags.  Two real artefacts were then found:
  1. **QLP flux-column mix.**  Old QLP sectors have `KSPSAP_FLUX`, new ones have `DET_FLUX`;
     they give different depths.  Example TIC 239574473: KSPSAP sector 55 depth 0.18% vs
     TESS-SPOC sector 82 7.3%, but SAP gives **7.1% and 6.6%**.  TIC 382672776 policy depths
     alternate 0.008/0.20, SAP gives 0.196/0.204/0.235/0.207/0.196; TIC 121310961 SAP gives
     0.104/0.104 vs 0.013/0.106; TIC 400921505 SAP gives 0.093 in the "missing" cycle 162;
     TIC 380501281's second eclipse is 16% on SAP but only 2% in the mixed policy flux.
  2. **Eclipse-time shifts.**  With a fixed window, a drift in eclipse time masquerades as a
     depth change.  TIC 150398573 (TESS-SPOC only, no QLP mix) has primary depth stable
     ~18-22% while its phase moves 0.457 -> 0.442 -> 0.429 -> 0.401 over cycles 82-143
     (1.39 d).  On uniform SAP, 55 of the 58 flagged stars with >=2 measured events have
     per-event eclipse-centre shifts >0.1 d; **none** has shift <=0.1 d and depth range >1.5.
  S4 is therefore a timing-drift/product-effect flag, not evidence of changing eclipse depth.

## 4. Best five with numbers (leads, not discoveries)

All five satisfy the job's "two dips or one dip on Gaia's date within 2 errors" for their slow
eclipse.  Every primary dip is on the target in the pixels.

| # | TIC (rank) | P (d) | What is odd / number | Verdict |
|---|---:|---:|---|---|
| 1 | **76764109** (141) | 45.556 | e=0.709, i=91.67 +/- 8.21, M1=1.524, M2=1.242 Suns, fluxratio 0.283; SAP primary depth 3.74% (z=321, 5 cycles), largest other-conjunction dip 0.032% (z=2.27); nominal b=1.39 vs R1+R2=3.93 R_sun | **S2 lead only** (inclination error 8.2 deg) |
| 2 | **150398573** (42) | 24.399 | e=0.419, i=91.08 +/- 4.49; primary depth 18-22%, phase drifts 0.457 -> 0.401 over 61 cycles = 1.39 d; TESS-SPOC only, so not a QLP flux artefact | timing-drift lead (apsidal/third body), not a depth change |
| 3 | **43823321** (39) | 17.513 | SB2 M1=1.621, M2=1.602 Suns; eclipse phase drifts 0.374 -> 0.343 over cycles 93-238 = 0.54 d; depth ~0.04-0.05 in SAP | timing-drift lead; depth not the anomaly |
| 4 | **380501281** (57) | 36.496 | e=0.034, i=88.45 +/- 6.98; M1=1.590, M2=1.089, fluxratio 0.147; primary phase drifts ~0.55 -> 0.53; SAP shows **two 16-20% eclipses per orbit** (phase ~0.55 and ~0.91-0.93; the second was only 2% in the mixed policy flux) | timing-drift lead; both eclipses present, so not a dark-companion case |
| 5 | **258973039** (65) | 26.517 | e=0.117, i=90.28 +/- 5.69, M1=1.234, M2=0.594, fluxratio 0.043; primary depth 2.35% SAP; positive bump 0.51% z=12.5 on QLP policy but 0.32% z=4.7 on SAP | **S3 retracted**; useful cautionary check |

Two further S4 "changing depth" examples that looked dramatic and are **retracted** by SAP:
TIC 239574473 (rank 128: 0.18% -> 7.3% on mixed QLP, 7.1% -> 6.6% on SAP, both cycles on
target) and TIC 382672776 (rank 217: 0.008/0.20 alternating, 0.196-0.235 on SAP).

## 5. Pixel checks (is the dip on this star?)

* SPOC/TESS-SPOC `MOM_CENTR1/2` in-vs-out median shifts: TIC 76764109 0.15", 150398573 0.07",
  239574473 0.15", 283270571 0.05", 357031563 0.25" (all << 21"/pixel).
* TESScut 13x13 difference-image centroid (1.5-pixel target aperture), primary dip: TIC
  76764109 7.2" (0.34 px), 258973039 2.9", 382672776 2.4", 121310961 3.1", 239574473 0.9" and
  0.6" (sectors 82 and 55), 150398573 1.3", 380501281 1.3".  **All on the target.**  TIC
  258973039's "brightening" centroid was only 16.3" away with low S/N, another reason it is
  not claimed.  TIC 258973039 has a 3.1-mag-brighter star 50" away inside a 3.5-px aperture;
  restricting to the target (1.5 px) moves the primary centroid to 2.9", i.e. the wide-aperture
  offset was the neighbour, not a blend.  TIC 121310961 has a similar-brightness neighbour at
  15.5"; the peak decrement is nevertheless at the target pixel (3.1" offset in a 1.5-px
  aperture).
* TIC radii, masses, Teff, logg are from the MAST TIC match (`sample_gaia.csv`); Gaia
  `nss_masses` (299/300) supplies m1, m2, fluxratio.  TIC radii are present for 112 of the 114
  confirmed slow eclipsers (2 missing; `R_allow` then uses only the mass term).  The giant
  test is automatic via `rad_TIC` and `R_allow`.

## 6. How often does luck do it?

* **Random-period test** (114 slow eclipsers x 100 periods drawn log-uniform 15-700 d, seed
  20261226, same fold test): mean fraction of random periods that pass (z>=20, depth threshold,
  ncyc>=2) is **0.259 per star** (median 0.27); **111/114 stars** have at least one passing
  random period.  Per trial the false rate is ~0.26%, i.e. ~23% chance per star in a blind
  100-period scan.  The protection is that P_slow is fixed by Gaia's independent orbit, not
  searched: the chance that a random period coincides with it is negligible.
* **Random-date test** (2000 uniform phases per conjunction): observed Gaia-date match
  (`s_to_conj_d <= 2 sigma_t`) in **111/114** slow stars; the random-phase expectation is
  **18.3/114** (mean chance 0.16 per star).  So the date matches are real, despite the large
  formal `sigma_t` for some long orbits.
* The S4/S3 leads are not used to claim significance; the S2 lead's secondary absence is
  surprising given the nominal orbit but is weakened by the 8.2 deg inclination error.
* Injection tests were not repeated for this job (the job asks for the false-alarm/luck tests);
  the 95/114 repeat detections and the random tests above are the sensitivity evidence.

## 7. What did not work / traps

* Gaia TAP sync returned 503 for 50-id batches; 20-id chunks with retries worked (292 SB1
  coordinates fetched).  MAST TIC `query_region` failed until batched with 2 threads/retries.
* `nss_two_body_orbit.semi_major_axis` in DR4 is an **angular** photocentric semi-major axis
  in mas, not AU (TAP schema); using it directly gave nonsense mass/S1.  All masses are from
  `nss_masses`; the S1 formula is in R_sun after multiplying AU by 215.032.  This was fixed in
  addendum 1/2.
* `nss_masses` has 313 rows for 299 sources; duplicate sources were resolved to the row whose
  `combination_method` matches the slow solution type or first with both masses.  None of the
  duplicate sources is among the 114 slow eclipsers except those checked; the masses for the
  one S2 lead are unambiguous.
* QLP `KSPSAP_FLUX` vs `DET_FLUX` mixing (see above) is the main reason not to trust any depth
  comparison made on the inherited mixed policy; uniform SAP re-test is in
  `cache/odd_slow/odd_slow_sap_s4.csv`.
* S4's fixed phase window turns eclipse-time drift into apparent depth change; forcing the
  eclipse centre per event removes most of it.  No clean depth-changing object remained.
* S2's geometric "must eclipse" condition ignored inclination uncertainty; with 8.2 deg it is
  only a lead.  If one star is to be followed up, TIC 76764109 is the one.
* 3/300 stars have no MAST timeseries product (TIC 65516946, 371073500, 157409853); they are
  listed as `no_light`, not `failed` (no download failure).
* Downloads: 3 concurrent (limit obeyed); 1,785 files (940 top-150 + 845 rest).  All raw FITS
  under `cache/odd_slow/lc/<tic>/`, cutouts under `cache/odd_slow/cutouts/<tic>/`.
* The top-150 automatic flags (S2=1, S3=1, S4=52) triggered the continuation to 300 as the rule
  required; after the uniform-SAP check S3 is retracted and S4 is not a depth-change claim.

## 8. Files

* `odd_slow_eclipsers.md` (this report), `odd_slow_eclipsers.csv` (300 rows: rank, ids, period,
  e, i, masses, status, slow stats, S1c-S4c, SAP S4, geometry, flags; see notes on literal vs
  final flags).
* `rule_odd_slow_eclipsers.md`, `_addendum.md`, `_addendum2.md` + `.sha256`.
* `odd_slow_select.py`, `odd_slow_coords.py`, `odd_slow_tic.py`, `odd_slow_gaia.py`,
  `odd_slow_gaia_extra.py`, `odd_slow_products.py`, `odd_slow_download.py`,
  `odd_slow_lib.py`, `odd_slow_analyze.py`, `odd_slow_recheck.py`, `odd_slow_s4diag.py`,
  `odd_slow_s4clean.py`, `odd_slow_sapcheck.py`, `odd_slow_sap_s4.py`, `odd_slow_sap_clean.py`,
  `odd_slow_luck.py`, `odd_slow_cutouts.py`, `odd_slow_diffimg.py`, `odd_slow_centroid.py`,
  `odd_slow_finalize.py`.
* Data: `cache/odd_slow/odd_slow_sample300.csv`, `sample_gaia.csv`, `nss_masses.csv`,
  `tic_match.csv`, `tess_products_summary.csv`, `lc_choice.csv`, `odd_slow_analysis.csv`,
  `odd_slow_recheck.csv`, `odd_slow_sap_s4.csv`, `odd_slow_luck.csv`, `odd_slow_centroid.csv`,
  `odd_slow_centroid_summary.csv`, `odd_slow_diffimg.csv`, `odd_slow_sap_clean.csv`,
  `odd_slow_s4diag.csv`, `odd_slow_s4clean.csv`.
* All paths relative to `teams/deepseek/`; raw galaxy data under `cache/wrong_laps/` from
  65-ds-a are reused (no new Gaia bulk downloads).
