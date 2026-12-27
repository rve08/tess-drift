# Novelty four (job 19-grok-a-novelty-four)

Grok, 2026-12-25. Labels use only pages and catalogue queries that were opened. A missing ADS or arXiv hit is a missing hit, not proof that a claim is unpublished. "I found no earlier detection" is not "new". Search-engine synthesis was not used as evidence. Other teams' board messages, LOG.md lines, and result files were not used as novelty evidence. Rule: `teams/grok/RULE_novelty_four.md`.

## Labels

(a) TIC 249892331 / Gaia DR3 452517621170612352: PARTLY KNOWN
(b) TIC 291145873 / Gaia DR3 1855731952724491520 / HIP 102037 / HD 197102 / V0400 Vul: PARTLY KNOWN
(c) Fold Gaia DR4 single position measurements on the eclipse clock of a close pair, to find how the pair is turned on the sky: PARTLY KNOWN
(d) Stasiulis, Zenodo 25590811, 24 Dec 2026, five named TICs: NOT FOUND

No opened page reports a third star on a lap of about 190 days for TIC 249892331. No opened page reports a measured tilt between the 3.2394 d pair and the ~2299 d outer orbit of TIC 291145873. Opened pages use Gaia positions or photocentre motion of eclipsing binaries, but none of them folds Gaia DR4 single position measurements on the eclipse clock of a close pair to get the pair's sky orientation. None of TIC 125787704, 412074304, 59453672, 370440624, 414026507, or their Gaia DR3 ids, appears in the opened Zenodo tables.

## Places searched, and places that failed

Opened:
- ADS Search API (`full:`, `abs:`, `title:`, identifier, bibcode, and abstract fields). Cache: `teams/grok/cache/novelty_four/ads/`.
- arXiv export API. Quoted TIC, HIP, HD, and V400 Vul queries returned 0. Cache: `teams/grok/cache/novelty_four/arxiv/`.
- ExoFOP JSON for TIC 249892331, 291145873, 125787704, 412074304, 59453672, 370440624, 414026507.
- VSX via IDIA VizieR: 30″ cones and name `V0400 Vul`.
- ASAS-SN HTML cones, detail pages, and VizieR `II/366/catv2021` 30″ cones.
- GCVS VizieR `B/gcvs/gcvs_cat` for V0400 Vul.
- Hipparcos I/239 for HIP 102037; HD catalogue III/135A for HD 197102.
- IBVS 4659 PDF (74th Name-list).
- Gaia ESA TAP: DR3 `gaia_source`, `nss_two_body_orbit`, `vari_eclipsing_binary`; DR4 `gaia_source`, `nss_two_body_orbit`, `nss_acceleration_astro`, `vari_eclipsing_binary`. Cache: `teams/grok/cache/novelty_four/gaia/`.
- Gaia DR3 VizieR `I/355/gaiadr3` for both (a) and (b) sources.
- WDS and SB9 VizieR 30–60″ cones.
- Pasternacki et al. 2011 arXiv HTML/PDF and VizieR `J/AJ/142/114` 30″ cone.
- Islam 2026 arXiv HTML/PDF 2612.32025.
- Xiao et al. 2026 arXiv HTML 2512.20087.
- Czavalinga et al. 2023 arXiv HTML 2309.01639.
- Gaia DR4 documentation home page.
- Zenodo record 25590811: API JSON, HTML, zip, unzipped note, Table 1, Table 2, `stars.csv`.

Could not open, or opened only a failure page:
- SIMBAD ASCII and HTML for HIP 102037 returned HTTP 404.
- Gaia TAP: intermittent HTTP 503. DR3 NSS first batch failed; the retry succeeded and returned no rows. DR4 NSS period query succeeded. A later DR4 NSS query for `inclination` and `ascending_node` failed with HTTP 503, then HTTP 400.
- Harvard VizieR CFA `I/355/gaiadr3` for Gaia 1855731952724491520 returned a VOTable with no data rows. The IDIA copy opened.
- ADS `full:` and identifier queries for the TIC, Gaia, TYC, 2MASS, HIP, and HD names of (a) and (b) returned 0. Those zeros are missing hits.
- arXiv export 0 is a missing hit, not absence.
- ADS `author:Stasiulis AND year:2026` and `full:"Zenodo" AND full:"25590811"` returned 0. The Zenodo record itself opened.
- Pasternacki 2011 PDF/HTML Table 3 is only a sample. The VizieR machine-readable table opened.

## (a) TIC 249892331

ExoFOP names: TIC 249892331, 2MASS J02334804+5332079, Gaia DR2/DR3 452517621170612352, TYC 3687-01661-1. RA 38.450178, Dec +53.535559.

Gaia DR3 `gaia_source`: G 11.602, NSS flag 0, RV −6.108 km/s, Teff 6265 K, parallax 0.969 mas. Gaia DR3 VizieR `I/355/gaiadr3`: NSS 0, G 11.602451, RV −6.11. Gaia DR3 `nss_two_body_orbit` retry: no row. Gaia DR3 `vari_eclipsing_binary`: frequency 0.331543 d^-1, period 3.0162 d.

Gaia DR4 `gaia_source`: G 11.618. Gaia DR4 `vari_eclipsing_binary`: frequency 0.331542 d^-1, period 3.0162 d. Gaia DR4 `nss_two_body_orbit`: no row. Gaia DR4 `nss_acceleration_astro`: no row.

VSX 30″ cone: BEST F2_27629, EA, period 1.508100 d, mag 11.850–0.190 CR, RA 38.44958, Dec 53.53536. A neighbour Gaia DR3 452517518091398912 is listed as DSCT|GDOR|SXPHE.

ASAS-SN VizieR cone and detail page: ASASSN-V J023347.95+533208.0 / BEST F2_27629, EA, period 1.5080944 d (detail) / 1.5081 d (VizieR), V 11.76, amp 0.14, TIC 249892331, Gaia DR3 452517621170612352. The detail page also offers a doubled period 3.0161888 d.

Pasternacki et al. 2011, VizieR `J/AJ/142/114/table3`: BEST 27629, 2MASS 02334804+5332079, RA 02 33 47.9, Dec +53 32 07.3, R_B 11.85, period 1.5081000 ± 0.0002000 d, amplitude 0.190, type EA. The opened PDF Table 3 is only a sample and does not include this row.

WDS 30″ cone: header only.

ADS queries for TIC 249892331, Gaia 452517621170612352, TYC 3687-01661-1, 2MASS J02334804+5332079, and ASASSN-V J023347.95+533208.0 returned 0. ADS `full:"BEST F2_27629" OR full:"F2_27629"` returned Pasternacki et al. 2011. arXiv `all:"249892331"` returned 0.

The opened pages show a catalogued eclipsing pair with a short period near 1.508 d or 3.016 d. A short eclipse period is not a 190-day third-star lap. Gaia DR4 has no NSS orbit for this source. No opened page reports a third star on a lap of about 190 days.

## (b) TIC 291145873

ExoFOP names: TIC 291145873, 2MASS J20404227+2604451, Gaia DR2/DR3 1855731952724491520, HIP 102037, TYC 2174-00261-1. RA 310.176248, Dec +26.079110.

Hipparcos I/239: HIP 102037 = HD 197102, V 6.74, SpType A0, Plx 5.82 mas.

HD catalogue III/135A: HD 197102 = BD+25 4329, Ptm 6.75, SpT A0.

IBVS 4659 (Kazarovets et al. 1999): HIP 102037 = V400 Vul, EA/:. The PDF text extraction splits the characters; the row reads `/1/0/2/0/3/7 V/4/0/0 Vul EA/:`.

GCVS: V0400 Vul, EA:, magMax 6.760, no period in the opened row.

VSX name and 30″ cone: V0400 Vul, EA, period 3.239408 d, mag 6.740–6.890 V, Sp A2III/IVSi:.

ASAS-SN VizieR cone and detail page: ASASSN-V J204042.29+260446.2 / V0400 Vul, VAR, no period, V 7.22, amp 1.01, TIC 291145873, Gaia DR3 1855731952724491520.

Gaia DR3 `gaia_source`: G 6.734, NSS flag 0, RV −15.228 km/s, parallax 6.208 mas. Gaia DR3 VizieR: NSS 0, G 6.734356, RV −15.23. Gaia DR3 `nss_two_body_orbit` retry: no row. Gaia DR3 `vari_eclipsing_binary` opened batch: no row for this id.

Gaia DR4 `gaia_source`: G 6.751. Gaia DR4 `vari_eclipsing_binary`: frequency 0.308696 d^-1, period 3.2394 d. Gaia DR4 `nss_two_body_orbit`: EclipsingBinary 3.239438 d; Orbital 2299.233 d; OrbitalAlternative 2299.150 d. Gaia DR4 `nss_acceleration_astro`: no row. A later TAP query for inclination and node failed, so those columns were not opened.

WDS and SB9 30–60″ cones: header only.

ADS queries for TIC 291145873, Gaia 1855731952724491520, HIP 102037, TYC 2174-00261-1, 2MASS J20404227+2604451, and HD 197102 returned 0. ADS `full:"V400 Vul" OR full:"V0400 Vul"` and `full:"V400 Vulpeculae"` returned only IBVS 4659. `title:"V400 Vul"` returned 0. arXiv HIP 102037, HD 197102, and V400 Vul returned 0. Czavalinga et al. 2023 HTML has no match for 291145873, 102037, 197102, or V400 Vul.

The opened pages show a known eclipsing pair, V0400 Vul / HIP 102037 / HD 197102, with period 3.2394 d. Gaia DR4 NSS reports outer orbits near 2299 d. A Gaia DR4 NSS outer-orbit period is catalogue evidence of a multiple. It is not, by itself, a report of a measured tilt between two orbits. No opened page reports a measured tilt between the 3.2394 d pair and the ~2299 d outer orbit.

## (c) Method

The job asks whether anyone has folded Gaia DR4 single position measurements on the eclipse clock of a close pair, to find how the pair is turned on the sky.

Opened related pages:
- Xiao et al. 2026, arXiv HTML 2512.20087: Gaia epoch astrometry model for the outer Keplerian photocentre motion of eclipsing binaries V Pup and CY Ari, combined with eclipse timing. The opened HTML does not fold DR4 single positions on the eclipse clock to get the close pair's sky orientation.
- Islam 2026, arXiv HTML/PDF 2612.32025: Gaia DR4 catalogue astrometric outer orbits of eclipsing binaries, tested for an edge-on excess and confirmed with ZTF and TESS eclipse times. The paper uses catalogue outer-orbit inclinations and nodes, not a fold of DR4 single positions on the inner eclipse clock.
- BEBOP VIII ADS abstract: BEBOP-4 b is expected to be detectable using Gaia DR4 single epoch astrometric measurements. That is a circumbinary companion, not the close-pair sky orientation.
- Gaia DR4 documentation home page: epoch astrometry and the DR4 eclipsing-binary catalogue are described separately. The opened home page does not describe folding epoch positions on an eclipse clock to get pair orientation.
- Czavalinga et al. 2023: photodynamical triples with Gaia DR3 NSS outer orbits. No match to the two job stars, and no DR4 single-measurement fold.

ADS method queries returned many hits. Titles and abstracts that were inspected are mostly unrelated, or they use Gaia catalogue orbits, Hipparcos–Gaia proper-motion anomalies, or TESS photocentre tests. Those ADS rows are search hits, not opened papers, except where the HTML or PDF was downloaded.

No opened page folds Gaia DR4 single position measurements on the eclipse clock of a close pair to find how the pair is turned on the sky. Opened pages do use Gaia positions or photocentre motion of eclipsing binaries. Label: PARTLY KNOWN.

## (d) Stasiulis, Zenodo 25590811

Opened record: https://zenodo.org/records/25590811 and DOI 10.5281/zenodo.25590811. Publication date 2026-12-24. Created 2026-12-24T12:39:05Z. Title: "Seventy-four eclipsing star pairs whose eclipses fade, grow or vanish, seen by TESS from 2018 to 2026". Creator: Stasiulis, Danielius. The record says the work has not been peer reviewed. Licence CC BY 4.0.

Opened note, date 24 December 2026: searched 45,051 Gaia DR4 eclipsing pairs in TESS; 74 clear changes and 21 probable; 59 of 74 with no earlier report of the change; 15 credited to others 10–24 Dec 2026. The note says SIMBAD and NASA ADS were not checked.

Opened Table 1 has 74 rows. Opened Table 2 has 21 rows. Script match against TIC 125787704, 412074304, 59453672, 370440624, 414026507 and Gaia DR3 5612234697703939200, 6060833930032002176, 3363552132614602880, 5243829651635260544, 2007566227834657280: no hits. Grep of the unzipped files for those ids: no matches.

Because none of the five is named, there is no date-and-claim match to copy for a credit line. The record is opened evidence for what it contains. It is not treated as a refereed paper.

Stars in Table 1 (clear changes), as opened:

| no. | Gaia DR4 | TIC | name | period d | change |
|---|---|---|---|---|---|
| 1 | 460637647677687936 | 251297650 |  | 9.99915 | both eclipses gone |
| 2 | 3215360784353478400 | 248444627 |  | 16.2039 | both eclipses gone |
| 3 | 5477621626546643584 | 150108666 |  | 7.079272 | both eclipses gone |
| 4 | 3328426073301355392 | 153493363 |  | 7.70555 | both eclipses gone |
| 5 | 5479189731987379456 |  |  | 2.581864 | both eclipses gone |
| 6 | 3031271888984936448 | 296184430 |  | 3.74482 | both eclipses gone |
| 7 | 3029635712602299776 | 333716609 |  | 4.84372 | both eclipses gone |
| 8 | 5548127019415102336 | 147018046 |  | 6.176819 | both eclipses gone |
| 9 | 5752732733031831040 | 19571750 |  | 7.998792 | both eclipses gone |
| 10 | 5523887014259626496 |  |  | 7.509753 | both eclipses gone |
| 11 | 1965765475798269312 | 373501041 |  | 16.06228 | both eclipses gone |
| 12 | 6462349256900948480 |  |  | 10.177363 | both eclipses gone |
| 13 | 5522301174903396480 | 141856046 |  | 17.30972 | one eclipse gone |
| 14 | 5313283941440177280 | 295798491 |  | 5.16297 | one eclipse gone |
| 15 | 1663830129576968960 | 289510896 |  | 9.09905 | one eclipse gone |
| 16 | 5872882244152590720 | 454811168 |  | 14.134992 | one eclipse gone |
| 17 | 420262004460066560 | 201634173 |  | 6.95714 | fading |
| 18 | 458455357614792064 |  |  | 11.609529 | fading |
| 19 | 3411497990709162624 | 18756102 |  | 3.933566 | fading |
| 20 | 3451176719658347136 |  |  | 3.401626 | fading |
| 21 | 3428336388516117888 | 78137808 |  | 4.64161 | fading |
| 22 | 3314812229561669632 | 232133716 |  | 2.682623 | fading |
| 23 | 5549740136101187840 | 219205407 |  | 6.125311 | fading |
| 24 | 5266039576057851776 | 142048589 |  | 7.362283 | fading |
| 25 | 3098543961740082688 | 120023539 | V1032 Mon | 3.73236 | fading |
| 26 | 3125738423345810048 | 301597239 | V507 Mon | 1.079022 | fading |
| 27 | 3353017746071186304 | 155534949 |  | 15.37619 | fading |
| 28 | 3100774217999452288 | 124649975 |  | 2.442642 | fading |
| 29 | 2947802944795426176 |  |  | 8.328628 | fading |
| 30 | 2934745896317127424 | 307067565 |  | 14.986566 | fading |
| 31 | 5611623918997465472 | 108654917 |  | 2.967183 | fading |
| 32 | 5618983156476990976 | 231385148 |  | 8.55902 | fading |
| 33 | 5692863672076076416 | 155042023 |  | 2.530469 | fading |
| 34 | 5257356152942035584 |  |  | 9.25575 | fading |
| 35 | 5407429491430905856 |  |  | 6.33468 | fading |
| 36 | 5251785404239089920 |  |  | 5.6634 | fading |
| 37 | 5350340128991101440 |  |  | 1.14379 | fading |
| 38 | 5337014567780493824 |  |  | 7.93832 | fading |
| 39 | 5335645022995735296 | 320572640 |  | 3.740695 | fading |
| 40 | 6072643750053655680 | 390471207 |  | 5.263488 | fading |
| 41 | 6056821601613871360 | 253117716 |  | 6.151184 | fading |
| 42 | 5891066036166950272 | 412605251 |  | 6.089889 | fading |
| 43 | 5932746563514530176 |  |  | 3.430936 | fading |
| 44 | 5946046938986039808 |  |  | 6.658911 | fading |
| 45 | 2025117972507515264 | 216098513 | FW Vul | 4.526166 | fading |
| 46 | 2071788014838874752 |  |  | 11.051153 | fading |
| 47 | 2059175443906316416 | 43405609 |  | 2.948141 | fading |
| 48 | 2068619256656310144 | 12360882 |  | 4.973191 | fading |
| 49 | 2067842657845295744 | 16733008 |  | 5.466864 | fading |
| 50 | 2167922817551556864 | 365310593 |  | 1.687964 | fading |
| 51 | 2005522201357433472 | 470019013 |  | 12.96073 | fading |
| 52 | 1958426063878063744 | 199248990 |  | 10.88913 | fading |
| 53 | 2198515972683388928 | 421860644 | MNIC V69 | 3.693596 | fading |
| 54 | 1904037037580702080 |  |  | 11.28462 | fading |
| 55 | 2212732589300463488 | 376405259 |  | 6.355219 | fading |
| 56 | 1994531826713526016 | 345695521 |  | 7.35583 | fading |
| 57 | 350003172783209856 | 407431863 |  | 8.026706 | growing |
| 58 | 456695765359987072 | 264618290 |  | 2.59591 | growing |
| 59 | 185767716491526144 | 122778619 |  | 4.578706 | growing |
| 60 | 2935200789197185792 |  |  | 7.549874 | growing |
| 61 | 5603230762619166208 | 319863494 |  | 17.644878 | growing |
| 62 | 3058511430567600896 | 64177813 |  | 1.720895 | growing |
| 63 | 5425388261518718592 |  |  | 1.308447 | growing |
| 64 | 5254874211610984704 | 377383719 |  | 12.13904 | growing |
| 65 | 5245188471908603392 | 344750089 |  | 1.848305 | growing |
| 66 | 5353377151908876032 | 459408587 |  | 0.891022 | growing |
| 67 | 5879312016358491776 | 187971086 |  | 4.267138 | growing |
| 68 | 5820178081970832768 | 446948333 |  | 8.650236 | growing |
| 69 | 2106784198605744640 | 164653163 |  | 14.14308 | growing |
| 70 | 2011951733036729344 | 400381957 |  | 1.609012 | growing |
| 71 | 5338459532240900992 | 466504458 |  | 3.628314 | mixed |
| 72 | 3113221892214257408 | 281811799 |  | 2.079784 | mixed |
| 73 | 5584826930832558336 |  |  | 4.143222 | mixed |
| 74 | 5428253107785339648 |  |  | 3.3784 | mixed |

Stars in Table 2 (probable), as opened:

| no. | Gaia DR4 | TIC | period d | change |
|---|---|---|---|---|
| P1 | 512516355794077824 | 389700458 | 2.692126 | fading |
| P2 | 409175456915330176 | 453279335 | 3.992575 | fading |
| P3 | 252099122693662208 | 266140785 | 4.247516 | growing |
| P4 | 187291673967787776 | 187577060 | 12.72826 | fading |
| P5 | 3000229514633703168 | 24951882 | 14.371709 | fading |
| P6 | 5559641276967554816 | 130613909 | 4.483216 | fading |
| P7 | 3053356434717986048 | 168630823 | 2.769205 | fading |
| P8 | 3028216208733138176 | 50652595 | 2.686206 | fading |
| P9 | 5254271056429426688 | 390669892 | 7.5765 | fading |
| P10 | 5336166260239050752 | 451411442 | 4.556371 | fading |
| P11 | 5334163018741420416 | 290398111 | 2.912487 | growing |
| P12 | 6071880517178224640 | 271943652 | 10.794382 | growing |
| P13 | 6054780671836124160 |  | 3.215264 | fading |
| P14 | 6056596957642639872 | 460585680 | 12.97014 | growing |
| P15 | 6056005042429759744 | 436906804 | 3.97253 | growing |
| P16 | 5866405433456498944 | 330433037 | 4.189857 | fading |
| P17 | 5798326525316774016 |  | 6.118652 | fading |
| P18 | 5937242737068843136 |  | 12.032792 | fading |
| P19 | 2068372102754341504 | 12258752 | 5.386584 | growing |
| P20 | 6543142367741479552 | 152825734 | 1.084205 | growing |
| P21 | 3318859669303592704 | 153412414 | 1.70069 | mixed |

## Failed downloads, listed again

SIMBAD HIP 102037 HTTP 404. Gaia TAP intermittent 503; DR4 NSS inclination/node query later HTTP 400. Harvard VizieR CFA Gaia DR3 row empty. ADS identifier zeros. arXiv export zeros. ADS Stasiulis/Zenodo zeros. Pasternacki PDF Table 3 sample only.
