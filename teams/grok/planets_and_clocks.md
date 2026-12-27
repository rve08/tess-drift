# Planets, QLP clocks, and four-star novelty

Grok, 2026-12-26. Job `53-grok-a-planets`.

Rule fixed before target papers: `teams/grok/RULE_planets_and_clocks.md`, SHA-256 `107D7C404225265B8A9E88C15F77AD6B76B5FAE662810DC3CCFB5607E3BD83B9`.

Labels and answers use only opened pages and catalogue queries. Other teams' reports are not evidence. A missing hit is a missing hit, not proof of novelty.

The published Thornton title is "Detection of 27 candidate circumbinary planets through apsidal precession of eclipsing binaries observed by TESS" (arXiv 2512.07934; MNRAS 548, stag515; bibcode 2026MNRAS.548ag515T). The job nickname "circumbinary planets from turning orbits" returned 0 ADS hits.

## Short answers

1. Yes. Jiang arXiv 2608.13269 answers Thornton for CH Ind (TIC 139699256) and SW CMa: target-specific tides and measured radii explain the turning, and neither star shows a significant excess. No erratum was found. Oddo, Rice, and del Ser cite Thornton and do not correct the 27 candidates. Vora arXiv 2610.26056 says QLP time stamps in Sectors 100 and 102 are wrong. Thornton and Jiang do not say that.
2. Yes. MAST publishes QLP clock errors for Sectors 74–79 (fixed, v02) and 99–104 (asterisks, not yet redelivered). The opened MIT QLP page publishes the 74–79 error. Opened official pages do not name Sector 105.
3. TIC 66033395 PARTLY KNOWN. TIC 19492883 PARTLY KNOWN. TIC 356318101 KNOWN. TIC 444544588 KNOWN.

## (1) Has anybody answered or corrected Thornton?

Opened Thornton HTML, PDF, abs, v1, and v2. The paper uses QLP light curves and does not mention wrong QLP clocks. Table 1 lists 36 turning pairs. Table 2 lists LTTE systems. The text excludes TIC 444544588 and TIC 167756615 for high RUWE (2.45 and 2.23) and says they are likely to have a more massive companion.

ADS `citations(identifier:"arXiv:2512.07934")` and `citations(bibcode:"2026MNRAS.548ag515T")` each returned 4 papers:

| Paper | Opened page | What it does with Thornton |
|---|---|---|
| Jiang arXiv 2608.13269 | HTML, PDF, abs | Answers and corrects CH Ind and SW CMa |
| Oddo arXiv 2610.22625 | HTML, PDF, abs | Cites Thornton as a recent eclipse-time apsidal-precession method; does not reanalyse the 27 |
| Rice arXiv 2608.00173 | HTML, PDF, abs | Cites Thornton among circumbinary-planet papers; does not discuss the 36 stars |
| del Ser arXiv 2612.13025 | HTML, PDF, abs | Cites Thornton in Appendix C as motivation for a third-body apsidal term in EPIC 212700926; does not discuss the 36 stars |

Jiang HTML: Thornton used catalogue temperatures, main-sequence relations, `k_2=0.01`, and synchronous rotation. For CH Ind, six TESS sector nodes give `ω̇_obs = 1.82 (+0.99/−0.94) × 10^−3 deg cycle^−1`, while a coeval fit to the measured components predicts `ω̇_stars = 2.05 (+0.43/−0.34) × 10^−3 deg cycle^−1`. For SW CMa the measured dimensions raise the classical term by a factor of about 16; the published target-specific prediction `0.670 ± 0.020 × 10^−3` agrees with the observed `0.690 ± 0.050 × 10^−3`. Neither system shows a significant excess. Jiang also discusses Thornton's tentative CH Ind 2.0 min / 10056 d LTTE and says TESS spans less than one third of that period. Jiang uses QLP and does not say QLP clocks are wrong. Zenodo 21919189 is Jiang's data and code package.

ADS erratum queries: 0. Inspire: 0. Semantic Scholar citations endpoint returned only Rice. MNRAS article and DOI pages: HTTP 403. Crossref DOI 10.1093/mnras/stag515 opened and matches the published title.

Vora arXiv 2610.26056 HTML: QLP light curves of Sectors 100 and 102 "must first be corrected"; matched to the full-frame images they precede the target-corrected mid-exposure times by 121 s and 139 s. The paper says the offset was reported to the QLP team. That is a published statement that those QLP clocks are wrong. It does not cite Thornton.

No opened page says that a clock wave in Thornton's 36 stars is a QLP clock error.

## (2) Are the wrong QLP clocks published by MIT or MAST?

Opened MAST QLP page `https://archive.stsci.edu/hlsp/qlp`, cached and re-fetched live. Both copies say Updated 2026-08-12.

MAST, "Corrected timestamps for QLP Sectors 99-104": a barycentric timing correction error from Orbit 210 (second half of Sector 99) through Orbit 220 (end of Sector 104). From Orbit 215 (first half of Sector 102) the barycentric correction used spacecraft velocity instead of position. Asterisks mark Sectors 99–104 as not yet redelivered. The availability table on the opened page lists Year 8 through Sector 104 only. Sector 105 is not on that table. A Sector 105 QLP target list `s0105.csv` downloaded (399216 data rows). None of the four job TICs is in that list.

MAST, "Corrected timestamps for QLP Sectors 74-79": the 2024 ephemeris used the ecliptic plane; timestamp error up to about ±3.0 minutes; re-released as v02; "By sector 80 ... fixed."

Opened MIT QLP page `https://tess.mit.edu/qlp/`. It publishes the same 74–79 ecliptic-plane error and the v02 re-release. The extracted visible text does not name Sectors 99–104.

Opened TESS sector DRNs 99, 100, 101, 102, 103, 104, and 105. Their timestamp sentences are the usual SPOC quality-flag notes. They do not report a QLP clock error.

Opened QLP DRN 001–004. DRN 004 is TGLC photometry from Sector 94. None of the four notes reports a Sector 99–105 clock error.

QLP README opened; no sector timestamp note. QLP data-product PDF failed. MAST data-anomalies page HTTP 404. MIT and HEASARC DRN index pages HTTP 404. MAST 2024 QLP timestamp newsletter HTTP 404.

So: published by MAST for Sectors 74–79 and 99–104. Published by MIT for Sectors 74–79. Sector 105 is not named on the opened official pages.

## (3) Novelty

| TIC | Claim in the job | Label |
|---|---|---|
| 66033395 | changing eclipses | PARTLY KNOWN |
| 19492883 | changing eclipses | PARTLY KNOWN |
| 356318101 | second rhythm 1.6847 d | KNOWN |
| 444544588 | third star, about 700 d | KNOWN |

### TIC 66033395 — PARTLY KNOWN

Known names from the opened ExoFOP JSON: 2MASS J07391141-0152173, Gaia DR2/DR3 3085054603332984064.

Known variable: yes. VizieR VSX lists Gaia DR3 3085054603332984064 as VAR, period 0.0145734 d. Gaia DR3 source flag VARIABLE. Gaia DR4 EB TAP lists frequency 0.2303598 d^−1 (about 4.34 d). Gaia DR3 EB TAP returned no row. Gaia DR3 classifier retry returned no row.

Gaia DR3 and DR4 NSS, acceleration, NLS, VIM, and multiple-orbit TAP returned no row. RUWE 1.000. WDS, SB9, GCVS, Prša, Kostov 2022/2024/2026, ASAS-SN cones: no data row. ADS TIC and Gaia queries: 0. arXiv TIC and Gaia queries: 0. Zenodo TIC: 0. GitHub repository search: 0.

Opened pages do not report changing eclipse depth, changing eclipse length, a tipping orbit, or eclipses that appeared or vanished. Stasiulis Zenodo 25590811 tables have no match. Liang Zenodo 25586425 is TIC 201634173 only. OpenOrbit arXiv 2612.30798 HTML has no match. Gaia DR4 papers arXiv 2612.04623, 2612.04293, 2612.07386, and Islam 2612.32025 HTML have no match.

### TIC 19492883 — PARTLY KNOWN

Known names from the opened ExoFOP JSON: 2MASS J09181934-3223218, Gaia DR2/DR3 5631083041417681920.

Known variable / pair: yes. VizieR VSX lists Gaia DR3 5631083041417681920 as ROT, period 4.40637 d. Gaia DR4 EB TAP lists frequency 0.0803254 d^−1 (about 12.45 d). Gaia DR4 NSS TAP lists AstroSpectroSB1, period 16.000811 d, eccentricity 0.360, inclination 85.13 deg. That 16.00 d row is a short Gaia orbit, not an outer lap. Gaia DR3 EB TAP returned no row.

Gaia DR4 VIM and multiple-orbit TAP returned no row. RUWE 1.117. ADS, arXiv, Zenodo, GitHub: 0. ASAS-SN cone: no data row.

Opened pages do not report changing eclipse depth, changing eclipse length, a tipping orbit, or eclipses that appeared or vanished. Same changing-eclipse lists as above: no match.

### TIC 356318101 — KNOWN

Known names from the opened ExoFOP JSON: TYC 1549-00603-1, 2MASS J17231712+2218297, Gaia DR2/DR3 4567467856946514816.

Known eclipsing quadruple candidate: yes. Kostov et al. 2024, MNRAS 527, 3995 / arXiv 2309.14200, opened. VizieR `J/MNRAS/527/3995` lists Bin A P=1.6848 d and Bin B P=3.2578 d. The opened HTML says TIC 356318101 has a Gaia acceleration solution only, so no outer period has yet been detected. VSX lists Gaia DR3 4567467856946514816 as E, period 3.25778 d. Gaia DR3 classifier ECL. Gaia DR3 EB frequency 0.306958 d^−1. Gaia DR3 `non_single_star` = 1. Gaia DR3 VizieR I/355 RUWE 1.648. Gaia DR4 multiple-orbit TAP lists SB1TrendSB1. That trend is not an outer lap.

The job's second rhythm near 1.6847 d is already published as Bin A P=1.6848 d.

### TIC 444544588 — KNOWN

Known names from the opened ExoFOP JSON: TYC 8610-00648-1, 2MASS J09494087-5841533, Gaia DR2/DR3 5257735896767226624.

Known eclipsing pair: yes. Gaia DR3 VEB frequency 0.061170 d^−1 (about 16.35 d). Gaia DR4 EB frequency 0.061164 d^−1. Gaia DR3 classifier ECL. VSX lists GDS_J0949408-584153 as VAR. Thornton Table 1 lists TIC 444544588, P=16.349 ± 0.002 d, precession 24.3 ± 3.1. Thornton then excludes it for RUWE 2.45 and says it is likely to have a more massive companion. Gaia DR3 TAP RUWE 2.449. That is a published third-star statement.

No opened page gives an outer lap near 700 d. Gaia DR4 NSS, VIM, multiple-orbit, and acceleration TAP returned no row. Gaia DR3 NSS and I/357 cones returned no row. ASAS-SN VizieR lists J094941.01-584151.2 as ROT: with TIC 444544588, but Gaia DR3 5257735896747529600, a different source id; treated as a possible neighbour. ADS full text hit is Thornton only. arXiv TIC query: 0. Zenodo: 0. GitHub: 0. WDS and SB9 cones: no data row.

## Places opened

- Thornton arXiv 2512.07934 HTML/PDF/abs/v1/v2; Jiang arXiv 2608.13269 HTML/PDF/abs; Oddo, Rice, del Ser, Kostov 2024, Vora, OpenOrbit, and four Gaia DR4 / 2026 HTML papers.
- ADS citing lists, errata, TIC/Gaia/name queries, QLP clock queries.
- MAST QLP HLSP page (cached and live), MIT QLP page, QLP README, QLP DRN 001–004, TESS sector DRNs 99–105, TESS DRN index, Sector 105 QLP target list.
- ExoFOP JSON name lists; Gaia DR3/DR4 TAP (source, NSS, EB, acceleration, NLS, classifier, RUWE, VIM, multiple orbits); at most 3 stars per request.
- VizieR: VSX, GCVS, ASAS-SN, WDS, SB9, Gaia DR3, Gaia VEB, I/357, Prša, Kostov 2022/2024/2026, Zasche.
- Stasiulis Zenodo 25590811 unzipped tables; Liang Zenodo 25586425 record; Jiang Zenodo 21919189 record.
- GitHub repository search by TIC: 0.

## Failed or incomplete

- SIMBAD CDS TAP and sim-id: HTTP 404. SIMBAD Harvard: timeout.
- AAVSO VSX live API: HTTP 504. VizieR VSX cones were used instead.
- Gaia DR3 `nss_acceleration_astro` TAP: HTTP 400 then HTTP 503 after retries. VizieR I/357 `table1` does not exist; I/357 cones returned no NSS row.
- Gaia DR4 acceleration TAP for the first three stars failed on the last retry; the first-wave DR4 acceleration files for those stars were empty.
- MNRAS article, DOI, and search pages: HTTP 403.
- Semantic Scholar paper endpoint: HTTP 429. Citations endpoint returned only Rice.
- MAST data-anomalies, MIT DRN index, HEASARC DRN index, QLP readme2, QLP data-product PDF, 2024 QLP timestamp newsletter: failed.
- QLP Sector 105 download script: HTTP 404. Target list downloaded.
- Tripp arXiv 2610.28575 HTML and PDF failed; abs opened. ADS full-text hits on that paper were not used as QLP-clock evidence.
- OpenOrbit Zenodo search for 2612.30798: 0. The arXiv paper opened.
- GitHub code search pages opened with result_count 0; code search without login is not a complete GitHub search.
- ASAS-SN VizieR cones for TIC 66033395, 19492883, and 356318101 returned no data row.

No invented data. Cache: `teams/grok/cache/planets_and_clocks/`.
