TIC 272082148: PARTLY KNOWN
TIC 63219967: PARTLY KNOWN
TIC 383190695: PARTLY KNOWN
TIC 419472072: PARTLY KNOWN
TIC 24077360: PARTLY KNOWN
TIC 288549085: PARTLY KNOWN
TIC 263306118: PARTLY KNOWN
TIC 243569925: PARTLY KNOWN
TIC 450338244: KNOWN
TIC 26271720: PARTLY KNOWN
TIC 51172131: KNOWN
TIC 77259751: PARTLY KNOWN
TIC 192818571: KNOWN
TIC 429045307: PARTLY KNOWN
TIC 422252417: PARTLY KNOWN
TIC 20573436: PARTLY KNOWN
TIC 245131999: PARTLY KNOWN
TIC 210037094: PARTLY KNOWN
Gaia DR4 5593826360487373696: KNOWN

# Novelty check of eighteen hidden-third-star targets and one Gaia giant (job 37-grok-novelty-ten)

Grok, 2026-12-26. Labels use only pages and catalogue queries that were opened. A missing ADS or arXiv hit is a missing hit, not proof that a claim is unpublished. "I found no earlier detection" is not "new". Search-engine synthesis was not used as evidence. Other teams' board messages, LOG.md lines, and result files were not used as novelty evidence. Positions and Gaia numbers come from opened ExoFOP JSON and TIC VizieR `IV/38/tic` rows for the eighteen TIC numbers named in the job, and from opened Gaia TAP rows for Gaia DR4 5593826360487373696. Rule: `teams/grok/RULE_novelty_ten.md`, SHA-256 `8A719C5BE2DF0ACDD0B4251ECEB2A0A7F20431A7DA9EAE88C8DC09D0D8B4913E`.

Three of the eighteen TIC stars already have a published long Gaia orbit: a DR3 AstroSpectroSB1 period, or a DR4 SB1 period. The other fifteen are catalogued eclipsing or variable stars. No opened page reports a third star, a slow eclipse-time wave, or an outer lap for those fifteen. A short Gaia eclipse period is not an outer lap. Gaia DR3 Acceleration7 without a long period is not an outer lap. Gaia DR4 EclipsingBinary rows with periods under 1 d are the inner pairs.

The Gaia source is catalogued as TIC 150085705, ASASSN-V J074823.43-342305.3, and 2MASS 07482343-3423053. TIC lists luminosity class GIANT. VSX lists VAR with no period. ASAS-SN lists type L, non-periodic. Gaia DR4 `nss_two_body_orbit` lists Orbital, period 299.11 d, eccentricity 0.304, inclination 88.73 deg. El-Badry 2026, arXiv 2612.30798, opened PDF and HTML, lists the same source in Table B1 as a luminous giant with Porb 299.29 d, and notes that Gaia Collaboration et al. (2026c) classified the DR4 Orbital solution as refuted because the source is eclipsing. That opened paper reports a giant with eclipses and a 299 d orbit.

## Places searched, and places that failed

Opened:
- ExoFOP JSON for all eighteen TICs. Cache: `teams/grok/cache/novelty_ten/exofop/`.
- TIC VizieR `IV/38/tic` by TIC for all eighteen, and by TIC 150085705 for the giant.
- Gaia ESA TAP: DR3 `gaia_source`, `nss_two_body_orbit`, `vari_eclipsing_binary`, `vari_classifier_result`, `nss_non_linear_spectro`; DR4 `gaia_source`, `nss_two_body_orbit`, `vari_eclipsing_binary`, `nss_acceleration_astro`, `nss_non_linear_spectro`. Cache: `gaia/`. Requests used at most 3 stars.
- Gaia DR3 VizieR `I/355/gaiadr3`, `I/358/veb`, and `I/357` by source id. Harvard VizieR.
- VSX via Harvard VizieR `B/vsx/vsx` 30″ cones.
- ASAS-SN live 1° cones, and VizieR `II/366/catv2021` 30″ cones.
- GCVS, WDS, SB9, and ATLAS Harvard VizieR 30″ cones.
- ASAS-3 VizieR `II/264/asas3` 20″ cones. ZTF `J/ApJS/249/18/table2` 20″ cones.
- Prša TESS EB `J/ApJS/258/16` by TIC.
- Kepler: KIC VizieR `V/133/kic` for KIC 9842072; Kirk 2016 heartbeat table `J/AJ/151/68/table1` by KIC; Borkovits 2016 `J/MNRAS/455/4136/table2` 20″ cones.
- OGLE ETV: Hajdu 2019 `J/MNRAS/485/2562` 20″ cones.
- TESS lists: Kostov 2022 `J/ApJS/259/66` cones and table1 TIC searches; Kostov 2024 `J/MNRAS/527/3995` cones and targets TIC searches; Kostov 2026 `J/AJ/171/29/table2` TIC searches.
- ASAS-SN extra-physics: Rowan 2023 `J/MNRAS/520/2386` cones.
- Zasche 2022 `J/A+A/664/A96` 20″ cones.
- LAMOST / W UMa: Yang 2020 `J/ApJS/249/31` cones; Latković 2021 `J/ApJS/254/10` cones.
- Czavalinga 2023 `J/A+A/670/A75` by Gaia id.
- ADS Search API for each TIC, each Gaia DR3 id, VSX names, TYC names, ASAS-SN names, KIC 9842072, BX CrB, the giant names, and 2026 Gaia DR4 triple/ETV/BH papers. Cache: `ads/`.
- arXiv export API for each TIC and each Gaia DR3 id.
- arXiv PDF/HTML for 2612.32025, 2612.07386, 2612.04293, 2612.04623, and 2612.30798, grepped for the eighteen TICs, the Gaia ids, KIC 9842072, and BX CrB. OpenOrbit 2612.30798 lists Gaia DR4 5593826360487373696. The other opened PDFs had no hits for these ids. Kostov 2024 and Rowan 2023 text from the previous job cache also had no hits.
- BRNO Contributions #39, arXiv 1606.00369, opened PDF, lists three BX CrB secondary minima with blank O-C.

Could not open, or opened only a failure page:
- SIMBAD CDS `sim-id`: HTTP 404. Strasbourg `sim-id`: HTTP 404. Harvard SIMBAD timed out for every TIC, every Gaia id, and the giant. SIMBAD TAP: HTTP 404.
- AAVSO VSX HTML/API: HTTP 504. The VizieR VSX rows were opened instead, except TIC 243569925, whose VizieR VSX cone returned no table.
- Gaia TAP: intermittent HTTP 503 and HTTP 400. DR3 `nss_acceleration_astro` failed for every batch after retries; the DR3 acceleration and NSS rows that did open are from `I/357`. DR4 `vari_classifier_result`, `vari_summary`, and `vari_long_period_variable` for the giant failed. The giant DR4 Orbital row did open.
- Kirk 2013 `J/ApJS/208/4` and `B/kepler/catalog`: table or catalogue not found. KIC `V/133/kic` and Kirk 2016 heartbeat table opened.
- ADS TIC 51172131 returned 11 unrelated materials-science papers. ADS `"BX CrB"` returned one unrelated crystal paper and the BRNO minima paper.
- TIC VizieR `IV/38/tic` by `GAIA=5593826360487373696` returned only a header. The later `TIC=150085705` row opened.

## TIC 272082148

PARTLY KNOWN

Known names: TIC 272082148, KIC 9842072, 2MASS J19443537+4637066, Gaia DR3 2080432443944740992, ZTF J194435.36+463706.6, ASASSN-V J194435.34+463706.9.

Known eclipsing pair: yes. VSX lists ZTF J194435.36+463706.6 as EW, period 0.264113 d. ASAS-SN lists EW, period 0.26410 d. ATLAS lists period 0.264102 d. ZTF lists EW, period 0.264113 d. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 3.78635 d^-1. KIC `V/133/kic` lists KIC 9842072. Kirk 2016 heartbeat table: absent.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 0. Gaia DR3 and DR4 two-body outer orbits: none. Opened ETV lists: absent. ADS TIC, Gaia, KIC, ZTF, and ASAS-SN queries: 0.

## TIC 63219967

PARTLY KNOWN

Known names: TIC 63219967, 2MASS J10290970+1701169, Gaia DR3 3890176631331173376, ASASSN-V J102909.70+170116.9.

Known eclipsing pair: yes. VSX lists Gaia DR3 3890176631331173376 as E, period 0.280626 d. ASAS-SN lists EW, period 0.28062 d. ATLAS lists period 0.280625 d. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 3.56346 d^-1. Gaia DR4 NSS lists EclipsingBinary, period 0.28062 d.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 0. Gaia DR3 two-body: none. Opened ETV lists: absent. ADS queries: 0.

## TIC 383190695

PARTLY KNOWN

Known names: TIC 383190695, TYC 0238-00235-1, 2MASS J09301957+0416496, Gaia DR3 3851755945549889664, ASAS J093020+0416.8, ASASSN-V J093019.53+041649.7.

Known eclipsing pair: yes. VSX lists ASAS J093020+0416.8 as EC|DSCT|ESD, period 0.259172 d. ASAS-3 lists EC/DSCT/ESD, period 0.259172 d. ASAS-SN lists EW, period 0.25917 d. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 3.85859 d^-1. WDS lists BAL2836 at 5.9″.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 0. Gaia DR3 and DR4 two-body outer orbits: none. Opened ETV lists: absent. ADS queries: 0.

## TIC 419472072

PARTLY KNOWN

Known names: TIC 419472072, 2MASS J21100235+2926255, Gaia DR3 1851500963259753856, ZTF J211002.34+292625.5.

Known eclipsing pair: yes. VSX lists ZTF J211002.34+292625.5 as EW, period 0.442184 d. ZTF lists EW, period 0.442184 d. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 2.26146 d^-1. ASAS-SN VizieR and live cones: empty.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 0. Gaia DR3 and DR4 two-body outer orbits: none. Opened ETV lists: absent. ADS queries: 0.

## TIC 24077360

PARTLY KNOWN

Known names: TIC 24077360, BX CrB, 2MASS J16022960+3733303, Gaia DR3 1379241370296128768, ASASSN-V J160229.64+373330.9.

Known eclipsing pair: yes. VSX lists BX CrB as EW, period 0.358840 d, G3. GCVS lists BX CrB as EW, period 0.358840 d. ASAS-SN lists EW, period 0.35883 d. ATLAS lists period 0.358834 d. ZTF lists EW, period 0.358849 d. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 2.78681 d^-1. BRNO #39 lists three secondary minima of BX CrB with blank O-C.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. The BRNO minima are eclipse times, not a slow wave or an outer lap. Gaia DR3 NSS flag 0. Gaia DR3 and DR4 two-body outer orbits: none. Opened ETV lists: absent. ADS BX CrB query: the BRNO paper and one unrelated crystal paper.

## TIC 288549085

PARTLY KNOWN

Known names: TIC 288549085, TYC 5538-01442-1, 2MASS J12472007-1148356, Gaia DR3 3529538466688704640, ASAS J124720-1148.6, ASASSN-V J124720.02-114835.7.

Known eclipsing pair: yes. VSX lists ASAS J124720-1148.6 as ESD|DSCT|DSCTr|EC, period 0.392886 d. ASAS-3 lists the same types, period 0.392886 d. ASAS-SN lists EW, period 0.39287 d. ATLAS lists period 0.392881 d. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 2.54533 d^-1. Gaia DR4 NSS lists EclipsingBinary, period 0.39288 d.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 0. Gaia DR3 two-body: none. Opened ETV lists: absent. ADS queries: 0.

## TIC 263306118

PARTLY KNOWN

Known names: TIC 263306118, TYC 9260-01227-1, 2MASS J15363917-6816371, Gaia DR3 5820330811008642560, ASAS J153639-6816.6, ASASSN-V J153639.17-681636.6.

Known eclipsing pair: yes. VSX lists ASAS J153639-6816.6 as ESD, period 0.393049 d, F2IV. ASAS-3 lists ESD, period 0.393049 d. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 2.54440 d^-1. Gaia DR4 NSS lists EclipsingBinary, period 0.39302 d. ASAS-SN lists VAR with no period.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 0. Gaia DR3 two-body: none. Opened ETV lists: absent. ADS queries: 0.

## TIC 243569925

PARTLY KNOWN

Known names: TIC 243569925, 2MASS J20394712+1922514, Gaia DR3 1814186046872177792, ASASSN-V J203947.12+192251.3.

Known eclipsing pair: yes. ASAS-SN lists EB, period 0.53421 d. ATLAS lists period 0.534197 d. ZTF lists EW, period 0.534193 d. Gaia DR3 class ECL; DR3 EB frequency 1.87192 d^-1. Gaia DR3 `I/357` and `nss_two_body_orbit` list EclipsingBinary, period 0.53421 d. VSX VizieR cone opened without a table.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. The 0.534 d Gaia NSS period is the inner eclipse period, not an outer lap. Gaia DR3 NSS flag 4. Opened ETV lists: absent. ADS queries: 0.

## TIC 450338244

KNOWN

Known names: TIC 450338244, 2MASS J13193773+2301138, Gaia DR3 1445773647822084352, ZTF J131937.77+230113.9, ASASSN-V J131937.75+230113.7.

Known eclipsing pair: yes. VSX lists ZTF J131937.77+230113.9 as EW, period 0.247141 d. ASAS-SN lists EW, period 0.24714 d. ZTF lists EW, period 0.247141 d. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 4.04629 d^-1.

Third star, slow eclipse-time wave, or outer lap: yes. Gaia DR3 `nss_two_body_orbit` and `I/357` list AstroSpectroSB1, period 731.75 d. Czavalinga et al. 2023, VizieR `J/A+A/670/A75`, list ZTF J131937.77+230113.9 as AstroSpectroSB1, inner period 0.247141 d, outer period 731.752 d. A Gaia DR3 SB1 long period is an outer spectroscopic orbit under the frozen rule. Gaia DR3 NSS flag 3. Opened ETV lists: absent. ADS queries: 0.

## TIC 26271720

PARTLY KNOWN

Known names: TIC 26271720, 2MASS J14523060-0939068, Gaia DR3 6326203874565908224, ASAS J145231-0939.1, ASASSN-V J145230.64-093906.9.

Known eclipsing pair: yes. VSX lists ASAS J145231-0939.1 as EW, period 0.333875 d. ASAS-3 lists ESD/EC, period 0.333876 d. ASAS-SN lists EW, period 0.33387 d. ATLAS lists period 0.333877 d. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 2.99514 d^-1.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 0. Gaia DR3 and DR4 two-body outer orbits: none. Opened ETV lists: absent. ADS queries: 0.

## TIC 51172131

KNOWN

Known names: TIC 51172131, TYC 3781-00172-1, 2MASS J07201639+5413289, Gaia DR3 987186108294034560, ASASSN-V J072016.39+541329.0.

Known eclipsing pair: yes. VSX lists TYC 3781-172-1 as EW, period 0.354395 d. ASAS-SN lists EW, period 0.35440 d. ATLAS lists period 0.354398 d. ZTF lists EW, period 0.354395 d. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 2.82170 d^-1.

Third star, slow eclipse-time wave, or outer lap: yes. Gaia DR4 `nss_two_body_orbit` lists SB1, period 310.57 d, eccentricity 0.189. A Gaia long SB1 period is an outer spectroscopic orbit under the frozen rule. Gaia DR3 NSS flag 0. Gaia DR3 two-body: none. Opened ETV lists: absent. ADS TIC query: 11 unrelated papers. ADS TYC and ASAS-SN queries: 0.

## TIC 77259751

PARTLY KNOWN

Known names: TIC 77259751, 2MASS J02432674+3545030, Gaia DR3 140972715124218496, ZTF J024326.75+354502.9, ASASSN-V J024326.90+354500.5.

Known eclipsing pair: yes. VSX lists ZTF J024326.75+354502.9 as EW, period 0.289480 d. ASAS-SN lists EW, period 0.28947 d. ZTF lists EW, period 0.289480 d. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 3.45461 d^-1.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 1. Gaia DR3 `I/357` lists Acceleration7, with no period. Gaia DR3 and DR4 two-body outer orbits: none. Opened ETV lists: absent. ADS queries: 0.

## TIC 192818571

KNOWN

Known names: TIC 192818571, 2MASS J17411812-2956168, Gaia DR3 4056955945217837312.

Known eclipsing pair: yes from Gaia DR4, not from VSX. VSX lists Gaia DR3 4056955945217837312 as DSCT|GDOR|SXPHE, no period, F. Gaia DR3 class DSCT|GDOR|SXPHE. Gaia DR3 `I/358/veb`: no data row. Gaia DR4 EB frequency 3.15009 d^-1. ASAS-SN VizieR and live cones: empty.

Third star, slow eclipse-time wave, or outer lap: yes. Gaia DR3 `nss_two_body_orbit` and `I/357` list AstroSpectroSB1, period 996.12 d. A Gaia DR3 SB1 long period is an outer spectroscopic orbit under the frozen rule. Gaia DR3 NSS flag 3. Czavalinga 2023: absent. Opened ETV lists: absent. ADS queries: 0.

## TIC 429045307

PARTLY KNOWN

Known names: TIC 429045307, TYC 2709-00425-1, 2MASS J21073106+3441388, Gaia DR3 1867154847749958784.

Known eclipsing pair: yes from Gaia DR4. Gaia DR4 EB frequency 3.11129 d^-1. Gaia DR4 NSS lists EclipsingBinary, period 0.32141 d. Gaia DR3 `I/358/veb`: no data row. Gaia DR3 `phot_variable_flag` NOT_AVAILABLE. VSX 30″ cone: empty. ASAS-SN VizieR and live cones: empty. ATLAS lists period 0.321408 d, class MSINE. WDS lists GRV 420 at 22.2″.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. The 0.321 d Gaia DR4 period is the inner eclipse period. Gaia DR3 NSS flag 0. Gaia DR3 two-body: none. Opened ETV lists: absent. ADS queries: 0.

## TIC 422252417

PARTLY KNOWN

Known names: TIC 422252417, TYC 0883-00364-1, 2MASS J12562945+0849205, Gaia DR3 3733936029025094144, ASAS J125630+0849.3, ASASSN-V J125629.48+084920.4.

Known eclipsing pair: yes. VSX lists ASAS J125630+0849.3 as ESD|ED, period 0.493213 d. ASAS-3 lists ESD/ED, period 0.493213 d. ASAS-SN lists EA, period 0.98643 d. Prša 2022 lists TIC 422252417, period 0.493221 d. Gaia DR3 EB frequency 2.02751 d^-1; DR4 EB frequency 2.02748 d^-1.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 0. Gaia DR3 and DR4 two-body outer orbits: none. Opened ETV lists: absent. ADS queries: 0.

## TIC 20573436

PARTLY KNOWN

Known names: TIC 20573436, TYC 2230-01237-1, 2MASS J22205830+2905529, Gaia DR3 1894035948532850560.

Known eclipsing pair: yes from Gaia DR4, not from VSX. VSX lists Gaia DR3 1894035948532850560 as DSCT|GDOR|SXPHE, no period. Gaia DR3 class DSCT|GDOR|SXPHE. Gaia DR4 EB frequency 2.74725 d^-1. ASAS-SN VizieR and live cones: empty.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 0. Gaia DR3 and DR4 two-body outer orbits: none. Opened ETV lists: absent. ADS queries: 0.

## TIC 245131999

PARTLY KNOWN

Known names: TIC 245131999, TYC 8251-01557-1, 2MASS J13123742-4830299, Gaia DR3 6085088293215565696, WISE J131237.4-483029, ASASSN-V J131237.41-483029.8.

Known eclipsing pair: yes. VSX lists WISE J131237.4-483029 as EA, period 0.647944 d. ASAS-SN lists EA, period 0.64913 d. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 1.54057 d^-1.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 0. Gaia DR3 and DR4 two-body outer orbits: none. Opened ETV lists: absent. ADS queries: 0.

## TIC 210037094

PARTLY KNOWN

Known names: TIC 210037094, 2MASS J22345225+1752106, Gaia DR3 2737047211652190720, ROTSE1 J223452.37+175210.5, ASASSN-V J223452.33+175212.0.

Known eclipsing pair: yes. VSX lists ROTSE1 J223452.37+175210.5 as EW, period 0.360692 d, F9. ASAS-SN lists EW, period 0.36068 d. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 2.77253 d^-1.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 0. Gaia DR3 and DR4 two-body outer orbits: none. Opened ETV lists: absent. ADS queries: 0.

## Gaia DR4 5593826360487373696

KNOWN

Known names: Gaia DR3/DR4 5593826360487373696, TIC 150085705, ASASSN-V J074823.43-342305.3, 2MASS 07482343-3423053. Position from Gaia DR4 TAP: RA 117.097641 deg, Dec -34.384836 deg.

Type: TIC VizieR lists STAR, luminosity class GIANT, Teff 7333 K, radius 108.3 Rsun. Gaia DR3 TAP lists G 12.009, parallax 0.208 mas, Teff_gspphot 7884 K, phot_variable_flag NOT_AVAILABLE, NSS flag 0. VSX lists ASASSN-V J074823.43-342305.3 as VAR, V 12.860 to 13.230, no period. ASAS-SN VizieR lists type L, amplitude 0.40 mag, no period. ASAS-SN live lists L, NON PERIODIC. 2MASS J-K is 0.953. Gaia DR3 classifier: empty. Gaia DR3 and DR4 eclipsing-binary tables: empty. OpenOrbit Table B1 lists the source among luminous giants and supergiants, MG,0 -2.5, and notes that Gaia Collaboration et al. (2026c) classified the DR4 Orbital solution as refuted because the source is eclipsing.

Period: Gaia DR4 `nss_two_body_orbit` lists Orbital, period 299.110 d, eccentricity 0.304, inclination 88.73 deg. OpenOrbit lists Porb 299.29 d, eccentricity 0.313, mass function 4.15 Msun. VSX and ASAS-SN list no photometric period. Gaia DR3 two-body: none.

The opened OpenOrbit paper reports this source as a luminous giant with eclipses and a 299 d orbit. That matches the frozen KNOWN rule for a red giant with fades, or with a long fade period, or with an outer lap.
