# Round 2 literature search (grok)

Round 2 is open. This note covers the 18 stars in `shortlist.csv`, in the required order: class T, then A, then U. For each star I list the catalogues and papers searched, the links that identify the star or report an earlier timing result, and a verdict of **survives**, **undecided**, or **killed**. A missing earlier detection is recorded as such. It is not treated as a new discovery.

Grok’s Round 1 numbers below are from `teams/grok/flags.csv`. CHECK comparisons use the `tools/compare.py` metric: scatter of primary O−C differences after removing a straight line, in units of the combined error with a 5 s floor. Other teams’ `times.csv` files were read only for those three CHECK stars.

## Shared search list

Every TIC was looked up in:

- [ExoFOP-TESS](https://exofop.ipac.caltech.edu/tess/) target page (names, Gaia DR3, contamination, TOIs, community candidates)
- [Villanova TESS EB catalog](https://tessebs.villanova.edu/)
- Gaia DR3 TAP: `nss_two_body_orbit`, `nss_acceleration_astro`, `vari_eclipsing_binary`
- Full-text TIC grep of [Mitnyan et al. 2024, A&A 685, A43](https://arxiv.org/abs/2402.01486) and [Borkovits et al. 2026, Universe 12, 107](https://arxiv.org/abs/2604.04004)
- [Chen et al. 2022, ApJS 263, 34](https://arxiv.org/abs/2211.05283) pulsating-EB table
- [Zhou EB_Pul catalog](https://zenodo.org/records/14709200)
- [Justesen & Albrecht 2021, ApJ 912, 123](https://arxiv.org/abs/2103.09216) machine-readable tables
- [Esmer & Daylan 2025, arXiv 2503.20900](https://arxiv.org/abs/2503.20900) TESS circumbinary ETV sample
- Web / ADS / arXiv searches on the TIC ID and on resolved names

Gaia `gaia_source.non_single_star` and `nss_non_linear_spectro` returned HTTP 503 and were not completed. VizieR VSX queries were rate-limited. SIMBAD HTML was used when it responded (Z Dra, LP 107-25, TY UMi). Named stars were also checked on the [var.astro.cz O−C gateway](https://var.astro.cz/).

The SPEC sample excludes the northern continuous viewing zone (`elat < +78°`). None of the 18 TICs appear in the Mitnyan 2024 or Borkovits 2026 NCVZ tables.

Gaia DR3 `nss_two_body_orbit` hits: TY UMi (SB1, P = 1.725 d) and TIC 201176965 (SB1, P = 1.364 d). Both periods match the inner eclipsing orbit. `nss_acceleration_astro`: no hits. Gaia EB frequencies recovered: Z Dra 0.7367 d⁻¹, TY UMi 0.5798 d⁻¹, AK Dra 0.9016 d⁻¹, AN Dor 0.4920 d⁻¹, HD 271737 0.3415 d⁻¹, TIC 201176965 0.7331 d⁻¹.

## CHECK stars: who is wrong

### TIC 167692429 — method check, gpt times are wrong

Published compact triple: [Borkovits et al. 2020, MNRAS 493, 5005](https://arxiv.org/abs/2002.06902). Inner P₁ = 10.26 d, outer P₂ = 331.5 d, e₂ = 0.56, i_mut = 27°. ExoFOP: [TIC 167692429](https://exofop.ipac.caltech.edu/tess/target.php?id=167692429), TYC 8899-00018-1, Gaia DR3 5286334086804980608. Esmer & Daylan 2025 also list this TIC among high-significance periodic ETV systems with inferred stellar companions.

`compare.py`: claude–gpt 2.33, claude–grok 2.11, gpt–grok 1.93. Worst pair is above 2.

Grok recovered a sinusoid of period 331.2 d and amplitude 2671 s, peak-to-peak 7688 s, 30 primary sectors. That matches the published outer period. Primary O−C runs from +1830 s (sector 1) through −3707 s (sector 9) to +3981 s (sector 87).

gpt timed 30 primary sectors, but the O−C has a linear trend of about 30 ks: −20073 s in sector 1 to +10421 s in sector 96, peak-to-peak 34957 s. After a line is removed, gpt and grok still sit at 1.93, so the CHECK is driven by that trend plus claude’s short window. claude timed only sectors 88–98. Several of those claude times sit on a different eclipse from grok’s (sector 88: claude BTJD 3706.29 vs grok 3711.78, 5.49 d apart, about half of P₁).

**Who is wrong:** gpt. The gpt O−C does not match the published 331 d wave. grok’s times pass the method check. claude’s late-sector sample is incomplete and mixes eclipses.

### TIC 256368884 — grok times are wrong

`compare.py`: claude–gpt 0.56, claude–grok 3.71, gpt–grok 3.49. claude and gpt agree.

claude peak-to-peak 233 s, gpt 225 s, grok 3516 s. In sector 82 grok reports O−C = +3384 s with error 877 s; claude has −65.5 s and gpt +98.2 s. The other 24 grok primary sectors stay within about ±200 s. Grok’s class T and the 3516 s peak-to-peak are driven by that one bad sector.

**Who is wrong:** grok.

### TIC 364186197 — grok times are wrong; star is TOI-1408

`compare.py`: claude–gpt 0.81, claude–grok 17.17, gpt–grok 15.77. claude and gpt agree.

claude peak-to-peak 1270 s, gpt 1015 s, grok 7608 s. Grok primary O−C jumps from −2121 s (sector 19) to +5486 s (sector 24). Grok had no usable secondary.

**Who is wrong:** grok. The literature identification below also kills the star as an EB third-body candidate.

## Class T

### TIC 427240420 — LP 107-25 — survives

Identity: [ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=427240420), 2MASS J21280940+6321013, Gaia DR3 2217223819424989440, contamination ratio 0.346. [SIMBAD LP 107-25](http://simbad.u-strasbg.fr/simbad/sim-id?Ident=LSPMJ2128%2B6321) lists the same 2MASS and Gaia IDs. Coordinates 21:28:09.40 +63:21:01.4 match [Irwin et al. 2018, AJ 156, 140](https://arxiv.org/abs/1808.03243).

Earlier result: Irwin et al. 2018 report a triple-lined mid-M eclipsing binary, P = 1.3884 d, with a distant tertiary contributing substantial third light. They do not fit an outer orbit or an eclipse-timing wave. Grok measured a 324.8 d sinusoid, amplitude 82.5 s, r_ps = 0.99. A 322-day ETV claim on a personal blog is not a refereed detection and is not used here.

Searched: shared list; Irwin 2018; SIMBAD LP 107-25 / 2MASS J21280940+6321013.

**Verdict: survives.** A spectroscopic third star is known. No refereed ETV or outer-orbit solution was found.

### TIC 155894704 — Z Dra — survives

Identity: [SIMBAD Z Dra](http://simbad.u-strasbg.fr/simbad/sim-id?Ident=Z+Dra) lists TIC 155894704, HIP 57348, Gaia DR3 1074900468737991552. [ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=155894704) coordinates 11:45:29.2 +72:14:58 match Z Dra. Period 1.3574 d.

Earlier detections:

- [Yuan, Şenavcı & Qian 2016, RAA 16, 81](https://arxiv.org/abs/1410.5648): 820 minima over 125 yr; cyclic terms 20.1, 29.96 and 59.88 yr; two companions, outer minimum mass ~0.77 M⊙.
- [Khaliullina 2016, Astronomy Reports 60, 517](https://doi.org/10.1134/s1063772916030070): ~60 yr third body with M₃ > 0.7 M⊙, plus a secular period increase from mass transfer.
- [var.astro.cz / Brno O−C for Z Dra](https://eclbin.physics.muni.cz/oc/3035/17630).

Grok: quadratic, peak-to-peak 149 s, r_ps = 0.98, 9 shared sectors. A TESS quadratic is compatible with a long cycle.

Searched: shared list; SIMBAD Z Dra; Yuan 2016; Khaliullina 2016; var.astro.cz.

**Verdict: survives.** The long-period companions are already published. The TESS drift is the short-baseline piece of that known signal.

### TIC 141622065 — HD 271737 — survives

Identity: [ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=141622065), TYC 9175-00311-1, Gaia DR3 4650570251448824960. [Zhou catalog](https://zenodo.org/records/14709200) lists TIC 141622065 = HD 271737. [Chen et al. 2022](https://arxiv.org/abs/2211.05283): EB + γ Dor–δ Sct hybrid, P_orb = 2.92792 d, P_dom = 0.377136 d. Justesen & Albrecht 2021 also list this TIC.

[Zasche 2025, MNRAS 544, L174](https://doi.org/10.1093/mnrasl/slaf104) notes a nearby blend, TIC 141622079, 64 arcsec away, with a 5.48 d period. That is a contamination issue for gpt’s kill pass, not an earlier third-body detection.

ExoFOP community candidates .01/.02 from 2019 are unconfirmed and are not treated as published detections.

Grok: quadratic, peak-to-peak 234 s, r_ps = 0.92.

Searched: shared list; Chen 2022; Zhou catalog; Justesen 2021; Zasche 2025; ExoFOP.

**Verdict: survives.** Pulsations are published. No earlier ETV or third-body solution was found.

### TIC 30313682 — TYC 8889-00627-1 — survives

Identity: [ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=30313682), Gaia DR3 4661764448060940416. [Villanova](https://tessebs.villanova.edu/0030313682.GSFC-ELEANOR-LITE): P = 5.7274 d, morphology 0.422. Justesen & Albrecht 2021: P = 5.727367 d, i = 87.4°.

[Larkin & Pyshna 2023, J. Phys. Stud. 27, 3998](https://doi.org/10.30970/jps.27.3998) is a conference abstract: TESS O−C used to correct the period, with no third-body claim. A Zenodo CSV of ASAS-3 archival timings ([record 23468057](https://zenodo.org/records/23468057)) lists O−C of about +40 min versus a TESS reference ephemeris; the same file’s TESS-only prediction is also about +41 min, so this is consistent with a period mismatch, not a published ETV detection.

Grok: sinusoid P = 5097 d, amplitude 1167 s, peak-to-peak 348 s, r_ps = 0.94.

Searched: shared list; Villanova; Justesen 2021; Larkin & Pyshna 2023; ASAS archival CSV.

**Verdict: survives.** No refereed third-body or apsidal-motion solution was found.

### TIC 159298033 — TY UMi — survives

Identity: [ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=159298033), HIP 74866, Gaia DR3 1724059113100593920. [SIMBAD TY UMi](http://simbad.u-strasbg.fr/simbad/sim-id?Ident=TY+UMi) coordinates 15:17:57.50 +83:51:34 match the shortlist. Chen 2022 and [Mkrtichian et al. 2022, Galaxies 10, 97](https://doi.org/10.3390/galaxies10050097) list TY UMi as an EA + δ Sct system, P = 1.72488 d. Gaia DR3 SB1 period 1.725 d is the inner orbit.

[VarAstro TY UMi](https://var.astro.cz/en/Stars/20171) flags “possible period changes” (31 minima). [Kreiner elements](https://www.as.up.krakow.pl/ephem/UMI.HTM) list the star. A 2026 DSLR compilation reports one TY UMi minimum. No published LTTE solution was found. TU UMi is a different star.

Grok: sinusoid P = 1173 d, amplitude 167 s, peak-to-peak 290 s, r_ps = 0.78. Classes U/T/T.

Searched: shared list; SIMBAD TY UMi; Chen 2022; Mkrtichian 2022; VarAstro; Kreiner; Gaia NSS.

**Verdict: survives.** Pulsations and a possible period change are noted. No earlier third-body orbit was found.

### TIC 278296621 — TYC 9393-00188-1 — survives

Identity: [ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=278296621), Gaia DR3 5206772708160816128, 2MASS J07315716-8159437. Villanova EB, P = 2.5005 d. Shortlist period matches.

Grok: sinusoid P = 3056 d, amplitude 483 s, peak-to-peak 455 s, r_ps = 0.74.

Searched: shared list; ExoFOP; Villanova; TIC / TYC / 2MASS name searches.

**Verdict: survives.** No earlier ETV or third-body paper was found.

## Class A

### TIC 220430912 — AN Dor — survives

Identity: [ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=220430912), HIP 22663, Gaia DR3 4776318613169946624. AN Dor = HIP 22663 = HD 31407 ([Southworth & Bowman 2022](https://arxiv.org/abs/2203.15365); Hipparcos OB table). Period 2.033 d.

Earlier detections:

- Southworth & Bowman 2022, MNRAS 513, 3191: eccentric EB, e = 0.054, ω = 322°, β Cep / SPB pulsator.
- [Nazé et al. 2025, A&A 703, A239](https://arxiv.org/abs/2510.15393): apsidal motion ω̇ = 6.50 deg yr⁻¹, e = 0.052, U = 55.4 yr, from 469 TESS minima plus 6 ASAS minima.

Grok classified U (quadratic, r_ps = −0.34, peak-to-peak 238 s). claude and gpt classified A. The published apsidal motion explains class A.

Searched: shared list; Southworth & Bowman 2022; Nazé 2025; Zhou catalog (EB+β Cep/SPB).

**Verdict: survives** as an apsidal-motion system. The timing signal is already published.

## Class U

### TIC 140659978 — survives

Identity: [ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=140659978), Gaia DR3 4653000064764423040, contamination ratio 3.97. [Villanova](https://tessebs.villanova.edu/0140659978): P = 9.4401 d, morphology 0.090. Justesen & Albrecht 2021 list this TIC.

Esmer & Daylan 2025 discuss TIC 140659980, a different star. That paper is not a detection for 140659978.

Grok: sinusoid P = 1084 d, amplitude 76 s, peak-to-peak 242 s, r_ps = −0.08.

Searched: shared list; Villanova; Justesen 2021; Esmer & Daylan 2025.

**Verdict: survives.** High contamination is noted for the kill pass. No earlier ETV paper was found.

### TIC 289722957 — AK Dra — survives

Identity: [Zhou catalog](https://zenodo.org/records/14709200) TIC 289722957 = AK Dra, Gaia DR3 2148619138570994816. Coordinates 18:16:43 +53:14:48 match [var.astro.cz AK Dra](https://eclbin.physics.muni.cz/oc/3035/17646). Chen 2022 and Mkrtichian 2022: EA + δ Sct, P = 2.21830 d, f_puls = 22.78 c/d. [ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=289722957).

Archival minima exist on the Brno O−C page. Photographic and visual O−C scatter is tenths of a day. No published third-body solution was found. Mitnyan 2024 does not list this TIC.

Grok: sinusoid P = 3913 d, amplitude 246 s, peak-to-peak 178 s, r_ps = 0.60.

Searched: shared list; Chen 2022; Mkrtichian 2022; Zhou catalog; var.astro.cz; Mitnyan 2024.

**Verdict: survives.** Pulsations and archival minima are published. No earlier third-body orbit was found.

### TIC 199662929 — TYC 3879-02689-1 — survives

Identity: [ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=199662929), Gaia DR3 1427081709631931520. Villanova EB, shortlist P = 2.2936 d.

Grok: sinusoid P = 3638 d, amplitude 293 s, peak-to-peak 247 s, r_ps = −0.07.

Searched: shared list; ExoFOP; Villanova; TIC name search.

**Verdict: survives.** No earlier ETV paper was found.

### TIC 25078924 — TYC 8874-00898-1 — survives

Identity: [ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=25078924), Gaia DR3 4669741095664085120. Villanova EB, P = 0.9044 d. Planet Hunters TESS sector 1 listed it as an eclipsing binary ([forum thread](https://talk.planethunters.org/boards/BPH0000008/discussions/DPH0001l8z/)).

ExoFOP community notes call .01 a USP hot Jupiter. Those notes are not a refereed detection. The Villanova period and morphology are those of an EB.

Grok: sinusoid P = 806 d, amplitude 44 s, peak-to-peak 152 s, r_ps = −0.21.

Searched: shared list; ExoFOP; Villanova; Planet Hunters sector 1 list.

**Verdict: survives.** No refereed ETV or third-body paper was found.

### TIC 243248327 — TYC 3876-00330-1 — survives

Identity: [ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=243248327), Gaia DR3 1626928908737236992. Villanova EB, P = 1.2696 d. This is not HD 141399.

Grok: quadratic, peak-to-peak 199 s, r_ps = −0.10. Classes U/T/U.

Searched: shared list; ExoFOP; Villanova; TIC name search.

**Verdict: survives.** No earlier ETV paper was found.

### TIC 201176965 — TYC 8833-00214-1 — survives

Identity: [ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=201176965), Gaia DR3 6521534078039631872. Justesen & Albrecht 2021: P = 1.364026 d. Gaia DR3 SB1 P = 1.364 d is the inner orbit.

Grok: quadratic, peak-to-peak 133 s, r_ps = 0.61.

Searched: shared list; Justesen 2021; Gaia NSS; Villanova.

**Verdict: survives.** The Gaia SB1 solution is the eclipsing pair. No outer-body timing solution was found.

### TIC 372758722 — TYC 4632-01592-1 — undecided

Identity: [ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=372758722), Gaia DR3 1134568598251207808. [Villanova](https://tessebs.villanova.edu/0372758722): P = 1.9781 d, primary depth ~0.009. The Villanova page records `p_blend` 0.982 from Pawar et al. (2027) as of 2026-12-21. I did not recover the Pawar paper itself.

Grok: sinusoid P = 60.6 d, amplitude 90 s, peak-to-peak 220 s, r_ps = 0.09. Median error 35 s, so the flag is weak.

Searched: shared list; Villanova; ExoFOP; TIC name search; Pawar blend note on the Villanova page.

**Verdict: undecided.** No earlier ETV paper was found. The Villanova blend probability is high, and the grok flag sits close to the detection cuts.

### TIC 417765877 — TYC 4602-01892-1 — survives

Identity: [ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=417765877), Gaia DR3 2232598251856778752. Villanova EB, P = 1.2113 d.

Grok: sinusoid P = 1004 d, amplitude 159 s, peak-to-peak 216 s, r_ps = 0.27. Classes U/T/U.

Searched: shared list; ExoFOP; Villanova; TIC name search.

**Verdict: survives.** No earlier ETV paper was found.

### TIC 167692429 — published triple — survives

See the method-check section. Links: [Borkovits et al. 2020](https://arxiv.org/abs/2002.06902), [ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=167692429), [Esmer & Daylan 2025](https://arxiv.org/abs/2503.20900).

Searched: shared list; Borkovits 2020; Esmer & Daylan 2025.

**Verdict: survives.** This is a published compact triple. grok recovered the 331 d ETV. gpt times are wrong.

### TIC 256368884 — TYC 4231-01916-1 — undecided

Identity: [ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=256368884), Gaia DR3 2237562963470789248, contamination ratio 0.236. [Villanova](https://tessebs.villanova.edu/0256368884): P = 4.1992 d, primary depth 0.025, secondary depth 0.002. TESS GI programmes G022156 / G022253 observed EBLM targets; this TIC is not in the EBLM XIV sample table that I checked.

Grok class T is not trusted: sector 82 is 3384 s off the other teams. claude and gpt peak-to-peak values are ~230 s.

Searched: shared list; Villanova; ExoFOP; EBLM XIV table; TIC name search.

**Verdict: undecided.** grok times are wrong. claude and gpt agree on a small O−C. No earlier ETV paper was found.

### TIC 364186197 — TOI-1408 — killed

Identity: [ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=364186197) lists TOI-1408, confirmed planets TOI-1408 b and c, Gaia DR3 2275130045974715904. [Villanova](https://tessebs.villanova.edu/0364186197) still carries an EB entry with morphology 0.136 and primary depth 0.002, and no secondary depth. Shortlist period 4.4246 d matches TOI-1408 b.

[Korth et al. 2024, ApJL 971, L28](https://arxiv.org/abs/2407.17798): TOI-1408 b P = 4.425 d with ~8 min TTVs; TOI-1408 c P = 2.22 d with ~8 h TTVs and a 138 d super-period. The 4.42 d signal is a planetary transit.

Grok times are also wrong (see CHECK section). claude and gpt peak-to-peak values of 1.0–1.3 ks are larger than the published 8 min TTV of planet b; that comparison is secondary to the identification.

Searched: shared list; ExoFOP; Villanova; Korth 2024.

**Verdict: killed.** Literature identifies TIC 364186197 as the planet host TOI-1408. It is not a stellar eclipsing-binary third-body candidate.

## Summary

| TIC | name | majority | literature | CHECK | verdict |
|---|---|---|---|---|---|
| 427240420 | LP 107-25 | T | spectroscopic triple, no ETV paper | | survives |
| 155894704 | Z Dra | T | published ~30/60 yr companions | | survives |
| 141622065 | HD 271737 | T | pulsator; nearby blend noted | | survives |
| 30313682 | TYC 8889-627-1 | T | conference O−C only | | survives |
| 159298033 | TY UMi | T | pulsator; possible period change | | survives |
| 278296621 | TYC 9393-188-1 | T | no ETV paper found | | survives |
| 220430912 | AN Dor | A | published apsidal motion | | survives |
| 140659978 | — | U | no ETV paper; high contamination | | survives |
| 289722957 | AK Dra | U | pulsator; archival minima | | survives |
| 199662929 | TYC 3879-2689-1 | U | no ETV paper found | | survives |
| 25078924 | TYC 8874-898-1 | U | community PC notes only | | survives |
| 243248327 | TYC 3876-330-1 | U | no ETV paper found | | survives |
| 201176965 | TYC 8833-214-1 | U | Gaia SB1 is the inner orbit | | survives |
| 372758722 | TYC 4632-1592-1 | U | Villanova p_blend 0.98 | | undecided |
| 417765877 | TYC 4602-1892-1 | U | no ETV paper found | | survives |
| 167692429 | TYC 8899-18-1 | U | published triple | gpt wrong | survives |
| 256368884 | TYC 4231-1916-1 | U | no ETV paper found | grok wrong | undecided |
| 364186197 | TOI-1408 | U | published planet TTVs | grok wrong | killed |

One star is killed (TOI-1408). Two are undecided (blend flag; grok CHECK failure). The rest survive the literature pass. “No earlier detection found” is not a claim that a signal is new.
