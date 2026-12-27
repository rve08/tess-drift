# Novelty sweep (job 3-novelty-sweep)

Grok, 2026-12-25. Labels use only pages that were opened. A missing ADS hit is a missing hit, not proof that a star is new. "I found no earlier detection" is not "new".

None of the job claims is fully KNOWN as stated. No KNOWN row was posted on the board.

## Places searched, and places that failed

Opened: ADS Search API (`full:` queries by TIC, Gaia id and other names); arXiv html/pdf/export API; Google Scholar in the browser; Villanova TESS EB pages; Harvard VizieR VSX (`vizier.cfa.harvard.edu`); Gaia ESA TAP; ExoFOP; Planet Hunters TESS Talk on Zooniverse; GitHub raw files and repository search; BAV, VSOLJ bulletin, OEJV, O-C gateway, WDS, ASAS Vars.E.

Could not open, or opened only a failure page:
- SIMBAD: CDS TAP and HTML mostly HTTP 404. Harvard TAP returned three names for TIC 350622185 (see that row) and 404 for the rest. Browser SIMBAD timed out or stayed busy.
- VSX live site (`aavso.org`): HTTP 504 / timeout. Harvard VizieR VSX was used instead. Some later Harvard VSX name queries returned a Postgres connect error or "Too many requests".
- CDS VizieR ASU: HTTP 404. IUCAA VizieR timed out.
- ADS HTML: SciX landing page with a captcha. The API still returned records. ADS `full:` often misses catalogue tables.
- IOPScience: WebFetch HTTP 403. Some papers opened in the browser.
- Google Scholar: WebFetch HTTP 429. Browser searches opened.
- X / Twitter: WebFetch HTTP 403; browser hit a login wall. Search results were not opened.
- GitHub code search: login required / HTTP 403. Repository search API returned 0 for the TIC queries tried.
- MAST TIC API: HTTP 404.
- Gaia TAP: intermittent HTTP 503 on some batches.
- VSOLJ No. 43 PDF: HTTP 404/500.
- OEJV 160/168 PDFs: HTTP 404 this pass (OEJV 160 had opened earlier).
- Guizhou University journal PDF for the 2018 AK Dra paper: site alert "本文暂未上传全文" (full text not uploaded). Abstract page opened with an empty abstract.

Search-engine synthesis was not used as evidence.

## Summary table

| Star | Label | What opened pages already had |
|---|---|---|
| A. V548 Cyg / TIC 165310952 | PARTLY KNOWN | Known Algol; third light; published ~5.5 yr LTTE companion (Zhu 2016) and later 5.4 yr cycle (Khaliullina 2025). Mkrtichian 2022 and Chen 2022 put pulsation in the eclipsing pair. No opened page says the pulsator is the third star, or gives a steep tilt. |
| B. TIC 358018610 | PARTLY KNOWN | VSX lists Gaia DR3 1149198218934709632 as ROT, no period. Villanova: no EB entry. Gaia DR3/DR4 EB tables did not return this id. 8.80994 d eclipses not found in opened catalogues or literature. |
| C. TIC 350622185 | PARTLY KNOWN | Known EB P≈1.16857 d (ASAS, VSX, Villanova). Extra ~2.62 d (or 5.24 d) dips already discussed on Planet Hunters and in Eisner 2021. Bound 1.16857+2.62050 d quadruple not published in opened pages. |
| C. TIC 298264838 | PARTLY KNOWN | Villanova EB P≈3.226 d. VSX WISE J163047.5+545403 EW P=0.29128 d. Planet Hunters already asked "double EB?" / detached + contact. Bound quadruple not published in opened pages. |
| C. TIC 177118376 | PARTLY KNOWN | Known EB P≈0.41129 d (Villanova, VSX MISC). Second period 0.64555 d not found in opened pages. |
| C. Gaia DR4 4761540214820969216 | PARTLY KNOWN | Planet Hunters already discussed ~7.6 d V-shaped dips on TIC 55746262, centroid on 3 stars. Neighbour not listed as an EB in opened VSX or Gaia EB tables. |
| D. TIC 26542657 | PARTLY KNOWN | Known EB. Kostov 2025: ETVs, tertiary eclipse, outer period "about 300 days". Esmer 2025: LS period 1140.6 d. Job period 577.8 d not found in opened pages. |
| D. TIC 102929927 | PARTLY KNOWN | Known EB. Esmer 2025: LS 2535.9 d / long-term trend. Job 12-year orbit not found as a published solution. |
| D. TIC 280321964 | PARTLY KNOWN | Known EB P≈2.173 d. Gaia DR3 NSS flag 1, acceleration model. 12-year third-star orbit not found in opened literature. |
| D. TIC 141685465 | PARTLY KNOWN | Known EB. Marcadon & Prša 2026: hierarchical-triple candidate, large ETVs, no published outer period. Job 7.6 yr not found. |
| D. TIC 260502102 | PARTLY KNOWN | Known EB. Esmer 2025 v2: anti-correlated ETVs, apsidal motion. Job 13.7 yr tilted third star not found. |
| D. TIC 373915220 | PARTLY KNOWN | Known EB. Marcadon 2026 HT candidate; Esmer 2025 stellar-mass third companion. Job 6.7 yr not found as a published orbit. |
| D. TIC 32000625 | PARTLY KNOWN | Known EB P≈0.70175 d. Two 2023 JPS abstracts plot O−C. 750 d orbit not found in opened literature. |
| E. TIC 377278259 | PARTLY KNOWN | Known EB P≈2.522 d (Villanova, VSX, Gaia EB). Depth-change claim not found in opened pages. |
| F. AK Dra / TIC 289722957 | NOT FOUND | Known EB and pulsator. No opened page claims a hidden third star from eclipse times. 2018 Chinese period-change paper exists; full text could not be opened. |
| F. TY UMi / TIC 159298033 | NOT FOUND | Known EB and pulsator. No opened page claims a hidden third star from eclipse times. |

---

## A. V548 Cyg (TIC 165310952)

**PARTLY KNOWN.**

Opened literature:
- Zhu et al. 2016, AJ 151, 107, https://iopscience.iop.org/article/10.3847/0004-6256/151/4/107 — Algol V548 Cyg; third light; three LTTE companions with periods about 5.5, 23.3 and 69.9 yr; m sin i ~ 1.09, 0.20, 0.52 Msun; companions contribute about 32.4% of the light.
- Yang et al. 2016, AJ 152, 49, HTML https://iopscience.iop.org/article/10.3847/0004-6256/152/2/49 and PDF https://iopscience.iop.org/article/10.3847/0004-6256/152/2/49/pdf — third light; timing residuals hint at a third star; light-time period ≈19 or ≈46 yr; inclination 23° or 15° if the third star has mass ≈1.5 Msun.
- Khaliullina 2025, Astronomy Reports, https://journals.rcsi.science/0004-6299/article/view/349807 — cyclic periods 5.4 and 43.8 yr; magnetic activity rejected; "Apparently, this is quadruple system." Cites Zhu 2016 and Yang 2016.
- Mkrtichian et al. 2022, Galaxies 10, 97, PDF https://mdpi-res.com/d_attachment/galaxies/galaxies-10-00097/article_deploy/galaxies-10-00097.pdf — Table 1 row: `V548 Cyg 165310952 1.80523 EA/SD A1V+F7 7.59`. The pulsation frequency is listed on the Algol pair, not on a third star.
- Chen et al. 2022, arXiv:2211.05283, https://arxiv.org/html/2211.05283 — table row TIC 165310952, Porb 1.80517 d, class Maia, oscillating flag Y.
- Planet Hunters Talk search https://www.zooniverse.org/projects/nora-dot-eisner/planet-hunters-tess/talk/search?query=165310952 — known EB V548 Cyg, pulsating component, possible Maia citing Chen 2022.

Catalogues opened:
- Villanova https://tessebs.villanova.edu/165310952 — EB P=1.80522 d.
- Harvard VizieR VSX cone for TIC 165310952 — V0548 Cyg, EA/SD, P=1.805233 d.
- Gaia DR3 TAP — source 2137780359106512640, G=8.53, RUWE 1.86, NSS flag 0.
- Gaia DR3 EB — frequency 0.55395 d^-1 (P≈1.805 d).
- Gaia DR4 source — G=8.54, RUWE 3.00. Gaia DR4 EB — frequency 0.55394 d^-1.

ADS `full:"V548 Cyg"` = 36; `full:"165310952"` = Chen 2022 only. arXiv title/abstract search for "V548 Cygni" returned 0.

Not found in opened pages: the pulsating star identified as the third star; a steeply tilted outer orbit.

## B. TIC 358018610 = Gaia DR3 1149198218934709632

**PARTLY KNOWN** as a VSX rotating variable / Gaia source. The 8.80994 d eclipse claim was **NOT FOUND**.

Opened:
- Villanova https://tessebs.villanova.edu/358018610 — "No associated EB entries found." Tmag 14.04; RA 126.191, Dec 84.013.
- Harvard VizieR VSX — Gaia DR3 1149198218934709632, Type ROT, G 14.67–14.71, no period. Same row by name search.
- Gaia DR3 TAP — G=14.70, RUWE 1.03, RV −60.85 km/s, NSS 0.
- Gaia DR4 source — G=14.72, RUWE 1.02.
- Gaia DR3 and DR4 `vari_eclipsing_binary` queries that succeeded did not return this source id.
- ADS TIC and Gaia queries: 0. arXiv API: 0. Google Scholar `"TIC 358018610"`: no articles. Planet Hunters search: no results. GitHub repository search: 0.

VSX live search timed out. SIMBAD TAP 404 for this TIC and Gaia id.

## C. Second pairs

### TIC 350622185 (ASAS J055010-5648.4, HU 1395)

**PARTLY KNOWN.**

Opened:
- Villanova https://tessebs.villanova.edu/350622185 — EB P=1.16857 d.
- ASAS Vars.E catalogue file — 055010-5648.4, P=1.1685 d, ED.
- Harvard VizieR VSX — ASAS J055010-5648.4, ED, P=1.1685 d.
- Eisner et al. 2021, arXiv:2011.13944, https://arxiv.org/html/2011.13944 — Table 2: TIC 350622185, periods 1.1686 d and 5.2410 d, "Candidate multiple system".
- Planet Hunters search https://www.zooniverse.org/projects/nora-dot-eisner/planet-hunters-tess/talk/search?query=350622185 — extra dips at ~2.62 d or 5.24 d discussed since 2018–2019 as planet, hierarchical candidate, or blend (TIC 734511288).
- GitHub TTS-0075 README and catalogues.csv, TTS-0079 README — leftover 2.6206 d; NASA SPOC already lists 2.62049 d; second pair vs blend left unsettled there.
- WDS summ file — HU 1395 at 05502-5648.
- SIMBAD TAP HTTP 200: TIC 350622185 → main_id HD 39578, otype `**`. ASAS and HU 1395 TAP 200 with empty data.
- Gaia DR3 EB frequency 0.85570 d^-1. Gaia DR4 EB frequency 0.85574 d^-1. Gaia DR3 RUWE 1.66.

ADS name queries 0. arXiv API 0. Scholar `"TIC 350622185"` zero articles.

Not found: a published bound quadruple with periods 1.16857 + 2.62050 d.

### TIC 298264838 (WISE J163047.5+545403)

**PARTLY KNOWN.**

Opened:
- Villanova https://tessebs.villanova.edu/298264838 — EB P=3.22590 d.
- Harvard VizieR VSX — WISE J163047.5+545403, EW, P=0.2912787 d.
- Planet Hunters search `query=298264838` — volunteers already wrote "~0.3 d" plus "~3.2 d", "double EB?", "eclipsing triple", "Detached EB + contact binary".
- Gaia DR3 — source 1429924904966731392, G=11.46, RUWE 7.14, NSS 0.

ADS 0. arXiv 0. Scholar zero articles. Gaia DR4 EB batch for this id returned empty.

Not found: a published bound 3.2262 + 0.29128 d quadruple.

### TIC 177118376 (WISE J065712.7-661648)

**PARTLY KNOWN** as a known EB. The second period 0.64555 d was **NOT FOUND**.

Opened:
- Villanova https://tessebs.villanova.edu/177118376 — EB P=0.41129 d.
- Harvard VizieR VSX — WISE J065712.7-661648, MISC, P=0.4112856 d.
- Planet Hunters search `query=177118376` — listed as EB in the TESS EB catalog; VSX miscellaneous; nearby RR Lyrae. No 0.64555 d second pair.
- Gaia cone at the TIC position — nearby sources including G≈12.83 and G≈12.96.

ADS 0. arXiv 0. Scholar zero articles.

### Gaia DR3/DR4 4761540214820969216 next to TIC 55746262

**PARTLY KNOWN** as ~7.6 d V-shaped dips discussed on Planet Hunters for TIC 55746262. The neighbour was **NOT FOUND** as a catalogued 7.6117 d EB.

Opened:
- Villanova https://tessebs.villanova.edu/55746262 — signal P=3.55980 d (this is TIC 55746262, not the neighbour).
- Harvard VizieR VSX — Gaia DR3 4761540210523636608, ACV|roAm|roAp|SXARI, no period. Name search for Gaia DR3 4761540214820969216 returned header only.
- VSX 60″ cone at TIC 55746262 — only the ACV star above.
- Planet Hunters search `query=55746262` — ~7.6 d V-shaped dips, centroid on 3 stars, even-odd fail, possible contamination.
- Gaia DR3 source query for 4761540214820969216 returned empty. DR3 cone retry found nearby 4761540214820236032, G=13.05.
- Gaia DR4 source — 4761540214820969216, G=13.179, RUWE 24.77, RA 74.904101, Dec −60.955220.
- Gaia DR4 EB query for that neighbour id returned empty.

ADS 0. Scholar `"TIC 55746262"` no articles. SIMBAD 404.

## D. Third-star orbits

### TIC 26542657 (KIC 12013550)

**PARTLY KNOWN.** Job period 577.8 d not found.

Opened:
- Kostov et al. 2025, arXiv:2506.05631 html/pdf — known EB TIC 26542657; ETVs; tertiary eclipse in Sector 81; eclipse-shape change; Kepler tertiary eclipse; outer period "about 300 days"; 1″ neighbour TIC 1882992210.
- Esmer & Daylan 2025, arXiv:2503.20900 v1 table — TIC 26542657, LS period 1140.6 d, amplitude 31.75 min, FAP 1.01e-11. v2 text: stellar-mass third companion; eclipse shape V-shaped then total; RUWE 4.4.
- Villanova — EB P=11.00477 d.
- Planet Hunters — volunteers quote Kostov 2025 ~300 d triple; extra Sector 81 dip.
- Gaia DR3 — RUWE 4.35.
- VSX 60″ cone — header only.
- ADS `full:"TIC 26542657"` = Kostov 2025 + Esmer 2025.

### TIC 102929927 (BD+71 475)

**PARTLY KNOWN.** Job 12-year orbit not found as a published solution.

Opened:
- Esmer 2025 v1 table — TIC 102929927, LS 2535.9 d, 6.29 min, FAP 1.74e-11. v2: long-term trend, secular or period longer than the TESS baseline.
- Villanova — EB P=5.52933 d.
- Planet Hunters — known EB, no third-star orbit.
- Gaia DR3 — RUWE 4.19, NSS 0.
- VSX name BD+71 475 and 60″ cone — header only.
- ADS TIC queries = Esmer 2025 only. `full:"BD+71 475"` = 0.

### TIC 280321964

**PARTLY KNOWN.** 12-year orbit **NOT FOUND** in opened literature.

Opened:
- Villanova — EB P=2.17337 d.
- Planet Hunters — known EB; Gaia DR3 NSS astrometric binary / acceleration model, RUWE 1.883.
- Gaia DR3 — RUWE 1.88, NSS flag 1; `nss_acceleration_astro` Acceleration7; `nss_two_body_orbit` empty.
- Mitnyan 2024 arXiv:2402.01486 and Borkovits/Mitnyan 2026 arXiv:2604.04004 grepped: 280321964 absent.
- VSX 60″ cone — header only.
- ADS 0. arXiv 0. Scholar zero articles.

### TIC 141685465

**PARTLY KNOWN.** Job 7.6-year orbit not found.

Opened:
- Marcadon & Prša 2026, RNAAS 10, 120, https://iopscience.iop.org/article/10.3847/2515-5172/ae6b6c — HT candidate; large ETVs; eccentric inner orbit; outer-orbit parameters deferred to a later paper.
- Marcadon & Prša 2024, arXiv:2403.07694 — Table 1 lists TIC 141685465, P1=7.807423 d, RUWE 1.882. The five systems with constrained outer orbits in that paper are other TICs.
- Villanova — EB P=7.80742 d.
- Justesen 2021 machine-readable table — TIC 141685465, P=7.80753 d.
- Gaia DR3 — RUWE 1.88, NSS flag 3; SB1 P=7.80746 d (inner binary).
- SIMBAD TAP earlier HTTP 200 for Gaia DR3 5265856885329446400: main_id TYC 9176-485-1, otype SB*.
- Planet Hunters — known EB, spectroscopic binary, not in VSX.
- VSX name TYC 9176-485-1 and 60″ cone — header only.
- ADS `full:"141685465"` = Marcadon 2026 only.

### TIC 260502102

**PARTLY KNOWN.** Job 13.7-year tilted third star not found.

Opened:
- Esmer 2025 v1 table — LS 2592.8 d, amplitude ≥8.58 min. v2: anti-correlated primary/secondary ETVs consistent with apsidal motion, plus flares/activity.
- Davies et al. 2026, arXiv:2604.09435 — Sector 12 unclassified event, no preferred transit model.
- Chakraborty 2020, arXiv:2009.10232 — table row TIC 260502102, P=7.3158 d, EB.
- Villanova — EB P=7.31521 d.
- Justesen 2021 MRT — P=7.31520 d.
- Planet Hunters — eccentric EB; CTOI/TCE planet candidates; no 13.7-year orbit.
- Gaia DR3 — RUWE 1.32.
- VSX 60″ cone query failed (Postgres error).

### TIC 373915220

**PARTLY KNOWN.** Job 6.7-year orbit not found as a published solution.

Opened:
- Marcadon 2026 RNAAS — HT candidate, eccentric, large ETVs, no outer period.
- Esmer 2025 v1 table — LS 590.5 d, 3.41 min. v2: stellar-mass third companion; secondary at phase 0.54; not apsidal motion.
- Villanova — EB P=6.47068 d.
- Planet Hunters — known eccentric EB, no outer period.
- Gaia DR3 — RUWE 1.90.
- VSX 60″ cone — three faint nearby Gaia variables (P=3.854 d, 2.939 d, 0.498 d), not this TIC.

### TIC 32000625

**PARTLY KNOWN.** 750-d orbit **NOT FOUND** in opened literature.

Opened:
- Villanova — EB P=0.70175 d.
- Harvard VizieR VSX — WISE J034357.1-712844, EA, P=0.7017535 d.
- ADS `full:"TIC 32000625"` = two 2023 J. Phys. Stud. abstracts. Third-body query 0.
- JPS DOI/PDF 3998 — Dzygunenko & Tvardovskyi and Larkin & Pyshna; O−C plotted; neither mentions a third star or 750-d orbit.
- Planet Hunters — known EB, no third-star orbit.
- Gaia DR3 — RUWE 11.51.
- Justesen 2021 MRT opened this job: 32000625 absent from the opened table.

## E. TIC 377278259 = Gaia DR3 2213047255786256000

**PARTLY KNOWN** as a known EB. The depth-change claim was **NOT FOUND**.

Opened:
- Villanova — EB P=2.52212 d.
- Harvard VizieR VSX — Gaia DR3 2213047255786256000, E, P=2.52223 d.
- Gaia DR3 EB frequency 0.39647 d^-1. Gaia DR4 EB frequency 0.39649 d^-1 (P≈2.522 d). Gaia DR3 RUWE 0.87.
- Planet Hunters — EB; one comment "depth ~4%"; no depth-change claim.
- Mitnyan 2024 and Borkovits 2026 grepped: 377278259 absent.

ADS 0. arXiv 0. Scholar zero articles.

## F. AK Dra and TY UMi

Question: has a hidden third star been claimed from their eclipse times?

### AK Dra (TIC 289722957)

**NOT FOUND** for a readable third-star claim.

Opened:
- Mkrtichian 2022 Table 1 — AK Dra 289722957, EA, F3, fpuls 22.78.
- Chen 2022 — TIC 289722957, δ Sct, Y.
- Villanova — EB P=2.21830 d.
- Harvard VizieR VSX name and 60″ cone — AK Dra, EA, P=2.218237 d.
- ADS `full:"AK Dra"` = 2015 OEJV minima list only. Third-body query 0.
- O-C gateway https://eclbin.physics.muni.cz/oc/3035/17646 — minima list, no third-star claim.
- Planet Hunters — known EB AK Dra.
- Gaia DR3 — RUWE 1.09. Gaia DR3 EB frequency 0.90161 d^-1. Gaia DR4 EB frequency 0.45079 d^-1 (P≈2.218 d).
- Scholar `"AK Dra" OR "AK Draconis"` — noisy hits. One citation: 田乐, 张立云, 岳强 et al., 贵州大学学报 (自然科学版) 2018, 35(4):62-68, "具有LAMOST光谱两颗分离食双星AK Dra和CW Peg周期变化研究". Issue TOC and abstract page opened; abstract empty; PDF page said the full text is not uploaded. Contents of that paper were not read, so it is not used as a third-star claim.

### TY UMi (TIC 159298033)

**NOT FOUND** for a hidden third star from eclipse times.

Opened:
- Mkrtichian 2022 Table 1 — TY UMi 159298033, EA, F0, fpuls 18.04.
- Chen 2022 — TIC 159298033, δ Sct, Y.
- Villanova — EB P=1.72484 d.
- Harvard VizieR VSX 60″ cone — TY UMi, EA, P=1.724800 d. Name search TY UMi failed (Postgres error).
- ADS `full:"TY UMi"` = 4 hits (Law 2013 Arctic exoplanet survey; Zhou 2010 oscillating-binary catalog; Kim 2005 Delta Scuti survey; IBVS 4659). Third-body query 0.
- arXiv:2607.05059 DSLR minima — one TY UMi minimum, no third-star analysis.
- Planet Hunters — known EB TY UMi, pulsations.
- Gaia DR3 — NSS flag 2; SB1 P=1.72495 d (inner binary). Gaia DR3/DR4 EB frequency 0.57975 d^-1.
- Scholar TY UMi results included Mkrtichian 2022 and minima papers; no opened third-star claim.
- A CAOSP PDF opened earlier is TU UMi, not TY UMi, and is not used here.

## Open points

- SIMBAD remained mostly unavailable. A later successful SIMBAD pass could still add names or references.
- The 2018 Guizhou AK Dra paper could change the F label if its full text claims a third body.
- X/Twitter was not searchable.
- ADS full text missed several catalogue-only stars; those stars were checked in Villanova, VSX, Gaia and Zooniverse instead.
