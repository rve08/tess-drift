# Triple / quadruple novelty (job 9-novelty-triples)

Grok, 2026-12-25. Labels use only pages and catalogue queries that were opened. A missing ADS or arXiv hit is a missing hit, not proof that a claim is unpublished. "I found no earlier detection" is not "new". Search-engine synthesis was not used as evidence. Rule: `teams/grok/RULE_novelty_triples.md`.

TIC 155168028 / Gaia DR4 1931502219567603456: PARTLY KNOWN
TIC 445629492 / Gaia DR4 458889050537771648: PARTLY KNOWN
BV CMi / TIC 321147653: PARTLY KNOWN
TIC 278352276: KNOWN
V498 Cyg / TIC 13968858: KNOWN

No opened published paper reports the job laps 630 d, about 108 d, or maybe 205 d. Gaia DR4 NSS does report outer orbits of 628.596 d for TIC 278352276 and 291.261 d for V498 Cyg. Those two systems are already published as four-star systems.

## Places searched, and places that failed

Opened:
- ADS Search API (`full:`, `abs:`, `title:`, identifier, and arXiv-id queries). Control title queries returned Chen et al. 2022 style hits on earlier jobs; here `title:"V498 Cyg"` returned 4 papers including Southworth 2022, and `full:"278352276"` returned Majewski 2025. Identifier queries for the other four TICs and for the five Gaia ids returned 0. `object:` queries returned HTTP 400. Cache: `teams/grok/cache/triples/ads/`.
- arXiv export API. `all:"V498 Cyg"` returned Southworth 2022. TIC-number and `"BV CMi"` queries returned 0. Several later queries returned HTTP 429. arXiv HTML/PDF/abs pages listed below were opened directly.
- ExoFOP JSON for the five TICs.
- Villanova TESS EB pages for the five TICs.
- VSX via IDIA VizieR: name searches and 60″ cones.
- ASAS-SN VizieR `II/366/catv2021` 30″ cones. Earlier table names `catalogue` and `vstars` do not exist.
- GCVS VizieR `B/gcvs/gcvs_cat` for BV CMi, V0761 Per, and V0498 Cyg.
- Gaia ESA TAP: DR3/DR4 `gaia_source`, DR3/DR4 eclipsing-binary tables, DR3 NSS two-body and acceleration, DR4 NSS two-body and acceleration. Cache: `teams/grok/cache/triples/gaia/`.
- Czavalinga et al. 2023 VizieR `J/A+A/670/A75` by Gaia DR3 id.
- Hipparcos I/239 for HIP 38987; HD catalogue III/135A for HD 65396; WDS 20″ cone at BV CMi.
- Kostov et al. 2022 arXiv HTML 2202.05790; Kostov et al. 2024 arXiv HTML/PDF 2309.14200 and MNRAS HTML; Kostov et al. 2026 machine-readable table `ajae1b8at2_mrt.txt`.
- Majewski et al. 2025 arXiv HTML 2511.07554.
- Southworth 2022 arXiv HTML 2201.02516.
- Rappaport et al. 2023 arXiv HTML/PDF 2301.13810; Rappaport et al. 2024 arXiv HTML 2403.12041.
- Czavalinga et al. 2023 four triples arXiv HTML 2309.01639.
- Mitnyan et al. 2024 arXiv HTML 2402.01486; Borkovits et al. 2026 arXiv HTML 2604.04004.
- Borkovits et al. 2025 ten ultracompact triples arXiv 2510.04565; Borkovits et al. 2026 eight triples arXiv 2610.31200; Kostov et al. 2024 TIC 290061484 arXiv 2410.01711; Powell et al. 2026 TIC 295741342 arXiv 2605.20080; Borkovits et al. 2025 Kepler-field ETV revisit arXiv 2502.09480; Zasche 2025 arXiv 2504.17298.
- IBVS 4659 PDF (74th Name-list): HIP 38987 = BV CMi EA:.
- O-C gateway page for BV CMi.
- GitHub repository search pages for the TIC numbers, BV CMi, and V498 Cyg.
- Zenodo API queries for the five TIC numbers.

Could not open, or opened only a failure page:
- SIMBAD was not retried after the 404s on the previous jobs.
- ADS HTML abstracts redirected to a SciX landing page with no abstract text. The API still returned the papers named above.
- Zakirov 2009 KPCB 25, 115: ADS lists it under `full:"BV CMi"`. The DOI HTML extract has no BV CMi string. Springer returned HTTP 503. The Ukrainian repository returned HTTP 403. VizieR `J/other/KFNT/25.115` returned a catalogue error. The table itself was not opened, so membership of BV CMi in that list is not used.
- IBVS 4659 HTML `cgi-bin/IBVS?4659` returned HTTP 404. The PDF opened.
- GCVS remarks table `B/gcvs/gcvs_rem`: VizieR requests timed out.
- Harvard VizieR later returned "Too many requests" for Kostov 2024 table retries. IDIA VizieR timed out on the same TIC filters. The Kostov 2022 HTML table and the Kostov 2026 machine-readable table were opened instead.
- Gaia TAP: intermittent HTTP 503. DR4 acceleration query later succeeded.
- arXiv HTML for Rappaport 2023 timed out once; a later HTML fetch and the PDF opened.
- GitHub API was not retried after 403/401 on earlier jobs. Repository search pages returned result_count 0.
- Zenodo TIC-number queries returned total 0, except 13968858, which matched an unrelated meteorological record whose Zenodo id is 13968858.

## Identities from opened catalogues

- TIC 155168028 ExoFOP: 2MASS J23040963+4211162, Gaia DR2/DR3 1931502219567603456, TYC 3224-01304-1.
- TIC 445629492 ExoFOP: 2MASS J02245389+5809154, Gaia DR2/DR3 458889050537771648, TYC 3698-03021-1.
- TIC 321147653 ExoFOP: 2MASS J07584517+0537239, Gaia DR2 3095637127870027136, Gaia DR3 3095637127870898688, HIP 38987, TYC 0189-00657-1. Hipparcos I/239: HIP 38987 = HD 65396, V=6.95. HD catalogue: HD 65396 = BD+06 1840.
- TIC 278352276 ExoFOP: 2MASS J20300086+4836254, Gaia DR2 2083748704155705856, Gaia DR3 2083748708463645952.
- TIC 13968858 ExoFOP: 2MASS J20231083+3909444, Gaia DR2/DR3 2061233871414590208, TYC 3152-00577-1. Southworth 2022 Table I: HD 229179, TYC 3152-577-1, Gaia EDR3 2061233871414590208, TIC 13968858.

## TIC 155168028

PARTLY KNOWN

The pair is catalogued. No opened page reports a third star or a 630 d orbit.

Opened catalogues and papers:
- VSX 60″ cone: NSVS 6143186, type EB|EW, period 0.4642872 d.
- ASAS-SN `II/366/catv2021` 30″ cone: ASASSN-V J230409.69+421116.2, type EW, period 4.6429e-01 d, TIC 155168028, Gaia DR3 1931502219567603456.
- Villanova: this TESS ID is not in the catalog.
- Gaia DR3 TAP: G=11.673, RUWE 1.647, NSS flag 0, parallax 1.467 mas. DR3 eclipsing-binary frequency 2.153819 d^-1 (period 0.4643 d). DR3 NSS two-body and acceleration: empty.
- Gaia DR4 TAP: G=11.705, parallax 1.518 mas. DR4 eclipsing-binary frequency 2.153807 d^-1. DR4 NSS two-body, including a single-id retry: empty. DR4 acceleration: empty.
- Czavalinga 2023 VizieR, GaiaDR3=1931502219567603456: header only.
- ADS `full:"155168028"`, `full:"TIC 155168028"`, `full:"1931502219567603456"`, `full:"NSVS 6143186"`: 0. arXiv export `all:155168028`: 0.
- Opened triple and quadruple lists named above: 155168028 absent.

The job lap of 630 d is not in the opened pages.

## TIC 445629492

PARTLY KNOWN

The pair is catalogued. No opened page reports a third star or an orbit near 108 d.

Opened catalogues and papers:
- VSX 60″ cone: V0761 Per, type EA/RS:, period 3.9926 d. That is half of 7.985 d.
- GCVS: V0761 Per, EA/RS:, period 3.9926 d, magMax 11.650.
- ASAS-SN 30″ cone: ASASSN-V J022453.75+580916.5, type VAR, no period, TIC 445629492, Gaia DR3 458889050537771648.
- Villanova: TIC 445629492 is listed (Tmag 10.9847, Teff 7256 K, sectors 18, 58, 85-86). "No associated EB entries found."
- Gaia DR3 TAP: G=11.486, RUWE 1.097, NSS flag 0, parallax 1.451 mas. DR3 eclipsing-binary frequency 0.125226 d^-1 (period 7.985 d). DR3 NSS two-body and acceleration: empty.
- Gaia DR4 TAP: G=11.501, parallax 1.469 mas. DR4 eclipsing-binary frequency 0.125228 d^-1. DR4 NSS: EclipsingBinary P=7.985405 d, e=0.0, i=89.930°. DR4 acceleration: JerkColour. No outer-orbit period.
- Czavalinga 2023 VizieR, GaiaDR3=458889050537771648: header only.
- ADS `full:"445629492"`, `full:"TIC 445629492"`, `full:"458889050537771648"`, `full:"V0761 Per"`, `abs:"V761 Per"`, `abs:"V0761 Per"`: 0. arXiv export `all:445629492`: 0.
- Opened triple and quadruple lists: 445629492 absent.

The job lap of about 108 d is not in the opened pages.

## BV CMi / TIC 321147653

PARTLY KNOWN

The pair is catalogued. WDS lists a 6″ visual companion. No opened page reports a 205 d third-star orbit.

Opened catalogues and papers:
- VSX name and 60″ cone: BV CMi, type EA, period 2.6824 d.
- GCVS: BV CMi, EA, period 2.6824 d, magMax 6.920, SpType B9.
- IBVS 4659 PDF: HIP 38987 = BV CMi, type EA:.
- ASAS-SN 30″ cone: header only.
- Villanova: this TESS ID is not in the catalog.
- Gaia DR3 TAP: G=6.968, RUWE 0.997, NSS flag 0, parallax 1.769 mas. DR3 eclipsing-binary frequency 0.372799 d^-1 (period 2.682 d). DR3 NSS two-body and acceleration: empty.
- Gaia DR4 TAP: G=6.976, parallax 1.610 mas. DR4 eclipsing-binary frequency 0.372807 d^-1. DR4 NSS: EclipsingSpectroSB1 P=2.682353 d, e=0.0, i=78.143°. DR4 acceleration: JerkColour. No outer-orbit period.
- WDS 20″ cone: 07588+0537 STF1168, first observed 1831, sep 6.00″, mag 6.970 and 14.60, DM +06 1840. That is a catalogued visual companion. No orbit is given on the opened row.
- O-C gateway: BV CMi, period 2.6825 d. The opened table has one Hipparcos minimum and no third-body period.
- Czavalinga 2023 VizieR, GaiaDR3=3095637127870898688: header only.
- ADS `full:"BV CMi"`: 4 hits. Opened IBVS 4659 names the star. ADS `abs:"BV CMi"` returned 2001BSAO...51...68S, whose title is about BG CMi, YY Dra and GK Persei; that paper was not used as BV CMi evidence. Zakirov 2009 is in the ADS hit list; the table was not opened (see failures). `full:"HIP 38987"` and `full:"HD 65396"`: 0. arXiv export `"BV CMi"` and `321147653`: 0.
- Opened triple and quadruple lists: 321147653 and BV CMi absent.
- Search-engine pages about AV CMi were not used.

The job lap of maybe 205 d is not in the opened pages.

## TIC 278352276

KNOWN

A four-star system and an outer orbit matching the job lap are already in opened catalogues and papers.

Opened catalogues and papers:
- Kostov et al. 2022 arXiv HTML 2202.05790, TGV-47: TIC 278352276, Gaia EDR3 2083748708463645952, pair A period 12.403102 d, pair B period 18.810761 d. Comments: prominent ETVs on both pairs. No outer period is printed on those rows.
- Majewski et al. 2025 arXiv HTML 2511.07554: TIC 278352276 is an HQND with a 38 au upper limit (Table 5: 37.6 au). The paper says K22 noted prominent primary and secondary ETVs, and that the ETVs are consistent with a compact quadruple. No 624 d period is printed.
- ADS `full:"278352276"` and `full:"TIC 278352276"` returned Majewski 2025. arXiv export `all:278352276` returned 0 even though the opened Majewski HTML contains that TIC.
- VSX 60″ cone: Gaia DR3 2083748708463645952, type E, period 3.63879 d. A neighbour HADS star is also in the cone.
- ASAS-SN 30″ cone: header only.
- Villanova: this TESS ID is not in the catalog.
- Gaia DR3 TAP: G=10.320, RUWE 0.845, NSS flag 0, parallax 1.326 mas. DR3 eclipsing-binary frequency 0.274817 d^-1 (period 3.639 d). DR3 NSS two-body and acceleration: empty.
- Gaia DR4 TAP: G=10.334, parallax 1.337 mas. DR4 eclipsing-binary table: this source id absent. DR4 NSS: Orbital P=628.596±8.768 d, e=0.411, i=85.667°. That matches the job lap of 624 d.
- Czavalinga 2023 VizieR, GaiaDR3=2083748708463645952: header only.
- Kostov 2024 arXiv HTML/PDF 2309.14200: 278352276 absent. Kostov 2026 machine-readable table: 278352276 absent.
- Other opened triple lists: 278352276 absent.

## V498 Cyg / TIC 13968858

KNOWN

A four-star system is already published, and Gaia DR4 reports an outer orbit matching the job lap of 291 d.

Opened catalogues and papers:
- Southworth 2022 arXiv HTML 2201.02516: V498 Cyg is a doubly eclipsing quadruple. Pair A period 3.48 d, pair B period 1.44 d. Table I lists TIC 13968858 and Gaia EDR3 2061233871414590208. Third light is about 10%; the paper says a fifth star is the most plausible source of that light. Eclipse-timing residuals of the two pairs are anti-correlated. The opened HTML does not print a 291 d outer period.
- ADS `title:"V498 Cyg"` and `abs:"V498 Cyg"` returned Southworth 2022 plus older photometric papers (Magalashvili 1978, Zakirov 2008, Mayer 1991, Diethelm 1980). Those older papers were not opened in full. arXiv export `all:"V498 Cyg"` returned Southworth 2022. arXiv export `all:13968858` returned 0 even though the opened Southworth HTML contains that TIC.
- VSX name search for V498 Cyg: header only. VSX 60″ cone: V0498 Cyg, type EA/DM, period 3.4848355 d. Neighbours: Gaia DR3 2061233871414589824 RRC 0.230 d, and ZTF J202314.37+390929.5 RS 7.430 d.
- GCVS: V0498 Cyg, EA/DM, period 3.4848355 d, SpType B1:III:.
- ASAS-SN 30″ cone: ASASSN-V J202310.82+390945.5, type VAR, no period, TIC 13968858, Gaia DR3 2061233871414590208.
- Villanova: TIC 13968858, signal period 3.485593847 d.
- Gaia DR3 TAP: G=9.543, RUWE 1.519, NSS flag 0, parallax 0.591 mas. DR3 eclipsing-binary frequency 0.286963 d^-1 (period 3.485 d). DR3 NSS two-body and acceleration: empty.
- Gaia DR4 TAP: G=9.577, parallax 0.518 mas. DR4 eclipsing-binary frequency 0.286951 d^-1. DR4 NSS: Orbital P=291.261±1.230 d, e=0.690, i=85.210°. That matches the job lap of 291 d.
- Czavalinga 2023 VizieR, GaiaDR3=2061233871414590208: header only.
- Kostov 2022/2024/2026 lists and the other opened triple lists: 13968858 and V498 Cyg absent, except Southworth 2022.

## Recent tight-triple lists, 2023 to December 2026

Opened and grepped for the five TICs, BV CMi, V498 Cyg, and the VSX names NSVS 6143186 and V0761 Per / V761 Per. None of those identifiers appear in:
- Czavalinga et al. 2023 A&A 670, A75 (VizieR queries by Gaia id: header only)
- Czavalinga et al. 2023 four triples, arXiv 2309.01639
- Rappaport et al. 2023 nine triples, arXiv 2301.13810
- Rappaport et al. 2024 seven triples, arXiv 2403.12041
- Mitnyan et al. 2024, arXiv 2402.01486
- Borkovits et al. 2025 Kepler-field revisit, arXiv 2502.09480
- Borkovits et al. 2025 ten ultracompact triples, arXiv 2510.04565
- Borkovits et al. 2026 NCVZ revisit, arXiv 2604.04004
- Borkovits et al. 2026 eight triples, arXiv 2610.31200
- Kostov et al. 2024 TIC 290061484, arXiv 2410.01711
- Powell et al. 2026 TIC 295741342, arXiv 2605.20080

TIC 278352276 is in Kostov 2022 and Majewski 2025, as above. V498 Cyg is in Southworth 2022, as above.
