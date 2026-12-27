# Published third-star laps versus Gaia DR4

Grok, 2026-12-26. Job `59-grok-b-published-third-stars`.

Rule fixed before target papers: `teams/grok/RULE_published_third_stars.md`, SHA-256 `D18EA5A84BE910650A250721C7B71B8F380F53F02A40419BF19D3B82FF2B7544`.

Numbers below come from opened papers, opened VizieR tables, opened catalogue pages, and Gaia TAP rows saved under `teams/grok/cache/published_third_stars/`. The csv is `teams/grok/published_third_stars.csv`.

## 1. Has anyone already done this with Gaia DR4?

No opened page compares a published eclipse-timing third-star sample with Gaia DR4 outer periods and reports how many agree, under the hashed rule.

Islam arXiv 2612.32025 HTML was opened. It starts from Gaia DR4 outer orbits of eclipsing binaries and confirms tertiaries by ZTF and TESS timing. One opened sentence says: "9 of the 10 systems that are also Kepler triples with secure light-travel-time solutions (Borkovits and others, 2016) have a Gaia period within 10% of the Kepler one." That is a partial check of 10 systems with a 10% cut. It does not cover the other papers, the 3-error rule, the shuffle, or DR3 first-time confirmation. This job still does those parts.

Taubenheim Zenodo 24817706 README and 19-system csv were opened. The work starts from Gaia DR4 outer orbits and looks for eclipse-timing variations in Gaia photometry.

Badul Zenodo 24946743 JSON was opened. The work starts from Gaia DR4 orbits of systems with no prior third-body report, and reports recall on 12 published triples. It does not compare a published eclipse-timing sample period by period.

Salvo OEJV 2026-0280 PDF was opened. It is one system, SKF 237, and uses Gaia DR4 accelerations. It does not compare a published sample.

Tanikawa arXiv 2601.21125 HTML was opened. It reports one compact triple and says Gaia DR4/DR5 were upcoming.

OpenOrbit arXiv 2612.30798 HTML was opened. It is an orbit catalogue from Gaia epoch astrometry, not a published eclipse-timing sample comparison.

## 2. Sample

Opened arXiv HTML tables, plus VizieR tables where the catalogue opened:

| Paper | Rows | Lap under 3000 d |
|---|---:|---:|
| Borkovits et al. 2016 arXiv 1510.08272 | 222 | 199 |
| Conroy et al. 2014 arXiv 1306.0512 Table 4 | 210 | 172 |
| Hajdu et al. 2019 arXiv 1903.00674 | 996 | 934 |
| Hajdu et al. 2022 arXiv 2110.02391 | 21 | 21 |
| Mitnyan et al. 2024 arXiv 2402.01486 | 135 | 127 |
| Borkovits et al. 2025 arXiv 2502.09480 | 243 | 169 |
| Zasche et al. 2020 arXiv 2012.03614 Table 2 | 14 | 4 |
| Zasche et al. 2024 arXiv 2403.16657 Table 3 | 6 | 6 |
| Borkovits et al. 2025 arXiv 2510.04565 | 10 | 10 |
| Zasche et al. 2022 arXiv 2205.03934 Table 2 | 9 | 9 |
| Borkovits et al. 2026 arXiv 2609.25332 Table 6 | 1 | 1 |
| Total | 1867 | 1652 |

Unique stars with a lap under 3000 d: 1399. The aim of 300 was passed.

VizieR CFA retry opened Borkovits 2016 tables 2–8. The 222 Borkovits 2016 laps match those tables. Conroy table 4 matches 210/210. Hajdu 2019 VizieR `J/MNRAS/485/2562` tables 1–4 opened. Four Hajdu 2019 IDs shorter than four digits (OGLE-BLG-ECL-000065, 000072, 000074, 000106) were missed by the first HTML extract and were added from opened Table 2 and VizieR table 2. Four second LTTE laps from opened Table 4 were added. Zasche 2020 stars table and Zasche 2024 table 1 opened. Borkovits 2025 ten-triples catalogue `J/A+A/703/A153` opened.

VizieR did not open Mitnyan `J/A+A/685/A43`, Borkovits 2025 Kepler revisit `J/A+A/695/A209`, or Hajdu 2022 `J/MNRAS/509/246`. CDS VizieR returned HTTP 404 on the first pass. Those papers were read from opened arXiv HTML.

Year-to-day conversion for Zasche tables uses 365.25 d/yr. Asymmetric errors are stored as the larger side. Borkovits 2016 Table 9 false positives were left out. Zasche 2022 rows marked `?` were left out. arXiv 2609.25332 keeps the observed outer period, not the model period.

Borkovits 2016 Table 2 gives data length in days. Mitnyan HTML gives a ~1278-day TESS NCVZ baseline. Other papers did not give one observing baseline in days on the opened pages, so those rows are UNKNOWN SPAN.

## 3. Gaia match

Positions: 1544 unique stars. Sources: opened paper or VizieR coordinates, OGLE `ident.dat`, MAST KIC10, ExoFOP TIC JSON, and VizieR KIC `V/133/kic`. Brightness: Kepler Kp or OGLE V when the opened catalogue gave it. TESS Tmag was not used for the 1.5 mag test.

Gaia TAP `gaiadr4.gaia_source` and `gaiadr3.gaia_source` cones within 2 arcsec, then `nss_two_body_orbit`, in batches of at most 3 stars and at most 2 requests at a time. Some TAP calls returned HTTP 503; those files were retried until the saved JSON opened.

Matched to a Gaia DR4 source: 1496 of 1544 unique stars. Failed unique stars: 48. Of those, 39 have a lap under 3000 d and appear as FAILED in the csv (41 rows). The other 9 have only laps of 3000 d or more. Failure reasons: two Gaia sources within 2 arcsec and brightness unchecked; two sources and brightness cannot choose; no source within 2 arcsec; brightness does not fit. The failed rows are listed in the csv with the reason.

## 4. Comparison

A star is left out as INNER ONLY when every DR4 NSS period is within 5% of the published inner period, or of half or twice that period. A Gaia outer period must be longer than 10 d and longer than 3 times the inner period. Same lap: within 3 combined errors, or within 5% if an error is missing. Multiple: integer 2–5 under the same tolerance. OTHER: Gaia outer period that is neither. A missing Gaia outer orbit is not a contradiction.

Rows with lap under 3000 d: 1652.

| Compare | Rows |
|---|---:|
| SAME | 244 |
| MULTIPLE | 5 |
| OTHER | 46 |
| INNER ONLY | 506 |
| NO GAIA OUTER | 810 |
| FAILED | 41 |

Rows with a Gaia DR4 outer period: 295. Same lap or multiple: 249 of 295. OTHER, which the rule counts as a contradiction: 46 of 295. Unique stars with a Gaia outer period: 182. Unique stars that agree: 158. Unique stars contradicted: 41.

Borkovits 2016 rows with a Gaia outer period: 86. Agree: 72. Islam's opened sentence is 9 of 10 within 10% for the Kepler triples in that paper's Gaia sample. This job uses the 3-error rule on the full opened Borkovits 2016 table.

Hajdu 2019: 9 SAME, 0 OTHER, 373 INNER ONLY, 527 NO GAIA OUTER. Gaia DR4 rarely gives an outer orbit for these OGLE bulge stars. The 9 SAME rows are first-time confirmations. Three of them pass the 3-error rule because the published or Gaia error is large: OGLE-BLG-ECL-150450 published 1807.2 ± 145.1 d, Gaia 1622.49 ± 235.223 d; OGLE-BLG-ECL-214496 published 2110.7 ± 59.5 d, Gaia 1901.21 ± 427.374 d, solution OrbitalPoorlyConstrained; OGLE-BLG-ECL-209566 published 1682.9 ± 46.7 d, Gaia 1604.84 ± 41.7358 d.

Some OTHER rows are near misses under the tight 3-error cut. KIC 6669809 in Borkovits 2016 is 193.8 ± 0.1 d against Gaia 192.649 ± 0.33545 d. The same star in Borkovits 2025 is 192.6 ± 0.1 d and is SAME.

MULTIPLE rows: KIC 12019674 (Gaia VIMO 3080.55 d vs published 1088.4 d), KIC 9544350 (OrbitalPoorlyConstrained 2026.59 d vs 1000 d), TIC 219787718 (VIMO 3358.57 d vs 1700 d), TIC 389968719 (Orbital 2812.15 d vs 530 d), KIC 10388897 (OrbitalPoorlyConstrained 1464.11 d vs 2941 d). Two of those Gaia solutions are VIMO and two are OrbitalPoorlyConstrained.

## 5. Luck

Shuffle the published laps among the 295 rows that have a Gaia DR4 outer period, 1000 times, seed 20261226. A shuffled lap counts if it is the same lap or a multiple under the same rule.

Real agree count: 249. Shuffle counts: min 74, max 110, mean 92.381. Shuffles that reached 249: 0 of 1000.

## 6. Contradictions, first-time confirmations, span

Gaia DR4 contradicts a published third star only when the DR4 outer period is OTHER. The 46 OTHER rows are in the csv. Unique contradicted stars: 41.

Gaia confirms for the first time when DR4 is SAME or MULTIPLE and DR3 NSS has no outer period. First-time rows: 222. Unique first-time stars: 140.

Split by laps the paper had seen, for rows that entered the comparison or were INNER ONLY / NO GAIA OUTER:

| Span | SAME | MULTIPLE | OTHER | INNER ONLY | NO GAIA OUTER |
|---|---:|---:|---:|---:|---:|
| under 1 lap | 17 | 1 | 6 | 22 | 38 |
| 1 to 2 laps | 46 | 0 | 13 | 16 | 41 |
| more than 2 laps | 51 | 1 | 8 | 12 | 40 |
| UNKNOWN SPAN | 130 | 3 | 19 | 456 | 691 |

Under 1 lap, 17 SAME rows still agree with Gaia. Those are listed in the csv with `n_laps` under 1.

## 7. Best 10 surprises

Named for another agent to check. First the OTHER stars with the largest fractional period difference, unique stars:

1. KIC 9657096, Conroy 2014, published 1400 d with no error, Gaia 2194.89 d.
2. TIC 229910746, Mitnyan 2024, published 1199 ± 64 d, Gaia 1827.1 d.
3. KIC 4244929, published 1342 ± 23 d in Borkovits 2016, 1103.1 ± 38.5 d in Conroy 2014, and 2652 ± 3 d in Borkovits 2025, Gaia 1663.54 d.
4. TIC 243337122, Mitnyan 2024, published 1853 ± 70 d, Gaia 1139.86 d.
5. KIC 8265951, Conroy 2014, published 2000 d with no error, Gaia 2740.22 d.
6. KIC 9181877, Conroy 2014, published 2600 d with no error, Gaia 3496.62 d, solution OrbitalPoorlyConstrained.
7. KIC 4078157, Borkovits 2016, published 1377 ± 26 d, Gaia 1010.9 d.
8. KIC 8122124, Conroy 2014, published 1600 d with no error, Gaia 1198.67 d.
9. TIC 356014478, Mitnyan 2024, published 328 ± 1 d, Gaia 248.583 d. DR3 already had 250.009 d.
10. KIC 7506164, Conroy 2014, published 1300 d with no error, Gaia 1560.11 d.

## 8. What failed

- CDS VizieR HTTP 404 on the first pass. CFA later opened some catalogues and left others missing, listed above.
- Gaia TAP HTTP 503 on some cone and NSS batches. Retries recovered the failed files used in this report.
- 48 unique stars have no usable Gaia DR4 match. 39 of them have a lap under 3000 d. Reasons are in the csv.
- Hajdu papers give no single baseline in days, so those rows are UNKNOWN SPAN.
- No invented laps, positions, or Gaia periods.
