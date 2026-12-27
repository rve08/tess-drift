TIC 353265013: PARTLY KNOWN
TIC 190498704: KNOWN
TIC 45813458: PARTLY KNOWN
TIC 32304746: KNOWN
TIC 144637761: PARTLY KNOWN
TIC 122501841: KNOWN
TIC 390299306: PARTLY KNOWN
TIC 50492743: KNOWN
TIC 278520683: KNOWN
TIC 127011022: PARTLY KNOWN
TIC 187663930: PARTLY KNOWN
TIC 202664216: PARTLY KNOWN

# Novelty check of twelve stars (job 35-grok-novelty-eight)

Grok, 2026-12-26. Labels use only pages and catalogue queries that were opened. A missing ADS or arXiv hit is a missing hit, not proof that a claim is unpublished. "I found no earlier detection" is not "new". Search-engine synthesis was not used as evidence. Other teams' board messages, LOG.md lines, and result files were not used as novelty evidence. Positions and Gaia numbers come from opened ExoFOP JSON and TIC VizieR `IV/38/tic` rows for the twelve TIC numbers named in the job. Rule: `teams/grok/RULE_novelty_twelve.md`, SHA-256 `330DABAB7250B29A7A2B86C61F3E131B1A5DFC4BB61D97A51727276313A9BF1E`.

Five stars already have a published long Gaia orbit: a DR4 VIMO period, a DR4 SB1 period, or a DR3 SB1 period. The other seven are catalogued eclipsing or variable stars, or published quadruple / doubly eclipsing candidates. No opened page reports the 214 d, 2,770 d, or 1,950 d outer laps named in the job. Gaia DR4 TrendSB1 or VIMA rows, and a Gaia DR3 acceleration or VIMF row, are NSS flags without a long period. They do not by themselves make a star KNOWN under the frozen rule. A short Gaia eclipse period is not an outer lap. Kostov's "potential ETVs" note is not a measured slow wave or an outer lap. The job lap guesses are not used as evidence.

## Places searched, and places that failed

Opened:
- ExoFOP JSON for all twelve TICs. Cache: `teams/grok/cache/novelty_twelve/exofop/`.
- TIC VizieR `IV/38/tic` by TIC for all twelve, after `IV/39/tic82` returned only a header.
- Gaia ESA TAP: DR3 `gaia_source`, `nss_two_body_orbit`, `vari_eclipsing_binary`, `vari_classifier_result`, `nss_non_linear_spectro`; DR4 `gaia_source`, `nss_two_body_orbit`, `vari_eclipsing_binary`, `nss_acceleration_astro`, `nss_non_linear_spectro`. Cache: `gaia/`.
- Gaia DR3 VizieR `I/355/gaiadr3`, `I/358/veb`, and `I/357` by source id. Harvard VizieR.
- VSX via Harvard VizieR `B/vsx/vsx` 30″ cones for all twelve.
- ASAS-SN live 1° cones, and VizieR `II/366/catv2021` 30″ cones.
- GCVS, WDS, SB9, and ATLAS Harvard VizieR 30″ cones.
- ASAS-3 VizieR `II/264/asas3` 20″ cones. ZTF `J/ApJS/249/18/table2` 20″ cones: empty for all twelve.
- Prša TESS EB `J/ApJS/258/16` by TIC: empty for all twelve.
- Kepler ETV: Borkovits 2016 `J/MNRAS/455/4136/table2` 20″ cones. OGLE ETV: Hajdu 2019 `J/MNRAS/485/2562` 20″ cones.
- TESS lists: Kostov 2022 `J/ApJS/259/66` cones and table1 TIC searches; Kostov 2024 `J/MNRAS/527/3995` cones, full `targets` and `bincomp` downloads, arXiv HTML/PDF 2309.14200; Kostov 2026 `J/AJ/171/29/table2` TIC searches.
- ASAS-SN extra-physics: Rowan 2023 `J/MNRAS/520/2386` cones, TIC search, and arXiv HTML/PDF 2210.06486.
- Zasche 2022 `J/A+A/664/A96` full download and arXiv HTML 2205.03934.
- LAMOST / W UMa: Yang 2020 `J/ApJS/249/31` cones; Latković 2021 `J/ApJS/254/10` cones.
- Czavalinga 2023 `J/A+A/670/A75` by Gaia id: empty for all twelve.
- ADS Search API for each TIC, each Gaia DR3 id, VSX names, TYC names, ASAS-SN names, 2MASS names, TGV-102, TGV-119, and 2026 Gaia DR4 triple/ETV papers. Cache: `ads/`.
- arXiv export API for each TIC and each Gaia DR3 id: 0 entries.
- arXiv PDF for 2612.32025, 2612.07386, 2612.04293, and 2612.04623, grepped for the twelve TICs and Gaia ids. Arenou 2612.04623 lists Gaia DR3 5621637682477223040 and 5303294470289151104 in the VIMO reference-flux table. The other three PDFs had no hits.

Could not open, or opened only a failure page:
- SIMBAD CDS `sim-id`: HTTP 404. Strasbourg `sim-id`: HTTP 404. Harvard SIMBAD opened TIC 32304746, 45813458, 144637761, 122501841, 50492743, 278520683, and 187663930. Harvard timed out for TIC 353265013, 190498704, 390299306, 127011022, and 202664216, and for every Gaia-id retry.
- AAVSO VSX HTML/API: HTTP 504. The VizieR VSX rows were opened instead.
- First ASAS-SN live cone for TIC 353265013: HTTP 429. A later retry opened and found no variables. VizieR ASAS-SN was empty for that star.
- Gaia TAP: intermittent HTTP 503. DR3 `gaia_source` for the third batch failed after retries; the VizieR `I/355` rows opened. DR3 `nss_acceleration_astro` failed after retries; the DR3 acceleration and VIMF rows that did open are from `I/357`.
- ADS `object:"TIC …"` and `object:"Gaia DR3 …"` returned HTTP 400. The `full:` queries are the ones used.
- ADS `"SSS_J095751.4-395550"` returned 106 SuperCOSMOS hits unrelated to this star.
- ADS TIC 144637761 returned one unrelated fish-farm paper.
- ADS abstract pages for 2020AJ....160...83S and 2017MNRAS.469.3688D opened as Science Explorer redirects, not the papers. SIMBAD lists those bibcodes for TIC 50492743 and 45813458.
- First Kostov fetch used arXiv 2308.07856, which is an unrelated mathematics paper. The later 2309.14200 HTML and PDF are the Kostov 2024 pages used here. The printed Table 1 in that PDF is partial; TIC 202664216 is in the opened VizieR full tables.
- Zasche 2022 PDF text extract failed. The arXiv HTML and the VizieR table opened.
- Zasche VizieR `J/A+A/664/A96/table2` does not exist. The parent-catalogue download opened table1 and the doubly eclipsing table.

## TIC 353265013

PARTLY KNOWN

Known names: TIC 353265013, 2MASS J19150808+2036485, Gaia DR3 4516908390991003904, UCAC4 554-083019.

Known eclipsing pair: yes. VSX lists Gaia DR3 4516908390991003904 as E, period 0.259724 d. ATLAS lists period 0.259715 d, class dubious. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 3.85025 d^-1. ASAS-SN VizieR and live cones: empty. SIMBAD Harvard timed out.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 1. Gaia DR3 `I/357` lists Acceleration9, with no period. Gaia DR3 and DR4 two-body outer orbits: none. Opened ETV lists: absent. ADS TIC, Gaia, and 2MASS queries: 0.

## TIC 190498704

KNOWN

Known names: TIC 190498704, 2MASS J08534437-3953171, Gaia DR3 5621637682477223040, ASAS J085344-3953.3, ASASSN-V J085344.36-395316.9.

Known eclipsing pair: yes. VSX lists ASAS J085344-3953.3 as ESD|EC, period 0.396770 d, G4V+G4V. ASAS-3 lists ESD/EC, period 0.396770 d. ASAS-SN lists EW, period 0.39677 d. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 2.52031 d^-1.

Third star, slow eclipse-time wave, or outer lap: yes. Gaia DR4 `nss_two_body_orbit` lists VIMO, period 2981.09 d, eccentricity 0.524, inclination 65.0 deg. Arenou et al. 2026, arXiv 2612.04623, opened PDF, defines VIMO as a full Keplerian orbit of the variable component, and lists this Gaia id in the VIMO reference-flux table. Gaia DR4 also lists TrendSB1, with no period. Gaia DR3 NSS flag 0. Opened ETV lists: absent. ADS Gaia query: 1 hit, the Arenou processing paper. The job does not name a lap for this hidden-third-star target.

## TIC 45813458

PARTLY KNOWN

Known names: TIC 45813458, 2MASS J09575147-3955511, Gaia DR3 5419764053383299328, SSS_J095751.4-395550, CRTS J095751.4-395550, ASASSN-V J095751.56-395551.1.

Known eclipsing pair: yes. VSX lists SSS_J095751.4-395550 as EW, period 0.300998 d. ASAS-SN lists EW, period 0.30100 d. SIMBAD lists EB*. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 3.32232 d^-1.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 0. Gaia DR3 and DR4 two-body outer orbits: none. Gaia DR4 NSS lists VIMA4, with no long period. Opened ETV lists: absent. ADS TIC, Gaia, CRTS, and ASAS-SN queries: 0 useful hits.

## TIC 32304746

KNOWN

Known names: TIC 32304746, BD-07 2203, 2MASS J07493547-0801381, Gaia DR3 3042596102832555648, TYC 5411-398-1, ASAS J074935-0801.6, ASASSN-V J074935.42-080140.0, PPM 190677. SIMBAD notes TYC 5411-398-2 = TYC 5411-398-1, not a double star. WDS lists TDS5236 at 0.4″.

Known eclipsing pair: yes. VSX lists ASAS J074935-0801.6 as EC|ESD, period 0.404017 d, G0. ASAS-3 lists EC/ESD, period 0.404017 d. SIMBAD lists EB*. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 2.47499 d^-1. Gaia DR4 NSS also lists EclipsingBinary 0.40405 d. ASAS-SN lists VAR, period 728.21 d.

Third star, slow eclipse-time wave, or outer lap: yes. Gaia DR4 `nss_two_body_orbit` lists SB1ScanAngleK1, period 2200.68 d, eccentricity 0.326. A Gaia long SB1 period is an outer spectroscopic orbit under the frozen rule. Gaia DR4 also lists VIMA4. Gaia DR3 NSS flag 0. The ASAS-SN 728 d VAR period is not an eclipse-time wave or an outer lap. Opened ETV lists: absent. ADS queries: 0.

## TIC 144637761

PARTLY KNOWN

Known names: TIC 144637761, 2MASS J15190099-4219495, Gaia DR3 6004020789809996032, TYC 7830-84-1, ASAS J151901-4219.8, ASASSN-V J151901.01-421949.5.

Known eclipsing pair: yes. VSX lists ASAS J151901-4219.8 as EC|ESD, period 0.370032 d. ASAS-3 lists EC/ESD, period 0.370030 d. ASAS-SN lists EW, period 0.37002 d. SIMBAD lists EB*. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 2.70250 d^-1.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 1. Gaia DR3 `I/357` lists VIMF, with no period. Gaia DR4 NSS lists VIMA4, with no long period. Gaia DR3 and DR4 two-body outer orbits: none. Opened ETV lists: absent. ADS queries: 0 useful hits.

## TIC 122501841

KNOWN

Known names: TIC 122501841, 2MASS J08544516-5914227, Gaia DR2 5303294470274811136, Gaia DR3 5303294470289151104, TYC 8594-2495-1, ASAS J085445-5914.4, ASASSN-V J085445.20-591422.7.

Known eclipsing pair: yes. VSX lists ASAS J085445-5914.4 as EC, period 0.356527 d. ASAS-3 lists EC, period 0.356527 d. ASAS-SN lists VAR with no period. SIMBAD lists EB*. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 2.80486 d^-1. TIC VizieR still carries the DR2 Gaia id.

Third star, slow eclipse-time wave, or outer lap: yes. Gaia DR4 `nss_two_body_orbit` lists VIMO, period 3066.88 d, eccentricity 0.397, inclination 145.0 deg. Arenou et al. 2026 lists this Gaia DR3 id in the VIMO reference-flux table. Gaia DR4 also lists TrendSB1, with no period. Gaia DR3 NSS flag 0. The DR2 id is absent from DR3 `gaia_source` and from DR4 two-body. Opened ETV lists: absent. ADS Gaia query: 1 hit, the Arenou processing paper.

## TIC 390299306

PARTLY KNOWN

Known names: TIC 390299306, 2MASS J17574490-5057336, Gaia DR3 5947022175748224768, WISE J175744.9-505733.

Known eclipsing pair: yes. VSX lists WISE J175744.9-505733 as EW, period 0.3878349 d. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 2.57569 d^-1. ASAS-SN VizieR and live cones: empty. SIMBAD Harvard timed out.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 0. Gaia DR3 and DR4 two-body outer orbits: none. Gaia DR4 NSS lists VIMA2, with no long period. Opened ETV lists: absent. ADS queries: 0.

## TIC 50492743

KNOWN

Known names: TIC 50492743, 2MASS J02291758-7745215, Gaia DR3 4632931233072288896, TYC 9353-516-1, ASAS J022917-7745.3, ASASSN-V J022917.55-774521.1, RAVE J022917.6-774522.

Known eclipsing pair: yes. VSX lists ASAS J022917-7745.3 as EC|ESD, period 0.602140 d. ASAS-3 lists EC/ESD, period 0.602140 d. ASAS-SN lists EW, period 0.60215 d. SIMBAD lists EB*. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 1.66069 d^-1.

Third star, slow eclipse-time wave, or outer lap: yes. Gaia DR4 `nss_two_body_orbit` lists SB1, period 1728.78 d, eccentricity 0.404. A Gaia long SB1 period is an outer spectroscopic orbit under the frozen rule. Gaia DR4 also lists VIMA4. Gaia DR3 NSS flag 0. Opened ETV lists: absent. ADS queries: 0.

## TIC 278520683

KNOWN

Known names: TIC 278520683, 2MASS J08040137-8240063, Gaia DR3 5194562975131598208, TYC 9506-1637-1, ASASSN-V J080401.35-824006.3 / J080401.44-824006.2.

Known eclipsing pair: yes from Gaia DR4, not from VSX or ASAS-SN. VSX lists ASASSN-V J080401.35-824006.3 as DSCT, period 0.177781 d. ASAS-SN lists DSCT, period 0.17778 d. SIMBAD lists SB*. Gaia DR3 classifier did not return ECL in the opened batch; Gaia DR3 `I/358/veb` had no data row. Gaia DR4 lists EclipsingBinary, period 0.35556 d, and DR4 EB frequency 2.81246 d^-1.

Third star, slow eclipse-time wave, or outer lap: yes. Gaia DR3 `nss_two_body_orbit` and `I/357` list SB1, period 941.11 d. A Gaia DR3 SB1 long period is an outer spectroscopic orbit under the frozen rule. Gaia DR3 NSS flag 2. Gaia DR4 NSS lists TrendSB1, with no period. Opened ETV lists: absent. ADS queries: 0.

## TIC 127011022

PARTLY KNOWN

Known names: TIC 127011022, 2MASS J07460146-2528182, Gaia DR3 5614373041669940480, GDS_J0746014-252818, ASASSN-V J074601.35-252817.9, TGV-102.

Known eclipsing pair: yes, and a published quadruple candidate. VSX lists GDS_J0746014-252818 as VAR, no period. ASAS-SN lists EA, period 2.8549 d. Kostov et al. 2024, arXiv HTML/PDF 2309.14200 and VizieR `J/MNRAS/527/3995`, list TGV-102 with two eclipsing periods, 2.2689 d and 2.8549 d. Gaia DR3 class ECL; DR4 EB period 2.85494 d. ATLAS class dubious.

Third star, slow eclipse-time wave, or outer lap: no opened page reports the 214 d lap named in the job, or any outer lap of the two pairs. Kostov comments: "potential ETVs" and "PB potentially half". That is not a measured slow wave or an outer period. Gaia DR3 NSS flag 0. Gaia DR3 and DR4 two-body outer orbits: none. Rowan, Zasche, Kepler, OGLE, and Kostov 2022/2026 lists: absent. ADS TIC, Gaia, TGV-102, and ASAS-SN queries: 0. SIMBAD Harvard timed out.

## TIC 187663930

PARTLY KNOWN

Known names: TIC 187663930, 2MASS J07230489-1100435, Gaia DR3 3046862100568754816, ASASSN-V J072304.90-110043.5, ASASSN-V J072304.97-110042.9, ATO J110.7704-11.0120.

Known eclipsing pair: yes, and a published doubly eclipsing candidate. VSX lists ASASSN-V J072304.90-110043.5 as EA, period 2.552980 d. ASAS-SN lists EA, period 2.5530 d. ATLAS lists DBF, period 2.552304 d. SIMBAD lists EB*. Zasche et al. 2022, arXiv HTML 2205.03934 and VizieR `J/A+A/664/A96`, list TIC 187663930 as EA + EA, periods 2.553083 d and 2.2011469 d, note "eccentric pair B". Rowan 2023 lists extra_eclipses, period 2.55313 d, P2 empty. Gaia DR3 and DR4 classify it as an eclipsing binary; DR4 EB period 2.55311 d. The ASAS-SN VizieR cone row carries Gaia DR3 3046862104875145472 and TIC 751991152; VSX, Rowan, Zasche, and Gaia TAP match the ExoFOP position and Gaia DR3 3046862100568754816.

Third star, slow eclipse-time wave, or outer lap: no opened page reports the 2,770 d lap named in the job, or any outer lap of the two pairs. Zasche reports two inner periods, not an outer period. Rowan extra_eclipses with empty P2 is not an outer lap. Gaia DR3 NSS flag 0. Gaia DR3 and DR4 two-body outer orbits: none. Kostov 2022/2024/2026 lists: absent. ADS ASAS-SN name query: 1 hit, the Zasche 2022 paper.

## TIC 202664216

PARTLY KNOWN

Known names: TIC 202664216, 2MASS J00301812+5338327, Gaia DR3 416537374463489664, TGV-119.

Known eclipsing pair: yes, and a published quadruple candidate. VSX lists Gaia DR3 416537374463489664 as E, period 3.983840 d. ATLAS class dubious. Kostov et al. 2024 VizieR full tables list TGV-119 with two eclipsing periods, 1.9919 d and 4.0076 d. The printed Table 1 in the opened arXiv PDF is partial and does not include this TIC. Gaia DR3 class ECL; DR3 EB period 3.98384 d. ASAS-SN VizieR and live cones: empty. SIMBAD Harvard timed out.

Third star, slow eclipse-time wave, or outer lap: no opened page reports the 1,950 d lap named in the job, or any outer lap of the two pairs. Gaia DR3 NSS flag 0. Gaia DR3 and DR4 two-body outer orbits: none. Opened ETV lists: absent. ADS TIC, Gaia, TGV-119, and 2MASS queries: 0.
