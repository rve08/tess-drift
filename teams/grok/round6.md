# Round 6 literature search (grok)

ADS API token test: one query to `https://api.adsabs.harvard.edu/v1/search/query` with `Authorization: Bearer <token>` returned HTTP 200. The token was not printed, logged, or written to a file.

This round finishes the ADS full-text search that Round 5 could not do. No star is called new. A missing ADS hit is recorded as a missing hit.

ADS links below use `https://ui.adsabs.harvard.edu/abs/<bibcode>`. Round 5 found that the ADS HTML site now serves a SciX landing page; the API still returned records.

## ADS coverage limits found while searching

These limits apply to every star.

- `full:` searches abstracts and indexed full text. Catalogue tables are often missing. Control: `bibcode:2022ApJS..258...16P AND full:"32000625"` returned 0, and `bibcode:2025ApJS..279...50K AND full:"167692429"` returned 0, even though those catalogues contain the stars. The published triple TIC 167692429 does appear in ADS full text (`full:"TIC 167692429"` = 10), because later papers name it in the text.
- `citations(bibcode:...) AND full:"name"` works when the citing paper actually contains the name. Control: `citations(bibcode:2016AJ....151..107Z) AND full:"V548 Cyg"` = 6.
- `object:"..."` returned HTTP 400 for every name tried.
- `all:"TIC 32000625"` and `identifier:32000625` returned 0.

Because ADS full text misses catalogue tables, TIC 32000625 was also checked by downloading arXiv sources of citing papers and grepping the files, and by Harvard VizieR (`vizier.cfa.harvard.edu`). CDS VizieR TAP timed out again.

---

## TIC 32000625 — TYC 9155-22-1, in depth

**Answer:** ADS full text contains two 2023 conference abstracts that plot O−C curves for this TIC. No ADS paper, and no grepped citing arXiv paper, reports a third star, an outer orbit, or changing radial velocities. The star is in several catalogue tables that ADS full text does not index.

### Names searched in ADS full text

| Query | Hits |
|---|---|
| `full:"TIC 32000625"` | 2 |
| `full:"32000625"` | 4 (the same 2 astronomy abstracts, plus 2 seagrass papers) |
| `abs:"32000625"` | 2 |
| `full:"TYC 9155-22-1"`, `"TYC 9155-00022-1"`, `"TYC 9155-22"`, `"TYC 9155"` | 0 |
| `full:"2MASS J03435710-7128445"`, `"03435710-7128445"` | 0 |
| `full:"4642053155197039104"`, Gaia DR2/DR3/DR4 forms | 0 |
| `full:"RAVE J034357.1-712845"`, `"J034357.1-712845"` | 0 |
| `full:"WISE J034357.1-712844"`, `"WISE J034357.10-712844.3"`, `"WISEA J034357.10-712844.3"` | 0 |
| `full:"ASASSN-V J034357.14-712844.4"` | 0 |
| `full:"UCAC4 093-004348"`, `"APASS 33553165"` | 0 |

The two astronomy hits:

- [2023JPhSt..2739982D](https://ui.adsabs.harvard.edu/abs/2023JPhSt..2739982D) Dzygunenko & Tvardovskyi, [J. Phys. Stud. 27, 3998](https://doi.org/10.30970/jps.27.3998). Abstract: TIC 32000625 is one of 6 EA stars; they plotted O−C curves. No third-body orbit in the abstract. ADS citation count 0.
- [2023JPhSt..2739982L](https://ui.adsabs.harvard.edu/abs/2023JPhSt..2739982L) Larkin & Pyshna, same DOI. Abstract: TIC 32000625 classified EA; O−C curve plotted to correct the period. No third-body orbit in the abstract. ADS citation count 0.

`full:"32000625" AND` third-body / O−C / LTTE / period-change terms returned those same two abstracts.

### Known SIMBAD references, and papers that cite them

| Bibcode | Paper | ADS citations |
|---|---|---|
| [2013AJ....146..134K](https://ui.adsabs.harvard.edu/abs/2013AJ....146..134K) | RAVE DR4 | 323 |
| [2017AJ....153...75K](https://ui.adsabs.harvard.edu/abs/2017AJ....153...75K) | RAVE DR5 | 450 |
| [2020AJ....160...83S](https://ui.adsabs.harvard.edu/abs/2020AJ....160...83S) | RAVE DR6 | 188 |
| [2021ApJ...912..123J](https://ui.adsabs.harvard.edu/abs/2021ApJ...912..123J) | Justesen & Albrecht TESS EBs | 46 |
| [2022ApJS..258...16P](https://ui.adsabs.harvard.edu/abs/2022ApJS..258...16P) | Prša et al. TESS EBs | 253 |
| [2022AJ....163..152S](https://ui.adsabs.harvard.edu/abs/2022AJ....163..152S) | APOGEE Net | 53 |
| [2022ApJS..259...35A](https://ui.adsabs.harvard.edu/abs/2022ApJS..259...35A) | SDSS DR17 | 1624 |
| [2022ApJS..259...50S](https://ui.adsabs.harvard.edu/abs/2022ApJS..259...50S) | Shi et al. EA pulsators | 49 |

Unique citing papers: 2726, of which 2385 have an arXiv id.

`citations(bibcode:REF) AND` any of the star’s names in `full:` returned 0 for every one of the 8 references. The same query with third-body terms added also returned 0.

Because ADS misses catalogue tables, 307 citing arXiv sources were downloaded and grepped for the TIC, TYC, 2MASS, Gaia, RAVE, WISE and ASAS-SN strings. The set was: every arXiv paper that cites Justesen 2021, Prša 2022 or Shi 2022, plus citing papers whose titles contain TESS, eclipse, timing, triple, third body, O−C, LTTE or hierarchical. One file contained `32000625`:

- [2024ApJ...962...47C](https://ui.adsabs.harvard.edu/abs/2024ApJ...962...47C) Claytor et al., [arXiv:2307.05664](https://arxiv.org/abs/2307.05664). Table 6, rotationally non-detected SCVZ stars: TIC 32000625, TESS-SPOC, RUWE 11.512, Tmag 11.053. The star is not in their detected-rotation table. No third body, outer orbit, or eclipse-time analysis.

The Justesen arXiv source itself contains the TIC in `datafile2.txt`: P = 0.7017507822 d, Tmag 11.053. Harvard VizieR [J/ApJ/912/123](https://vizier.cfa.harvard.edu/viz-bin/VizieR-3?-source=J/ApJ/912/123&TIC=32000625) returns the same row.

### Catalogue rows that ADS full text missed

Harvard VizieR, queried this round:

- Prša et al. 2022 [J/ApJS/258/16](https://vizier.cfa.harvard.edu/viz-bin/VizieR-3?-source=J/ApJS/258/16&TIC=32000625): TIC 0032000625, P = 0.7017512 d, morphology 0.535.
- Shi et al. 2022 [J/ApJS/259/50 table 1](https://vizier.cfa.harvard.edu/viz-bin/VizieR-3?-source=J/ApJS/259/50&TIC=32000625): TIC 32000625 = WISE J034357.1-712844, P = 0.701753500 d. This is the EA parent sample, not a published third-body claim.
- RAVE DR6 cone, 10″: [J034357.1-712845](https://vizier.cfa.harvard.edu/viz-bin/VizieR-3?-source=III/283/ravedr6), SPARV HRV 11.21 ± 1.83 km/s, one observation on 2011-11-02. Round 5 recorded a different RAVE velocity from the SIMBAD page (24.3537 ± 0.0436 km/s). Both numbers are catalogue values; they do not agree.
- ASAS-SN VizieR II/366 cone: J034357.14-712844.4, EA, P = 0.70177 d, V = 11.78, amp 0.07.

Gaia TAP, which answered this round after retries:

- DR3 `4642053155197039104`: RUWE 11.51, `non_single_star` = 0, RV 22.28 ± 3.26 km/s, `ipd_frac_multi_peak` = 60. No DR3 two-body orbit row.
- DR4 probable match `4642053159495176576` (1.47 mas from the DR3 position): RUWE 6.58. `gaiadr4.nss_two_body_orbit` and `nss_non_linear_spectro` returned no row. A neighbour at 0.33″, `4642053159495176448`, has RUWE 4.02 and is not the probable DR3 match.

### Third star, outer orbit, changing times or velocities?

In ADS and in the grepped citing arXiv files: no published third star and no outer orbit. Changing eclipse times appear only as the two 2023 JPS O−C abstracts. No ADS paper reports a changing radial-velocity curve for this star. RAVE gives one velocity; Gaia DR3 gives one mean RV. Round 5 already recorded the public TTS-0002 ~758 d sine; that table is not in ADS.

Could not finish for this star: ADS `object:`; full text of the 102 filtered citing papers that have no arXiv id; arXiv downloads that returned 404 (`2404.13374`, withdrawn; `2511.13610`; `2610.28575`); Gaia DR4 acceleration table (TAP failed after retries). CDS VizieR TAP timed out. The 2317 citing papers of the RAVE/SDSS/APOGEE releases whose titles did not look like TESS/eclipse/timing papers were checked only with the ADS `citations(...) AND full:name` query, which returned 0.

---

## The other 15 stars, briefly

Harvard VizieR Prša catalogue J/ApJS/258/16 has a row for every one of these 15 TICs.

### TIC 396486931 — BD+81 47

ADS `full:` hits for TIC, bare number, BD+81 47, TYC, 2MASS, Gaia DR3 and DR4 ids: all 0. No ADS paper names this star. Gaia DR3 RUWE 20.64. Gaia DR4 `572053398603065728` RUWE 11.35. Round 5 TTS-0074 remains the timing report; it is not in ADS.

### TIC 33834253 — VX Hyi

ADS: `full:"VX Hyi"` = 1, [2010arXiv1002.2729Z](https://ui.adsabs.harvard.edu/abs/2010arXiv1002.2729Z), a catalogue of oscillating binaries. TIC `33834253` is in Chen et al. 2022 [arXiv:2211.05283](https://arxiv.org/abs/2211.05283) as a δ Scuti eclipsing binary. Gaia DR4 NSS: SB1, P = 3.232 d, matching the eclipse period. No ADS third-body or LTTE paper found.

### TIC 335265326 — V446 Cep

ADS full text finds the star. Third-body / multiple-system papers:

- [2026MNRAS.548ag772M](https://ui.adsabs.harvard.edu/abs/2026MNRAS.548ag772M) / [arXiv:2604.25056](https://arxiv.org/abs/2604.25056): tertiary from eclipse timing and pulsation-period changes; P2 = 2303 ± 69 d; M3 min = 4.11 ± 0.32 Msun; 2+2 quadruple or compact-object triple.
- [2014arXiv1406.0499C](https://ui.adsabs.harvard.edu/abs/2014arXiv1406.0499C): SB2 masses, no outer orbit.
- Chen 2022 and Eze & Handler 2024 list TIC 335265326 as a β Cep pulsator in an EB.

Gaia DR4 NSS: EclipsingSpectroSB1, P = 3.809 d. No outer orbit in that table.

### TIC 55652785 — TYC 8881-322-1

ADS `full:` hits for every name tried: 0. Gaia DR3 RUWE 1.26, RV 29.64 ± 13.48 km/s. No ADS third-body paper.

### TIC 165310952 — V548 Cyg

ADS `full:"V548 Cyg"` = 36. Third-body / LTTE papers already known from Round 5 are in ADS:

- [2016AJ....151..107Z](https://ui.adsabs.harvard.edu/abs/2016AJ....151..107Z) Zhu et al.: three cyclic O−C periods, three additional companions.
- [2016AJ....152...49Y](https://ui.adsabs.harvard.edu/abs/2016AJ....152...49Y) Yang et al.: third star, LTTE 19 or 46 yr.
- [2025ARep...69..581K](https://ui.adsabs.harvard.edu/abs/2025ARep...69..581K) Khaliullina: probable quadruple.
- [2018ApJS..235....6T](https://ui.adsabs.harvard.edu/abs/2018ApJS..235....6T) Updated Multiple Star Catalog.

Chen 2022 lists TIC 165310952. Gaia DR4 NSS: SB1 P = 1.805 d and EclipsingBinary P = 1.805 d. No new ADS outer-orbit paper beyond those already found.

### TIC 268404844 — HIP 91333 / BD+85 320

ADS `full:` hits for every name tried: 0. Gaia DR3 RUWE 3.66, `non_single_star` = 1. Gaia DR4 RUWE 3.27. No ADS third-body paper.

### TIC 270204401 — HD 210055

ADS `full:"270204401"` = 2:

- [2020MNRAS.499.4011C](https://ui.adsabs.harvard.edu/abs/2020MNRAS.499.4011C) weirddetector: TIC 270204401 listed as an EB, P = 2.2383 d.
- [2024arXiv240413374S](https://ui.adsabs.harvard.edu/abs/2024arXiv240413374S): ADS full text matches the TIC. The arXiv abstract page says the paper was withdrawn. No PDF was retrieved.

`full:"HD 210055"` = 0. Gaia DR4 NSS: EclipsingBinary, P = 4.476 d. Round 5 TTS-0074 1342 d orbit is not in ADS.

### TIC 387901176 — TYC 4460-525-1

ADS `full:` hits: 0. Gaia DR4 NSS: SB1, P = 3.716 d, matching the eclipse period. No ADS third-body paper.

### TIC 198076334 — HD 27221

ADS `full:"198076334"` = 1: weirddetector 2020, listed as an EB. `full:"HD 27221"` = 0. Gaia DR3 RUWE 7.70, `non_single_star` = 3; DR4 RUWE 14.63. No ADS third-body paper.

### TIC 349835367 — PY Car

ADS `full:"PY Car"` = 1, a chemistry paper, not the star. TIC and TYC queries: 0. Gaia DR4 NSS: EclipsingSpectroSB1, P = 3.341 d. No ADS third-body paper.

### TIC 33862174 — SW Men

ADS `full:"SW Men"` hits are false positives (the string appears in unrelated papers). TIC, TYC, ASAS and Gaia queries: 0. Gaia DR3 and DR4 NSS: EclipsingBinary, P = 1.4145 d. No ADS third-body paper.

### TIC 167304040 — ASAS J063202-6750.7

ADS `full:` hits for TIC, ASAS, TYC, Gaia and GALAH names: 0. The Round 5 Trinity / Tsybin reports are not in ADS. Gaia DR3 NSS: SB2, P = 0.756 d. No DR4 NSS row for the DR3 id.

### TIC 236714379 — TOI-1254

ADS `full:"TOI-1254"` = 3:

- [2025AJ....170..148G](https://ui.adsabs.harvard.edu/abs/2025AJ....170..148G) / [arXiv:2508.02782](https://arxiv.org/abs/2508.02782): TOI-1254.01 false positive; TIC 236714379 in the table.
- [2021ApJS..253...35T](https://ui.adsabs.harvard.edu/abs/2021ApJS..253...35T)
- [2020AN....341..996M](https://ui.adsabs.harvard.edu/abs/2020AN....341..996M) Mugrauer TOI companion survey.

Mugrauer 2025 [arXiv:2505.01470](https://arxiv.org/abs/2505.01470) does not contain TOI-1254. ADS has no 2025 RNAAS Mugrauer note for this TOI. Gaia DR3 `non_single_star` = 1; no DR3 two-body row. No ADS LTTE paper.

### TIC 160472514 — RS UMi

ADS `full:"RS UMi"` = 13, mostly RS CVn catalogues and radio papers. [2004MNRAS.349.1069K](https://ui.adsabs.harvard.edu/abs/2004MNRAS.349.1069K) discusses CAB period decrease as a population. [1985ApJ...295L..39V](https://ui.adsabs.harvard.edu/abs/1985ApJ...295L..39V) discusses activity-driven period changes in RS CVn systems. Neither ADS abstract reports an LTTE third body for RS UMi. TIC / HIP / Gaia queries: 0.

### TIC 278861826 — TYC 8544-1497-1

ADS `full:"278861826"` = 1: weirddetector 2020, listed as an EB. Other names: 0. The Tsybin 2026 Zenodo outer orbit is not in ADS. Gaia DR3 RUWE 2.25, RV 14.59 ± 0.38 km/s; DR4 RUWE 1.87.

---

## What still could not be searched

- ADS `object:` field (HTTP 400).
- ADS full-text indexing of catalogue tables, including Prša 2022 and Kostov 2025.
- arXiv source download for three citing records that returned 404, including the withdrawn Siqueira et al. paper.
- Full text of 102 filtered citing papers with no arXiv id, beyond the ADS `full:` query.
- CDS VizieR TAP (timeout). Harvard VizieR worked for the catalogues listed above.
- Gaia DR4 `nss_acceleration_astro` for TIC 32000625 (TAP failed after retries).
- Brno / Krakow O−C gateways, still not searched.

Nothing in this note was submitted anywhere.
