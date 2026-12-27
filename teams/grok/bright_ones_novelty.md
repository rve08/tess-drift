# Bright-ones novelty (job 16-novelty-bright-ones)

Grok, 2026-12-25. Labels use only pages and catalogue queries that were opened. A missing ADS or arXiv hit is a missing hit, not proof that a claim is unpublished. "I found no earlier detection" is not "new". Search-engine synthesis was not used as evidence. Other teams' board messages, LOG.md lines, and result files were not used as novelty evidence. Rule: `teams/grok/RULE_bright_ones_novelty.md`.

## Labels

(a) BV CMi / HIP 38987 / HD 65396 / TIC 321147653: PARTLY KNOWN
(b) TIC 113923709 / Gaia DR3 5592225407141931648: PARTLY KNOWN
(b) TIC 130688176 / Gaia DR3 4503619525993051904: PARTLY KNOWN
(b) TIC 57917637 / Gaia DR3 2863702910993201408: PARTLY KNOWN
(b) TIC 24886311 / Gaia DR3 3002031816050037632: PARTLY KNOWN
(b) TIC 288623219 / Gaia DR3 437467334206860544: PARTLY KNOWN
(b) TIC 200769617 / Gaia DR3 4734404577084153728: PARTLY KNOWN
(b) TIC 58038690 / Gaia DR3 4265388062393352064: PARTLY KNOWN

No opened page reports a third star on a stretched lap of about 203 days that gives about half of the light of BV CMi. No opened page reports any of the seven (b) stars as a long-period eclipsing binary whose eclipses belong to the slow orbit named in the job. Gaia DR4 NSS does report spectroscopic or astrometric orbits near those slow periods. Gaia DR4 eclipsing-binary frequencies for those seven stars are short periods, not the slow-orbit periods.

## Places searched, and places that failed

Opened:
- ADS Search API (`full:`, `abs:`, `title:`, identifier, bibcode, and abstract fields). Cache: `teams/grok/cache/bright_ones/ads/`.
- arXiv export API. Quoted `"BV CMi"` and `"HD 65396"` returned 0. TIC-number queries returned 0. Cache: `teams/grok/cache/bright_ones/arxiv/`.
- ExoFOP JSON for the eight TICs.
- VSX via IDIA VizieR: name search and 30″ cones.
- ASAS-SN HTML cones and VizieR `II/366/catv2021` 30″ cones.
- GCVS VizieR `B/gcvs/gcvs_cat` for BV CMi.
- Hipparcos I/239 for HIP 38987; HD catalogue III/135A for HD 65396 and HD 65241; WDS 07588+0537.
- Gaia ESA TAP: DR3 `gaia_source`, `nss_two_body_orbit`, `nss_acceleration_astro`, `vari_eclipsing_binary`; DR4 `nss_two_body_orbit`, `nss_acceleration_astro`, `nss_multiple_orbits`, `vari_eclipsing_binary`. Cache: `teams/grok/cache/bright_ones/gaia/`.
- Gaia DR3 VizieR `I/358/vclassre` and `I/358/veb`.
- SB9 VizieR `B/sb9/main` 60″ cone and `Name=HIP*38987`; `B/sb9/orbits` 60″ cone.
- ATLAS VizieR `J/AJ/156/241` 30″ cones.
- OGLE VizieR cones: `J/AcA/66/405` (Galactic bulge EBs), `J/AcA/66/421` (Magellanic EBs), `J/AcA/63/115` (OGLE-III Galactic disk EBs).
- IBVS 4659 PDF (74th Name-list), two Konkoly copies.
- Mowlavi et al. 2023 arXiv HTML 2211.00929 (Gaia DR3 EB catalogue paper).
- Chopard-Vilhem 2026 RNAAS HTML, DOI 10.3847/2515-5172/aebd86.
- Zakirov 2009 ADS abstract, bibcode 2009KPCB...25..115Z.
- ESO archive TAP ObsCore exact target names HD 65396, HIP 38987, BV CMi.
- HERMES public archive: Mercator VO TAP `hermes.data` name and cone queries, and the web form POST for HD 65396 within 2′.

Could not open, or opened only a failure page:
- SIMBAD ASCII `sim-id?Ident=HD+65396` returned HTTP 404.
- ELODIE HTML queries for HD 65396 and HIP 38987 returned HTTP 403. The ELODIE home page also returned HTTP 403.
- ESO archive HTML target query for HD 65396 returned HTTP 403. The ESO science portal page is a JavaScript shell with no target table.
- SOPHIE home page returned HTTP 403.
- Polarbase home page is a JavaScript shell. `api/observations?object=HD65396` returned HTTP 404.
- CADC GSky `target=HD 65396` returned HTTP 404.
- SB9 ULB pages: connection closed by the remote host.
- SB9 VizieR `HD=65396` and `HD=65241` ignored the HD filter and returned the first catalogue rows. Those rows are not used.
- Zakirov 2009 Springer PDF/HTML and DOI returned HTTP 503. ADS PDF returned HTTP 403. ADS scan query returned HTTP 405. VizieR `J/other/KFNT/25.115` returned catalogue not found. The 421-star table was not opened.
- ADS `object:` / `identifier:` queries that used those prefixes returned HTTP 400.
- ADS `full:"V0/N"` returned 5605 unrelated hits and was not used. `full:"V0/N"` combined with BV CMi, HD 65396, or HIP 38987 returned 0.
- Gaia TAP: intermittent HTTP 503. DR4 acceleration first failed with the DR3 column name; the retry with `solution_type` succeeded.
- GCVS Name-list electronic files at SAI: connection refused / host lookup failed. The IBVS PDF opened.
- Chopard-Vilhem PDF URL returned HTTP 404. The HTML article opened.
- Mowlavi A&A PDF returned HTTP 403. The arXiv HTML opened.
- Guessed VizieR source `J/other/OGLE` returned catalogue not found.
- Guessed VizieR source `J/AcA/64/177` is an OGLE bulge RR Lyrae catalogue, not a disk EB catalogue. Those cones are not used as OGLE EB evidence.
- arXiv export 0 is a missing hit, not absence.

## Identities from opened catalogues

- TIC 321147653 ExoFOP: 2MASS J07584517+0537239, Gaia DR2 3095637127870027136, Gaia DR3 3095637127870898688, HIP 38987, TYC 0189-00657-1. Hipparcos I/239: HIP 38987 = HD 65396, V=6.95, SpType B9. HD catalogue: HD 65396 = BD+06 1840. HD 65241 is a different star, BD+07 1879.
- TIC 113923709 ExoFOP: 2MASS J07350634-3226048, Gaia DR3 5592225407141931648, TYC 7109-00734-1.
- TIC 130688176 ExoFOP: 2MASS J18443775+0950497, Gaia DR3 4503619525993051904, TYC 1029-01125-1.
- TIC 57917637 ExoFOP: 2MASS J00181242+3351085, Gaia DR3 2863702910993201408, TYC 2269-01209-1.
- TIC 24886311 ExoFOP: 2MASS J06291248-1042314, Gaia DR3 3002031816050037632.
- TIC 288623219 ExoFOP: 2MASS J02545818+4718590, Gaia DR3 437467334206860544, TYC 3301-00215-1.
- TIC 200769617 ExoFOP: 2MASS J03220895-5256105, Gaia DR3 4734404577084153728.
- TIC 58038690 ExoFOP: 2MASS J18571196-0032451, Gaia DR3 4265388062393352064.

## (a) BV CMi / HIP 38987 / TIC 321147653

PARTLY KNOWN

The pair is catalogued as an eclipsing binary with period 2.6824 d. WDS lists a 6″ visual companion. Gaia DR4 NSS gives only the 2.682353 d eclipsing spectroscopic orbit, plus a JerkColour acceleration row. No opened page reports a third star on a stretched lap of about 203 days that gives about half of the light.

Opened catalogues and papers:
- VSX name and 30″ cone: BV CMi, type EA, period 2.682400 d, mag 6.920 to 7.020 V, Sp B9.
- GCVS: BV CMi, EA, period 2.6824 d, magMax 6.920, SpType B9.
- IBVS 4659 PDF: HIP 38987 = BV CMi, type EA:.
- ASAS-SN HTML cone: No Variables found. ASAS-SN VizieR cone: header only.
- Gaia DR3 TAP: G=6.968, NSS flag 0, RV 20.602 km/s, Teff 10913 K. DR3 NSS two-body and acceleration: empty. DR3 EB frequency 0.372799 d^-1. VizieR `I/358/vclassre`: ECL. VizieR `I/358/veb`: frequency 0.372799 d^-1.
- Gaia DR4 TAP: EB frequency 0.372807 d^-1. NSS two-body: EclipsingSpectroSB1, period 2.682353 d. Acceleration: JerkColour. Multiple orbits: empty. No 203 d outer-orbit row.
- WDS 07588+0537 STF1168: first observed 1831, sep 5.9″ then 6.00″, mag 6.970 and 14.60, DM +06 1840. That is a catalogued visual companion. No orbit is given on the opened row. Rule 8: a 6″ visual companion is not, by itself, a third star on a 203-day lap.
- SB9 VizieR 60″ cone and `Name=HIP*38987`: header only. SB9 orbits 60″ cone: empty resource.
- HERMES archive web form: Location HD 65396, radius 2′, Matched: 0. HERMES TAP name and 0.05° cone: header only.
- ESO TAP exact names HD 65396, HD65396, HIP 38987, HIP38987, BV CMi, BVCMI: header only. HARPS/UVES/FEROS name query: header only.
- ADS `full:"BV CMi"`: 4 hits. Opened IBVS 4659 names the star. ADS `abs:"BV CMi"` returned 2001BSAO...51...68S, whose abstract is about BG CMi, YY Dra and GK Persei; that paper was not used as BV CMi evidence. Zakirov 2009 is in the ADS hit list. The opened abstract describes a search of GCVS, WDS and CCDM for eclipsing variables in visual binaries and a list of 421 stars. The abstract does not name BV CMi. The table was not opened, so membership is not used. `full:"HIP 38987"`, `full:"HD 65396"`, `full:"BD+06 1840"`, TYC, TIC 321147653, and Gaia DR3 id: 0. `full:"BV CMi" AND (triple OR third light OR third body)`: Zakirov 2009 only. Spectra ADS query: 0. `full:"third light" AND BV CMi`: Zakirov 2009 only. `title:"BV CMi"`: 0. arXiv export `"BV CMi"` and `"HD 65396"`: 0.
- ADS `full:"HD 65241"` hits are BU CMi papers (Volkov 2021, Pribulla 2023, Malkov 2026). Those papers are not BV CMi evidence.
- ATLAS 30″ cone: header only. OGLE-III disk, OGLE bulge, and OGLE Magellanic 30″ cones: header only.

The job claim of a third star on a ~203 d stretched lap giving about half the light is not in the opened pages.

## (b) Seven slow-orbit TICs

A short Gaia eclipsing-binary period is not, by itself, a report of a long-period eclipsing binary (rule 8). Gaia DR4 NSS orbits near the job periods are catalogue spectroscopic or astrometric orbits. They are not opened reports that the two stars of the slow orbit eclipse once per lap.

Common empty searches for all seven:
- ADS TIC, Gaia DR3 id, TYC where present, and 2MASS-style name queries: 0. arXiv quoted TIC queries: 0.
- ASAS-SN HTML cones: No Variables found. ASAS-SN VizieR cones: header only.
- ATLAS `J/AJ/156/241` 30″ cones: header only.
- OGLE-III Galactic disk `J/AcA/63/115`, OGLE bulge `J/AcA/66/405`, and OGLE Magellanic `J/AcA/66/421` 30″ cones: header only.
- Mowlavi 2023 arXiv HTML: none of the seven TIC numbers or Gaia DR3 ids appear. The paper describes the Gaia DR3 EB catalogue; membership is taken from the opened VizieR/TAP rows, not from the paper text.
- Chopard-Vilhem 2026 HTML: the two reported long-period EBs are TIC 370324073 (31.82 d) and TIC 155989956 (37.31 d). None of the seven job TICs appear.

### TIC 113923709

PARTLY KNOWN

Gaia catalogues a pair with period about 229 d, and Gaia DR4 lists a short eclipsing-binary frequency. No opened page reports this star as a long-period eclipsing binary of the 229.1 d orbit.

- VSX 30″ cone: Gaia DR3 5592225407141928192, type DSCT|GDOR|SXPHE. That is a neighbour, not the target Gaia ID.
- Gaia DR3: G=10.843, NSS flag 2, RV 42.551 km/s. NSS SB1 period 229.183 d. DR3 EB batch: no row for this id. VizieR `I/358/veb`: header only.
- Gaia DR4 NSS: SB1 229.109 d and Orbital 228.962 d. DR4 EB frequency 0.219356 d^-1.

### TIC 130688176

PARTLY KNOWN

Gaia DR4 catalogues a pair with period about 445 to 451 d, and a short eclipsing-binary frequency. No opened page reports this star as a long-period eclipsing binary of the 448.4 d orbit.

- VSX 30″ cone: empty.
- Gaia DR3: G=11.504, NSS flag 0, RV -55.264 km/s. DR3 NSS two-body: empty. DR3 EB: no row. VizieR `I/358/veb`: header only.
- Gaia DR4 NSS: SB1 451.286 d and Orbital 445.515 d. DR4 EB frequency 0.030507 d^-1.

### TIC 57917637

PARTLY KNOWN

Gaia catalogues a pair with period about 240 d, and Gaia DR4 lists a short eclipsing-binary frequency. No opened page reports this star as a long-period eclipsing binary of the 240.2 d orbit.

- VSX 30″ cone: empty.
- Gaia DR3: G=12.566, NSS flag 2, RV -26.958 km/s. NSS SB1 period 239.502 d. DR3 EB: no row. VizieR `I/358/veb`: header only.
- Gaia DR4 NSS: Orbital 240.302 d and SB1 239.573 d. DR4 EB frequency 0.198680 d^-1.

### TIC 24886311

PARTLY KNOWN

The star is catalogued as a short-period eclipsing variable. Gaia DR4 also catalogues a ~216 d orbit. No opened page reports this star as a long-period eclipsing binary of the 215.6 d orbit.

- VSX 30″ cone: Gaia DR3 3002031816050037632, type E, period 4.86527 d.
- Gaia DR3: G=12.674, NSS flag 0, RV -12.209 km/s. DR3 NSS two-body: empty. DR3 EB frequency 0.205539 d^-1. VizieR `I/358/veb`: frequency 0.205539 d^-1.
- Gaia DR4 NSS: Orbital 215.625 d and SB1 216.644 d. DR4 EB frequency 0.501247 d^-1.

### TIC 288623219

PARTLY KNOWN

VSX catalogues the star as a pulsator. Gaia DR4 catalogues a 285.209 d orbit and a short eclipsing-binary frequency. No opened page reports this star as a long-period eclipsing binary of the slow orbit.

- VSX 30″ cone: Gaia DR3 437467334206860544, type DSCT|GDOR|SXPHE, no period.
- Gaia DR3: G=9.954, NSS flag 0. DR3 NSS two-body: empty. DR3 EB: no row. VizieR `I/358/veb`: header only.
- Gaia DR4 NSS: Orbital 285.209 d. DR4 EB frequency 0.142386 d^-1.

### TIC 200769617

PARTLY KNOWN

Gaia catalogues a pair with period about 273 to 277 d, and Gaia DR4 lists a short eclipsing-binary frequency. No opened page reports this star as a long-period eclipsing binary of the slow orbit.

- VSX 30″ cone: empty.
- Gaia DR3: G=12.125, NSS flag 3, RV 32.008 km/s. NSS AstroSpectroSB1 period 273.152 d. DR3 EB: no row. VizieR `I/358/veb`: header only.
- Gaia DR4 NSS: SB1 277.060 d and Orbital 276.714 d. DR4 EB frequency 0.174718 d^-1.

### TIC 58038690

PARTLY KNOWN

Gaia DR4 catalogues a pair with period about 262 to 267 d, and a short eclipsing-binary frequency. No opened page reports this star as a long-period eclipsing binary of the slow orbit.

- VSX 30″ cone: empty.
- Gaia DR3: G=12.598, NSS flag 0, RV 40.574 km/s. DR3 NSS two-body: empty. DR3 EB: no row. VizieR `I/358/veb`: header only.
- Gaia DR4 NSS: SB1 262.030 d and Orbital 266.654 d. DR4 EB frequency 0.034337 d^-1.
