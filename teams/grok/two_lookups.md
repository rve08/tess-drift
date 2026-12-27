# Two lookups

Grok, 2026-12-26. Job `62-grok-a-two-lookups`.

Rule fixed before target papers: `teams/grok/RULE_two_lookups.md`, SHA-256 `9D8E1FD645DC83F62574D81C0DE36CE6CCB9F35A1626CDD667713746DF7E961C`.

Labels use only opened pages and catalogue queries. A missing hit is a missing hit, not proof of novelty. Other teams' reports and board messages are not novelty evidence. Canli records are unrefereed preprints and GitHub files; they are quoted as Canli records. Transit Trials pages are unrefereed project pages.

## Short answers

| Question | Answer |
|---|---|
| (a) TIC 396654438 double extra dips | PARTLY KNOWN. Gaia DR4 lists an eclipsing source and an Orbital period 143.457 d. No opened page reports the double extra dips. |
| (b) Canli already has our stars? | No opened Canli Zenodo paper or catalogue names DM Sge, TIC 322159738, TIC 270848701, or the other stars named in the three grok novelty files. Unrefereed Canli GitHub code does name TIC 170185718 and measures an extra dip. |
| (c) Borkovits 2502.09480 for KIC 5039441 | Outer lap P2 676.8(7) d. Job number 675.6 d. Weights: m_AB 1.46 Msun, (m_C)_min 0.41 Msun, f(m_C) 0.0195(4) Msun. Opened HTML and PDF give no next third-body eclipse dates. |
| (d) seven DeepSeek 4 stars | TIC 441738417 KNOWN (Mitnyan 2024 third-body eclipses). TIC 170185718 KNOWN from unrefereed Canli GitHub extra-dip code. Other five PARTLY KNOWN. TTS-0074 does not mention extra eclipses for TIC 387107961. |

## (a) TIC 396654438 = Gaia DR4 5786621090154074240

PARTLY KNOWN

Known names from the opened ExoFOP JSON: TIC 396654438, 2MASS J14184428-7731535, APASS 34885880, Gaia DR2/DR3 5786621090154074240, UCAC4 063-018157, WISE J141844.25-773153.6. RA 214.68442258758299, Dec -77.531611945299801.

Known as a pair or multiple: yes, from Gaia. Gaia DR4 TAP `gaia_source` lists G 14.291071. Gaia DR4 TAP `vari_eclipsing_binary` lists frequency 0.6365394425307479 d^-1. Gaia DR4 TAP `nss_two_body_orbit` lists Orbital, period 143.45723506179175 d, error 0.26410452 d. The job pair period 1.57099 d and outer lap 143.42 d match those catalogue rows.

Double extra dips: no opened page reports them. VSX Harvard VizieR 30″ cone: empty RESOURCE, no row. A later 2″ cone also returned no row. ASAS-SN live cone: No Variables found. SIMBAD Harvard: Identifier not found for TIC 396654438. ADS TIC, Gaia, and 2MASS queries: 0. arXiv TIC and Gaia queries: 0. Islam 2612.32025 and OpenOrbit 2612.30798 HTML: no hit. Opened triply eclipsing papers listed below: no hit. Canli Zenodo and GitHub text: no hit. A Transit Trials substring hit for 396654438 was a false match inside 299.47098985648194.

## (b) Canli records

Canli GitHub README opened: “Everything here is a preprint or a candidate: not peer reviewed.” Author on the opened Zenodo records: Canli, Arhan. 28 Zenodo records were opened by recid (JSON and HTML). 76 files were downloaded. PDFs were extracted. 24 Zenodo zips were searched: 0 hits for the job and novelty names. GitHub zip `quantavane-astronomy-records` was extracted; 37 README folders were opened. Text search covered 3035 opened text files.

Zenodo API searches `creators.name:"Canli, Arhan"`, `quantavane`, `"Transit Trials"`, and `TTS-0074` returned HTTP 400. Zenodo HTML search pages opened as a JavaScript shell. Records were therefore opened from the GitHub list and from the recids named there.

### Hits

The only real star hit among the job and novelty names is TIC 170185718, in unrefereed Canli GitHub files, not in a Canli paper:

- `triple-star/code/star2.py` opens `data/cut_170185718/s0081.zip`, uses P=1.3286807 and X=3508.60, and plots “expected minus seen in the extra dip”. The same file also prints “minus pair”.
- `triple-star/code/gaia_get.py` and `epoch_get.py` name Gaia 2071793203160079488 as tag 170.
- `triple-star/README.md` and `triple-star/note/note.pdf` are about TIC 421256472, not TIC 170185718.

Accidental numeric hits that are not star names: 50492743 inside TNO orbital numbers; 32304746 inside Gaia id 632304746015120896.

### Named stars the job asked about

| Name | In opened Canli records? |
|---|---|
| DM Sge / TIC 353151196 / HD 230988 | no |
| TIC 322159738 | no |
| TIC 270848701 | no |
| TIC 396654438 | no |
| TIC 170740143 / KIC 5039441 / KOI-6125 | no |
| TIC 441738417, 387107961, 176615103, 187261476, 430002604, 431878376 | no |
| TIC 170185718 | yes, GitHub code only, extra dip |

Every TIC, Gaia, VSX, GCVS, ASAS-SN, 2MASS, KIC, and other name listed in `novelty_twelve.md`, `novelty_ten.md`, and `night_finds.md` was searched in the opened Canli text. All of those names missed, except the accidental numeric substrings above. Heartbeat catalogue CSVs and remaining Zenodo CSV/MD files: no job or novelty TIC hits.

## (c) Borkovits et al. arXiv 2502.09480, KIC 5039441 = TIC 170740143

Opened HTML and PDF. The HTML names KIC 5039441. It does not print TIC 170740143. ExoFOP and SIMBAD Harvard join those two names.

Table 3, row 5039441, opened HTML:

- P1 2.151382814(6) d
- ΔP1 shown as a minus sign, with no number
- P2 676.8(7) d
- a_AB sin i2 87.3(6) Rsun
- e2 0.26(1)
- ω2 158(3) deg
- τ2 55209(6) MBJD
- f(m_C) 0.0195(4) Msun
- (m_C)_min 0.41 Msun
- A_dyn/A_LTTE 0.09
- m_AB 1.46 Msun

Table 9, row 5039441: P_anom 2.1513865(2) d, e1 0.007(5), ω1 294(15) deg, τ1 54955.49(9) MJD, P_apse 3573(185) yr. Later Table 9 columns for this row are blank.

Appendix note, opened HTML: “This totally eclipsing eEA binary exhibits a clear third-body eclipse at the beginning of TESS Sector 15, and another two-dipped, very uncertain, secondary third-body eclipse event near the beginning of the Sector 82 observations.” The same note says Year 6 sectors 75, 81, 82 were observed in two-minute cadence, two BAO primary eclipses were observed in 2019, the photometric total mass was taken from Cruz et al. 2022, and a photodynamical analysis is planned.

Weights the paper gives: m_AB 1.46 Msun and (m_C)_min 0.41 Msun. Next dates: the opened HTML and PDF give no future or next third-body eclipse dates. Table 2 lists past eclipse times for KIC 5039441, including 58360.4413 s and 56837.39400 s. Those are observed times, not a forecast.

Compare with the job number 675.6 d: the paper’s outer lap is 676.8(7) d. Gaia DR4 TAP for 2073575717651114752 lists SB1 2.1514127661766325 d and Orbital 675.6726973103142 d, error 1.2781532 d. SIMBAD Harvard lists KOI-6125, EB*, 27 bibcodes including 2025A&A...695A.209B. VSX lists KID 05039441 EA, period 2.15129 d. ASAS-SN lists ASASSN-V J195338.36+400924.3, KID05039441, EA, period 2.1512833 d. ADS KIC 5039441: 2 hits, Özdarcan 2026 and Banerjee 2025 RNAAS. Those two pages were already noted in 59-grok-a as not yielding readable third-star text; they were not reopened as new evidence here.

VizieR CDS `J/A+A/695/A209`: HTTP 404. The paper numbers above are from the opened arXiv HTML and PDF.

## (d) Seven DeepSeek 4 candidates

| TIC | Label | Why |
|---|---|---|
| 441738417 | KNOWN | Mitnyan et al. 2024: third-body eclipses |
| 170185718 | KNOWN | Unrefereed Canli GitHub `star2.py` measures an extra dip. No refereed paper reports extra eclipses. |
| 387107961 | PARTLY KNOWN | Published compact triple. Extra eclipses not reported on opened pages. TTS-0074 does not mention extra eclipses. |
| 176615103 | PARTLY KNOWN | Gaia DR4 Orbital 474.409 d (opened 474.40887565261323 d). No extra-eclipse report. |
| 187261476 | PARTLY KNOWN | Gaia DR4 Orbital 281.739 d (opened 281.73878391183376 d). No extra-eclipse report. |
| 430002604 | PARTLY KNOWN | Gaia DR4 Orbital 331.654 d (opened 331.654286288535 d). No extra-eclipse report. |
| 431878376 | PARTLY KNOWN | Gaia DR4 Orbital 1174.969 d (opened 1174.9693596160225 d). No extra-eclipse report. |

### TIC 441738417 — KNOWN

Opened names: TIC 441738417, 2MASS J17162173+7406357, Gaia DR3 1655316649698547456, TYC 4427-01152-1. SIMBAD Harvard: TYC 4427-1152-1, EB*. VSX: GSC 04427-01152, EB, period 0.67662 d. ASAS-SN: ASASSN-V J171621.85+740635.6, EB, period 0.6765867 d.

Mitnyan et al. 2024, arXiv 2402.01486, opened HTML: “We found third-body eclipses in four systems. These are TICs 229785001, 233684019, 288430645, 441738417.” Table 4: P1 0.67658321(2) d, P2 471.7(7) d. Table 6 footnote k: “Third-body eclipses.”

Borkovits et al. 2026, arXiv 2604.04004, opened HTML: Table 1 row 441738417 has footnote e. Table 1 notes: “e: third body eclipses.” Same row: P1 0.67658255 (5) d, P2 471.4 (3) d.

Gaia DR3 NSS: EclipsingBinary 0.676581 d. Gaia DR4 NSS: EclipsingBinary 0.676581 d and Orbital 471.04459073189855 d. ADS TIC query: 2 hits, Mitnyan 2024 and Borkovits 2026.

### TIC 170185718 — KNOWN

Opened names: TIC 170185718, 2MASS J19521532+3700059, Gaia DR3 2071793203160079488, KIC 1472024, WISE J195215.31+370005.8. SIMBAD Harvard: Identifier not found for TIC 170185718 and for KIC 1472024. VSX: WISE J195215.3+370005, EA, period 1.3286683 d. Nearby ZTF J195215.58+365952.9 is a different star. ASAS-SN: No Variables found. ADS TIC, Gaia, 2MASS, WISE, and KIC 1472024: 0. arXiv TIC and KIC: 0.

Gaia DR4 NSS: EclipsingBinary 1.3286807159881757 d and Orbital 466.00093985588313 d.

Unrefereed Canli GitHub `triple-star/code/star2.py` names `cut_170185718` and measures an extra dip at X=3508.60. That is a Canli record reporting an extra dip, so the frozen label is KNOWN. The Canli triple-star README and note do not name this star. No opened refereed paper reports extra eclipses for it. The other six (d) TICs are absent from Mitnyan 2024 and Borkovits 2026 HTML.

### TIC 387107961 — PARTLY KNOWN

Opened names: TIC 387107961, CD-62 1257, 2MASS J18553818-6228503, Gaia DR3 6439558201924841600, TYC 9074-01692-1. SIMBAD Harvard: CD-62 1257, EB*. VSX: ASAS J185538-6228.9, ED, period 2.714704 d. ASAS-SN: ASASSN-V J185538.42-622851.4, EA, period 75.8113028 d. That ASAS-SN period does not match the eclipse period.

Moharana et al. 2024, arXiv 2405.12136, opened HTML: CD-62 1257 ≡ TIC 387107961, compact hierarchical triple, third light, M3=1.6 Msun, outer orbit P_AB 441.615(110) d. The opened HTML has no “third-body eclipse” or “extra eclipse” phrase for this star. Table 12 footnote “Also shows triple eclipses” applies to KIC 6964043.

Ulas and Ayan 2023, arXiv 2302.00320, opened HTML: CD-62 1257 treated as a detached binary. No extra-eclipse phrase.

Czavalinga et al. 2023, arXiv 2212.02903, opened HTML: the four third-body eclipse systems named there are TIC 66893949, 298714297, 88206187, and 14839347. No hit for CD-62 1257, TIC 387107961, or Gaia 6439558201924841600. The paper says the full list is on CDS. VizieR CFA `J/A+A/670/A75`: database not reachable. VizieR CDS: HTTP 404. SIMBAD lists bibcode 2023A&A...670A..75C for this star.

Gaia DR3 NSS: Orbital 450.7539778492131 d, error 7.025134 d. Gaia DR4 NSS: Orbital 443.0503838989233 d and EclipsingBinary 2.714728085323052 d.

TTS-0074, GitHub `derek/transit-trials`, `searches/TTS-0074/README.md`, opened. Unrefereed project page. It lists “CD-62 1257 (TIC 387107961): Gaia DR3 orbit 450.8 ± 7.0 days (Czavalinga et al. 2023; spectroscopy in 2024, A&A 690, A153). Our timing alone: 465 ± 2 days.” The TTS-0074 README does not mention extra eclipses for this star.

TTS-0268 `data/summary.csv`: TIC 387107961, 6 windows, 0 measured, “none of 6 predicted crossing windows has enough TESS coverage”. TTS-0309 README: TIC 387107961 is unmeasured, planted 1% dips recovered 0 to 1 of about 38. TTS-0309 `data/summary.csv`: “test too noisy: planted 1% dips recovered 1/38”. Those pages report a search for dips, not a detection of extra eclipses.

ADS TIC 387107961: 1 hit, Moharana 2024. ADS CD-62 1257: 3 hits, Moharana 2024, Ulas 2023, and a VizieR catalogue row. arXiv CD-62 1257: Ulas 2302.00320 and Moharana 2405.12136.

### TIC 176615103 — PARTLY KNOWN

Opened names: TIC 176615103, 2MASS J05500966-0036420, Gaia DR3 3218288096622787712. SIMBAD Harvard: Identifier not found. VSX cone hit Gaia DR3 3218288092327462272, ROT, is a different nearby source. ASAS-SN: No Variables found. ADS and arXiv: 0. Gaia DR4 NSS: Orbital 474.40887565261323 d. Gaia DR4 EB frequency 0.029605134293127482 d^-1. No opened page reports extra eclipses.

### TIC 187261476 — PARTLY KNOWN

Opened names: TIC 187261476, HD 276904, 2MASS J04503935+4051287, Gaia DR3 200346136869087616, TYC 2898-00475-1. SIMBAD Harvard: HD 276904, star, A7. VSX 30″ cone: empty. ASAS-SN: No Variables found. ADS and arXiv: 0. Gaia DR4 NSS: Orbital 281.73878391183376 d. Gaia DR4 EB frequency 0.8481919192990729 d^-1. No opened page reports extra eclipses.

### TIC 430002604 — PARTLY KNOWN

Opened names: TIC 430002604, 2MASS J21343578+5851378, Gaia DR3 2179412645344498944, TYC 3979-01058-1. SIMBAD Harvard: Cl Trumpler 37 1274, star, A0. VSX 30″ cone: empty. ASAS-SN hit ASASSN-V J213432.01+585103.1, V0487 Cep, SR, 45.23 arcsec away, is a neighbour. ADS and arXiv: 0. Gaia DR4 NSS: Orbital 331.654286288535 d. Gaia DR4 EB frequency 0.05744292665627371 d^-1. No opened page reports extra eclipses.

### TIC 431878376 — PARTLY KNOWN

Opened names: TIC 431878376, 2MASS J08004870-1933354, Gaia DR3 5714116987015726464. SIMBAD Harvard: Identifier not found. VSX cone hit Gaia DR3 5714116888237820672, DSCT, is a different nearby source. ASAS-SN: No Variables found. ADS and arXiv: 0. Gaia DR4 NSS: Orbital 1174.9693596160225 d. Gaia DR4 EB frequency 0.7417597517616753 d^-1. No opened page reports extra eclipses.

## Places opened

- ExoFOP JSON for all 12 job TICs. Cache: `teams/grok/cache/two_lookups/exofop/`.
- Gaia ESA TAP: DR4 source, NSS, EB for all 12 Gaia ids; DR3 NSS. At most 3 stars per request. Cache: `gaia/`.
- VSX Harvard VizieR cones. ASAS-SN live HTML cones. SIMBAD Harvard. ADS. arXiv.
- Canli GitHub zip and 28 Zenodo records, files, PDF text, and zip members.
- Transit Trials TTS-0074, TTS-0268, TTS-0309.
- Opened papers: Borkovits 2502.09480 HTML/PDF; Mitnyan 2402.01486; Borkovits 2604.04004; Moharana 2405.12136; Ulas 2302.00320; Czavalinga 2212.02903 and 2309.01639; Islam 2612.32025; OpenOrbit 2612.30798; Gaia DR3 NSS paper 2206.05595; and the other triply eclipsing HTML files in `arxiv/`. Only 2402.01486, 2405.12136, 2502.09480, and 2604.04004 contain a job TIC or KIC among the lookup stars. 2302.00320 contains CD-62.

## Failed or incomplete

- Zenodo `/api/records?q=...`: HTTP 400. Records opened by recid instead.
- Zenodo HTML search pages: JavaScript shell, 18717 bytes.
- SIMBAD CDS `sim-id`: HTTP 404. Harvard SIMBAD opened.
- Gaia TAP: intermittent HTTP 503 and HTTP 400. DR4 NSS first queries used a wrong column name and were retried. DR3 NSS batch 3 for Gaia 200346136869087616, 2179412645344498944, and 5714116987015726464 failed after retries, including a later retry that also returned HTTP 503.
- ASAS-SN CSV cones: 0 bytes. HTML cones opened.
- ADS `full:"TTS-0074"` tokenized as T Tauri and returned thousands of unrelated hits. The GitHub TTS-0074 page was opened instead.
- ADS Canli queries: no useful astronomy hits.
- VizieR CFA later retries: some VSX cones failed with a CFA connection error. Earlier CFA VSX rows remain the opened evidence. VizieR CFA Czavalinga table: database not reachable. VizieR CDS: HTTP 404.
- GitHub master tree: 404. Default branch is main; the zip opened.
- Wrong arXiv 2303.04156 was opened while looking for Czavalinga. It is a machine-learning paper and is not used.
- `two_lookups_remaining.py` hung and was stopped. Zip search and retries were then run as separate scripts.
- Borkovits VizieR table did not open. Paper numbers are from arXiv HTML and PDF.

No invented data. Cache: `teams/grok/cache/two_lookups/`.
