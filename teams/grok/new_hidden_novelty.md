TIC 373241833: PARTLY KNOWN
TIC 351246771: PARTLY KNOWN
TIC 22042280: PARTLY KNOWN
TIC 152177726: PARTLY KNOWN
TIC 79180548: PARTLY KNOWN
TIC 380393525: PARTLY KNOWN
TIC 130734172: PARTLY KNOWN
TIC 92628769: PARTLY KNOWN
TIC 376904498: PARTLY KNOWN

# New hidden novelty (job 29-grok-a-new-hidden)

Grok, 2026-12-25. Labels use only pages and catalogue queries that were opened. A missing ADS or arXiv hit is a missing hit, not proof that a claim is unpublished. "I found no earlier detection" is not "new". Search-engine synthesis was not used as evidence. Other teams' board messages, LOG.md lines, and result files were not used as novelty evidence. Positions and Gaia numbers come from opened ExoFOP and TIC pages for the nine TIC numbers named in the job. Rule: `teams/grok/RULE_new_hidden_novelty.md`, SHA-256 `4629E2D3617454310237694877716D9DE630C9749D4E600FE54D9EC58E7E2870`.

All nine stars are catalogued eclipsing or variable stars. No opened page reports a third star, a slow eclipse-time wave, or an outer lap for any of them. Gaia DR4 TrendSB1 or VIMA4 rows, and a Gaia DR3 acceleration or first- or second-degree RV trend, are NSS flags without a long period. They do not by themselves make a star KNOWN under the frozen rule. A short Gaia eclipse period is not an outer lap. Gaia DR4 lists an SB1 period 1.743 d for TIC 92628769 beside the 0.312 d eclipse period. That spectroscopic period is not a long outer lap, and no opened page calls it a third star.

## Places searched, and places that failed

Opened:
- ExoFOP JSON for all nine TICs. Three first downloads were empty and were retried. Cache: `teams/grok/cache/new_hidden/exofop/`.
- TIC VizieR `IV/39/tic82` by TIC for all nine, after a first query that returned only a header.
- Gaia ESA TAP: DR3 `gaia_source`, `nss_two_body_orbit`, `vari_eclipsing_binary`, `vari_classifier_result`, `nss_non_linear_spectro`; DR4 `gaia_source`, `nss_two_body_orbit`, `vari_eclipsing_binary`, `nss_acceleration_astro`, `nss_non_linear_spectro`. Cache: `gaia/`.
- Gaia DR3 VizieR `I/355/gaiadr3`, `I/358/veb`, and `I/357` by source id. Harvard VizieR.
- VSX via Harvard VizieR `B/vsx/vsx` 30″ cones for all nine.
- ASAS-SN live 1° cones for five stars, and VizieR `II/366/catv2021` 30″ cones for all nine.
- GCVS, WDS, SB9, and ATLAS Harvard VizieR 30″ cones for all nine.
- ASAS-3 VizieR `II/264/asas3` 20″ cones for all nine.
- ZTF variable catalogue `J/ApJS/249/18/table2` 20″ cones for all nine.
- Prša TESS EB `J/ApJS/258/16` by TIC.
- Kepler ETV: Borkovits 2016 `J/MNRAS/455/4136/table2` 20″ cones.
- OGLE ETV: Hajdu 2019 `J/MNRAS/485/2562` 20″ cones.
- TESS lists: Kostov 2022 `J/ApJS/259/66` cones and table1 TIC searches; Kostov 2024 `J/MNRAS/527/3995` cones; Kostov 2026 `J/AJ/171/29/table2` TIC searches and full download.
- ASAS-SN extra-physics: Rowan 2023 `J/MNRAS/520/2386` cones.
- LAMOST / W UMa: Yang 2020 `J/ApJS/249/31` cones; Latković 2021 `J/ApJS/254/10` cones.
- Czavalinga 2023 `J/A+A/670/A75` by Gaia id, and table1 full download grepped.
- Shi et al. `J/ApJS/259/50/table1` full download grepped.
- ADS Search API for each TIC, each Gaia DR3 id, VSX names, TYC names, ASAS-SN names, 2MASS names, and 2026 Gaia DR4 triple/ETV papers. Cache: `ads/`.
- arXiv export API for each TIC and each Gaia DR3 id.
- arXiv HTML for 2612.32025, 2612.07386, 2612.04293, and 2612.03650, grepped for the nine TICs and Gaia ids. No hits.
- IBVS 4895 PDF opened. The opened text does not name V1514 Her.
- arXiv 1909.09841 HTML opened. The opened HTML does not name V1514 Her or TIC 22042280.

Could not open, or opened only a failure page:
- SIMBAD: CDS and Strasbourg `sim-id` HTTP 404 for the nine TICs. Harvard SIMBAD timed out. SIMBAD names and references were not obtained.
- AAVSO VSX HTML/API: HTTP 504. The VizieR VSX rows were opened instead.
- ASAS-SN live cone for TIC 373241833: HTTP 429. The VizieR ASAS-SN row was opened instead.
- SuperWASP VizieR `J/A+A/520/A10`: table not found. VSX already lists 1SWASP J112047.99-401142.8 for TIC 152177726.
- Gaia TAP: intermittent HTTP 503/400. DR3 `nss_acceleration_astro` for all nine failed after retries. The DR3 acceleration row that did open is from `I/357` and from an earlier batch query for TIC 351246771.
- Gaia DR4 source id for TIC 152177726 is 5383865857729655168, not the DR3 id. A DR4 cone found that id. DR4 EB frequency 2.67652 d^-1. DR4 NSS two-body: none. DR4 TrendSB1. DR4 acceleration: none. DR4 classifier query failed after retries.
- Kostov 2024 `J/MNRAS/527/3995/table1` does not exist. The parent-catalogue cones opened and were empty.
- ADS `full:"V 1514 Her"` returned 1936 unrelated hits. The quoted `"V1514 Her"` query returned 3 hits; none reports a third star or eclipse-time wave. ADS `"SSS_J122755.8-352818"` returned 106 SuperCOSMOS hits unrelated to this star.
- arXiv export TIC queries returned 0, except two first tries that failed HTTP 429 and were retried to 0. Those zeros are missing hits.

## TIC 373241833

PARTLY KNOWN

Known names: TIC 373241833, 2MASS J04401978+1103055, Gaia DR3 3294261566964506112, TYC 0686-00999-1, ASAS J044020+1103.1, ASASSN-V J044019.80+110306.3.

Known eclipsing pair: yes. VSX lists ASAS J044020+1103.1 as ESD|EC, period 0.397090 d. ASAS-3 lists ESD/EC, period 0.397090 d. ASAS-SN lists ROT: with no period. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 2.51825 d^-1.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 0. Gaia DR3 and DR4 two-body outer orbits: none. Gaia DR4 NSS lists TrendSB1 and VIMA4, with no long period. Opened ETV lists: absent. ADS TIC, Gaia, TYC, ASAS, and 2MASS queries: 0.

## TIC 351246771

PARTLY KNOWN

Known names: TIC 351246771, 2MASS J20013523-6228430, Gaia DR3 6442511009119203200, TYC 9090-00063-1, ASASSN-V J200135.23-622843.1.

Known eclipsing pair: yes. VSX lists ASASSN-V J200135.23-622843.1 as EW, period 0.372358 d. ASAS-SN lists EW, period 0.37236 d. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 2.68561 d^-1.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 1. Gaia DR3 `I/357` lists Acceleration7, with no period. Gaia DR3 and DR4 two-body outer orbits: none. Opened ETV lists: absent. ADS queries: 0.

## TIC 22042280

PARTLY KNOWN

Known names: TIC 22042280, 2MASS J17563231+3248038, Gaia DR3 4604028263537352704, V1514 Her, ASASSN-V J175632.23+324804.4, ZTFJ175632.30+324803.7, ROTSE1 J175632.30+324803.2.

Known eclipsing pair: yes. VSX and GCVS list V1514 Her as EW, period 0.3150011 d. ASAS-SN lists EW, period 0.31500 d. ZTF lists EW, period 0.314989 d. ATLAS lists CBF, period 0.314998 d, and a long-fit period 31.627 d. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 3.17461 d^-1.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. The ATLAS 31.627 d long-fit period is a photometric period, not an eclipse-time wave or an outer lap. Gaia DR3 NSS flag 2. Gaia DR3 `I/357` lists FirstDegreeTrendSB1, with no period. Gaia DR4 lists TrendSB1, with no long period. Gaia DR3 and DR4 two-body outer orbits: none. Opened ETV lists: absent. ADS TIC and Gaia queries: 0. ADS V1514 Her: 3 hits, none reporting a third star or eclipse-time wave.

## TIC 152177726

PARTLY KNOWN

Known names: TIC 152177726, 2MASS J11204799-4011426, Gaia DR3 5383865857727257856, Gaia DR4 5383865857729655168, TYC 7743-01193-1, 1SWASP J112047.99-401142.8, ASASSN-V J112047.98-401142.6.

Known eclipsing pair: yes. VSX lists 1SWASP J112047.99-401142.8 as EW, period 0.37361629 d. ASAS-SN lists EW, period 0.37362 d. Gaia DR3 class ECL; DR3 EB frequency 2.67650 d^-1. Gaia DR4 EB frequency 2.67652 d^-1.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 0. Gaia DR3 and DR4 two-body outer orbits: none. Gaia DR4 lists TrendSB1, with no long period. Opened ETV lists: absent. ADS queries: 0.

## TIC 79180548

PARTLY KNOWN

Known names: TIC 79180548, 2MASS J21091803-4924151, Gaia DR3 6478833650620523904, TYC 8429-00217-1, ASAS J210918-4924.3, ASASSN-V J210918.06-492415.4.

Known eclipsing pair: yes. VSX lists ASAS J210918-4924.3 as ESD, period 0.347189 d. ASAS-3 lists ESD, period 0.347189 d. ASAS-SN lists EW, period 0.34719 d. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 2.88028 d^-1.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 2. Gaia DR3 `I/357` lists SecondDegreeTrendSB1, with no period. Gaia DR4 lists TrendSB1, with no long period. Gaia DR3 and DR4 two-body outer orbits: none. Opened ETV lists: absent. ADS queries: 0.

## TIC 380393525

PARTLY KNOWN

Known names: TIC 380393525, 2MASS J17124016-7103127, Gaia DR3 5804891636211140224, ASASSN-V J171240.17-710312.8.

Known eclipsing pair: yes. VSX lists ASASSN-V J171240.17-710312.8 as EA, period 0.565943 d. ASAS-SN lists EA, period 0.56594 d. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 3.53400 d^-1.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 0. Gaia DR3 and DR4 two-body outer orbits: none. Gaia DR4 lists TrendSB1, with no long period. Opened ETV lists: absent. ADS queries: 0.

## TIC 130734172

PARTLY KNOWN

Known names: TIC 130734172, 2MASS J12275596-3528174, Gaia DR3 6157974270482214016, SSS_J122755.8-352818, ASASSN-V J122756.05-352817.4.

Known eclipsing pair: yes. VSX lists SSS_J122755.8-352818 as EW, period 0.276959 d. ASAS-SN lists EW, period 0.27696 d. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 3.61061 d^-1.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 0. Gaia DR3 and DR4 two-body outer orbits: none. Opened ETV lists: absent. ADS TIC, Gaia, and 2MASS queries: 0.

## TIC 92628769

PARTLY KNOWN

Known names: TIC 92628769, 2MASS J21031476-3227053, Gaia DR3 6781133240123828608, ASASSN-V J210314.76-322705.4.

Known eclipsing pair: yes. VSX lists ASASSN-V J210314.76-322705.4 as EW, period 0.312217 d. ASAS-SN lists EW, period 0.31222 d. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 3.20287 d^-1. Gaia DR4 NSS lists EclipsingBinary 0.312221 d.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 0. Gaia DR3 two-body: none. Gaia DR4 NSS also lists SB1 period 1.743112 d, eccentricity 0.368, K1 10.86 km/s. That spectroscopic period is not a long outer lap, and no opened page reports it as a third star. Opened ETV lists: absent. ADS queries: 0.

## TIC 376904498

PARTLY KNOWN

Known names: TIC 376904498, 2MASS J01133913+0836027, Gaia DR3 2579446685260933248, Gaia DR3 2579446685260933248 in VSX.

Known eclipsing pair: yes. VSX lists Gaia DR3 2579446685260933248 as E, period 0.278539 d. Gaia DR3 and DR4 classify it as an eclipsing binary; DR3 frequency 3.59016 d^-1. Gaia DR4 NSS lists EclipsingBinary 0.278540 d. ASAS-SN VizieR cone: no row. ATLAS lists dubious, period 0.139269 d, and a long-fit period 56.707 d.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. The ATLAS 56.707 d long-fit period is a photometric period, not an eclipse-time wave or an outer lap. Gaia DR3 NSS flag 0. Gaia DR3 and DR4 two-body outer orbits: none besides the short eclipsing-binary solution. Opened ETV lists: absent. ADS queries: 0.
