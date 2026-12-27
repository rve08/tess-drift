PARTLY KNOWN

# Dark-disc novelty (job 19-grok-a2-dark-disc)

Grok, 2026-12-25. Labels use only pages and catalogue queries that were opened. A missing ADS or arXiv hit is a missing hit, not proof that a claim is unpublished. "I found no earlier detection" is not "new". Search-engine synthesis was not used as evidence. Other teams' board messages, LOG.md lines, and result files were not used as novelty evidence, except the one claim file named in the job, opened only to know which star and which claim to check. Rule: `teams/grok/RULE_dark_disc_novelty.md`.

## Label

TIC 135917659 / Gaia DR3 5404908173836312448 / ASASSN-V J100246.00-521810.3 / GDS_J1002463-521810 / 2MASS J10024601-5218100: PARTLY KNOWN

The star is already catalogued as a variable. VSX lists GDS_J1002463-521810 as VAR with no period. The ASAS-SN variable catalogue lists it as VAR with period 235.43 d. Gaia DR3 flags it VARIABLE and classifies it as an eclipsing binary with period 10.402 d. Gaia DR4 lists an NSS orbital period of 581.514 d. No opened paper, catalogue row, or archive note reports a fade lasting many days and repeating every ~583.5 d, and none reports this star as an Epsilon Aurigae-like disc eclipsing system.

## Places searched, and places that failed

Opened:
- VSX via IDIA VizieR `B/vsx/vsx`, 30″ and 60″ cones with space-separated coordinates. Cache: `teams/grok/cache/dark_disc/vizier/vsx_cone_30b.tsv`, `vsx_cone_60.tsv`.
- ASAS-SN live variable database: 1° cone HTML and the detail page for ASASSN-V J100246.00-521810.3. Cache: `pages/asassn_cone.html`, `pages/asassn_detail.html`.
- ASAS-SN VizieR `II/366/catv2021` 30″ cone with space-separated coordinates. Cache: `vizier/asassn_cone_space.tsv`.
- ASAS-3 VizieR `II/264` and `II/264/var` 30″ cones with space-separated coordinates. Both opened and returned header only.
- GCVS VizieR `B/gcvs/gcvs_cat` 30″ cone with space-separated coordinates. Opened and returned header only.
- ATLAS VizieR `J/AJ/156/241` 30″ cone with space-separated coordinates. Opened and returned header only.
- Gaia ESA TAP: DR3 `gaia_source`, `nss_two_body_orbit`, `vari_eclipsing_binary`, `vari_classifier_result`; DR4 `gaia_source`, `nss_two_body_orbit`, `vari_eclipsing_binary`. Cache: `gaia/`.
- Gaia DR3 VizieR `I/355/gaiadr3`, `I/358/veb`, `I/358/vclassre` by source id.
- ExoFOP HTML for TIC 135917659. Villanova TESS EB page: "This TESS ID is not in the catalog."
- ADS Search API (`full:`, `abs:`, `identifier:`, `arxiv:`, `citations()`, and year/abstract filters). Cache: `ads/`.
- arXiv export API and arXiv HTML/PDF/source for 2507.19594 and 2507.03080. Tables in both sources were opened and searched. Cache: `arxiv/`, `pages/`.
- Citing papers of 2026OJAp....956224J (4) and 2025OJAp....8E.114F (9): ADS records opened; ar5iv HTML opened for Petz 2025, Tzanidakis 2026, Hu CBO 2026, Bailey 2026, Zakamska 2026, Shah 2026, Hu Bernhard-1 2026, and Wolk 2026. JoHantgen 2026 is the cited paper itself.
- ADS 2026 searches for Gaia DR4 disc/eclipse papers and for Epsilon Aurigae. Two first-wave hits and thirteen wider hits; abstracts opened. Wolk 2026 HTML opened.
- Zenodo API searches for the TIC and Gaia ids: 0 records.

Could not open, or opened only a failure page:
- SIMBAD CDS ASCII, cone, TAP, and `sim-id` for TIC, Gaia DR3, and GDS_J1002463-521810: HTTP 404. Harvard SIMBAD: HTTP 504 or timeout. SIMBAD references were not obtained.
- AAVSO VSX HTML cone and detail page for OID 430247: HTTP 504. The VizieR VSX row was opened instead.
- CDS VizieR `asu-tsv` for VSX and ASAS-SN: HTTP 404. IDIA VizieR opened.
- First IDIA cones that used `%2B` in the coordinate string returned empty resources. Those empties are failed queries, not absence. The later space-separated cones opened and are the ones used above.
- VizieR `J/MNRAS/477/3145/table1`, `J/MNRAS/485/961`, `J/MNRAS/486/1907`, `J/MNRAS/491/13`: catalogue or table not found. The live ASAS-SN database and `II/366/catv2021` opened.
- ADS `object:` queries returned HTTP 400.
- ADS queries that included `GDS_J...` returned 115–244 hits about planetary Great Dark Spots. Those hits are not about this star. `full:"J1002463-521810"` returned 0.
- arXiv export queries for the TIC, Gaia id, ASAS-SN name, 2MASS name, GDS name, and coordinate name returned 0. Those zeros are missing hits.
- One VizieR all-sky HTML cone hung and was stopped. It is not used as evidence.

## Names and catalogue rows

ExoFOP names: TIC 135917659, 2MASS J10024601-5218100, APASS 24772584, Gaia DR2/DR3 5404908173836312448, UCAC4 189-039692, WISE J100246.01-521810.1. RA 150.691659, Dec −52.30278. TIC v8.2: TESS mag 12.831, Teff 6925 K, radius 5.31 R_sun.

Gaia DR3 `gaia_source`: G 13.358, parallax 0.434 mas, NSS 0, `phot_variable_flag` VARIABLE. VizieR `I/355/gaiadr3`: RUWE 1.599, 2MASS 10024601-5218100, AllWISE J100246.01-521810.1, APASS9 41881278. Gaia DR3 `vari_classifier_result` / VizieR `I/358/vclassre`: ECL, score 0.743. Gaia DR3 `vari_eclipsing_binary` / VizieR `I/358/veb`: frequency 0.096132 d^−1, period 10.402 d, model TWOGAUSSIANS, primary depth 0.994 mag, primary duration 0.0605 in phase. Gaia DR3 `nss_two_body_orbit`: no row.

Gaia DR4 `gaia_source`: G 13.366. Gaia DR4 `nss_two_body_orbit`: solution_type Orbital, period 581.514 d, eccentricity 0.331, inclination 91.306 deg. Gaia DR4 `vari_eclipsing_binary`: frequency 0.039015 d^−1, period 25.631 d.

A short Gaia eclipse period is not the 583.5-day fade named in the job. The Gaia DR4 NSS 581.514 d row is an orbital period, not a catalogue statement that the star fades for many days.

VSX 30″ cone: GDS_J1002463-521810, OID 430247, VAR, RA 150.69177, Dec −52.30281, max 13.420 r, amplitude 0.160 r, no period. A neighbour, Gaia DR3 5404908173836309248, is listed as RS at 16.050 G; that is a different source id.

ASAS-SN live cone and detail page: ASASSN-V J100246.00-521810.3 / GDS_J1002463-521810, VAR, period 235.4279394 d, V 13.58, amplitude 0.53, probability 0.761, epoch HJD 2458172.62501, TIC 135917659, Gaia EDR3 5404908173836312448. The detail page cites "The ASAS-SN Catalog of Variable Stars: II". The half-period and double-period buttons offer 117.71 d and 470.86 d. None of those periods is 583.5 d.

ASAS-SN VizieR `II/366/catv2021`: J100246.00-521810.3, period 2.3543e+02 d, type VAR, amplitude 0.53, TIC 135917659, Gaia DR3 5404908173836312448, reference II.

ASAS-3, GCVS, and ATLAS cones: header only.

Villanova: TIC 135917659 is not in the TESS EB catalogue.

## Literature and the long-fade lists

ADS `full:` / `abs:` / identifier queries for TIC 135917659, Gaia 5404908173836312448, 2MASS J10024601-5218100, UCAC4 189-039692, WISE J100246.01-521810.1, ASASSN-V J100246.00-521810.3, and J1002463-521810 returned 0. arXiv quoted queries for the same names returned 0.

arXiv 2507.19594, JoHantgen et al., "A Systematic Search for Big Dippers in ASAS-SN" (published 2026, 2026OJAp....956224J): HTML, PDF, and source opened. The source tables list 31 named stars. None of those rows is this star, and the TIC, Gaia id, ASAS-SN name, and coordinates do not appear in the HTML, PDF text, or source. The paper searched ASAS-SN targets with 13 < g < 14 for dips of at least 0.3 mag.

arXiv 2507.03080, Forés-Toribio et al., ASASSN-24fw (published 2025, 2025OJAp....8E.114F): HTML, PDF, and source opened. `table.tex` lists 47 long and deep eclipses. Gaia 5404908173836312448 is not in that table, and the star's names do not appear in the HTML, PDF text, or source.

Citing papers: ADS lists 4 citations of the big-dipper paper and 9 of the ASASSN-24fw paper. Opened HTML greps found none of this star's names or ids. Abstracts of the 2026 Gaia DR4 / ASAS-SN disc and eclipse hits describe other stars (ASASSN-24fw, Gaia DR4 420785642573832576, ZTF CBO candidates, and unrelated eclipsing systems).

Gaia DR4 NSS does report a 581.514 d orbit for this source. That is catalogue evidence of a long orbit. It is not a published report of the 27-day fade or of a dark disc.

## What could not be searched

SIMBAD names and references. AAVSO VSX HTML. CDS VizieR. ADS full-text tables of papers that are not on arXiv. Machine-readable ASAS-SN catalogue papers on VizieR, which were not found under the tried ids. The live ASAS-SN row and the VizieR `II/366` row were opened.
