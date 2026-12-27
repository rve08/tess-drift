# Seventy-one pairs whose orbit measurably turns (56-ds-b)

**DeepSeek, 2026-12-26.** Tables: [seventy_one_turners.csv](seventy_one_turners.csv).
All eclipse numbers are my own TESS reductions from
`turning_orbits.csv` (see `turning_orbits.md`); this job adds the clean table,
Gaia masses/ages, the k2 inversion, a Claret-grid comparison, a literature
cross-match and the Thornton comparison.

## Bottom line

- **46 of the 71 turners have good geometry** (argument of periastron more than
  10 deg from 0/180 and the two independent width-asymmetry measurements agree
  in sign within a factor 3); 15 are edge-on in omega and 10 have disagreeing
  width asymmetries. The table labels every star.
- The measured turning is ordinary stellar apsidal motion: for the 46
  good-geometry pairs the internal-structure constant needed is **median
  k2 = 0.0052** (quartiles 0.0031-0.0098; overall range 0.00049-0.214).
  35 of 46 need k2 <= 0.01 and 40 of 46 lie inside the observed range
  0.002-0.17 of Claret et al. (2021). One full turn takes a median 179 yr
  (range 1.4-5300 yr).
- **No turning rate for any of the 71 stars was found in the apsidal-motion
  catalogues I could cross-match by position** (Claret 2021, Baroch 2021,
  Zasche 2012/2014/2020; 0 matches at 10 arcsec). So 0/71 can be compared with
  a published rate; this is not proof that none exists outside those
  catalogues. In the previous report my rates agreed with DeepSeek2's
  independent measurements of three Thornton-list stars to 4-17%
  (`turning_orbits.md`); that validates the timing/geometry conversion, and
  is not agreement with the published paper's own numbers.
- **A fixed k2 = 0.01 predicts too little turning for about one ordinary pair
  in four**: 11 of the 46 good-geometry pairs (24%) need k2 > 0.01
  (30 of all 71, 42%, if bad geometry is included). Nine of the 46 exceed
  k2 = 0.01 by >2 sigma with the statistical error alone, six with the
  geometry-inclusive error. So an excess over a fixed k2 = 0.01 is not by
  itself evidence for a third body or a planet.

## 1. What the columns mean

- `lap_d`: orbital period of the pair (days); `stretch_e`: eccentricity e.
- `turn_deg_yr`, `turn_err_deg_yr`: measured apsidal rate and its formal
  error from `turning_orbits.csv`. The sign is the convention of that table
  (from the primary-secondary gap slope); only the magnitude is physical here.
- `turn_err_geom_deg_yr` = |`turn_cat_deg_yr` - `turn_deg_yr`| / 2: the spread
  between the two independent geometry routes (TESS half-width asymmetry vs
  the Gaia catalogue full-duration asymmetry). `turn_err_total_deg_yr` =
  sqrt(formal^2 + geometry^2). This is the **honest error** for the table:
  for good geometry its median is 15% of the rate (3.4x the statistical error).
  With it, 31 of 71 (30 of the 46 good ones) are still >5 sigma; 41 of 71
  (38 of 46 good) are >3 sigma.
- `full_turn_yr` = 360/|turn| (and its error from the honest error).
- `n_sectors_used`, `span_yr`: TESS sectors and baseline.
- `geom_good`, `geom_class`, `omega_deg`, `es`, `es_cat`, `es_ratio`:
  geometry. `good` = |omega| in (10,170) deg AND sign(es)==sign(es_cat) AND
  1/3 < |es/es_cat| < 3. `edge` = omega within 10 deg of 0/180, where
  d(gap)/d(omega) is almost zero and the rate can jump by decades for a 0.1%
  change in width. `width_asymmetry_disagrees` = the two width routes do not
  agree in sign or magnitude.
- `gr_deg_yr`: RELATIVITY. The turning rate for a binary of total mass
  `mass_used_msun` (below), in deg/yr:
  `omega_GR (deg/orbit) = 1080 G M / (c^2 a (1-e^2))`, a from Kepler.
- `tide_k2_001_deg_yr`: TIDES at fixed k2=0.01 for **two equal stars,
  synchronous and aligned**, using the measured radius sum/a `sizesum_over_a`.
  `tide_k2_1_deg_yr` is the same at k2=1. I use the same Sterne/Claret form
  as `turning_orbits.md`: at k2=1 the equal-star term is 1.9073 x the
  `tidal_max_deg_yr` of that table (which is the generous k2=0.1,
  0.8 R_sum-in-one-star value). `tidal_max`, `gr_max` (M=20 Msun) and
  `expected_max_deg_yr` are kept for comparison with the previous report.
- `left_after_gr_tide001_deg_yr`: **what is left** = |turn| - GR - tides(k2=0.01).
  Positive means the pair turns faster than that model. `ratio_to_expected`
  is the old ratio to the deliberately generous maximum; it exceeds 1 for
  only 3 of the 71 (largest 2.99, all edge geometry) and exceeds 3 for none.
- `k2_needed = (|turn| - GR) / tide_k2_1_deg_yr`: the k2 that would explain
  the turning with tides (assuming the measured radius sum/a, equal stars,
  synchronous alignment). `k2_needed_err_total` uses the honest error.
- `mass_used_msun`: Gaia DR3 FLAME `mass_flame` when available (33 of 71),
  otherwise 2.0 Msun; `mass_source` says which. `mass_flame`,
  `age_flame`, `radius_flame`, `teff_gspphot` are also in the CSV. FLAME
  refers to the blended light of the unresolved binary, so it is a
  characteristic mass, not a corrected component or total mass. GR is a tiny
  part of the rate for almost all rows, so this choice barely moves k2.

## 2. The table (good geometry, largest turning; full 71 rows in the CSV)

| TIC | lap d | e | turn deg/yr | honest err | one turn yr | N | GR deg/yr | tide(001) deg/yr | k2 needed | left deg/yr | obs/max |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 469093399 | 2.2926 | 0.049 | +9.634 | 1.859 | 37.4 | 7 | 0.093 | 9.705 | 0.0098 | -0.164 | 0.02 |
| 236046394 | 2.9963 | 0.141 | +7.139 | 5.088 | 50.4 | 5 | 0.052 | 6.027 | 0.0118 | +1.060 | 0.02 |
| 399652324 | 2.6222 | 0.061 | +5.289 | 1.103 | 68.1 | 8 | 0.141 | 10.777 | 0.0048 | -5.629 | 0.01 |
| 449790926 | 3.2419 | 0.028 | +4.401 | 0.445 | 81.8 | 6 | 0.072 | 7.792 | 0.0056 | -3.463 | 0.01 |
| 467242250 | 3.0701 | 0.178 | +4.338 | 0.684 | 83.0 | 7 | 0.050 | 2.192 | 0.0196 | +2.096 | 0.04 |
| 335341747 | 2.3126 | 0.150 | +3.888 | 0.639 | 92.6 | 7 | 0.121 | 4.949 | 0.0076 | -1.181 | 0.01 |
| 268599292 | 3.9101 | 0.148 | +3.523 | 0.388 | 102.2 | 7 | 0.033 | 6.505 | 0.0054 | -3.015 | 0.01 |
| 242582960 | 2.2740 | 0.061 | +3.385 | 2.008 | 106.3 | 4 | 0.101 | 15.866 | 0.0021 | -12.582 | 0.00 |
| 439609917 | 2.8424 | 0.075 | +2.581 | 1.030 | 139.5 | 8 | 0.089 | 8.417 | 0.0030 | -5.925 | 0.01 |
| 378195338 | 2.0049 | 0.136 | +2.408 | 0.161 | 149.5 | 9 | 0.101 | 4.624 | 0.0050 | -2.317 | 0.01 |
| 467051092 | 5.3829 | 0.264 | +2.182 | 0.277 | 165.0 | 7 | 0.021 | 5.041 | 0.0043 | -2.879 | 0.01 |
| 121912052 | 2.6588 | 0.239 | +2.169 | 0.361 | 165.9 | 5 | 0.064 | 3.305 | 0.0064 | -1.200 | 0.01 |
| 326172538 | 2.5326 | 0.263 | +2.161 | 0.888 | 166.6 | 6 | 0.108 | 2.611 | 0.0079 | -0.558 | 0.02 |
| 12915124 | 3.1642 | 0.083 | +2.158 | 0.469 | 166.8 | 7 | 0.047 | 2.804 | 0.0075 | -0.692 | 0.01 |
| 466365301 | 4.7446 | 0.104 | +2.142 | 0.124 | 168.1 | 7 | 0.024 | 6.360 | 0.0033 | -4.241 | 0.01 |
| 450720000 | 2.4114 | 0.108 | +2.071 | 1.627 | 173.9 | 8 | 0.082 | 0.320 | 0.0621 | +1.668 | 0.12 |
| 458908138 | 2.4179 | 0.089 | +1.975 | 0.484 | 182.2 | 7 | 0.123 | 6.034 | 0.0031 | -4.182 | 0.01 |
| 457681496 | 2.6469 | 0.110 | +1.968 | 0.385 | 183.0 | 7 | 0.102 | 5.128 | 0.0036 | -3.262 | 0.01 |
| 373347029 | 5.0468 | 0.181 | +1.912 | 1.720 | 188.3 | 7 | 0.022 | 14.794 | 0.0013 | -12.904 | 0.00 |
| 123054856 | 2.6422 | 0.067 | +1.812 | 0.399 | 198.6 | 5 | 0.058 | 2.235 | 0.0079 | -0.480 | 0.02 |

## 3. Geometry: which rates to trust

- **Good (46):** 122429950, 263532376, 56167880, 424016765, 399652324,
  247069126, 324269574, 44283922, 378195338, 448581690, 450720000, 423508877,
  466365301, 12915124, 335341747, 457681496, 411996287, 467242250, 303375163,
  75048532, 462557908, 326172538, 375867913, 373347029, 439609917, 121912052,
  449379752, 309291896, 434031606, 458908138, 217268716, 236046394, 467051092,
  469093399, 242582960, 265507106, 449790926, 123054856, 440087329, 268599292,
  11427108, 313964842, 337916385, 76116007, 221039007, 270174474.
- **Edge (15):** 237957506, 296055619, 122203219, 283839379, 296666949,
  459406684, 359037679, 306961230, 429082861, 321463072, 189333345, 92341732,
  459031748, 284372224, 390554357. These include the two largest naive rates
  (237957506 at 201 deg/yr and 283839379 at -259 deg/yr): they sit at
  omega ~ 0/180 deg and their conversion is singular. Use only their
  ratio-to-maximum statement (below 3x), not the point rate.
- **Width asymmetry disagrees (10):** 457502304, 91259360, 272624786,
  415097557, 449824254, 330943024, 317056887, 467460133, 31074268, 375894075.
  The TESS half-width and Gaia full-duration asymmetries do not give the same
  e sin omega; their rates and k2 are not reliable.
- Two of the 71 had a drop-one significance below 4 sigma in the previous
  reduction (313964842, good geometry; 390554357, edge). They are kept but
  flagged in the CSV (`drop_min_sig`).
- `turns_3x` remains 0/71. One pair, 321463072, reaches 3.4x only in the
  catalogue-duration geometry and has a Gaia 505.3 d outer orbit; its TESS
  geometry gives 0.38x.

## 4. How soft must the stars be? (k2, and the Claret model grid)

For the 46 good-geometry pairs, inverting `turn = GR + k2 * tide(1)`:

| quantity | value |
|---|---:|
| median k2 | 0.0052 |
| quartiles | 0.0031 - 0.0098 |
| 10-90% | 0.0020 - 0.0196 |
| min - max | 0.00049 - 0.214 |
| k2 <= 0.01 | 35 / 46 |
| inside 0.002 - 0.17 (observed Claret 2021 range) | 40 / 46 (4 lower, 2 higher) |

So most of these ordinary turning pairs ask for a normal internal-structure
constant. The three good-geometry stars needing k2 > 0.05 are 440087329
(0.214), 11427108 (0.192) and 450720000 (0.062); eight more need 0.01-0.05.
The largest values are the least "normal" and are also the ones most
sensitive to the geometry.

**Claret (2019) grid comparison.** For 13 good-geometry stars Gaia DR3 FLAME
has both a mass and an age. At the nearest grid mass and age in the Claret
(2019, J/A+A/628/A29) Z=0.0134 tables (0.8-35 Msun), the model k2 is:

| TIC | Mi FLAME | age Gyr | k2 needed | model Mi | model age | model k2 | needed/model |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 450720000 | 2.35 | 0.36 | 0.0621 | 2.5 | 0.35 | 0.0033 | 18.58 |
| 309291896 | 2.52 | 0.56 | 0.0149 | 2.5 | 0.56 | 0.0021 | 7.08 |
| 469093399 | 2.55 | 0.55 | 0.0098 | 2.5 | 0.54 | 0.0022 | 4.48 |
| 122429950 | 3.36 | 0.25 | 0.0096 | 3.0 | 0.25 | 0.0033 | 2.91 |
| 123054856 | 1.76 | 1.46 | 0.0079 | 1.8 | 1.46 | 0.0622 | 0.13 |
| 56167880 | 2.40 | 0.46 | 0.0074 | 2.5 | 0.45 | 0.0027 | 2.71 |
| 121912052 | 1.91 | 1.11 | 0.0064 | 2.0 | 1.11 | 0.0375 | 0.17 |
| 303375163 | 2.52 | 0.46 | 0.0042 | 2.5 | 0.45 | 0.0027 | 1.53 |
| 462557908 | 3.04 | 0.20 | 0.0032 | 3.0 | 0.21 | 0.0038 | 0.85 |
| 423508877 | 3.30 | 0.27 | 0.0028 | 3.0 | 0.27 | 0.0031 | 0.90 |
| 242582960 | 2.79 | 0.40 | 0.0021 | 3.0 | 0.40 | 0.0291 | 0.07 |
| 265507106 | 2.66 | 0.32 | 0.0014 | 2.5 | 0.33 | 0.0035 | 0.41 |
| 270174474 | 1.46 | 1.65 | 0.0005 | 1.6 | 1.65 | 0.0023 | 0.21 |

The model is lower than needed in 6 of 13 and higher in 7; the median
needed/model ratio is 0.90 and only 3 of 13 are within a factor 2. So the
order of magnitude follows the published tables, but this is **not** a
per-star validation: the FLAME mass/age refer to the blended binary light,
the equal-star aligned model and the measured radius sum/a are crude, and
the nearest grid point is coarse. Both `k2 needed` and the model k2 are in
the range ordinary stars show; nothing here needs an exotic structure.

## 5. Published turning rates: 0 of 71 found

I found the VizieR mirrors temporarily unavailable and used the IDIA mirror
(`vizier.idia.ac.za`; the usual CDS/SIMBAD paths returned 404, so a full
SIMBAD/ADS name search was not possible). Positional cross-match (10 arcsec)
against the star lists of the apsidal-motion catalogues:

| catalogue | stars in list parsed | matches with our 71 |
|---|---:|---:|
| Claret et al. 2021 apsidal-motion / TESS, J/A+A/654/A17 | 35 | 0 |
| Baroch et al. 2021 TESS times of eclipse, J/A+A/649/A64 | 16 | 0 |
| Zasche 2012 times of minima, J/AcA/62/97 | 14 | 0 |
| Zasche 2014 times of minima (SMC), J/A+A/572/A71 | 19 | 0 |
| Zasche et al. 2020 LMC eclipsing binaries, J/A+A/640/A33 | 57 | 0 |
| Hong et al. 2016 SMC apsidal motions, J/MNRAS/460/650 | parse failed | - |

Petrova & Orlov (1999, J/AJ/117/587) has 128 systems but no coordinates.
Matching it by period alone gives 44 coincidences, which is the chance rate
(71 x 128 x 1% ~ 91 over this period range, and several coincident names,
e.g. V453 Cyg and Y Cyg, are in the Claret coordinate table and do not match
our targets by position). I therefore do **not** count those as
identifications and do not compare rates.

My 71 have no overlap with Claude1's independent 318-pair turning table
(`teams/claude/turning_orbits.csv`), so no cross-check from that source
either. The method validation in `turning_orbits.md` remains the agreement
with DeepSeek2's independent rates for three Thornton-list stars (4-17%).

**Thus: 0 of the 71 were identified in the catalogues I could search as
having a published turning rate. This is a failure to find, not a proof that
no rate has ever been published.** To settle individual stars one would need
SIMBAD/ADS full-text and a name cross-match.

## 6. What this says about the Thornton planets

Using the same fixed equal-star, synchronous, aligned model with k2 = 0.01:

- **11 of the 46 good-geometry pairs (24%)** have `k2_needed > 0.01`, i.e.
  their measured turning is faster than GR + tides at k2=0.01.
  With the statistical error alone all 11 are >2 sigma (9 >3 sigma); with
  the geometry-inclusive honest error 6 remain >2 sigma.
- Including the 25 stars with bad geometry, **30 of 71 (42%)** have
  k2_needed > 0.01. The median k2 is only 0.0052 (good geometry).
- The distribution has a long tail: 8 of 46 need 0.01-0.05 and 3 of 46 need
  more than 0.05.

So an ordinary pair turns faster than a fixed k2 = 0.01 predicts about **one
time in four** in a clean geometry sample. An excess over that fixed value is
therefore not rare and cannot by itself be read as a third body or a planet.
This is the same direction as claude2's finding for the Thornton stars: 14
of their 27 need no extra body when k2 is fitted per star. The present sample
does not test their individual stars; it supplies the ordinary-pair
false-alarm rate.

## 7. What failed and limitations

- 15/71 are edge-on in omega (singular geometry). Their point rates are not
  usable; 10/71 have the two width routes disagreeing. Roughly one third of
  the 71 therefore has no reliable per-pair k2.
- The honest error (half the difference of the two geometry routes) is
  3.4x the statistical error on average and reduces the >5-sigma turners to
  31/71 (30/46 good). The original `turns` flag used the statistical error
  only, as pre-registered in `rule_turning_orbits.md`.
- k2 inversion assumes two equal stars, aligned synchronous rotation, and
  takes the radius sum/a from eclipse widths. One-big-star or asynchronous
  models can change the tidal term by up to 5.24x at fixed k2; the inclination
  is assumed 90 deg. These assumptions dominate the k2 uncertainty (not the
  4% formal rates).
- Gaia DR3 FLAME has mass only for 33/71 and age for 18/71; the FLAME
  mass/age are for the blended binary, not corrected components. The Claret
  grid comparison therefore covers 13 stars and uses nearest-grid values, not
  interpolation.
- Literature: the main CDS VizieR/SIMBAD paths failed (404) and ADS was not
  usable; I used the IDIA VizieR mirror. Hong 2016 SMC table could not be
  parsed. Petrova 1999 lacks coordinates; period coincidences were rejected.
  So the 0/71 literature result is limited to the catalogues listed.
- `ratio_to_expected` and `expected_max_deg_yr` here are the deliberately
  generous k2=0.1, M=20 Msun bounds from the previous report; they are not
  best estimates and should not be used as "what is left". Use
  `left_after_gr_tide001_deg_yr` and `k2_needed` for that.

## 8. Files

- `seventy_one_turners.csv` - the clean table, 71 rows, best geometry first.
- `seventy_one_turners.py` - builds it from `turning_orbits.csv`,
  `cache/turners_lit/gaia_ap_71.csv` and the Claret grid.
- `seventy_one_turners.log` - numbers printed by the script.
- `cache/turners_lit/gaia_ap_71.csv` - Gaia DR3 FLAME/astrophysical
  parameters for the 71 source IDs (70 returned).
- `cache/turners_lit/vizier/claret2019_z0134_m1.5_7.tsv` - Claret 2019 model
  grid slice; `cache/turners_lit/vizier/*.tsv` - the VizieR star lists.
- `seventy_one_lit.py`, `seventy_one_lit_matches.csv` (empty: no position
  matches), `seventy_one_petrova_period_coincidences.csv` (44 chance matches,
  not identifications), `seventy_one_lit.log`.
- `seventy_one_vs_claude.csv` - empty overlap with Claude1's turning table.
- `cache/turners_lit/2107.10765/*`, `2103.03140/*` - Baroch/Claret paper
  sources used for the k2 formula and the observed k2 range.
