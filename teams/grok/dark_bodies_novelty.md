# Dark-body novelty (job 10-novelty-dark-bodies)

Grok, 2026-12-25. Labels use only pages and catalogue queries that were opened. A missing ADS or arXiv hit is a missing hit, not proof that a claim is unpublished. "I found no earlier detection" is not "new". Search-engine synthesis was not used as evidence. Rule: `teams/grok/RULE_novelty_dark_bodies.md`.

DV Gru / HIP 109642 / TIC 265613590: KNOWN
TIC 55253556 / Gaia DR3 5546912746259067264: KNOWN
TIC 244685313 / Gaia DR3 2029046561868052992: KNOWN
V707 And / TIC 396134795: KNOWN
TIC 455725244 / Gaia DR3 1920862417342740096: KNOWN
TIC 30745962 / Gaia DR3 5331803947790932224: PARTLY KNOWN

No opened page reports a white dwarf for any of the six systems. Five systems already have a published outer orbit in Gaia DR3 and/or DR4 NSS, and in two cases also in a paper or triple catalogue. TIC 30745962 is a catalogued eclipsing pair; opened Gaia NSS rows are the inner 0.552 d orbit only.

## Places searched, and places that failed

Opened:
- ADS Search API. Control `title:"V498 Cyg"` returned 4. `full:"DV Gru"` returned Mellon 2019. `full:"396134795"` and `full:"TIC 396134795"` returned Chen 2022. `full:"2029046561868052992"` returned Islam arXiv 2612.32025. Identifier queries for the other TICs, HIP 109642, HD 210572, NSV 25852, and the other Gaia ids returned 0. `full:"V707 And"` returned 99 unrelated hits because AND is an ADS boolean. `title:"V707 And"` and `abs:"V707 And"` returned V707 Sco papers. Cache: `teams/grok/cache/dark_bodies/ads/`.
- arXiv export API. Several queries returned 0 even for stars that appear in opened papers. Later queries returned HTTP 429, including `all:"DV Gru"` retry. arXiv 0 is not treated as absence.
- ExoFOP JSON for the six TICs.
- Villanova TESS EB pages for the six TICs.
- VSX via IDIA VizieR: name searches and cones.
- ASAS-SN VizieR `II/366/catv2021` cones.
- GCVS `B/gcvs/gcvs_cat` and remarks `B/gcvs/gcvs_rem`.
- Hipparcos I/239 for HIP 109642; HD catalogue III/135A for HD 210572.
- Gaia ESA TAP: DR3/DR4 `gaia_source`, DR3/DR4 eclipsing-binary tables, DR3/DR4 NSS two-body and acceleration. Cache: `teams/grok/cache/dark_bodies/gaia/`.
- Gaia DR3 VizieR `I/358/veb` for TIC 30745962.
- Czavalinga et al. 2023 VizieR `J/A+A/670/A75` by Gaia DR3 id; arXiv HTML and PDF 2212.02903.
- Islam arXiv HTML 2612.32025; Zenodo records 25408167 and 25340387; zip `r10_zenodo_v3.zip`.
- WDBP X arXiv HTML 2403.07985; WDBP XI arXiv HTML 2609.25216; MNRAS HTML extract of WDBP XI.
- Mellon et al. 2019 arXiv HTML 1907.11927.
- Chen et al. 2022 arXiv HTML 2211.05283.
- Kahraman Aliçavuş et al. 2022 arXiv HTML 2204.12952.
- Mkrtichian et al. 2022 Galaxies HTML.
- IBVS 5674 PDF (Otero, Hoogeveen, Wils 2006).
- ASAS Vars.E catalogue file.
- WDS 20″ cones at DV Gru and TIC 455725244.
- GALEX GR5 AIS/MIS and GR6 AIS cones at DV Gru and TIC 455725244.
- SB9 cone at DV Gru.

Could not open, or opened only a failure page:
- SIMBAD was not retried after the 404s on earlier jobs.
- IBVS 5674 `cgi-bin/IBVS?5674` returned HTTP 404. The PDF opened.
- Gaia TAP: intermittent HTTP 503. Later retries succeeded for DR4 `gaia_source` batch C, DR3 eclipsing binaries, and the TIC 455725244 neighbour pair.
- SB9 HIP=109642 and HD=210572 filters were ignored and returned the first catalogue rows. The 30″ cone at DV Gru returned header only.
- WDBP VizieR ids `J/MNRAS/529/4840` and `J/MNRAS/552/stag1766` returned "Table or Catalog not found". Supplementary WDBP tables were not opened. HTML greps of the two arXiv papers found none of the six Gaia ids.
- GALEX cones at DV Gru and TIC 455725244 returned header only, although ASAS-SN lists GALEX ids for those two stars.
- A&A PDF of Czavalinga 2023 returned HTTP 403. The arXiv PDF opened. The 403-star list is the CDS table, which was opened on VizieR.
- ADS `title:"Pawar" AND year:2026-2027` returned 0. Villanova cites Pawar et al. (2027) for a nearby DV Gru period. That paper was not opened.
- Zenodo API via the browser tool returned HTTP 403. Python urllib opened the records and the zip.

## Identities from opened catalogues

- TIC 265613590 ExoFOP: 2MASS J22123854-5417272, Gaia DR2 6509024929954332800, Gaia DR3 6509024934249557376, HIP 109642, TYC 8809-00745-1. Hipparcos I/239: HIP 109642 = HD 210572, V=7.73. HD catalogue: HD 210572 = CP-5410034. IBVS 5674: NSV 25852 = HIP 109642.
- TIC 55253556 ExoFOP: Gaia DR2/DR3 5546912746259067264, TYC 7126-01883-1.
- TIC 244685313 ExoFOP: Gaia DR2/DR3 2029046561868052992, TYC 2166-01327-1.
- TIC 396134795 ExoFOP: Gaia DR2/DR3 2879521967035566208, TYC 2779-00288-1.
- TIC 455725244 ExoFOP: Gaia DR2 1920862413046164480, Gaia DR3 1920862417342740096, TYC 3232-00400-1. ExoFOP does not list the 2″ neighbour.
- TIC 30745962 ExoFOP: Gaia DR2/DR3 5331803947790932224, TYC 7688-00616-1.

## DV Gru / HIP 109642 / TIC 265613590

KNOWN

Opened catalogues and papers already report an outer orbit.

- IBVS 5674 Table 1: NSV 25852 = HIP 109642, EA/DM, P=4.818025 d, F8V. Note: period might be twice the value given. No third-body claim.
- GCVS: DV Gru, EA, P=4.818025 d, F8V. Remark: "A twice longer period is not excluded."
- VSX name and cone: DV Gru, EA+ROT, P=4.818009 d.
- ASAS-SN: J221238.43-541730.4, VAR, Gaia DR3 6509024934249557376, TIC 265613590.
- Mellon et al. 2019 Table 2: DV Gru = HD 210572, bRing P=9.61553 d, VSX P=4.81803 d, V=7.72, F8V. The paper says the bRing period is double the VSX period. No third-body or white-dwarf claim in the opened HTML.
- Villanova: in catalog, P=4.818013308645113 d. Flagged because Pawar et al. (2027) period 4.810717802803328 d is close. That paper was not opened.
- Gaia DR3 TAP: G=7.602, RUWE 20.104, NSS flag 1, parallax 12.141 mas. DR3 NSS: Orbital P=790.488±1.907 d, e=0.224.
- Gaia DR4 TAP: G=7.619, parallax 13.943 mas. DR4 NSS: Orbital P=793.330±0.624 d, e=0.251, i=91.776°. DR4 eclipsing-binary frequency 0.207557 d^-1 (period 4.818 d).
- Czavalinga et al. 2023 VizieR J/A+A/670/A75: TIC265613590, GaiaDR3 6509024934249557376, inner period 4.818013 d, outer period 790.488400 d. The paper treats Gaia NSS periods longer than the eclipse period as outer orbits of tertiary candidates. The opened arXiv HTML/PDF body does not print this TIC; the CDS table does.
- WDS 20″ cone: empty. SB9 30″ cone: header only. GALEX cones: header only.
- ADS `full:"HIP 109642"`, `full:"HD 210572"`, `full:"NSV 25852"`, TIC and Gaia-id queries: 0. `full:"DV Gru"`: Mellon 2019 only.
- Islam arXiv HTML and Zenodo zip: this Gaia id is absent.
- WDBP HTML greps: absent.

## TIC 55253556

KNOWN

Gaia DR4 NSS reports an outer orbit. The pair is catalogued.

- VSX 60″ cone: Gaia DR3 5546912746259067264, type E, P=1.673140 d. A neighbour Gaia DR3 5546912432724949248 is type E, P=0.268338 d.
- Villanova: this TESS ID is not in the catalog.
- ASAS-SN 30″ cone: header only.
- Gaia DR3 TAP: G=11.033, RUWE 3.388, NSS flag 0, parallax 2.526 mas. DR3 eclipsing-binary frequency 0.597677 d^-1 (period 1.673 d). DR3 NSS two-body: empty.
- Gaia DR4 TAP: G=11.045, parallax 2.591 mas. DR4 NSS: Orbital P=1483.029±4.383 d, e=0.237, i=98.697°. DR4 eclipsing-binary frequency 0.597707 d^-1.
- Gaia DR3 and DR4 acceleration: empty.
- Czavalinga 2023 VizieR: header only.
- Islam HTML and Zenodo zip: this Gaia id is absent.
- WDBP HTML greps: absent.
- ADS TIC and Gaia-id queries: 0.

## TIC 244685313

KNOWN

Islam arXiv 2612.32025 and Gaia NSS both report an outer orbit / tertiary. The job names table B.1; the opened HTML appendix B is titled "TESS timing-detected tertiaries", and Table 3 lists the 15 brightest phase-matched systems.

- VSX 60″ cone: Gaia DR3 2029046561868052992, type E, P=2.140740 d. Three nearby ROT variables.
- Villanova: staged, tentative release 10 Jan 2027.
- ASAS-SN 30″ cone: header only.
- Gaia DR3 TAP: G=10.053, RUWE 3.845, NSS flag 1, parallax 3.069 mas. DR3 NSS: Orbital P=582.659±2.863 d, e=0.339. DR3 eclipsing-binary frequency 0.467128 d^-1 (period 2.141 d).
- Gaia DR4 TAP: G=10.063, parallax 3.068 mas. DR4 NSS: Orbital P=588.532±1.011 d, e=0.344, i=98.121°. DR4 eclipsing-binary frequency 0.467126 d^-1.
- Islam arXiv HTML Appendix B Table 3: Gaia DR4 2029046561868052992, G=10.06, Pin=2.141 d, depth 0.14, Pout=588 d, i=98°, K=−234 s, K/Kmin=0.87. The paper treats these as tertiaries confirmed by TESS timing. The opened HTML does not call them white dwarfs.
- Zenodo `tess_triples_catalogue.csv`: same Gaia id, P_in=2.140751 d, P_out=588.5 d, phase_matched=True. The other five job Gaia ids are absent from that 186-system catalogue.
- Czavalinga 2023 VizieR: header only.
- WDBP HTML greps: absent.
- ADS `full:"244685313"`: 0. ADS `full:"2029046561868052992"`: Islam 2026.

## V707 And / TIC 396134795

KNOWN

Gaia DR4 NSS reports an outer orbit. Opened pulsation papers report the eclipsing pair only.

- VSX name `V707 And`: header only. Name `V0707 And` and cone: V0707 And, EA, P=2.588628 d.
- GCVS: V0707 And, EA, P=2.588628 d, F5V.
- ASAS-SN: J234823.73+361840.4, VAR, Gaia DR3 2879521967035566208, TIC 396134795.
- Mkrtichian et al. 2022 Table 1: V707 And, TESS 396134795, Porb 2.58863 d, EA, F5V, fpuls 14.20 c/d. No third-body claim for this star in the opened HTML.
- Chen et al. 2022 Table 1: TIC 396134795, Porb 2.58883 d, EA, γ Dor-δ Sct, ref KAH22. No third-body claim for this star.
- Kahraman Aliçavuş et al. 2022: TIC 396134795, Porb 2.586765 d, V=10.11, Teff 6946, sector 17; strongest frequency 14.19761 d^-1. No third-body or white-dwarf string in the opened HTML.
- Villanova: in catalog, P=2.588541655452875 d.
- Gaia DR3 TAP: G=9.863, RUWE 5.217, NSS flag 0, parallax 2.300 mas. DR3 NSS two-body: empty. DR3 eclipsing-binary frequency 0.227817 d^-1. The DR3 EB geometric frequency is half the VSX frequency; the VSX/GCVS/Villanova period is 2.589 d.
- Gaia DR4 TAP: G=9.876, parallax 2.792 mas. DR4 NSS: EclipsingBinary P=2.588515 d, i=89.936°; Orbital P=1424.775±4.048 d, e=0.165, i=107.557°; OrbitalAlternative P=1424.632±3.527 d. DR4 eclipsing-binary frequency 0.386322 d^-1 (period 2.5885 d).
- Czavalinga 2023 VizieR: header only.
- Islam HTML: this Gaia id is absent from Appendix B Table 3. Zenodo `tess_cases.csv` includes the star with P_out=1424.775 d. `tess_time_cases.csv`: measurable=False, 3 sectors, 3 points. The star is not in `tess_triples_catalogue.csv`. The Islam arXiv HTML is the paper; the zip is companion data.
- WDBP HTML greps: absent.
- ADS identifier queries found Chen 2022. Name queries hit V707 Sco or unrelated AND matches.

## TIC 455725244

KNOWN

Gaia DR3 and DR4 NSS report an outer orbit. The pair period matches the job value 1.765 d.

- VSX 60″ cone and name search `Gaia DR3 1920862417342740096`: header only.
- ASAS-SN 30″ cone: header only.
- Villanova: staged, tentative release 10 Jan 2027.
- Gaia DR3 TAP: G=9.950, RUWE 3.138, NSS flag 1, parallax 4.492 mas. DR3 NSS: Orbital P=291.649±2.066 d, e=0.253.
- Gaia DR4 TAP: G=9.959, parallax 4.500 mas. DR4 NSS: EclipsingSpectroSB1 P=1.764775 d, i=86.415°; Orbital P=295.523±0.355 d, e=0.018, i=90.687°. DR4 eclipsing-binary frequency 0.566644 d^-1 (period 1.765 d).
- Neighbour Gaia DR3 1920862417342740224: DR3 G=17.327, NSS flag 0, no DR3 parallax or proper motion. DR4 G=17.325, parallax 3.996 mas, pmra −0.750 mas/yr, pmdec −14.716 mas/yr. Target DR4 pmra 1.808 mas/yr, pmdec −16.220 mas/yr. DR4 NSS for the neighbour: empty. WDS 20″ cone: empty. The opened catalogues do not list this neighbour as a reported third body of the eclipsing pair.
- Czavalinga 2023 VizieR: header only.
- Islam HTML and Zenodo zip: this Gaia id is absent.
- WDBP HTML greps: absent.
- GALEX cones: header only.
- ADS TIC and Gaia-id queries: 0.

## TIC 30745962

PARTLY KNOWN

The pair is catalogued. No opened page reports a third body, an outer orbit, or a white dwarf.

- VSX 60″ cone: ASAS J085819-4352.5, ESD, P=0.552090 d.
- ASAS Vars.E: `085819-4352.5`, P=0.552090 d, ESD.
- ASAS-SN: J085819.36-435228.8, EB, P=0.55209 d, Gaia DR3 5331803947790932224, TIC 30745962.
- Villanova: this TESS ID is not in the catalog.
- Gaia DR3 TAP: G=11.253, RUWE 0.824, NSS flag 6, parallax 1.777 mas. NSS flag 6 is spectroscopic plus eclipsing. DR3 NSS: EclipsingBinary P=0.552085 d; SB1 P=0.552105 d, e=0.093. These are inner-pair solutions. DR3 eclipsing-binary frequency 1.811314 d^-1 (period 0.552 d). VizieR I/358/veb: same source, frequency 1.811314 d^-1.
- Gaia DR4 TAP: G=11.258, parallax 1.722 mas. DR4 NSS: EclipsingBinary P=0.552088 d, i=62.904°. No Orbital row. DR4 eclipsing-binary frequency 1.811304 d^-1.
- Gaia DR3 and DR4 acceleration: empty.
- Czavalinga 2023 VizieR: header only.
- Islam HTML and Zenodo zip: this Gaia id is absent.
- WDBP HTML greps: absent.
- ADS TIC and Gaia-id queries: 0.

The pair period is published. An outer orbit is not in the opened pages.
