# Clocks novelty (job 5-clocks-novelty)

Grok, 2026-12-25. Labels use only pages and catalogue queries that were opened. A missing ADS or arXiv hit is a missing hit, not proof that a claim is unpublished. "I found no earlier detection" is not "new". Search-engine synthesis was not used as evidence.

BD+70 1123 / TIC 255921197: PARTLY KNOWN
HD 136709 / TIC 202490797: PARTLY KNOWN
Gaia DR4 4761540214820969216: PARTLY KNOWN
TIC 377278259: PARTLY KNOWN

None of the four job claims is fully KNOWN as stated. No opened published paper places the pulsations of BD+70 1123 or HD 136709 in a third star. No opened catalogue or paper names Gaia DR4 4761540214820969216 as a 7.61 d eclipsing pair. No opened page describes TIC 377278259 as a pair whose eclipses get shallower.

## Places searched, and places that failed

Opened:
- ADS Search API (`full:`, `abs:`, identifier, and title queries). Control title queries returned Chen et al. 2022 and Shi, Qian & Li 2022. Identifier and `full:` queries for the TIC numbers and star names returned 0, including for stars that appear in those opened papers. Cache: `teams/grok/cache/clocks/ads/`, `ads2/`, `ads3/`.
- arXiv HTML/PDF/abs for Chen 2022 (arXiv:2211.05283), Shi 2022 (arXiv:2411.18854 posting of the 2022 ApJS paper), Mitnyan et al. 2024 (arXiv:2402.01486), Borkovits et al. 2026 (arXiv:2604.04004). arXiv export API returned 0 for the star names and TIC numbers, including stars that are in the opened papers. One export query for 377278259 failed with HTTP None.
- Chen et al. 2022 IOP PDF https://iopscience.iop.org/article/10.3847/1538-4365/aca284/pdf
- Villanova TESS EB pages for TIC 255921197, 202490797, 377278259, 55746262.
- Planet Hunters TESS Talk searches for those four TICs.
- VSX via Harvard VizieR 60″ cones. Name searches returned header only.
- Gaia ESA TAP: DR3/DR4 `gaia_source`, DR3/DR4 EB, DR3 NSS two-body and acceleration, DR4 NSS two-body and acceleration. Cache: `teams/grok/cache/clocks/gaia/`.
- VizieR I/357/acc7 for Gaia DR3 2274766275128228352; HD catalogue III/135A; Hipparcos I/239.
- ExoFOP JSON for the four TICs.
- Zhou eclipsing-binary pulsator CSVs on Zenodo (records 14709200 and 17388692), opened as file URLs.
- Kliapets et al. 2025 VizieR `J/A+A/703/A240` and A&A HTML/PDF.
- Liakos spectroscopic-target list https://alexiosliakos.weebly.com/systems-for-spectroscopic-observations.html
- GitHub repository search pages; GitHub raw `derek/transit-trials` TTC-0027 REPORT.md; derek.io Transit Trials case TTC-0027. These Transit Trials pages are unrefereed project notes, not a published paper.
- Pawar 2024 (arXiv:2410.00590) and Pawar 2025/2026 (arXiv:2502.20626): opened/grepped; 202490797 absent. No Pawar 2027 paper was opened. Villanova flags a Pawar et al. (2027) period for TIC 202490797.

Could not open, or opened only a failure page:
- SIMBAD: CDS, Harvard, and u-strasbg HTML/ASCII returned HTTP 404. Browser SIMBAD hung.
- ADS HTML: SciX landing page, no abstract text. The API still returned the two control papers.
- AAVSO VSX live site: timeout on the previous job; VizieR VSX was used here.
- Harvard VizieR later returned "Too many requests" for a BD+70 1123 HD-catalogue retry. IDIA VizieR succeeded for that query (header only).
- Gaia TAP: intermittent HTTP 503. DR4 NSS queries that used the DR3 column name `nss_solution_type` returned HTTP 400; DR4 uses `solution_type`. A later TAP retry of DR4 two-body for the two Gaia ids near TIC 55746262 returned an empty table.
- GitHub API: HTTP 403/401. GitHub code search for 255921197 and "BD+70 1123" returned result_count 0. Repository search pages for the TIC numbers, "BD+70 1123", "HD 136709", and the Gaia neighbour id said no repositories matched. The Transit Trials files were opened by direct URL, not by that search.
- Zenodo HTML search: WebFetch HTTP 403. Zenodo API TIC-number queries returned total 0. Name queries for "HD 136709" and "BD+70 1123" returned unrelated hits (matched "HD" or "1123"). The Zhou CSV file URLs opened.
- MAST TIC pages were cached earlier; they are not literature.

## Identities from opened catalogues

- TIC 255921197 ExoFOP: 2MASS J20294608+7125070, TYC 4455-01250-1, Gaia DR3 2274766275128228352. Zhou CSV: TIC 255921197 = BD+70 1123. HD catalogue DM query for BD+70 1123 returned header only (no HD number on that opened page).
- HD 136709 IDIA VizieR III/135A: DM BD+63 1185. HIP 74943: HD 136709, V=8.47. TIC 202490797 ExoFOP: HIP 74943, TYC 4184-01124-1, Gaia DR3 1616781928241415936. Shi 2022 coordinates match. HD 136709 is TIC 202490797, not BD+70 1123.
- TIC 55746262 ExoFOP: Gaia DR3 4761540210523636608 (the ACV neighbour, not 4761540214820969216).
- TIC 377278259 ExoFOP: Gaia DR3 2213047255786256000.

## BD+70 1123 / TIC 255921197

**PARTLY KNOWN** as a pulsating eclipsing pair, with Gaia DR3 acceleration and a Gaia DR4 orbital solution. The job question — pulsations placed in a third star — was **NOT FOUND** in opened published pages.

Opened literature and lists:
- Chen et al. 2022, arXiv:2211.05283 HTML https://arxiv.org/html/2211.05283 Table 1: TIC 255921197, Porb 1.77827 d, Pdom 0.053386 d, EB, δ Sct, New PB Y. The table assigns the pulsation to the eclipsing binary. No third-star pulsation placement.
- Zhou catalogues (Zenodo CSV file URLs above): `TIC 255921197 , BD+70 1123 , 2274766275128228352, ..., EB+DSCT, [Chen2022]`.
- Liakos list: TIC 255921197, P_orb 1.77827 d, f 18.73 c/d, type E.
- Kliapets et al. 2025 VizieR table1: TIC 255921197 listed as a hybrid candidate in several sectors (example sector 16, Prob 0.908). The paper HTML/PDF grep did not name this TIC. No third-star claim.
- Villanova https://tessebs.villanova.edu/255921197 — EB P=0.8892865 d (half of Chen’s 1.778 d).
- Planet Hunters search `query=255921197` — EB with a pulsating component; Gaia NSS astrometric binary, RUWE 4.477; TESS EB 0.8892865 d. No third-star pulsation claim.
- VSX 60″ cone at the TIC position: empty.

Catalogues:
- Gaia DR3 TAP: G=9.417, RUWE 4.477, NSS=1. DR3 two-body: empty. DR3 acceleration: Acceleration7. VizieR I/357/acc7: Acceleration7, parallax 3.278 mas.
- Gaia DR4 TAP source: G=9.429, RUWE null. DR4 `nss_two_body_orbit`: solution_type Orbital, period 1047.00 ± 3.24 d, eccentricity 0.377. DR4 acceleration query for this id: empty. Gaia DR3/DR4 EB tables did not return this id in the queries run.

Unrefereed Transit Trials pages (opened):
- https://derek.io/transit-trials/cases/ttc-0027/ and https://raw.githubusercontent.com/derek/transit-trials/main/cases/TTC-0027/REPORT.md — third-star timing orbit 1,040 ± 6 d from eclipse times; Gaia DR4 orbit quoted there as 1,047 d. Pulsations are mentioned only as scatter / a possible 2025 hybrid. Those pages do not place the pulsations in the third star.

Mitnyan 2024 and Borkovits 2026 grepped: 255921197 absent.

ADS `full:"255921197"` = 0; `full:"BD+70 1123"` = 0. arXiv export 0.

## HD 136709 / TIC 202490797

**PARTLY KNOWN** as a pulsating EA / δ Sct EB. The job question — pulsations placed in a third star — was **NOT FOUND**.

Opened literature and lists:
- Shi, Qian & Li 2022, ApJS 259, 50; arXiv HTML https://arxiv.org/html/2411.18854 Table 3: TIC202490797 = KELT KC21C00851, Porb 1.696176 d, Ppul 0.1575198 d, 0.50 mmag; δ Sct in an EA, not following the oEA relation. No third-star pulsation placement. The paper does not use the name HD 136709.
- Zhou catalogues: TIC 202490797 = KELT KC21C00851, Shi2022.
- Liakos list: TIC 202490797, P_orb 1.69618 d, f 6.35 c/d, type E.
- VSX 60″ cone: KELT KC21C00851, EA, P=1.69626 d, V 8.44.
- Villanova https://tessebs.villanova.edu/202490797 — EB P=3.39246 d; flagged that Pawar et al. (2027) period 1.69626 d is half. Pawar 2024 and 2025/2026 opened: 202490797 absent. No Pawar 2027 paper opened.
- Planet Hunters — EB; later “EB with a pulsating component”; RUWE 2.054. No third-star pulsation claim.
- Kliapets VizieR table1 query for TIC 202490797: header only.

Catalogues:
- Gaia DR3: G=8.423, RUWE 2.054, NSS=0. DR3 two-body and acceleration: empty.
- Gaia DR4 source: G=8.434, RUWE 6.492. DR4 `nss_two_body_orbit`: solution_type Orbital, period 3283.06 ± 580.74 d, eccentricity 0.649. That is a Gaia catalogue orbit, not a published paper that places the pulsations in a third star.

ADS `full:"HD 136709"` = 0; `full:"202490797"` = 0; `identifier:"HD 136709"` = 0. arXiv export 0.

## Gaia DR4 4761540214820969216

**PARTLY KNOWN** because Planet Hunters already discussed ~7.6 d V-shaped dips on TIC 55746262, with the centroid on 3 stars. The neighbour was **NOT FOUND** as a catalogued or named 7.61 d eclipsing pair.

Opened:
- Gaia DR4 TAP source: 4761540214820969216, RA 74.904101, Dec −60.955220, G=13.179, RUWE 24.77. Not in the DR4 EB query that returned only 377278259 among the queried ids. DR3 source query for this DR4 id returned empty on the previous job.
- Gaia DR4 acceleration query for 4761540214820969216 and 4761540210523636608: empty. DR4 two-body query for those two ids: empty.
- VSX name search for the Gaia id: header only. 60″ cones at TIC 55746262 and at the neighbour: only Gaia DR3 4761540210523636608, ACV|roAm|roAp|SXARI, no period.
- Planet Hunters search `query=55746262` — ~7.6 d V-shaped dips, centroid on 3 stars, even-odd fail, possible contamination. The opened comments do not name 4761540214820969216.
- Villanova TIC 55746262: catalogued signal P=3.55980 d (this TIC, not the neighbour).
- Mitnyan 2024 and Borkovits 2026 grepped: 55746262 and 4761540214820969216 absent.

ADS 0. arXiv 0. GitHub repository search 0.

## TIC 377278259

**PARTLY KNOWN** as a known EB. The job question — a pair whose eclipses get shallower — was **NOT FOUND**.

Opened:
- Villanova https://tessebs.villanova.edu/377278259 — EB P=2.52212 d.
- VSX 60″ cone: Gaia DR3 2213047255786256000, E, P=2.52223 d.
- Gaia DR3 EB frequency 0.39647 d^-1; DR4 EB 0.39649 d^-1. DR3 RUWE 0.87, NSS=0. DR4 two-body query for this id: no row.
- Planet Hunters: EB, depth ~4%; no depth-change claim.
- Mitnyan 2024 EDV list (eight TICs) and Borkovits 2026 EDV discussion: 377278259 absent.
- A northern-CVZ depth-change page that opened in search (sciscape) lists four other TICs; 377278259 absent. A KELT+TESS depth-variation paper that opened in search also does not name this TIC.

ADS 0. arXiv export for 377278259 failed once; later HTML greps of the timing papers found no match.

## What was not found

In the opened published papers, catalogues, VSX, Planet Hunters comments, GitHub repository pages, and Zenodo TIC queries:
- no placement of BD+70 1123 or HD 136709 pulsations in a third star;
- no description of Gaia DR4 4761540214820969216 as a 7.61 d eclipsing pair;
- no description of TIC 377278259 as a pair whose eclipses get shallower.

SIMBAD references were not obtained.
