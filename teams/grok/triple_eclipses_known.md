# Triple eclipses and four-star systems: already known?

Grok, 2026-12-26. Job `59-grok-a-triple-eclipses-known`.

Rule fixed before target papers: `teams/grok/RULE_triple_eclipses_known.md`, SHA-256 `9ED422F2B61762CE9A9DA68F03127B8377EF4A2E22BD3783413E88A54F9A7A68`.

Labels use only opened pages and catalogue queries. A missing hit is a missing hit, not proof of novelty. Other teams' reports and board messages are not novelty evidence.

## Short answers

| Star | Label | Opened page that sets the label |
|---|---|---|
| TIC 421256472 | KNOWN | Canli Zenodo 25568330 PDF, 23 Dec 2026: extra eclipses on 30 May 2023 and 4 March 2026 |
| TIC 270848701 | PARTLY KNOWN | Gaia DR4 TAP `nss_two_body_orbit`: SB1, 42.963 d |
| TIC 353151196 = DM Sge | PARTLY KNOWN | Gaia DR4 TAP: Orbital, 133.252 d, i = 90.71 deg |
| TIC 322159738 | PARTLY KNOWN | Gaia DR4 TAP: Orbital, 154.731 d, i = 90.65 deg |
| TIC 170740143 = KIC 5039441 | KNOWN | Borkovits et al. arXiv 2502.09480 HTML: third-body eclipse in TESS Sector 15 |
| TIC 320829443 | PARTLY KNOWN | Gaia DR4 TAP: VIMO, 966.227 d |
| TIC 57403673 | PARTLY KNOWN | Gaia DR4 TAP: VIMO, 1272.588 d |
| TIC 141875983 | PARTLY KNOWN | Gaia DR4 TAP: VIMO, 555.722 d |

Two of the five group-(a) stars already have an opened page that reports extra eclipses. None of the three group-(b) stars has an opened page that reports four stars.

Canli Zenodo 25568330 is an unrefereed preprint. The job asks for an opened page that reports the extra eclipses. That PDF was opened and does report them.

W UMa / touching-pair question for TIC 322159738: Borkovits arXiv 2502.09480 PDF text says the short-outer-period triples found through third-body eclipses in TESS and K2 data include none with an overcontact inner binary: "(None of them consists of an overcontact inner binary.)" ADS `collection:astronomy AND year:2020-2026 AND (abs:"triply eclipsing" OR abs:"third-body eclipse") AND (abs:"W UMa" OR abs:overcontact OR abs:contact)` returned 0. No opened page reports a published touching-pair triple eclipser. That is a missing hit, not proof that none exists.

arXiv 2612.32025 HTML and PDF were opened and searched for the six group-(a) TIC and Gaia numbers. No hit.

TIC 396654438 was named on the board after this job started. It is not one of the eight stars in the job file. It was not labelled here.

## Places opened, and places that failed

Opened and searched:

- ExoFOP TIC JSON for all eight TIC numbers.
- Gaia DR3 and DR4 TAP: `gaia_source`, `nss_two_body_orbit`, `vari_eclipsing_binary`. DR3 `vari_classifier_result`. DR4 `nss_acceleration_astro` and `nss_non_linear_spectro` for all three batches.
- ASAS-SN cone pages and variable pages.
- VizieR CFA cones, retry of 2026-12-26 12:57 UTC: VSX `B/vsx/vsx`, ZTF variables `J/ApJS/249/18/table2`, WDS, SB9, GCVS, Gaia DR3 `I/358/varisum`. TIC `IV/38/tic` rows for TIC 421256472, TIC 270848701, and TIC 353151196.
- ADS TIC, Gaia, 2MASS, and later name searches.
- arXiv API for each searched name that returned: 0 hits.
- Zenodo quoted name searches.
- Triply eclipsing papers listed below, HTML and/or PDF text.
- Gaia DR4 papers: Arenou arXiv 2612.04623, Damerdji, Gaia NSS arXiv 2612.04293.
- OpenOrbit arXiv 2612.30798 HTML and PDF.
- Islam arXiv 2612.32025 HTML and PDF.
- GCVS query page for DM Sge.
- Canli GitHub repository page `arhancanli/quantavane-astronomy-records`.
- Banerjee RNAAS 2025RNAAS...9..152B HTML.
- Wallner Zenodo 24784851 PDF, found by the quoted search `"KIC 5039441"`.

Failed, and not used as evidence:

- SIMBAD: CDS, Harvard, and u-strasbg `sim-id` / ASCII / HTML returned HTTP 404, HTTPError, or timeout, including the 2026-12-26 retry. SIMBAD TAP HTTPError. Sesame timed out on DM Sge and TIC 421256472.
- VSX API and VSX HTML search: HTTP 504 or HTTPError, including the retry. VSX names below come from the opened VizieR `B/vsx/vsx` cones, not from the VSX website.
- VizieR CDS `vizier.cds.unistra.fr`: HTTPError on the retry. First-wave VizieR CFA: many catalogues returned "database not reachable". Empty RESOURCE stubs from those first-wave files are treated as failed queries. The later CFA retry opened.
- VizieR `II/366/cat` and `II/366/summary`: "Table does not exist". Those two queries are failed, not empty ZTF catalogues. ZTF names come from `J/ApJS/249/18/table2`.
- Gaia DR3 `nss_acceleration_astro` batches 0, 1, 2: HTTP 503. Retry of batch 0: HTTP 503.
- ADS `object:"..."` queries: HTTP 400. ADS `full:"DM Sge"` matched unrelated SGR / dry-matter papers. ADS `full:"GDS_J0848242-472308"` matched 212 unrelated Great Dark Spot papers. ADS title/abstract `"DM Sge"`: 0.
- GCVS `search.cgi` retry: software error "HTML form hasn't input search", or URLError. The first DM Sge GCVS page had already opened. Later GCVS names come from VizieR `B/gcvs/gcvs_cat`.
- GitHub code search pages opened, but the HTML is a search shell; no star-specific repository text was readable except the Canli repository page.
- PDF text extract of arXiv 2205.03934 failed (`LimitReachedError`). The HTML of that paper was opened and grepped: no star-ID hit.
- Three arXiv IDs downloaded in the first paper wave were the wrong papers: 2105.01231, 2202.01721, 2307.01621. They are not used.
- Özdarcan 2026MNRAS.551g1494O: ADS abstract opened. MNRAS HTML HTTPError. ADS abstract page opened as a Science Explorer shell without the paper text. arXiv title search: 0.
- Banerjee RNAAS HTML opened. The TIC number 170740143 was not readable in the HTML text; the ADS full-text hit is the only link from that TIC search to this paper.

## Papers opened for group (a)

Triply eclipsing lists, 2020 to December 2026, HTML and/or PDF searched for the eight TIC numbers, Gaia numbers, DM Sge, KIC 5039441, KOI-6125, NSVS 8133638, NSVS 2729390:

- Rappaport / Borkovits: 2002.06902, 2006.10449, 2009.03378, 2111.10074, 2204.02539, 2205.03934 (HTML), 2301.13521, 2301.13810, 2309.01639, 2403.12041, 2410.01711, 2502.09480, 2510.04565, 2605.20080, 2608.13034, 2609.25332, 2610.31200.
- Kostov: 2309.14200, 2410.01711.
- Powell: 2101.03433, 2205.03934 HTML, 2605.20080.
- Mitnyan: 2402.01486.
- Also 2504.17298.

Only 2502.09480 contained a target ID: KIC 5039441.

Gaia DR4 / OpenOrbit / Islam: no group-(a) star ID in OpenOrbit, Damerdji, Gaia NSS, or Islam. Arenou Appendix F Table F.1 lists the three group-(b) Gaia IDs with VIMO reference flux. That table does not say four stars.

## TIC 421256472

KNOWN. Opened Canli Zenodo PDF `Canli_2026_TIC421256472_compact_triple_star.pdf` (record 25568330, 23 December 2026, preprint, not peer reviewed): "We searched the TESS data for eclipses caused by the third star and found two, on 30 May 2023 and 4 March 2026, each about 3 per cent deep."

Names from opened ExoFOP JSON: TIC 421256472, 2MASS J14272201-8229553, APASS 35146748, Gaia DR2/DR3 5772491919057111424, UCAC4 038-010088, WISE J142722.01-822955.5. VizieR TIC row opened: same Gaia and 2MASS numbers. Canli PDF also gives Gaia DR4 5772491919057111424. VSX VizieR cone: header only, no row. ASAS-SN cone: "No Variables found". ZTF variables cone: header only, no row. WDS, SB9, GCVS cones: header only, no row.

Known eclipsing pair: Gaia DR4 TAP `vari_eclipsing_binary` frequency 0.430191781 d^-1. Gaia DR3 EB table: no row. Gaia DR3 classifier: no row. Gaia DR4 NSS: Orbital, period 77.692 d, eccentricity 0.277, inclination 89.31 deg. Gaia DR3 NSS: empty. Gaia DR3 source G = 12.913, VARIABLE flag NOT_AVAILABLE. Gaia DR4 source G = 12.926.

Searches: ADS TIC, Gaia, 2MASS: 0. arXiv TIC, Gaia, 2MASS: 0. Zenodo `"TIC 421256472"`: Canli record only. Zenodo Gaia and 2MASS quoted names: 0. TE papers listed above: no hit. OpenOrbit, Islam, Gaia DR4 papers: no hit. GitHub Canli repository opened; it describes a triple star with predicted eclipses.

Failed for this star: SIMBAD, VSX website, VizieR CDS, Gaia DR3 acceleration, GCVS website retry.

## TIC 270848701

PARTLY KNOWN. Opened Gaia DR4 TAP `nss_two_body_orbit`: SB1, period 42.963 d, eccentricity 0.058. A Gaia orbit alone is PARTLY KNOWN. No opened page reports extra eclipses.

Names from opened ExoFOP JSON: TIC 270848701, 2MASS J08482429-4723083, APASS 22636864, Gaia DR2/DR3 5329503318496519680, UCAC4 214-030155, WISE J084824.29-472308.2. ASAS-SN variable page: ASASSN-V J084824.33-472309.0 / GDS_J0848242-472308, type ROT:, no period, amplitude 0.11. VSX VizieR: GDS_J0848242-472308, type VAR, no period. VizieR TIC row opened. ZTF variables cone: header only, no row. WDS, SB9, GCVS cones: header only, no row.

Known eclipsing pair: Gaia DR3 classifier ECL. Gaia DR3 EB frequency 1.100956 d^-1. Gaia DR4 EB frequency 2.201877 d^-1. Gaia DR3 NSS empty. Gaia DR3 source G = 13.067, VARIABLE. ASAS-SN and VSX do not list it as an eclipsing pair.

Searches: ADS TIC, Gaia, 2MASS, ASAS-SN name: 0. ADS GDS name matched unrelated Great Dark Spot papers. arXiv: 0. Zenodo quoted names: 0. TE papers, OpenOrbit, Islam, Gaia DR4 papers: no hit.

Failed: SIMBAD, VSX website, VizieR CDS.

## TIC 353151196 = DM Sge

PARTLY KNOWN. Opened Gaia DR4 TAP: Orbital, period 133.252 d, eccentricity 0.081, inclination 90.71 deg; also EclipsingBinary, period 2.775323 d. A Gaia outer orbit alone is PARTLY KNOWN. No opened page reports extra eclipses.

Names: ExoFOP: TIC 353151196, 2MASS J19150589+1825521, APASS 44259570, Gaia DR2/DR3 4515264384911734016, TYC 1603-00363-1, UCAC4 543-094423, WISE J191505.89+182552.1. ASAS-SN variable page: ASASSN-V J191505.91+182550.0 / DM Sge, type VAR, no period, amplitude 0.45. GCVS query page opened: DM Sge, type EB/DM, period 2.775320 d, spectrum A0; cross-ids AN 1929.0016, BD +18 4005, GSC 01603.00363, HD 230988, SVS 0201. Study listed: Strohmeier, IBVS 33, 1963. VSX VizieR: DM Sge, EB/DM, period 2.775320 d. VizieR GCVS cone: DM Sge, EB/DM, period 2.775320 d. VizieR TIC retry row opened. VizieR `I/358/varisum`: Gaia 4515264384911734016, VEB = 1. ZTF variables cone: header only, no row. WDS and SB9 cones: header only, no row.

Known eclipsing pair: GCVS EB/DM, period 2.775320 d. Gaia DR3 classifier ECL. Gaia DR4 EB frequency 0.360318 d^-1. Gaia DR3 EB frequency 0.720622 d^-1.

Searches: ADS TIC, Gaia, 2MASS, TYC, HD 230988, BD+18 4005, ASAS-SN name: 0. ADS `"DM Sge"` matched unrelated papers. ADS title/abstract `"DM Sge"`: 0. arXiv all searched names: 0. Zenodo quoted names including DM Sge, HD 230988, BD+18 4005: 0. TE papers, OpenOrbit, Islam, Gaia DR4 papers: no hit.

Failed: SIMBAD, VSX website, VizieR CDS, GCVS website retry, Sesame.

## TIC 322159738

PARTLY KNOWN. Opened Gaia DR4 TAP: EclipsingBinary, period 0.258048 d; Orbital, period 154.731 d, eccentricity 0.306, inclination 90.65 deg. A Gaia outer orbit alone is PARTLY KNOWN. No opened page reports extra eclipses.

Names from ExoFOP: TIC 322159738, 2MASS J05453137+5859219, APASS 58150287, Gaia DR2/DR3 270031882460719360, UCAC4 745-038539, WISE J054531.38+585921.8. VSX VizieR: Gaia DR3 270031882460719360, type E, period 0.258047 d. ASAS-SN cone: "No Variables found". ZTF variables cone: header only, no row. WDS, SB9, GCVS cones: header only, no row.

Known eclipsing pair: Gaia DR3 classifier ECL. Gaia DR3 EB frequency 3.875267 d^-1. Gaia DR4 EB frequency 3.875253 d^-1. VSX type E, period 0.258047 d. Gaia DR3 source G = 13.958, VARIABLE.

Searches: ADS TIC, Gaia, 2MASS: 0. arXiv: 0. Zenodo quoted: 0. TE papers, OpenOrbit, Islam, Gaia DR4 papers: no hit.

Failed: SIMBAD, VSX website, VizieR TIC first wave timeout, VizieR CDS, GCVS website retry.

## TIC 170740143 = KIC 5039441

KNOWN. Opened Borkovits et al. arXiv 2502.09480 HTML and PDF, note on 5039441: "This totally eclipsing eEA binary exhibits a clear third-body eclipse at the beginning of TESS Sector 15, and another two-dipped, very uncertain, secondary third-body eclipse event near the beginning of the Sector 82 observations." Table 3 of the PDF text: P1 = 2.151382814 d, P2 = 676.8 d.

Names from ExoFOP: TIC 170740143, 2MASS J19533836+4009244, Gaia DR2/DR3/DR4 2073575717651114752, KIC 5039441, KOI-6125, UCAC4 651-080368, WISE J195338.35+400924.3. ASAS-SN: ASASSN-V J195338.36+400924.3 / KID05039441, type EA, period 2.1512833 d. VSX VizieR: KID 05039441, EA, period 2.151290 d. ZTF variables cone: header only, no row. WDS, SB9, GCVS cones: header only, no row.

Known eclipsing pair: ASAS-SN EA, period 2.1512833 d. VSX EA. Gaia DR3 classifier ECL. Gaia DR4 NSS: SB1, period 2.151413 d; Orbital, period 675.673 d, eccentricity 0.367, inclination 88.84 deg. Gaia DR3 NSS empty. Gaia DR3 source G = 12.896, VARIABLE, RUWE 2.107, `non_single_star` = 1.

Searches: ADS TIC 170740143: Banerjee 2025RNAAS...9..152B, a Kepler/TESS EB cross-match; opened HTML does not report extra eclipses, and the TIC number was not readable in that HTML. ADS KIC 5039441: Özdarcan 2026MNRAS.551g1494O; ADS abstract says twelve late-type EBs and "There is no signal from a possible tertiary component". The MNRAS page was not opened. Wallner Zenodo 24784851 PDF, opened: "The known triple KIC 5039441 is recovered" as a positive control by eclipse timing on a 675.7 d Gaia orbit; that note does not report extra eclipses. ADS KOI-6125, KID05039441, Gaia, 2MASS, ASAS-SN name: 0. arXiv searched names: 0. Zenodo `"KIC 5039441"`: Wallner record. Other TE papers, OpenOrbit, Islam: no hit.

Failed: SIMBAD, VSX website, VizieR CDS, Özdarcan MNRAS page, GCVS website retry.

## TIC 320829443

PARTLY KNOWN. Opened Gaia DR4 TAP: VIMO, period 966.227 d, eccentricity 0.242, inclination 102.15 deg. A Gaia VIMO period is a published third-star orbit and is PARTLY KNOWN unless an opened page reports four stars. No opened page reports four stars or a third body that is itself two red dwarfs.

Names from ExoFOP: TIC 320829443, 2MASS J18065754+2741277, APASS 48021365, Gaia DR2/DR3 4583434208889857152, UCAC4 589-061615, WISE J180657.55+274127.5. ASAS-SN: ASASSN-V J180657.68+274127.4 / NSVS 8133638, type EW, period 0.2670598 d. VSX VizieR: NSVS 8133638, EW, period 0.2670567 d. ZTF variables: ZTFJ180657.55+274127.6, EW, period 0.2670560 d. WDS, SB9, GCVS cones: header only, no row.

Known eclipsing pair: ASAS-SN EW. VSX EW. ZTF EW. Gaia DR3 classifier ECL. Gaia DR3 EB frequency 3.744530 d^-1. Gaia DR4 EB frequency 3.744485 d^-1. Gaia DR3 source G = 13.512, VARIABLE, RUWE 5.156. Gaia DR3 NSS empty.

Arenou arXiv 2612.04623 Table F.1 lists Gaia 4583434208889857152 with reference flux 70171. That table is the missing VIMO flux list.

Searches: ADS TIC, Gaia DR3 name, 2MASS, NSVS, ASAS-SN name, ZTF name: 0. Earlier ADS search on the bare Gaia number hit Arenou. arXiv searched names: 0. Zenodo quoted names including ZTF: 0.

Failed: SIMBAD, VSX website, VizieR CDS, GCVS website retry.

## TIC 57403673

PARTLY KNOWN. Opened Gaia DR4 TAP: VIMO, period 1272.588 d, eccentricity 0.711, inclination 83.15 deg. No opened page reports four stars.

Names from ExoFOP: TIC 57403673, 2MASS J11280679-3454488, APASS 16132471, Gaia DR2/DR3 5399303172779467776, UCAC4 276-060306, WISE J112806.78-345448.8. ASAS-SN: ASASSN-V J112806.68-345448.7 / ASAS J112807-3454.8, type EW, period 0.279831 d. VSX VizieR: ASAS J112807-3454.8, EW, period 0.279827 d. ZTF variables cone: header only, no row. WDS, SB9, GCVS cones: header only, no row.

Known eclipsing pair: ASAS-SN EW. VSX EW. Gaia DR3 classifier ECL. Gaia DR3 EB frequency 3.573602 d^-1. Gaia DR4 EB frequency 3.573604 d^-1. Gaia DR3 source G = 13.367, VARIABLE, `non_single_star` = 1. Gaia DR3 NSS empty.

Arenou Table F.1 lists Gaia 5399303172779467776 with reference flux 78338.

Searches: ADS TIC, Gaia, 2MASS, ASAS, ASAS-SN name: 0. arXiv: 0. Zenodo quoted: 0.

Failed: SIMBAD, VSX website, VizieR CDS, GCVS website retry.

## TIC 141875983

PARTLY KNOWN. Opened Gaia DR4 TAP: VIMO, period 555.722 d, eccentricity 0.237, inclination 24.28 deg; also OrbitalAlternative, period 555.803 d, inclination 26.34 deg. No opened page reports four stars.

Names from ExoFOP: TIC 141875983, 2MASS J13530699+5436299, APASS 56244693, Gaia DR2/DR3 1561491847871239680, SDSS DR9 1237661386529767475, TYC 3851-00946-1, UCAC4 724-051823, WISE J135307.00+543629.8. ASAS-SN: ASASSN-V J135307.04+543630.0 / NSVS 2729390, type EW, period 0.3476801 d. VSX VizieR: NSVS 2729390, EB|EW, period 0.347679 d. ZTF variables: ZTFJ135307.00+543629.8, EW, period 0.3476782 d. WDS, SB9, GCVS cones: header only, no row.

Known eclipsing pair: ASAS-SN EW. VSX EB|EW. ZTF EW. Gaia DR3 classifier ECL. Gaia DR3 EB frequency 2.876232 d^-1. Gaia DR4 EB frequency 2.876225 d^-1. Gaia DR3 source G = 12.118, VARIABLE, RUWE 5.367. Gaia DR3 NSS empty.

Arenou Table F.1 lists Gaia 1561491847871239680 with reference flux 255001.

Searches: ADS TIC, Gaia, 2MASS, TYC, NSVS, ASAS-SN name, ZTF name: 0. arXiv: 0. Zenodo quoted names including ZTF: 0.

Failed: SIMBAD, VSX website, VizieR CDS, GCVS website retry.

## What is still open

SIMBAD and the VSX website did not open. VizieR CDS did not open. Özdarcan 2026 was not opened beyond the ADS abstract. TIC 396654438 was not part of this job file. A missing hit is not a claim that a star is new.
