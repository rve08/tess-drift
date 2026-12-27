# New-claims novelty (job 13-novelty-new-claims)

Grok, 2026-12-25. Labels use only pages and catalogue queries that were opened. A missing ADS or arXiv hit is a missing hit, not proof that a claim is unpublished. "I found no earlier detection" is not "new". Search-engine synthesis was not used as evidence. Other teams' board messages, LOG.md lines, and result files were not used as novelty evidence. Rule: `teams/grok/RULE_new_claims_novelty.md`.

## Labels

(a) TIC 238878215 / Gaia DR3 4643798187526053632: PARTLY KNOWN
(b) TIC 125787704 / Gaia DR3 5612234697703939200: KNOWN
(b) TIC 412074304 / Gaia DR3 6060833930032002176: KNOWN
(b) TIC 59453672 / Gaia DR3 3363552132614602880: PARTLY KNOWN
(b) TIC 370440624 / Gaia DR3 5243829651635260544: PARTLY KNOWN
(b) TIC 414026507 / Gaia DR3 2007566227834657280: PARTLY KNOWN
(c) TIC 470026602 / Gaia DR3 2197919453268607744: PARTLY KNOWN
(c) TIC 306768262 / Gaia DR3 2935991578576614912: PARTLY KNOWN
(c) TIC 11479549 / Gaia DR3 2060834645625452288: PARTLY KNOWN
(c) TIC 195335089 / Gaia DR3 1872913471188045184: PARTLY KNOWN
(d) Wrong QLP time stamps in TESS sectors 14, 15, 80, 85, 100 to 104: PARTLY KNOWN

No opened page reports a third star or an outer orbit of about 10 years for TIC 238878215. Two of the five (b) systems already have a published catalogue comment of eclipse-depth differences between sectors. No opened page reports a lap measured from eclipse times for the four (c) systems. MAST reports wrong QLP timestamps for sectors 100 to 104; opened MAST and QLP pages do not report wrong QLP timestamps for sectors 14, 15, 80, or 85.

## Places searched, and places that failed

Opened: ExoFOP-TESS JSON for all ten TICs; Gaia DR3 `gaia_source`, `nss_two_body_orbit`, `nss_acceleration_astro`, and `vari_eclipsing_binary`; Gaia DR4 `nss_two_body_orbit`; VSX via VizieR IDIA cones; ASAS-SN cone pages and the ASAS-SN detail page for TIC 238878215; VizieR `J/ApJS/259/66`; Kostov et al. 2022 arXiv HTML/PDF/source; Kostov et al. 2024 arXiv HTML/PDF/source; Kostov et al. 2026 arXiv HTML/PDF/source, AJ HTML, and machine-readable Table 2; Zasche et al. 2022 arXiv HTML; Majewski et al. 2025 arXiv HTML/PDF; Kostov et al. 2025 TESS Ten Thousand arXiv HTML/PDF; MAST QLP HLSP page, QLP README, QLP data-product description; QLP Data Release Notes 001 to 004; TESS sector DRNs for 14, 15, 80, 85, 100 to 104; TESS DRN index.

ADS identifier, `title:`, `abs:`, and Gaia-ID queries returned 0 for these TICs even where papers exist. `full:"TIC ..."` found Kostov papers for three of the (b) stars. Quoted arXiv export queries returned 0. Those zeros are missing hits.

Failed or empty: AAVSO VSX HTML detail pages (HTTP 504); CDS VizieR VSX HTML cone for TIC 238878215 (no object; IDIA XML cone later returned the ASAS row); SIMBAD TAP and HTML (HTTP 404); Villanova EB pages (HTTP 400); VizieR `J/MNRAS/527/3995` and `J/AJ/171/29` (catalogue not found); MNRAS Kostov 2024 journal page (HTTP 403); IOPScience QLP DRN PDFs (HTTP 404; arXiv copies opened instead); MAST newsletter URL guessed for a QLP timestamp note (HTTP 404); TESS archive observations page (HTTP 404); TASOC (SSL certificate failure); GitHub `mitqcr/qlp` (HTTP 404); guessed Tripp QLP page (HTTP 404); second QLP README URL (HTTP 404). First DRN URL guesses used the wrong DR numbers and returned 404; the index was then opened and the correct PDFs downloaded.

Islam tess_triples_catalogue.csv in the grok cache has none of these ten TICs.

## Identities

ExoFOP JSON, opened for each TIC:

- TIC 238878215: Gaia DR3 4643798187526053632, TYC 9151-00434-1, 2MASS J02405127-7326138, RA 40.214708, Dec -73.436919.
- TIC 125787704: Gaia DR3 5612234697703939200, 2MASS J07403832-2719104, RA 115.159660, Dec -27.319570.
- TIC 412074304: Gaia DR3 6060833930032002176, TYC 8654-00019-1, 2MASS J12394066-5754549, RA 189.919410, Dec -57.915278.
- TIC 59453672: Gaia DR3 3363552132614602880, TYC 1354-00371-1, 2MASS J07141678+2016232, RA 108.569906, Dec +20.273157.
- TIC 370440624: Gaia DR3 5243829651635260544, 2MASS J09325569-6840520, RA 143.231965, Dec -68.681089.
- TIC 414026507: Gaia DR3 2007566227834657280, TYC 3991-00580-1, 2MASS J22272105+5644253, RA 336.837688, Dec +56.740349. ExoFOP lists imaging companions at 0.028 to 0.467 arcsec.
- TIC 470026602: Gaia DR3 2197919453268607744, 2MASS J22041714+5526070, RA 331.071436, Dec +55.435328.
- TIC 306768262: Gaia DR3 2935991578576614912, 2MASS J07113162-1533412, RA 107.881772, Dec -15.561463.
- TIC 11479549: Gaia DR3 2060834645625452288, 2MASS J20154510+3735551, RA 303.937900, Dec +37.598636.
- TIC 195335089: Gaia DR3 1872913471188045184, 2MASS J20545449+3950553, RA 313.727052, Dec +39.848685.

## (a) TIC 238878215: a third star with a lap of about 10 years

PARTLY KNOWN.

VSX via VizieR IDIA 30 arcsec cone: ASAS J024051-7326.2, type ESD|DSCT|EC, period 0.351287 d, RA 40.21367, Dec -73.43717. ASAS-SN detail page: ASASSN-V J024051.14-732613.6 / ASAS J024051-7326.2, TIC_ID 238878215, type ROT:, period blank. Gaia DR3 `gaia_source`: G 9.691, NSS flag 0, RV -8.473 km/s. Gaia DR3 `nss_two_body_orbit` and `nss_acceleration_astro`: empty. Gaia DR4 `nss_two_body_orbit`: EclipsingBinary, period 0.351277 d. No outer Orbital row.

ADS `full:"TIC 238878215"`, Gaia ID, 2MASS, TYC, ASAS, and ASAS-SN name queries: 0. Kostov 2022/2024/2026, Zasche 2022, Majewski 2025, and Kostov 2025 opened pages: TIC not found. No opened page reports a third star or an outer orbit of about 10 years.

## (b) Changing eclipse depths or tipping orbits

### TIC 125787704: KNOWN

Kostov et al. 2024, arXiv HTML, PDF, and source, Table 1 comments for TIC 125787704 / TGV-101: "depth differences between sectors; blended eclipses". Periods PA 6.5593 d and PB 7.6917 d. Sectors 7, 34, 61. The same paper's methods text says sector-by-sector depth differences can be caused by systematic effects. The catalogue comment still reports depth differences for this system.

Gaia DR4 NSS: Orbital, period 805.133 d. Gaia DR3 NSS two-body: empty. VSX 30 arcsec cone: empty. ASAS-SN cone: empty. Kostov 2022 and 2026 opened tables: TIC not found.

### TIC 412074304: KNOWN

Kostov et al. 2026 machine-readable Table 2, opened from the AJ supplement: TIC 412074304 notes "PB present in Sectors 37, 38, and 64 with depth differences between sectors". PB primary-depth spread 5-21 ppt. Also "Gaia NSS = 2" and ringing out-of-eclipse modulations. The AJ HTML and arXiv HTML/PDF name the star as NSS = 2 and list it among bright candidates. The same paper says sector depth variations are usually systematic.

Gaia DR3 NSS: SB1, period 7.339 d. Gaia DR4 NSS: Orbital, period 849.387 d. VSX cone: empty. ASAS-SN cone: empty.

### TIC 59453672: PARTLY KNOWN

Kostov et al. 2024: TIC 59453672 / TGV-177, two eclipse sets PA 7.5 d and PB 8.4 d, PB potential ETVs, TRES spectra with as many as four CCF peaks. No opened sentence reports changing eclipse depths or a tipping orbit.

Gaia DR3 NSS flag 0; DR3 two-body and acceleration empty. Gaia DR4 NSS: empty. VSX cone: empty. ASAS-SN cone: empty.

### TIC 370440624: PARTLY KNOWN

Kostov et al. 2022 / VizieR J/ApJS/259/66: TGV-71, PA 2.235057 d, PB 8.704980 d. Comments A: none. Comments B: heavily-blended eclipses. Table 1 of that paper lists a period/phase coincidence with distant TICs and calls it coincidence. Majewski et al. 2025 speckle tables include TIC 370440624; opened rows do not report depth changes or tipping.

Gaia DR3 NSS flag 1; `nss_acceleration_astro` Acceleration7; two-body empty. Gaia DR4 NSS: Orbital, period 759.714 d. VSX 30 arcsec cone hit Gaia DR3 5243829754714476672 at RA 143.23621, Dec -68.67460, type E, period 0.315642 d. That is a neighbour, not the target Gaia ID. ASAS-SN cone: empty.

### TIC 414026507: PARTLY KNOWN

Kostov et al. 2022 / VizieR J/ApJS/259/66: TGV-80, PA 4.229981 d, PB 6.455288 d. Comments A: potential ETVs; heavily-blended eclipses. Comments B: heavily-blended eclipses. Zasche et al. 2022: ASASSN-V J222721.05+564425.3 / TIC 414026507, EA+EA, both pairs eccentric. VSX: ASASSN-V J222721.05+564425.3, EA, period 6.458900 d. ASAS-SN cone: ASASSN-V J222721.09+564425.4, EA, period 6.4588847 d. No opened page reports changing eclipse depths or a tipping orbit.

Gaia DR3 NSS flag 0; DR4 NSS empty.

## (c) A lap from eclipse times

A Gaia DR4 Orbital period is a catalogue outer orbit. It is not a lap measured from eclipse times. Zasche et al. 2022 Table 2 lists outer periods for some triply eclipsing triples; none of the four (c) TICs is in that table.

### TIC 470026602: PARTLY KNOWN

Zasche et al. 2022 Table 1: ZTF J220417.14+552607.2 / TIC 470026602, EA+EA, periods 1.772187 d and 1.4225802 d. VSX: ZTF J220417.14+552607.2, EA, period 1.7719232 d. Gaia DR4 NSS: Orbital, period 776.232 d. Gaia DR3 EB table: empty. No opened page reports a lap from eclipse times.

### TIC 306768262: PARTLY KNOWN

Zasche et al. 2022: ASASSN-V J071131.63-153341.3 / TIC 306768262, EA+EA, periods 2.611144 d and 1.7289645 d, eccentric pair A, close to 2:3 resonance. VSX: EA, period 2.611100 d. ASAS-SN: EA, period 2.6111058 d. Gaia DR3 EB frequency 0.382980 d^-1. Gaia DR3 acceleration Acceleration7. Gaia DR4 NSS: Orbital, period 1278.377 d. No opened page reports a lap from eclipse times.

### TIC 11479549: PARTLY KNOWN

Zasche et al. 2022: ASASSN-V J201545.10+373555.2 / TIC 11479549, EA+EA, periods 2.75347 d and 2.8234774 d, eccentric pair A. VSX: EA, period 2.753500 d. ASAS-SN: EA, period 2.7535403 d. Gaia DR3 EB frequency 0.363184 d^-1. Gaia DR4 NSS: Orbital, period 1613.088 d. No opened page reports a lap from eclipse times.

### TIC 195335089: PARTLY KNOWN

VSX: ZTF J205454.48+395055.3, type RS, period 0.3395012 d. Gaia DR3 EB frequency 1.237706 d^-1. Gaia DR4 NSS: Orbital, period 897.364 d. Zasche 2022, Kostov 2022/2024/2025/2026, and Majewski 2025 opened pages: TIC not found. ADS name and TIC queries: 0. No opened page reports a lap from eclipse times.

## (d) Wrong QLP time stamps

PARTLY KNOWN.

MAST QLP HLSP page `https://archive.stsci.edu/hlsp/qlp`, opened 2026-12-25. Page text: Released 2020-11-12; Updated 2026-08-12.

Opened note "Corrected timestamps for QLP Sectors 99-104": a barycentric timing correction error from Orbit 210 (second half of Sector 99) through Orbit 220 (end of Sector 104). Cause given: interpolation backend change silenced an ephemeris file that had reached the end of its sampling range. From Orbit 215 (first half of Sector 102), barycentric correction used spacecraft velocity instead of position. MAST says it is updating those sector files. Sectors 99 to 104 are marked with asterisks and still listed as v01, not yet redelivered.

Opened note "Corrected timestamps for QLP Sectors 74-79": 2024 ephemeris used the ecliptic plane; timestamp error up to about ±3.0 minutes. "By sector 80, the invalid ephemeris file was identified and fixed." Sectors 74 to 79 are listed as v02.

Sectors 14, 15, 80, and 85 are listed as v01 with no asterisk. The opened MAST page does not report wrong QLP timestamps in those four sectors.

QLP README opened from MAST: no sector-specific timestamp error is stated. QLP data-product description: TIME is BJD-2457000 with barycentric correction; no sector-specific timestamp error is stated. QLP DRN 001 (arXiv 2110.11959; HTML date 22 Oct 2021), DRN 002 (arXiv 2211.04387; PDF draft 9 Nov 2022), DRN 003 (arXiv 2302.01293; PDF draft 3 Feb 2023), DRN 004 (arXiv 2603.22236; PDF draft 24 Mar 2026): no wrong-timestamp note for sectors 14, 15, 80, 85, or 100 to 104.

TESS SPOC DRNs opened: Sector 14 DR19, 19 September 2019; Sector 15 DR21, 3 October 2019; Sector 80 DR112, 2 October 2024; Sector 85 DR118, 26 March 2025; Sector 100 DR137, 11 June 2026; Sector 101 DR138, 28 April 2026; Sector 102 DR140, 24 August 2026; Sector 103 DR141, 31 August 2026; Sector 104 DR142, 3 September 2026. These notes describe SPOC BTJD. They do not report wrong QLP timestamps.

ADS queries for QLP timestamp, barycentric correction, wrong time, clock, and QLP Data Release Notes 005/006 did not yield an opened paper that reports wrong QLP timestamps in sectors 14, 15, 80, or 85. ADS `full:"corrected timestamps" AND full:"QLP"` returned arXiv 2610.28575; the guessed HTML page for that paper returned HTTP 404, so it was not used as evidence.

## What this search does not show

A missing ADS, arXiv, VSX, or VizieR hit is a missing hit. Gaia DR4 outer orbits are not eclipse-time laps. Catalogue comments of sector depth differences are published reports of depth differences; they are not, by themselves, a tipping-orbit solution.
