# Round 5 literature search (grok)

Input: `shortlist2.csv` (16 stars) and `teams/claude/round4.md`. Task: try to prove that each star has already been reported. A claim counts even if it is not refereed. A missing earlier detection is recorded as such.

Claude’s Round 4 outer-orbit numbers are the comparison target. They are not used as evidence of prior work.

## Shared search list

Every TIC was looked up, when the service answered, in:

- SIMBAD via the IDIA mirror (`simbad.idia.ac.za`): `sim-id` pages, and TAP reference lists for most stars
- VSX name search
- ASAS-SN variable-star cone search, radius 3 arcmin
- Villanova TESS EB catalog pages for the stars that were fetched
- WDS summary file downloaded from GSU (`wdsweb_summ2.txt`) and grepped on precise coordinates and catalogue names
- arXiv API queries on TIC IDs and resolved names
- Gaia DR3 TAP (`gaia_source`, and `nss_two_body_orbit` where it answered)
- `teams/claude/gaia_dr4_nss.csv` (no row matches any of the 16 Gaia IDs, including DR4 id 572053398603065728)
- Transit Trials GitHub (`derek/transit-trials`): TTS-0002 tables, TTS-0060 README and ceiling table, TTS-0074 README and fit JSON, TTS-0075, TTS-0265, TTS-0304, TTS-0309, TTC-0005
- Zenodo record [10.5281/zenodo.23468056](https://doi.org/10.5281/zenodo.23468056) (Tsybin 2026 southern-CVZ timing)
- sciscape.io reports that name these stars
- Web search on resolved names plus eclipse timing / third body / LTTE
- TIC grep of Marcadon & Prša FFI timing ([arXiv:2403.07694](https://arxiv.org/abs/2403.07694)), Borkovits et al. 2026 NCVZ revisit ([arXiv:2604.04004](https://arxiv.org/abs/2604.04004)), Kostov et al. TESS 10k EB catalog ([arXiv:2506.05631](https://arxiv.org/abs/2506.05631)), Borkovits et al. 2026 triply eclipsing triples ([arXiv:2610.31200](https://arxiv.org/abs/2610.31200)), and Zasche 2026 blend list ([arXiv:2608.25387](https://arxiv.org/abs/2608.25387))

### What failed for every star, or nearly every star

- SIMBAD Strasbourg (`simbad.cds.unistra.fr`, `simbad.u-strasbg.fr`) returned HTTP 404. Harvard SIMBAD timed out. IDIA `sim-id` and TAP worked.
- CDS VizieR TAP timed out; CDS VizieR `asu-tsv` returned 404; Harvard VizieR was rate-limited. Independent VizieR cone searches were not completed.
- ADS HTML (`ui.adsabs.harvard.edu`) now serves a SciX landing page. ADS full-text search was not completed. arXiv API returned 0 hits for most TIC numbers and many named stars that have papers.
- Gaia ESA TAP was intermittent (503). Heidelberg DR4 TAP timed out. Gaia DR4 NSS was therefore checked in `teams/claude/gaia_dr4_nss.csv` and in published Transit Trials DR4 notes.
- WDS GSU HTTPS failed TLS; HTTP download of the summary file worked.
- Brno / Krakow O−C gateways were not fully searched for every named variable.
- The Tsybin RNAAS note itself was not retrieved (Zenodo tables were read).
- Mugrauer’s Jena TOI-1254 page redirected to an institute homepage; the 4.4″ companion is taken from WDS and from SIMBAD bibcode 2025RNAAS...9..275M.

SIMBAD reference counts below are from the IDIA `sim-id` page. Bibcodes are from IDIA TAP where that query succeeded.

---

## Priority 1

### TIC 396486931 — BD+81 47

**Verdict: already reported as a third-star timing candidate, with an outer orbit that matches Round 4.** Unrefereed.

Names: TIC 396486931, BD+81 47, TYC 4506-425-1, 2MASS J01412199+8204241, Gaia DR2/DR3 572053398600959872. TTS-0304 gives Gaia DR4 source id 572053398603065728. SIMBAD: EB*, F5, RV −34.46 ± 16.81 km/s (Gaia DR2), parallax 4.021 mas, 4 references: 2014ASPC..485..223B, 2019MNRAS.490.3158C, 2022ApJS..258...16P, 2023A&A...674A..16M. VSX: no match for BD+81 47 or TIC 396486931. ASAS-SN: no variable within 3′. WDS: no entry at 014122+820424. Villanova: P = 1.023788 d, morphology 0.555. On 2026-12-21 the Villanova history added `p_blend` from “Pawar et al. (2027)”; that paper was not found.

Prior timing / third-body reports:

- [TTS-0074](https://derek.io/transit-trials/searches/tts-0074/) (29 Nov 2026) lists BD+81 47 as an unconfirmed third star: pair P = 1.0238 d, 9 sectors, wobble ±4.7 ± 0.3 min, outer orbit 581 ± 5 d, e = 0.48, minimum third mass 0.8 Msun for a 2 Msun pair, Gaia DR3 RUWE 20.6, pixel offset 2.8 ± 0.6″. Fit JSON [`396486931.json`](https://raw.githubusercontent.com/derek/transit-trials/main/searches/TTS-0074/data/fits/396486931.json): P2 = 581.18 ± 4.50 d, e = 0.479 ± 0.075, A = 4.67 ± 0.27 min, m3min = 0.823 Msun. Claude’s Round 4 fit is P = 581.9 ± 2.1 d, e = 0.49 ± 0.05.
- [TTS-0265](https://raw.githubusercontent.com/derek/transit-trials/main/searches/TTS-0265/README.md): no second timing orbit; leftover rms 2.16 min; planted wobbles of 1.6 min recovered. Weak test.
- [TTS-0304](https://raw.githubusercontent.com/derek/transit-trials/main/searches/TTS-0304/README.md): Gaia DR4 has no orbit; RUWE 11.4; verdict unmeasured.
- [TTS-0309](https://raw.githubusercontent.com/derek/transit-trials/main/searches/TTS-0309/README.md): one usable third-star-crossing window, flat; 22/27 planted 1% dips recovered.

Gaia DR3 TAP (this search): RUWE 20.64, `ipd_frac_multi_peak` = 7, `non_single_star` = 0, no DR3 RV. Claude Round 4: DR4 no orbit, RUWE 11.4, double peaks in 39% of scans.

Masses / spectra: no published component masses found. Spectral type F5. Gaia DR2 RV only.

arXiv API: 0 hits for `396486931` and for `"BD+81 47"`. No refereed third-body paper found.

Could not search: ADS full text; VizieR; Gaia DR4 TAP.

### TIC 32000625 — TYC 9155-22-1

**Verdict: the star and its eclipses have been reported. The ~750 d timing wave that Round 4 fitted is already in a public TTS-0002 ranking table. No refereed third-body orbit was found.**

Names: TIC 32000625, TYC 9155-22-1, 2MASS J03435710-7128445, Gaia DR2/DR3 4642053155197039104, RAVE J034357.1-712845. SIMBAD: Star, RAVE RV 24.3537 ± 0.0436 km/s, parallax 2.1923 mas, 8 references: 2013AJ....146..134K, 2017AJ....153...75K, 2020AJ....160...83S, 2021ApJ...912..123J, 2022ApJS..258...16P, 2022AJ....163..152S, 2022ApJS..259...35A, 2022ApJS..259...50S. VSX: WISE J034357.1-712844 (also found via TIC 32000625 and TYC 9155-22-1), EA, P = 0.7017535 d. ASAS-SN: ASASSN-V J034357.14-712844.4, EA, P = 0.7017654 d, V = 11.78, amp 0.07. WDS: no entry at 034357−712844. Villanova: P = 0.701751 d, morphology 0.535.

Prior timing:

- [TTS-0002](https://derek.io/transit-trials/searches/tts-0002/) timed 280 southern-CVZ pairs. The public ranked table (`cache/round5/tts0002_etv_ranked.csv`, rank 10) has TIC 32000625 with primary sine P = 758.26 d, amplitude 5.06 min, peak-to-peak 12.94 min; secondary sine P = 766.65 d, amplitude 5.32 min. Claude’s Round 4 period is 753.3 ± 5.3 d. The public page claims three third-star candidates plus one lead; 32000625 is not among those promoted finds. The ranking itself is prior timing of the same wave.
- TTS-0002 `gaia.csv`: RUWE 11.51, RV 22.28 ± 3.26 km/s, `ipd_frac_multi_peak` = 60, nss = 0. Independent Gaia TAP for this ID returned 503 on later retries.
- Conference abstracts in [J. Phys. Stud. 27, 3998](https://physics.lnu.edu.ua/jps/2023/3/pdf/3998-6.pdf): Dzygunenko & Tvardovskyi 2023 and Larkin & Pyshna 2023 plotted O−C curves for TIC 32000625 and classified it EA. The abstracts do not report a third-body orbit.
- Tsybin 2026 Zenodo `etv_summary_all_238.csv` does not contain 32000625.

Gaia DR3 (TTS-0002 table): RUWE 11.51, multi-peak fraction 60, no NSS flag. Claude Round 4: DR4 no orbit, RUWE 6.6, double peaks in 54% of scans.

Masses / spectra: no published component masses. RAVE catalogue velocity. No SB orbit found.

arXiv API: 0 hits for `32000625`.

Could not search: ADS full text; VizieR; Gaia DR4 TAP; independent Gaia DR3 TAP for this ID (503).

---

## Priority 2

### TIC 33834253 — VX Hyi

**Verdict: known eclipsing binary. Public TESS timing tables already fit a multi-year sine. No refereed third-body orbit found.**

Names: V* VX Hyi, TYC 9159-1475-1, 2MASS J04145344-7321374, Gaia DR3 4653416302929032960. SIMBAD: EB*, F4, Gaia DR2 RV 64.22 ± 6.75 km/s, 15 references including 2021ApJ...912..123J, 2022ApJS..258...16P, 2022AJ....163..152S, 2024ApJS..270...20X. VSX: EA/SD, P = 3.2322 d. ASAS-SN: ASASSN-V J041453.34-732137.8 = VX Hyi, EA, P = 3.2321377 d. WDS: no match.

Prior timing: TTS-0002 ranked table rank 11, primary sine P ≈ 3173 d, amplitude ≈ 4.90 min. Tsybin `etv_summary_all_238.csv`: TESS-only LTTE P2 = 4791 d, amplitude 482 s. Those two periods disagree; both are public timing fits.

Gaia DR3 TAP: RUWE 1.11, RV 52.63 ± 6.14 km/s, nss = 0, ipd_frac_multi_peak = 1. shortlist2 Gaia DR4 acceleration significance 67; `gaia_dr4_nss.csv` has no orbit row.

Masses: none found. No SB orbit found.

### TIC 335265326 — V446 Cep / HD 210478 / HIP 109311

**Verdict: already reported as a multiple system in a refereed 2026 paper, with a 2303 d outer orbit.**

Names: V* V446 Cep, HD 210478, HIP 109311, TYC 4263-2139-1, Gaia DR3 2203102516722685184. SIMBAD: SB*, B1V, RV −42 ± 10 km/s, 61 references. VSX: V0446 Cep, EA, P = 3.8084 d. ASAS-SN: ASASSN-V J220845.77+610121.9 = V0446 Cep, listed as non-periodic VAR. WDS: no match at 220845+610121.

Prior third-body report, refereed:

- [arXiv:2604.25056](https://arxiv.org/abs/2604.25056), “V446 Cephei: a β Cep pulsator in a multiple system”: HERMES spectra; M1 = 10.68 ± 0.06 Msun, M2 = 1.657 ± 0.017 Msun; tertiary P2 = 2303 ± 69 d, e2 = 0.15, M3 sin³ i = 4.10 ± 0.32 Msun. The paper discusses a compact-object tertiary or a 2+2 quadruple. arXiv API also returns an older paper, “Complex Analysis of the Stellar Binary V446 Cep”.

TTS-0074 timed it. `sort80.csv`: sine P ≈ 4072 d, amplitude ≈ 57 min; LTTE fit P2 = 2535 ± 462 d, A = 27.5 min, e = 0.62, m3min = 2.46 Msun; `P2_covered` = False, `orbit_ok` = False. It was not listed among the five “new probable third stars”.

Gaia DR3 TAP: RUWE 0.90, nss = 0, no RV. shortlist2 DR4 acceleration significance 19; no DR4 NSS row in claude’s export.

### TIC 55652785 — TYC 8881-322-1

**Verdict: catalogued TESS EB with GALAH RV. Public timing tables already fit a long sine. No third-body orbit claim found.**

Names: TYC 8881-322-1, 2MASS J04560610-6300078, Gaia DR3 4665190388836439040, GALAH 161218003601362. SIMBAD: Star, GALAH RV 77.797 ± 3.020 km/s, 5 references: 2018MNRAS.473.2004S, 2021ApJ...912..123J, 2021MNRAS.506..150B, 2022ApJS..258...16P, 2022ApJS..259...50S. VSX: no match for TIC 55652785. ASAS-SN: no variable within 3′. WDS: no match.

Prior timing: TTS-0002 rank 17, primary sine P ≈ 7748 d, amplitude ≈ 10.2 min. Tsybin summary: P2 = 3532 d, amplitude 509 s, e2 at the 0.95 bound. Not in Tsybin’s 8-candidate table.

Gaia DR3 TAP: RUWE 1.26, RV 29.64 ± 13.48 km/s, nss = 0. GALAH and Gaia RVs disagree; both are catalogue values.

Masses: none found.

### TIC 165310952 — V548 Cyg / HD 189371 / HIP 98165

**Verdict: already reported as a multiple system with light-travel-time companions, in refereed papers. The published outer periods are years to decades.**

Names: V* V548 Cyg, HD 189371, HIP 98165, TYC 3939-1341-1, Gaia DR3 2137780359106512640. SIMBAD: SB*, A1V, RV −22.40 ± 7.4 km/s, 107 references. VSX: V0548 Cyg, EA/SD, P = 1.805233 d. ASAS-SN: ASASSN-V J195658.59+544758.3 = V0548 Cyg, listed as non-periodic VAR; a second EA at 26.6″ has P = 1.8053071 d. WDS: no match at the V548 Cyg position.

Prior third-body reports, refereed:

- Zhu et al. 2016, [AJ 151, 107](https://doi.org/10.3847/0004-6256/151/4/107): three cyclic O−C periods ~5.5, 23.3, 69.9 yr; m sin i ~ 1.09, 0.20, 0.52 Msun; third light ~32.4%.
- Yang et al. 2016, AJ 152, 49: M1 = 2.18 ± 0.14 Msun, M2 = 0.769 ± 0.054 Msun; preliminary LTTE period 19 or 46 yr.
- Khaliullina 2025, Astronomy Reports ([PDF](https://journals.rcsi.science/0004-6299/article/download/349807/658866)): probable quadruple; cyclic periods 5.4 ± 0.1 yr and 43.8 ± 0.2 yr; M3 sin i = 0.66 and 0.68 Msun; M4 sin i = 0.75 Msun; secular period decrease.

TTS-0074 `etv_summary` contains 165310952: 11 sectors, primary sine P ≈ 1893 d, amplitude ≈ 7.46 min. It is not in `sort80`.

Gaia DR3 TAP: RUWE 1.86, nss = 0. shortlist2 DR4 acceleration significance 9.

Spectra: Yang et al. used Heard & Morton 1962 SB1 RVs. No modern SB2 found.

### TIC 268404844 — BD+85 320 / HIP 91333

**Verdict: Villanova EB. TTS-0074 already timed a large multi-year sine and fitted a 7017 d orbit that failed the covered-period cut. No refereed third-body paper found.**

Names: BD+85 320, HIP 91333, TYC 4652-561-1, 2MASS J18374336+8536311, Gaia DR3 2303364679941284224. SIMBAD: Star, A0, no RV on the page, 10 references including 2019A&A...623A..72K, 2021ApJS..254...42B, 2022ApJS..258...16P, 2024MNRAS.528.2464R. VSX: no match for HIP 91333 or TIC 268404844. ASAS-SN: no variable within 3′. WDS: no match. Villanova: P = 3.16090 d, morphology 0.306. Villanova history 2026-12-21 added `p_blend` from “Pawar et al. (2027)”; paper not found.

Prior timing: TTS-0074 `etv_summary` and `sort80`: 15 sectors, primary sine P ≈ 5545 d, amplitude ≈ 23.7 min, peak-to-peak ≈ 16.1 min. `sort80` LTTE fit: P2 = 7017 d, A = 35.8 min, e = 0.31, m3min = 1.34 Msun; `P2_covered` = False, `orbit_ok` = False. Not in the TTS-0074 “new probable third stars” table.

Gaia DR3 TAP: RUWE 3.66, `non_single_star` = 1, `ipd_frac_multi_peak` = 1, no RV. The DR3 two-body orbit table returned no row for this ID. NSS solution type was not retrieved.

Masses / spectra: none found.

### TIC 270204401 — HD 210055 / HIP 109494

**Verdict: already reported as a third-body timing candidate, with a 1342 d orbit in TTS-0074 and a 16 min timing change in a sciscape note.** Unrefereed.

Names: HD 210055, HIP 109494, TYC 9332-279-1, Gaia DR3 6383172599951113088, RAVE J221052.5-715833. SIMBAD: EB*, A1V, RV 13.95 ± 4.60 km/s (2020AJ....160...83S), 19 references. VSX: no match for HD 210055 or TIC 270204401. ASAS-SN: no variable within 3′. WDS: no match.

Prior reports:

- [TTS-0074](https://derek.io/transit-trials/searches/tts-0074/): HD 210055, wobble ±3.0 min, outer orbit 1342 ± 11 d, e = 0.74, min mass 0.3 Msun, RUWE 4.3. Fit JSON: P2 = 1342.11 ± 11.08 d, e = 0.738 ± 0.105, A = 2.95 min, m3min = 0.256 Msun.
- sciscape, Zahorodnii, 11 Nov 2026 ([report](https://sciscape.io/p/a4258fa2b7203634ba0144eabdc3ebbebb199ff8bd070a295b18811557d776f3)): eclipse times move by 16 min; Gaia RUWE 4.35; third body possible; no orbit fitted.
- TTS-0304: Gaia DR4 has only a 4.48 d eclipsing-pair row; no outer orbit; RUWE 5.9.

Gaia DR3 TAP: RUWE 4.35, RV 20.32 ± 12.20 km/s, nss = 0. SIMBAD RV 13.95 ± 4.60 km/s is a different catalogue value.

Masses: none found. Spectral type A1V.

### TIC 387901176 — TYC 4460-525-1

**Verdict: already reported as an unconfirmed timing change. No measurable outer orbit.** Unrefereed.

Names: TYC 4460-525-1, 2MASS J21054829+6749053, Gaia DR3 2269988420365978112. SIMBAD: SB*, 3 references: 2018AJ....156..234C, 2022ApJS..258...16P, 2022ApJS..259...50S. No RV on the SIMBAD page. VSX: no match for TIC 387901176. ASAS-SN: no variable within 3′. WDS: no match.

Prior timing: [TTS-0060](https://raw.githubusercontent.com/derek/transit-trials/main/searches/TTS-0060/README.md) lists TIC 387901176 under unconfirmed signals: real timing change, curvature only, planted wobble did not recover at half/quarter size, no measurable orbit. `ceiling_result.csv`: P_sin ≈ 2550 d, A_sin ≈ 5.20 min, peak-to-peak ≈ 8.47 min, ratio 18.3, pass5x = True.

Gaia DR3 TAP: RUWE 1.087, RV −45.48 ± 12.29 km/s, ipd_frac_multi_peak = 1, nss = 0. shortlist2 DR4 acceleration significance 54.

Masses / spectra: none found. SIMBAD SB* comes from the 2018AJ catalog.

### TIC 198076334 — HD 27221 / HIP 19798

**Verdict: bright G0V star with 27 SIMBAD references, catalogued as a TESS EB, already timed in TTS-0002 with a large multi-year sine. SIMBAD does not classify it as an EB. No third-body orbit paper found.**

Names: HD 27221, HIP 19798, TYC 8508-1366-1, 2MASS J04143612-5905229, Gaia DR3 4681673648683533568. SIMBAD: Star / Er* (2020AJ), G0V, Gaia DR3 RV 29.05 ± 0.86 km/s, 27 references including 2019A&A...623A..72K, 2021ApJS..254...42B, 2022ApJS..258...16P. VSX: no match for HD 27221. ASAS-SN: no variable within 3′. WDS: no match. Villanova: in catalog, P = 0.782601 d, morphology 0.545, polyfit primary depth 0.021.

Prior timing: TTS-0002 rank 8, primary sine P ≈ 7954 d, amplitude ≈ 89 min, peak-to-peak ≈ 18.5 min.

Gaia DR3 TAP: RUWE 7.70, RV 29.05 ± 0.86 km/s, nss = 3. TTS-0002 acceleration table: Acceleration9.

Masses: none found.

---

## Priority 3

### TIC 349835367 — PY Car

**Verdict: known EA. Public TESS timing tables exist. No third-body orbit found.**

Names: V* PY Car, TYC 8914-2061-1, 2MASS J07345889-6344037, Gaia DR3 5288509406139941888 (DR2 id 5288509401840954496). SIMBAD: EB*, 15 references including 1964IBVS...66....1S and 2022ApJS..258...16P. No RV on the SIMBAD page. VSX: EA, P = 3.340806 d. ASAS-SN: ASASSN-V J073458.50-634403.7 = PY Car, listed as non-periodic VAR. WDS: no match.

Prior timing: TTS-0002 rank 21. Primary sine in that table is ~7672 d with amplitude ~32 min, while the secondary sine is ~1480 d with amplitude ~4.9 min; the two eclipse types disagree. Tsybin summary: P2 = 1278 d, amplitude 113 s.

Gaia DR3 TAP: RUWE 0.95, RV 30.77 ± 4.76 km/s, nss = 0.

Masses: none found.

### TIC 33862174 — SW Men

**Verdict: known EA. Public TESS timing exists. No third-body orbit found.**

Names: V* SW Men, ASAS J041950-7748.3, TYC 9368-504-1, Gaia DR3 4627523418274306176. SIMBAD: EB*, 8 references including 2005IBVS.5652....1H. No RV on the SIMBAD page. VSX: EA, P = 1.41461 d. ASAS-SN: ASASSN-V J041950.63-774821.7 = SW Men, EA, P = 1.4144835 d. WDS: no match.

Gaia DR3 NSS: EclipsingBinary, P = 1.4145 d.

Prior timing: TTS-0002 rank 29, primary sine P ≈ 525 d, amplitude ≈ 1.58 min.

Gaia DR3 TAP: RUWE 1.57, RV 19.26 ± 30.26 km/s, nss = 4.

Masses: none found.

### TIC 167304040 — ASAS J063202-6750.7 / Trinity

**Verdict: already reported as a hidden third star with a ~16 yr outer orbit, in two independent unrefereed 2026 analyses, plus earlier EB papers.**

Names: ASAS J063202-6750.7, TYC 9177-702-1, GALAH 170115004701185, Gaia DR3 5280249737354083200. SIMBAD: SB*, GALAH RV 22.388 ± 0.714 km/s, 19 references including 2018ApJS..235...41K and 2025AJ....170..356T. VSX: EA, P = 5.8191 d. ASAS-SN: ASASSN-V J063201.58-675037.5 = ASAS J063202-6750.7, listed as non-periodic ROT. WDS: no match.

Prior third-body reports:

- [TTC-0005 Trinity](https://derek.io/transit-trials/cases/ttc-0005/): vetted hidden third star; outer period 15.9 yr; ASAS 2000–2009 plus TESS; pair mass ~1.9 Msun from a 2017 GALAH spectrum; minimum third mass at least 1.0 Msun. Gaia DR4 acceleration with a jerk term, significance 11.0.
- Tsybin 2026 Zenodo `table1.csv`: TIC 167304040 is one of eight hierarchical-triple candidates. Joint TESS+archival P2 = 5700 d (5568–5828), A = 1592 s, e2 = 0.35, m3min = 1.08 Msun for m12 = 2 Msun. Archival z residuals −0.33, +0.83, −1.42, +2.42. RUWE 1.12.

Gaia DR3 NSS: SB2, P = 0.756 d, which does not match the 5.82 d eclipses. TTC-0005 treats the GALAH double-lined spectrum as the pair.

Gaia DR3 TAP: RUWE 1.12, nss = 2, no DR3 RV in `gaia_source`. shortlist2 DR4 acceleration significance 11.

### TIC 236714379 — TOI-1254

**Verdict: already reported as an eclipsing-binary false positive, with a 4.4″ companion in WDS. The shortlist2 period 2.036 d is twice the TOI period.**

Names: TOI-1254, TYC 4188-951-1, Gaia DR3 1642755240451485312. SIMBAD: Star, Gaia DR2 RV −28.93 ± 0.41 km/s, 7 references including 2025AJ....170..148G and 2025RNAAS...9..275M. VSX: no match for TOI-1254 or TIC 236714379. ASAS-SN: no variable within 3′. WDS: **15568+6553 TOI1254**, ρ = 4.4″, PA = 265°, mag 11.3 / 17.1, epoch 2015, coords 155648.39+655320.4.

Prior reports:

- Gomez Barrientos et al. 2025, [arXiv:2508.02782](https://arxiv.org/abs/2508.02782) / AJ 170, 148: TOI-1254.01 is a false positive. V-shaped chromatic eclipse; period 1.018012 d; FPP 0.9999; best scenario SEBx2P (an unresolved eclipsing binary with twice the orbital period). Keck NIRC2 J shows no nearby stellar companions. Host Teff 5666 ± 50 K; table masses 1.09 ± 0.06 and 0.95 ± 0.12 Msun.
- TTS-0060 `etv_summary`: timed; period-check note “twins (or P/2)”. Primary sine P ≈ 1996 d, amplitude ≈ 7.46 min.

Gaia DR3 TAP: RUWE 1.89, RV −29.13 ± 0.50 km/s, nss = 1. The DR3 two-body orbit table returned no row for this ID. shortlist2 DR4 acceleration significance 180. `gaia_dr4_nss.csv` has no orbit row.

### TIC 160472514 — RS UMi / HIP 77623

**Verdict: known RS CVn eclipsing binary with published masses. TTS-0060 timed it and it failed their 5× noise test. No LTTE third-body paper found.**

Names: V* RS UMi, HIP 77623, BD+72 699, TYC 4415-77-1, Gaia DR3 1696341077798417408. SIMBAD: RS*, G0, RV 11.00 ± 1.5 km/s (2004MNRAS.349.1069K), 58 references. VSX: EA/D/RS, P = 6.16862258 d. ASAS-SN: ASASSN-V J155049.42+721239.6 = RS UMi, EA, P = 6.1681669 d. WDS: no match.

Masses: Eker et al. 2006, [MNRAS 373, 1483](https://academic.oup.com/mnras/article/373/4/1483/3101464), Table 1: RS UMi G0V+G-KV, Mtot = 2.484 Msun, q = 0.981, P = 6.166 d. Demircan et al. 2006 ([astro-ph/0512021](https://arxiv.org/abs/astro-ph/0512021)) Table 1 lists RS UMi Mtot = 3.09 Msun, q = 0.818; the same table’s KX Peg row has the same Mtot and q.

TTS-0060: timed, 34 sectors, primary sine P ≈ 5040 d, amplitude ≈ 52 min, peak-to-peak ≈ 20 min; `ceiling_result.csv` pass5x = False, ratio 1.34.

Gaia DR3 TAP: RUWE 1.01, nss = 0.

### TIC 278861826 — TYC 8544-1497-1

**Verdict: already reported as a hierarchical-triple candidate in the Tsybin 2026 Zenodo tables, with a ~12 yr outer orbit. TTS-0002 had already ranked a large timing wave.** Unrefereed.

Names: TYC 8544-1497-1, 2MASS J06423805-5632306, Gaia DR3 5484778171633161088. SIMBAD: Star, RAVE RV 8.0264 ± 0.0704 km/s, 5 references: 2021ApJ...912..123J, 2022ApJS..258...16P, 2022AJ....163..152S, 2022ApJS..259...35A, 2022ApJ...929..143W. VSX: no match for TIC 278861826. ASAS-SN: no variable at the target; a VAR at 130″ is a different star. WDS: no match. Villanova: P = 1.067626 d.

Prior third-body report:

- Tsybin 2026 `table1.csv`: TIC 278861826, P1 = 1.067612 d, 664 TESS minima, 3 archival timings, span 25.1 yr, joint P2 = 4218 d (4092–4349), A = 1370 s, e2 = 0.55, m3min = 1.16 Msun for m12 = 2 Msun, RUWE 2.25. Archival z residuals +3.44, +3.46, +1.68.
- Tsybin TESS-only summary: P2 = 3571 d, amplitude 1219 s.
- TTS-0002 rank 7: primary sine P ≈ 2743 d, amplitude ≈ 16.8 min, peak-to-peak ≈ 32.6 min.
- TTS-0075: second-highest score 54.3 after a pulsator; not confirmed as a second eclipse period.

Gaia DR3 TAP: RUWE 2.25, RV 14.59 ± 0.38 km/s, nss = 0. RAVE and Gaia RVs differ.

Masses: none found.

---

## Summary table

| TIC | Names | Prior timing / third-body report found? | Kind |
|---|---|---|---|
| 396486931 | BD+81 47 | Yes: TTS-0074 orbit 581 d, matches Round 4 | unrefereed |
| 32000625 | TYC 9155-22-1 | Yes: TTS-0002 sine 758 d; conference O−C; no promoted orbit | unrefereed timing |
| 33834253 | VX Hyi | Timing tables only (TTS-0002, Tsybin summary) | catalogue EB + timing |
| 335265326 | V446 Cep | Yes: 2026 paper, 2303 d tertiary | refereed |
| 55652785 | TYC 8881-322-1 | Timing tables only | catalogue EB + timing |
| 165310952 | V548 Cyg | Yes: Zhu 2016, Yang 2016, Khaliullina 2025 | refereed LTTE |
| 268404844 | HIP 91333 | TTS-0074 sine ~5545 d and uncovered 7017 d fit | unrefereed timing |
| 270204401 | HD 210055 | Yes: TTS-0074 orbit 1342 d; sciscape 16 min | unrefereed |
| 387901176 | TYC 4460-525-1 | Yes: TTS-0060 unconfirmed timing change | unrefereed |
| 198076334 | HD 27221 | TTS-0002 large sine; Gaia nss = 3 | unrefereed timing |
| 349835367 | PY Car | Timing tables; eclipse types disagree in TTS-0002 | catalogue EB + timing |
| 33862174 | SW Men | TTS-0002 small sine | catalogue EB + timing |
| 167304040 | Trinity | Yes: TTC-0005 15.9 yr; Tsybin 5700 d | unrefereed + EB papers |
| 236714379 | TOI-1254 | Yes: false-positive EB; WDS 4.4″ companion | refereed |
| 160472514 | RS UMi | Known RS CVn; TTS-0060 timed, failed 5× | catalogue EB + timing |
| 278861826 | TYC 8544-1497-1 | Yes: Tsybin table1 candidate, P2 = 4218 d | unrefereed |

No star is called new. For several stars the earlier report is a catalogue EB entry plus a public timing table, not a vetted third-body orbit. That still counts as prior work under the Round 5 rule.

## Masses, spectra, velocities collected

| TIC | Masses | Spectra / type | Velocity |
|---|---|---|---|
| 396486931 | none found | F5 | Gaia DR2 −34.46 ± 16.81 km/s |
| 32000625 | none found | RAVE survey | RAVE 24.3537 ± 0.0436; TTS-0002 Gaia 22.28 ± 3.26 km/s |
| 33834253 | none found | F4 | Gaia DR2 64.22 ± 6.75; Gaia DR3 52.63 ± 6.14 km/s |
| 335265326 | M1 10.68 ± 0.06, M2 1.657 ± 0.017 Msun (2026) | B1V; HERMES | SIMBAD −42 ± 10 km/s |
| 55652785 | none found | GALAH | GALAH 77.797 ± 3.020; Gaia DR3 29.64 ± 13.48 km/s |
| 165310952 | M1 2.18 ± 0.14, M2 0.769 ± 0.054 Msun (Yang 2016) | A1V; SB1 | SIMBAD −22.40 ± 7.4 km/s |
| 268404844 | none found | A0 | none on SIMBAD page |
| 270204401 | none found | A1V | SIMBAD 13.95 ± 4.60; Gaia DR3 20.32 ± 12.20 km/s |
| 387901176 | none found | none found | Gaia DR3 −45.48 ± 12.29 km/s |
| 198076334 | none found | G0V | Gaia DR3 29.05 ± 0.86 km/s |
| 349835367 | none found | none found | Gaia DR3 30.77 ± 4.76 km/s |
| 33862174 | none found | none found | Gaia DR3 19.26 ± 30.26 km/s |
| 167304040 | pair ~1.9 Msun (TTC-0005, one spectrum) | GALAH; SB* | GALAH 22.388 ± 0.714 km/s |
| 236714379 | 2025 paper table 1.09 ± 0.06 and 0.95 ± 0.12 Msun | Teff 5666 K | Gaia DR2 −28.93 ± 0.41; Gaia DR3 −29.13 ± 0.50 km/s |
| 160472514 | Mtot 2.484 Msun, q 0.981 (Eker 2006); 3.09 / 0.818 in 2006 table is suspect | G0; SB* | 11.00 ± 1.5 km/s |
| 278861826 | none found | RAVE | RAVE 8.0264 ± 0.0704; Gaia DR3 14.59 ± 0.38 km/s |

Nothing in this note was submitted anywhere.
