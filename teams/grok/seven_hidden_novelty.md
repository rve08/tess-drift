TIC 63562828: PARTLY KNOWN
TIC 232530517: PARTLY KNOWN
TIC 258090106: KNOWN
TIC 194386142: KNOWN
TIC 49086824: KNOWN
TIC 241124870: PARTLY KNOWN
TIC 28006159: PARTLY KNOWN
TIC 354158980: PARTLY KNOWN
TIC 39718089: PARTLY KNOWN

# Seven hidden novelty (job 19-grok-a3-seven-hidden)

Grok, 2026-12-25. Labels use only pages and catalogue queries that were opened. A missing ADS or arXiv hit is a missing hit, not proof that a claim is unpublished. "I found no earlier detection" is not "new". Search-engine synthesis was not used as evidence. Other teams' board messages, LOG.md lines, and result files were not used as novelty evidence, except `teams/claude/shared/speed_leads_without_gaia_orbit.csv`, opened only for positions and Gaia numbers named in the job. Rule: `teams/grok/RULE_seven_hidden_novelty.md`.

Three stars are already published with a third star, a slow eclipse-time wave, or an outer lap. The other six are catalogued eclipsing or variable stars. No opened page reports a third star, a slow eclipse-time wave, or an outer lap for those six. Gaia DR4 TrendSB1 or VIMA4 rows, and a Gaia DR3 acceleration or first-degree RV trend, are NSS flags without a long period. They do not by themselves make a star KNOWN under the frozen rule.

## Places searched, and places that failed

Opened:
- ExoFOP JSON for all nine TICs. Cache: `teams/grok/cache/seven_hidden/exofop/`.
- Gaia ESA TAP: DR3 `gaia_source`, `nss_two_body_orbit`, `vari_eclipsing_binary`, `vari_classifier_result`; DR4 `gaia_source`, `nss_two_body_orbit`, `vari_eclipsing_binary`, `nss_acceleration_astro`, `nss_non_linear_spectro`. Cache: `gaia/`.
- Gaia DR3 VizieR `I/355/gaiadr3`, `I/358/veb`, and `I/357` by source id. Harvard VizieR. Cache: `vizier/`.
- VSX via Harvard VizieR `B/vsx/vsx` 30″ cones for all nine, and a 60″ cone for TIC 194386142.
- ASAS-SN live 1° cones and VizieR `II/366/catv2021` 30″ cones.
- GCVS, WDS, and SB9 Harvard VizieR 30″ cones.
- Prša TESS EB `J/ApJS/258/16` by TIC. Shi et al. `J/ApJS/259/50/table1` full download and TIC grep.
- Kepler ETV: Borkovits 2016 `J/MNRAS/455/4136` 20″ cones on table2; table3 cones returned an empty resource.
- OGLE ETV: Hajdu 2019 `J/MNRAS/485/2562` 20″ cones. A full `table1` download returned 250 data rows and was grepped; that download is incomplete, so the cones are the membership check.
- TESS lists: Kostov 2022 `J/ApJS/259/66/table1` full download and TIC/cone searches; Kostov 2024 `J/MNRAS/527/3995` cones; Kostov 2026 `J/AJ/171/29/table2` full download and TIC searches. arXiv HTML 2202.05790 grepped.
- ASAS-SN extra-physics: Rowan 2023 `J/MNRAS/520/2386` cones and arXiv HTML 2210.06486 grepped.
- LAMOST / W UMa: Yang 2020 `J/ApJS/249/31` cones; Latković 2021 `J/ApJS/254/10` cones (W UMa compilation, not a LAMOST ETV list).
- Czavalinga 2023 `J/A+A/670/A75/table1` full download, Gaia-id searches, and arXiv HTML 2309.01639 grepped.
- ADS Search API for each TIC, each Gaia id, TYC names, ASAS-SN names, V1175 Her, V1069 Per, NN Lyn, and 2026 Gaia DR4 triple/ETV papers. Cache: `ads/`.
- arXiv export API for each TIC. arXiv HTML/PDF for 2612.32025, 2612.07386, 2612.04293, and 2308.11345. IOP HTML for Chang et al. 2023.
- ATLAS VizieR `J/AJ/156/241` 30″ cones for TIC 194386142 and 49086824: header only.

Could not open, or opened only a failure page:
- SIMBAD CDS TAP and `sim-id`: HTTP 404. Harvard SIMBAD timed out for eight TICs. The one opened Harvard page, TIC 39718089, said "Identifier not found". SIMBAD names and references were not obtained.
- AAVSO VSX HTML/API: HTTP 504. The VizieR VSX rows were opened instead.
- Villanova TESS EB pages: HTTP 400.
- First IDIA VizieR cones used a raw space in the coordinate string and failed as InvalidURL. Those failures are not absence. Later Harvard cones with `%20` opened.
- IDIA VizieR later timed out. Harvard VizieR was used after that.
- CDS VizieR `asu-tsv`: HTTP 404.
- Gaia TAP: intermittent HTTP 503. DR3 `nss_acceleration_astro` and a later DR3 `nss_non_linear_spectro` retry failed. The DR3 NSS rows that did open are from the first TAP batch and from VizieR `I/357`.
- VizieR table ids `I/357/tboasb1`, `I/357/sb1`, `I/357/nss`, and `J/MNRAS/455/4136/table1` do not exist. The parent catalogue `I/357` opened.
- ADS `full:"V 1175 Her"` returned 1994 unrelated hits. The quoted `"V1175 Her"` query is the one used.
- ADS NN Lyn queries returned 0 useful papers, or 3 unrelated hits.
- arXiv export TIC queries returned 0. Those zeros are missing hits.
- Lu et al. 2018 AJ paper HTML was not opened. The ADS abstract opened.

## TIC 63562828

PARTLY KNOWN

Known names: TIC 63562828, 2MASS J02092442+3109278, Gaia DR3 300608235676352512, TYC 2309-00975-1, ASASSN-V J020924.42+310927.9 / J020924.42+310926.9.

Known eclipsing pair: yes. VSX lists ASASSN-V J020924.42+310927.9 as EW, period 0.343561 d. ASAS-SN lists EW, period 0.34356 d. Gaia DR3 and DR4 classify it as an eclipsing binary with period 0.34356 d. Gaia DR4 NSS lists EclipsingBinary 0.34356 d.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 0. Gaia DR3 and DR4 two-body outer orbits: none. Opened ETV lists: absent. ADS TIC, Gaia, TYC, and ASAS-SN queries: 0.

## TIC 232530517

PARTLY KNOWN

Known names: TIC 232530517, 2MASS J14205260+3552565, Gaia DR3 1480984133313085824, ZTF J142052.59+355256.5, ASASSN-V J142052.60+355256.5.

Known eclipsing pair: yes, from ASAS-SN and Gaia DR4. ASAS-SN lists EW, period 0.25644 d. Gaia DR4 lists an eclipsing-binary period 0.25644 d. VSX lists ZTF J142052.59+355256.5 as VAR, period 0.1282195 d. Gaia DR3 class is DSCT|GDOR|SXPHE, and DR3 has no eclipsing-binary row.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 0. Gaia DR4 NSS two-body: no outer orbit. Opened ETV lists: absent. ADS queries: 0.

## TIC 258090106

KNOWN

Known names: TIC 258090106, V1175 Her, 2MASS J16244622+2139032, Gaia DR3 1298281378502055296, TYC 1518-00913-1, ASASSN-V J162446.22+213903.3.

Known eclipsing pair: yes. VSX and GCVS list V1175 Her as EW, period 0.3212 d. ASAS-SN lists EB, period 0.32120 d. Gaia DR3 and DR4 list an eclipsing-binary period 0.32120 d.

Third star, slow eclipse-time wave, or outer lap: yes. Chang, Zhu and Meng 2023, Research in Astronomy and Astrophysics 23, 045017, opened at the IOP HTML page, report that V1175 Her shows a long-term period increase plus a cyclic oscillation of about 7.5 yr. They attribute the cyclic wave to a light-travel-time effect from a hierarchical third body with minimum mass above 0.46 solar masses. Lu et al. 2018, ADS abstract opened, report a period increase and do not report a third body. Gaia DR4 lists VIMA4 and TrendSB1, with no outer period. The job lap guess of 2834.58 d is not used as evidence.

## TIC 194386142

KNOWN

Known names: TIC 194386142, 2MASS J00131520+3834498, Gaia DR3 379790149667277824, TYC 2782-01723-1.

Known eclipsing pair: yes, from Gaia DR4. Gaia DR4 lists an eclipsing-binary period 0.32332 d. VSX 30″ and 60″ cones: header only. ASAS-SN live and VizieR cones: no variable. Gaia DR3 has no eclipsing-binary row. DR3 variability flag is NOT_AVAILABLE.

Third star, slow eclipse-time wave, or outer lap: yes. Gaia DR3 NSS catalogue I/357, opened on VizieR and on ESA TAP, lists SB1 period 1401.783 d, eccentricity 0.171, K1 3.43 km/s. That period is far longer than the 0.323 d eclipse period, so it is an outer spectroscopic lap. The same I/357 page also lists Acceleration7. Gaia DR4 lists TrendSB1 and no outer two-body period. ADS TIC and Gaia queries: 0. No opened paper was found that repeats this SB1.

## TIC 49086824

KNOWN

Known names: TIC 49086824, 2MASS J06444308-1929136, Gaia DR3 2939349074769032064, TYC 5957-01136-1.

Known eclipsing pair: yes. VSX lists Gaia DR3 2939349074769032064 as E, period 0.59045 d. Gaia DR3 and DR4 list an eclipsing-binary period 0.59045 d. ASAS-SN live and VizieR cones: no variable.

Third star, slow eclipse-time wave, or outer lap: yes. Gaia DR3 NSS catalogue I/357, opened on VizieR and on ESA TAP, lists SB1 period 847.623 d, eccentricity 0.648, K1 5.24 km/s. That period is far longer than the 0.590 d eclipse period, so it is an outer spectroscopic lap. Gaia DR4 lists EclipsingBinary 0.59044 d and no outer two-body period. ADS TIC, Gaia, TYC, and 2MASS queries: 0. No opened paper was found that repeats this SB1.

## TIC 241124870

PARTLY KNOWN

Known names: TIC 241124870, V1069 Per, 2MASS J01593556+5302485, Gaia DR3 360074463074725120, TYC 3684-00992-1, ASASSN-V J015935.58+530248.2.

Known eclipsing pair: yes, as a close pair. VSX and GCVS list V1069 Per as ELL, period 0.3522658 d. ASAS-SN lists EW, period 0.35224 d. Gaia DR3 and DR4 list an eclipsing-binary period 0.35224 d.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 I/357 lists Acceleration7, with no period. Gaia DR4 lists TrendSB1, with no period. Opened ETV lists: absent. ADS queries: 0.

## TIC 28006159

PARTLY KNOWN

Known names: TIC 28006159, 2MASS J22152121+2833250, Gaia DR3 1894125215132974080, ASASSN-V J221521.23+283325.1.

Known eclipsing pair: yes. VSX lists Gaia DR3 1894125215132974080 as E, period 0.280388 d. ASAS-SN lists EW, period 0.28039 d. Gaia DR3 and DR4 list an eclipsing-binary period 0.28039 d.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 I/357 lists FirstDegreeTrendSB1, mean velocity −22.00 km/s, slope 0.0106 km/s/d, and no period. Gaia DR4 lists TrendSB1, with no period. Opened ETV lists: absent. ADS queries: 0.

## TIC 354158980

PARTLY KNOWN

Known names: TIC 354158980, 2MASS J01251125+5118208, Gaia DR3 406816763954160768, TYC 3277-01057-1.

Known eclipsing pair: yes. VSX lists Gaia DR3 406816763954160768 as E, period 0.471065 d. Gaia DR3 and DR4 list an eclipsing-binary period 0.47106 d. Gaia DR4 NSS lists EclipsingBinary 0.47106 d. ASAS-SN live and VizieR cones: no variable.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 0. Gaia DR4 NSS two-body: inner eclipse only. Opened ETV lists: absent. ADS queries: 0.

## TIC 39718089

PARTLY KNOWN

Known names: TIC 39718089, NN Lyn, 2MASS J09103988+4557015, Gaia DR3 1011157007967734272, ASASSN-V J091039.89+455701.4.

Known eclipsing pair: yes. VSX and GCVS list NN Lyn as EW, period 0.2623925 d. ASAS-SN lists EW, period 0.26240 d. Gaia DR3 and DR4 list an eclipsing-binary period 0.26240 d.

Third star, slow eclipse-time wave, or outer lap: no opened page reports one. Gaia DR3 NSS flag 0. Gaia DR4 lists TrendSB1ScanAngleK1, with no period. Opened ETV lists: absent. ADS NN Lyn queries found no paper about this star. SIMBAD Harvard said the TIC identifier was not found.

## 2026 Gaia DR4 papers and other lists

ADS 2026 Gaia DR4 triple/ETV search: 34 hits. Opened HTML/PDF for Islam 2612.32025, Damerdji 2612.07386, and the DR4 multiplicity paper 2612.04293. None of the nine TIC or Gaia ids appears in those opened pages. Other 2026 hits were not opened as full papers; their ADS abstracts do not name these nine stars.

Opened Kepler, OGLE, TESS, ASAS-SN extra-physics, LAMOST/Yang, W UMa, and Czavalinga tables or cones do not list these nine stars. The incomplete Hajdu full-table download is not used as a complete membership check; the OGLE cones are.
