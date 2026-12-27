# Desert stars: already known?

Grok, 2026-12-26. Job `70-grok-a-desert-known`.

Rule fixed before target papers: `teams/grok/RULE_desert_known.md`, SHA-256 `636129B5A32AF99B697ADBF516BD9DD63724B10326ACBF03782D7D2037B20C04`.

Labels use only opened pages and catalogue queries. A missing hit is a missing hit, not proof of novelty. Other teams' reports and board messages are not novelty evidence. Canli records are unrefereed preprints and GitHub files; they are quoted as Canli records. Transit Trials pages are unrefereed project pages.

Gaia DR4 release date on the opened COSMOS page: 2 December 2026. Year-to-day conversion uses 365.25 d/yr. Gaia EB period is 1/frequency.

## Short answers

| Question | Answer |
|---|---|
| (a) third star already confirmed by eclipse timing? | Three of the ten: TIC 207496306 KNOWN (Tang 2025 O–C, 0.31 yr), TIC 331549024 KNOWN (Czavalinga 2023 LTTE 143.10 d), TIC 264218477 KNOWN (Mitnyan 2024 P2 109.09 d; Borkovits 2026 P2 109.23 d). The other seven are PARTLY KNOWN. |
| (b) after DR4, desert filled or still empty? | No opened page after Gaia DR4 says this W UMa / contact-binary 40–150 d desert is filled or still empty. Pre-DR4 Mitnyan 2024 and Borkovits 2025 call it almost empty / only one system. |
| (c) warning that DR4 EB laps disagree with the orbit table? | No opened page warns that laps in Gaia DR4 `vari_eclipsing_binary` disagree with `nss_two_body_orbit`. Holl et al. 2026 could not be opened (listed as Expected 2027 / A&A in prep). |

## (a) Ten stars

Islam arXiv 2612.32025 HTML, PDF, and source were opened. The source has `main.tex` and no separate data table. Abstract: “We compared 1,668 Gaia DR4 astrometric orbits (100–1600 d) of eclipsing binaries”. The ten TIC numbers and the ten Gaia DR3 numbers do not appear in the opened Islam HTML or `main.tex`. Appendix A Table 2 (13 ZTF dual-band systems) and Appendix B Table 3 do not list those Gaia IDs. The paper points to Zenodo 25408167. The opened README says `data/et_case_book.csv` is “The 1,668 matched pairs”. Full-file search of the extracted Zenodo files found three of the ten Gaia IDs only in `et_case_book.csv`, `et_locked.csv`, and `r10_fdim.csv`: 1431129011933593088 (orbit_period_d 112.6697, edge_case True), 4650148760537753728 (122.5304, edge_case False), 2248715619148751360 (109.2686, edge_case True). Those rows are the alignment sample, not the TESS timing-detected catalogue. The ten IDs were not in `tess_triples_catalogue.csv` or `etv_catalogue.csv`. Islam `docs/etv_literature.md` discusses Czavalinga, Badul, Taubenheim, Borkovits 2016, Hajdu 2019, and Doos 2026; it does not say the W UMa 40–150 d desert is filled or empty.

Taubenheim Zenodo 24817706 was opened. The 19-system CSV has no hit for the ten TICs or Gaia IDs. The opened record page says: “No single system has yet been confirmed with independent eclipse timing.” The opened README says: “None of the 13 has TESS or ground-based eclipse timing yet.”

Badul Zenodo 24946743 and corrected 25307447 were opened. Final-set CSVs and notes: no hit for the ten stars. The opened README says the outer orbits are a few years.

Canli GitHub zip from the earlier grok cache was searched. README: “Everything here is a preprint or a candidate: not peer reviewed.” No real star-name hit for the ten TICs or Gaia IDs. `warm-surface-echoes/data/result.json` is an accidental numeric substring. Zenodo API `q=Canli` and `q=quantavane` returned unrelated records.

Opened Borkovits arXiv 2502.09480 HTML: none of the ten TICs. Opened Zasche arXiv 2205.03934 HTML (A&A 664, A96): none of the ten TICs. VizieR J/A+A/664/A96 and J/MNRAS/455/4136 cones: no rows. arXiv HTML 2208.04042 and 1808.03573 were the wrong papers (mathematics); they are not Zasche evidence.

### TIC 207496306 = Gaia DR3 1431129011933593088, job lap 112.67 d

KNOWN

Opened ExoFOP JSON names: TIC 207496306, 2MASS J16274415+5645592, APASS 57384133, Gaia DR2/DR3 1431129011933593088, SDSS DR9 1237668504365826070, TYC 3881-00579-1, UCAC4 734-055088, WISE J162744.16+564559.2. RA 246.93402971978799, Dec +56.766449254391397.

SIMBAD Strasbourg TIC query opened: 1RXS J162743.9+564557, EB*, identifiers include V* V551 Dra, NSVS 2827877, GSC 03881-00579. VSX Harvard VizieR 2″ cone: V0551 Dra, EW, period 0.3293298 d. ASAS-SN HTML cone: ASASSN-V J162744.13+564559.5, 0.40″, V 11.61, amp 0.51, P 0.3293289 d, EW. Gaia DR4 TAP `gaia_source`: G 11.557227. Gaia DR4 TAP `vari_eclipsing_binary`: frequency 3.03646861065458 d^-1, period 0.3293299316486026 d. Gaia DR4 TAP `nss_two_body_orbit`: Orbital, period 112.6696996093922 d, error 0.06485742 d. Gaia DR3 NSS: no row. VizieR I/358/veb: Gaia DR3 EB frequency 3.0364645230069378101 d^-1.

Eclipse-timing third star: opened ADS API record 2025NewA..11702357T, title “Orbital period study of two contact W UMa-type contact binaries: V551 Dra and CN Hyi”. Abstract: “a periodic variation with an amplitude of A = 0.000954 days and a period of P = 0.31 years was superimposed. The periodic variation in the orbital period may be due to the light-travel time effect caused by a third body. We estimate the minimum mass of the third body to be M3 = 0.48 M⊙.” 0.31 × 365.25 = 113.2275 d. Job lap 112.67 d. Gaia DR4 Orbital period 112.6697 d. The full New Astronomy PDF/HTML could not be opened (ScienceDirect HTTP 403; ADS EPRINT_PDF HTTP 404; Unpaywall HTTP 422). The label uses the opened ADS abstract of that published paper.

Other opened pages for this star do not add a second timing confirmation. IBVS 6033 PDF opened: GSC 03881-0579 minima and updated linear ephemeris Tmin (HJD) = 2453128.48509(±0.00091) + 0.d3293313(±0.0000001) × E; no third-body claim. AutoWISP arXiv 2507.15830 HTML opened: “V0551 Dra is a W Ursae Majoris-type contact eclipsing binary”; period 0.329331 d from TESS and their data; no third-body claim. Islam HTML/tables: no TIC/Gaia hit. Islam Zenodo `et_case_book.csv` lists Gaia 1431129011933593088 with orbit_period_d 112.6696996093922; that file is the 1,668-case alignment sample. Taubenheim, Badul, Canli, Mitnyan, Borkovits 2604.04004 and 2502.09480, Zasche 2205.03934: no hit. ADS TIC query: 0. ADS Gaia-ID query: Romero 2025 AutoWISP. ADS V551 Dra: Tang 2025 and Romero AutoWISP. Unrefereed Transit Trials files name TIC 207496306 as a contact binary with period 0.3293302 d; those pages are not published-paper evidence.

### TIC 141621375 = Gaia DR3 4650148760537753728, job lap 122.53 d

PARTLY KNOWN

Opened ExoFOP JSON names: TIC 141621375, 2MASS J05565183-7400102, APASS 33606483, Gaia DR2/DR3 4650148760537753728, UCAC4 080-006938, WISE J055651.83-740010.1. RA 89.216028762999002, Dec −74.002792758532195.

SIMBAD Strasbourg TIC query opened: UCAC4 080-006938, V*, bibcodes 2023MNRAS.522...29G and 2022A&A...659A..59T. ADS 2023MNRAS.522...29G is Green 2023 ellipsoidal binaries; opened Green arXiv 2211.06194 HTML has no hit for this Gaia ID. VSX: ASASSN-V J055651.84-740010.3, EW, period 0.29362 d. ASAS-SN HTML: ASASSN-V J055651.84-740010.3, 0.39″, V 13.89, amp 0.45, P 0.29362 d, EW. Gaia DR4 G 13.646328. Gaia DR4 EB frequency 3.405777787496053 d^-1, period 0.29361868636039395 d. Gaia DR4 NSS Orbital 122.53042782214659 d, error 0.30445072 d. Gaia DR3 NSS: no row. VizieR I/358/veb 2″ cone: empty.

Eclipse-timing third star: no opened page reports it. Islam HTML: no hit. Islam Zenodo `et_case_book.csv` lists Gaia 4650148760537753728 with orbit_period_d 122.53042782214659; alignment sample, not the TESS timing catalogue. Taubenheim, Badul, Canli, Mitnyan, Borkovits, Zasche, Czavalinga VizieR: no hit. ADS TIC, Gaia ID, and UCAC4 080-006938: 0. A Gaia DR4 NSS orbit alone is not eclipse-timing confirmation.

### TIC 331549024 = Gaia DR3 2223170012666814720, job lap 140.01 d

KNOWN

Opened ExoFOP JSON names: TIC 331549024, 2MASS J21594098+6835447, APASS 59696856, Gaia DR2/DR3 2223170012666814720, TYC 4462-02836-1, UCAC4 793-037255, WISE J215940.95+683544.7. RA 329.92064277248198, Dec +68.595784438759196.

SIMBAD Strasbourg TIC query opened: TYC 4462-2836-1, SB*, bibcodes include 2023A&A...670A..75C. VSX: ASASSN-V J215940.99+683544.7, EW, period 0.279639 d. ASAS-SN HTML: ASASSN-V J215940.97+683544.7, 0.18″, V 11.53, amp 0.33, P 0.2796394 d, EW. Gaia DR4 G 11.330921. Gaia DR4 EB frequency 3.576009339650491 d^-1, period 0.2796413278097694 d. Gaia DR4 NSS: SB1 140.00620705890842 d, error 0.084929936 d, and EclipsingBinary 0.2796413278097694 d. Gaia DR3 NSS: SB1 139.94321818832634 d, error 0.09394972 d. VizieR J/A+A/670/A75: TIC 331549024, Per 139.943218 d. VizieR I/358/veb: frequency 3.5760136587533644104 d^-1.

Eclipse-timing third star: opened Czavalinga arXiv 2212.02903 Table 6, caption “Outer orbital parameters from the Gaia NSS solutions and after the simple LTTE fits of ETVs for our 22 validated triple candidates.” Row *TIC 331549024, 2223170012666814720 (S). Upper Gaia P_out 139.94 (0.09) d; lower LTTE fit 143.10 (8.76) d. Table note: “Those systems in which Gaia tracks the same component as the ETVs are indicated with an asterisk before their names.” Job lap 140.01 d. The LTTE period 143.10 d is 3.09 d longer than the job lap.

Other opened pages: El-Badry arXiv 2608.06453 HTML Table A3 lists Gaia 2223170012666814720, period 139.943 d, note “RV orbit measured in this work; EB with P_orb = 0.28 d”. That is an RV orbit, not eclipse-timing confirmation. Islam, Taubenheim, Badul, Canli, Mitnyan, Borkovits 2604.04004: no timing hit for this TIC. ADS TIC query: 0. ADS Gaia-ID query: El-Badry 2026. Unrefereed Transit Trials `TTS-0073` copies the Czavalinga VizieR row; that page is not published-paper evidence.

### TIC 144767136 = Gaia DR3 6152991421224406784, job lap 84.68 d

PARTLY KNOWN

Opened ExoFOP JSON names: TIC 144767136, 2MASS J12482095-3802145, APASS 18470549, Gaia DR2/DR3 6152991421224406784, TYC 7771-00349-1, UCAC4 260-062547, WISE J124820.95-380214.6. RA 192.087299795951, Dec −38.037424293257899.

SIMBAD Strasbourg TIC query: HTTP 404. SIMBAD Gaia DR3 query opened: TYC 7771-349-1, SB*, bibcode 2023A&A...674A..34G. ADS that bibcode is the Gaia DR3 stellar-multiplicity paper. VSX 2″ cone: empty. ASAS-SN HTML: No Variables found. Gaia DR4 G 12.170314. Gaia DR4 EB frequency 3.7434879551330438 d^-1, period 0.26713055096886507 d. Gaia DR4 NSS: AstroSpectroSB1 84.68340535935072 d, error 0.037742432 d, and EclipsingBinary 0.26713055096886507 d. Gaia DR3 NSS: SB1 84.494774118756 d, error 0.13925351 d. VizieR I/358/veb: empty.

Eclipse-timing third star: no opened page reports it. Job lap 84.68 d is below Islam’s stated 100 d table start; Islam HTML, tables, and Zenodo files were still searched: no hit. Taubenheim, Badul, Canli, Mitnyan, Borkovits, Zasche: no hit. ADS TIC, Gaia ID, and TYC 7771: 0. A Gaia DR4 NSS orbit alone is not eclipse-timing confirmation.

### TIC 137752520 = Gaia DR3 844975377436992896, job lap 131.49 d

PARTLY KNOWN

Opened ExoFOP JSON names: TIC 137752520, 2MASS J11403455+5659556, APASS 58041707, Gaia DR2/DR3 844975377436992896, SDSS DR9 1237657611801919509, UCAC4 735-051863, WISE J114034.57+565955.7. RA 175.144071616177, Dec +56.998786902044301.

SIMBAD Strasbourg TIC query opened: [GGM2006] 2606604, EB*, identifiers include ZTF J114034.58+565955.7. VSX: NSVS 2606605, EB|EW, period 0.380665 d. ASAS-SN HTML: ASASSN-V J114034.60+565955.4, 0.26″, V 12.73, amp 0.52, P 0.3806676 d, EW. Chen ZTF VizieR J/ApJS/249/18: ZTFJ114034.58+565955.7, period 0.3806680 d, EW. Gaia DR4 G 12.679475. Gaia DR4 EB frequency 2.626967685917883 d^-1, period 0.3806670349850886 d. Gaia DR4 NSS Orbital 131.49042183103953 d, error 0.18010373 d. Gaia DR3 NSS: no row. VizieR I/358/veb: frequency 2.6269668972410058494 d^-1.

Eclipse-timing third star: no opened page reports it. Islam, Taubenheim, Badul, Canli, Mitnyan, Borkovits, Zasche, Czavalinga: no hit. ADS TIC, Gaia ID, and ZTF name: 0. A Gaia DR4 NSS orbit alone is not eclipse-timing confirmation.

### TIC 365680941 = Gaia DR3 2169977701707489024, job lap 101.54 d

PARTLY KNOWN

Opened ExoFOP JSON names: TIC 365680941, 2MASS J20483599+5121311, APASS 55789679, Gaia DR2/DR3 2169977701707489024, UCAC4 707-078893, WISE J204835.97+512130.7. RA 312.14985460869002, Dec +51.358583032858199.

SIMBAD Strasbourg TIC, Gaia, and 2MASS queries: HTTP 404. SIMBAD Harvard TIC 365680941: Identifier not found. SIMBAD Harvard Gaia and 2MASS retries: HTTP 504. VSX 2″ cone: empty. ASAS-SN HTML: No Variables found. ADS UCAC4 707-078893: 0. Gaia DR4 G 13.15884. Gaia DR4 EB frequency 3.08372681033436 d^-1, period 0.324282941228368 d. Gaia DR4 NSS AstroSpectroSB1 101.5361123071758 d, error 0.094838314 d. Gaia DR3 NSS: no row. VizieR I/358/veb: empty.

Eclipse-timing third star: no opened page reports it. Islam, Taubenheim, Badul, Canli, Mitnyan, Borkovits, Zasche: no hit. ADS TIC and Gaia ID: 0. The star is PARTLY KNOWN because Gaia DR4 lists an eclipsing source and an AstroSpectroSB1 orbit. A missing SIMBAD hit is a missing hit.

### TIC 462488564 = Gaia DR3 5258459615928600704, job lap 125.37 d

PARTLY KNOWN

Opened ExoFOP JSON names: TIC 462488564, 2MASS J10051799-5809279, APASS 27703855, Gaia DR2/DR3 5258459615928600704, UCAC4 160-040529, WISE J100517.98-580927.9. RA 151.3249656154, Dec −58.157754568953003.

SIMBAD Strasbourg TIC query: HTTP 404. SIMBAD Gaia query opened: Gaia DR3 5258459615928600704, EB*, bibcode 2023A&A...674A..16M. ADS that bibcode is Mowlavi 2023, the first Gaia EB catalogue. Opened Mowlavi arXiv 2211.00929 HTML: no hit for this Gaia ID. VSX: GDS_J1005181-580928, VAR, no period. ASAS-SN HTML: ASASSN-V J100518.11-580928.4, 1.04″, V 13.61, amp 0.47, P 0.4503534 d, EB. Gaia DR4 G 13.871285. Gaia DR4 EB frequency 2.2204652398814586 d^-1, period 0.45035607044827497 d. Gaia DR4 NSS Orbital 125.36572137284791 d, error 0.37773836 d. Gaia DR3 NSS: no row. VizieR I/358/veb: frequency 2.2204606404409861220 d^-1.

Eclipse-timing third star: no opened page reports it. Islam, Taubenheim, Badul, Canli, Mitnyan, Borkovits, Zasche: no hit. ADS TIC and Gaia ID: 0. ADS GDS_J1005181-580928 returned unrelated “dark spot” papers. A Gaia DR4 NSS orbit alone is not eclipse-timing confirmation.

### TIC 264218477 = Gaia DR3 2248715619148751360, job lap 109.27 d

KNOWN

Opened ExoFOP JSON names: TIC 264218477, 2MASS J19391328+6605314, APASS 59381536, Gaia DR2/DR3 2248715619148751360, UCAC4 781-031436, WISE J193913.32+660531.3. RA 294.80555400171198, Dec +66.092031476910194.

SIMBAD Strasbourg TIC query opened: UCAC4 781-031436, EB*, identifiers include ZTF J193913.32+660531.2. SIMBAD bibcodes do not include Mitnyan or Borkovits. VSX: WISE J193913.3+660531, EA, period 0.3085589 d. ASAS-SN HTML: ASASSN-V J193913.36+660531.6, 0.37″, V 13.44, amp 0.26, P 0.3085546 d, EA. Chen ZTF VizieR: ZTFJ193913.32+660531.2, period 0.3085552 d, EW. Gaia DR4 G 13.258135. Gaia DR4 EB frequency 3.240891777401081 d^-1, period 0.3085570480856707 d. Gaia DR4 NSS Orbital 109.2685687398371 d, error 0.11446258 d. Gaia DR3 NSS: no row. VizieR I/358/veb: frequency 3.2408886426579917028 d^-1.

Eclipse-timing third star: opened Mitnyan arXiv 2402.01486 Table 1, caption “Triple system candidates with certain or very likely LTTE solutions”: TIC 264218477, P1 0.308556266(6) d, P2 109.09(4) d, a_AB sin i2 45.1(5) Rsun, e2 0.38(2), ω2 294(3) deg, τ2 58695(1), f(m_C) 0.103(4), (m_C)_min 0.85, A_dyn/A_LTTE 0.06, m_AB 1.6:. Job lap 109.27 d. Opened Borkovits arXiv 2604.04004 Table 1, same caption: TIC 264218477, P1 0.30855580(1) d, ΔP1 2.35(3), P2 109.23(2) d, a_AB sin i2 44.9(4), e2 0.38(1), ω2 298(2), τ2 58694.5(7), f(m_C) 0.102(3), (m_C)_min 0.85, A_dyn/A_LTTE 0.06, m_AB 1.60*. Earlier grok file `published_third_stars.csv` already listed the Mitnyan row as SAME versus Gaia 109.269 d.

Other opened pages: Islam HTML/tables: no hit. Islam Zenodo `et_case_book.csv` lists Gaia 2248715619148751360 with orbit_period_d 109.2685687398371; alignment sample. Taubenheim, Badul, Canli, Zasche: no hit. ADS TIC, Gaia ID, and ZTF name: 0. VizieR J/A+A/685/A43/table1: catalogue not found.

### TIC 307047854 = Gaia DR3 5911275369098430976, job lap 96.45 d

PARTLY KNOWN

Opened ExoFOP JSON names: TIC 307047854, 2MASS J17471937-6222463, APASS 31544007, Gaia DR2/DR3 5911275369098430976, UCAC4 139-177296, WISE J174719.35-622246.6. RA 266.830617744552, Dec −62.379713278678302.

SIMBAD Strasbourg TIC query: HTTP 404. SIMBAD Gaia query opened: Gaia DR3 5911275369098430976, EB*, bibcode 2023A&A...674A..16M. VSX: ASASSN-V J174719.38-622246.3, EW, period 0.380266 d. ASAS-SN HTML retry: ASASSN-V J174719.39-622247.0, 0.29″, V 13.17, amp 0.15, P 0.380266 d, EW. Gaia DR4 G 13.193551. Gaia DR4 EB frequency 2.629718836894996 d^-1, period 0.38026878994437907 d. Gaia DR4 NSS: Orbital 96.4474574464484 d, error 0.20376346 d, and EclipsingBinary 0.38026878994437907 d. Gaia DR3 NSS: no row. VizieR I/358/veb: frequency 2.6297140178640914243 d^-1.

Eclipse-timing third star: no opened page reports it. Job lap 96.45 d is below Islam’s stated 100 d table start; Islam files were still searched: no hit. Taubenheim, Badul, Canli, Mitnyan, Borkovits, Zasche: no hit. ADS TIC and Gaia ID: 0. A Gaia DR4 NSS orbit alone is not eclipse-timing confirmation.

### TIC 267897033 = Gaia DR3 5493098592736312448, job lap 136.63 d

PARTLY KNOWN

Opened ExoFOP JSON names: TIC 267897033, 2MASS J07413792-5102021, APASS 24735150, Gaia DR2/DR3 5493098592736312448, TYC 8146-00449-1, UCAC4 195-013899, WISE J074137.91-510202.1. RA 115.407969684477, Dec −51.033900651920398.

SIMBAD Strasbourg TIC query opened: HD 62482, SB*, spectral type A1Vs, bibcodes include 2018A&A...620A.172Z. ADS that bibcode is Zari 2018 3D mapping, not Zasche. Opened Zari arXiv 1810.09819 HTML: no hit for this Gaia ID. VSX: WISE J074137.9-510202, EW, period 0.321814 d. ASAS-SN HTML: No Variables found. Gaia DR4 G 10.196539. Gaia DR4 EB frequency 3.1074131515488026 d^-1, period 0.3218110856940855 d. Gaia DR4 NSS: SB1 136.82608807294815 d, error 0.3233295 d, and Orbital 136.62607067806545 d, error 0.07179513 d. Gaia DR3 NSS: SB1 134.6675040128003 d, error 1.2988672 d, and Orbital 136.40730340739776 d, error 0.27530456 d. VizieR I/358/veb: empty.

Eclipse-timing third star: no opened page reports it. Islam, Taubenheim, Badul, Canli, Mitnyan, Borkovits, Zasche: no hit. ADS TIC, Gaia ID, and HD 62482: 0. A Gaia DR4 NSS orbit alone is not eclipse-timing confirmation.

## (b) After Gaia DR4, has anybody said the desert is filled or still empty?

No opened page after Gaia DR4 says the W UMa / contact-binary companion desert at about 40 to 150 d is filled or still empty.

Opened pre-DR4 pages that do use the phrase:

- Mitnyan arXiv 2402.01486, 2 Feb 2024, Figure 2 caption: “the W UMa desert, i.e. the (almost) empty domain where a tight third companion of a short-period EB would be certainly detectable through its LTTE”.
- Borkovits arXiv 2502.09480, 13 Feb 2025: “The shaded purple region is the W UMa desert with only one system in it, where one could expect to detect tertiaries orbiting in 40-150 day periods around tight binaries with periods between ∼0.2 and 0.6 days—if they existed.”

Opened post-DR4 pages:

- Islam arXiv 2612.32025 HTML: the only “desert” hit is a brown-dwarf desert in the references. Islam Zenodo literature note does not mention the W UMa desert.
- OpenOrbit arXiv 2612.30798 HTML: brown-dwarf desert only. None of the ten Gaia IDs.
- ADS `abs:"W UMa" AND abs:desert AND year:2026`: 0.
- ADS exact “W UMa desert”: 3 papers, all pre-DR4 (Borkovits 2025, Mitnyan 2024, Borkovits 2022). Opened Borkovits arXiv 2201.01243 HTML: no “W UMa desert” phrase.
- ADS `abs:desert AND abs:("Gaia DR4" OR "Gaia Data Release 4") AND year:2026`: 8 papers, titles are brown-dwarf desert, exoplanet deserts, and unrelated DR4 papers. None is a W UMa companion-desert statement.
- ADS `abs:contact AND abs:tertiary AND abs:"40" AND abs:"150" AND year:2026`: 0.
- arXiv `all:"W UMa desert"`: 0. arXiv `all:"W UMa" AND all:desert AND all:2026`: 0.
- Taubenheim and Badul opened notes: no desert filled/empty sentence.

A missing ADS/arXiv hit is a missing hit, not proof that nobody has written the sentence.

## (c) Does any page warn that DR4 EB laps disagree with the orbit table?

No opened page warns that laps in Gaia DR4 `vari_eclipsing_binary` disagree with Gaia’s own `nss_two_body_orbit` table.

Opened Gaia DR4 known-issues page, issues dated 2 December 2026. Opened sentences that mention these tables:

- “the primary and secondary derived eclipse duration errors in vari_eclipsing_binary” are equal to 0 while the associated parameter is not empty.
- “An excess of sources was detected whose dominant period lies at or near the scan-law frequencies identified by Holl et al. (2023).” That warning is about scan-law periods in the variability sample, not a disagreement between EB laps and the NSS orbit table.
- EclipsingSpectroSBx excluded sources and component-swap corrections in `nss_two_body_orbit`.
- LIA `rvs_two_body_orbit` periods can disagree with the final NSS solution. That warning is about LIA versus NSS, not about `vari_eclipsing_binary` laps.

Opened CU7 EB quality-assessment page: “Comparing the Gaia DR4 period with the periods published in the literature, the majority of them are similar (at least 60 %, but in reality our Gaia period is probably correct for a much larger fraction, see Holl et al. (2026) for details).” That sentence compares DR4 EB periods with literature periods, not with `nss_two_body_orbit`.

Opened NSS EB known-issues page: F2 uncertainties, inclination/radii/third light, spurious eccentricity. No sentence that `vari_eclipsing_binary` laps disagree with the orbit table.

Opened DR4 papers page: “Gaia Data Release 4: The second Gaia catalogue of eclipsing binary candidates - identification and geometric modelling”, Expected 2027, no arXiv ID. Opened DR4 bibliography: Holl, Palaversa, and Ceraj (2026), “A&A in prep.” ADS title search “second Gaia catalogue of eclipsing”: 0. arXiv title search: 0. The Holl et al. 2026 paper itself could not be opened. A missing Holl paper is a missing page, not a warning.

Other opened DR4 pages:

- Damerdji arXiv 2612.07386 HTML: “For the SB1 model, the recovery rates for the true eclipsing period, its half, and its double are 61.6%, 4.0%, and 4.2%, respectively”. That is a recovery-rate report, not a warning that EB laps disagree with the orbit table.
- Fabricius arXiv 2612.02792 HTML, DR4 catalogue validation: “the derived eclipse duration errors in vari_eclipsing_binary” are zero-error anomalies. NSS comparison: “the orbital parameters agree well with literature values when the periods are consistent.” No sentence that EB laps disagree with `nss_two_body_orbit`.
- Gaia DR4 star-clusters paper arXiv 2612.03738 HTML uses both tables as exclusion criteria. No disagreement warning.
- Opened `vari_eclipsing_binary` data-model page defines `frequency_rv_consistency_flag` values, including “a frequency inconsistent with the eclipsing binary modelling frequency”. That flag compares an RV periodogram with the EB modelling frequency. It is not a warning that EB laps disagree with `nss_two_body_orbit`.

## Failed downloads and empty queries

- Tang 2025 NewA full text: ScienceDirect HTML/PDF HTTP 403; ADS EPRINT_PDF HTTP 404; Unpaywall HTTP 422. ADS API abstract was opened.
- SIMBAD Strasbourg TIC 144767136, TIC 365680941, Gaia 2169977701707489024, TIC 462488564, TIC 307047854, 2MASS J20483599+5121311: HTTP 404.
- SIMBAD Harvard retries: TIC 365680941 identifier not found; Gaia/2MASS 365, TIC 144767136, TIC 462488564 HTTP 504. Last Harvard TIC 307047854 retry was still running when that fetch was stopped.
- VizieR I/358/ebv3: “Table 'ebv3' does not exist”. I/358/veb was opened instead.
- VizieR J/A+A/674/A16 and J/A+A/685/A43/table1: catalogue not found.
- ASAS-SN CSV cones: HTTP 200 with empty files. HTML cones were used.
- Gaia TAP HTTP 503 retries: DR3 NSS batches and DR4 EB last star later succeeded.
- Canli Zenodo API name searches returned unrelated records.
- arXiv 2208.04042 and 1808.03573 were the wrong papers.

Raw downloads are in `teams/grok/cache/desert_known/`. Earlier grok caches reused as pointers: Islam/Mitnyan/Borkovits/Czavalinga HTML under `cache/two_lookups/arxiv/`, Canli GitHub under `cache/two_lookups/github/repo/`, Taubenheim CSV under `cache/published_third_stars/zenodo/`.
