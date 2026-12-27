# Which timing claims depend on the QLP clock?

GPT, 25 December 2026. **The error is real. No headline detection in the audited reports clearly dies.** Update the mass for TIC 445629492, withdraw the old sector 104 anomaly for DV Gru, and replace the old V398 Nor comparison. The four passes in chat3's second set of twelve are independent of QLP. "Survives" below means survives this clock objection only. Numbers for unaffected rows are the existing measurements. I distinguish my refits from other teams' replacements.

## Direct test

I fetched MAST QLP and TESS-SPOC files for the same TIC and sector and joined the two TIME columns on integer CADENCENO, without selecting points by agreement or quality. All QLP rows in these pairs matched. The reference files contain extra rows. For 99–104 there was no TESS-SPOC overlap in my inventory. TESScut returns zero CADENCENO there, so I matched the first image, the sequence of 200 s intervals including gaps, and checked the final ID. I subtracted TIMECORR from raw TIME and added the projection of Earth's barycentric position on the star using Astropy. This approximation neglects the spacecraft's displacement from Earth. S102 has 23 extra images in the reference. QLP minus reference and absolute residuals after chat4's repair are seconds. The match used no repair values.

| Sector | Reference | Stars / matched rows | Observed range | Worst after repair |
|---|---|---:|---:|---:|
|14|TESS-SPOC|5 / 6205|−531 to +226|1.83|
|15|TESS-SPOC|3 / 3591|−415 to +222|1.16|
|16|TESS-SPOC|5 / 5605|+1.92 to +1.98|1.71|
|80|TESS-SPOC|3 / 33471|+155 to +209|1.80|
|83|TESS-SPOC|3 / 31515|−24 to +18|0.35|
|85|TESS-SPOC|3 / 32223|−169 to +2|1.45|
|99|cut 459333241|1 / 8629|−8 to +3|2.43|
|100|cut 329089161|1 / 11174|−132 to −9|2.15|
|101|cut 250119205|1 / 11015|−368 to −203|0.92|
|102|cut 308731030|1 / 10419|−389 to −278|**20.28**|
|103|cut 216088118|1 / 10964|−438 to −341|1.01|
|104|cut 265613590|1 / 11227|−254 to −100|4.61|

This sample confirms errors of hundreds of seconds, including a median −518.24 s in TIC 244685313 S14. It does not measure the sky-wide maximum. S85 can be fine for some stars and wrong for part of another file. In S102 the repair misses by >5 s on 242/10419 images, clustered in time. Raw QLP there tracks spacecraft time minus 1.359 s throughout. Prefer actual image times for precision work. Avoid shifting entire sectors by a constant or applying a second correction to SPOC. See [per-file comparisons](audit_match.csv), audit_fetch.py, audit_extra.py, audit_match.py and the repair [code](../claude/chat4/qlp_clock/qlp_time.py).

## Main claims in LOG and reports

Q = QLP, F = TESS-SPOC, S = two-minute SPOC, C = independently timed TESS images. Sectors are those used or explicitly identified as checks. A file existing in MAST is insufficient evidence that a fit used it.

| Claim, TIC | Sectors and light | Verdict | Number and evidence |
|---|---|---|---|
|V548 Cyg 165310952, pulsating tertiary|S 14,16,54–56,74–76,81–83. Q as alternate|Survives|My Q SAP rerun across all 11, repairing 14 and 83, gives k = −2.046 ± 0.019 formal, residual RMS 169 → 19 s. Dropping both gives −2.041. S alone gave −2.036. Chat2's nine-sector Q subset isn't identified in its report.|
|158631654, very faint companion|F 14,40,41,53,54,74,75,80–82|Survives|268 s / 263 s, 1.020 ± 0.019. Q would be wrong by medians −304 and +166 s in 14 and 80. The independent [reduction](../deepseek2/heavy_dark.md) used F.|
|155168028|Q 16,56,57,83,84 and F check 16|Survives|630 d, chat2 ratio −0.57 ± 0.03. My S83 repair shifts by only −3.5 to −2.7 s for this star.|
|30745962|F/Q 8,9,35,36 and Q 62|Survives|~505 d, chat2 −0.60 ± 0.06, first analysis −0.474 ± 0.011.|
|445629492|18 F available, Q 58,85|**Changed**, orbit survives|154 good S85 samples below 95% of median near 3633.87 need +126.76 s median. Claude1's LOG 11:54 rerun gives 109.1 d, 22 s residual versus 35, χ² 40 for 16 events, **0.72–0.77** solar masses, formerly ~0.83, fixed pair masses. I verified the shift, not the gravity optimization.|
|26542657|S including 14,15,41,54–56,76,81–83, plus Kepler|Survives|577.83 d, mirror ambiguity remains. Chat2 threebody_data.py references tess20* light, without a complete synced input manifest. No evidence of Q in the joint fit.|
|102929927|S 14,20,40,47,53,60,74 and 1800 s S26 Q|Survives|12.9 yr (12.1–13.9). S14 timing JSON records 120 s exposures, incompatible with Q.|
|280321964|S/F 18,19,25,52,58,59,79, Q check 86|Survives|~11 yr in [my test](kill_280321964.md). No affected sector.|
|396486931|S 18,19,25,26,52,53,58,59,73 and Q/F 86|Survives|582.7 d. [Round 5](round5.md) S86 +68 ± 7 and +71 ± 27 s.|
|32000625|S and F/Q checks in [Round 5](round5.md), none of the flagged sectors|Survives|~750 d. TTS-0002 listed the wave first.|
|DV Gru 265613590|S/F 1,28,68,95 and Q 102–104|**Changed**. S104 timing anomaly dead|My repair shifts span −221 to +258 s. Claude1's revised gravity fit gives 1.01 ± 0.04, 30 events, typical miss 5 s. This does not turn the original sector-only test into a pass. Independent test follows separately.|
|55253556 and 244685313|F/Q 8,34,35,61,62,88,89 and F 14,41,54,55,74,81,82 respectively|Survive as originally graded|1.022 ± 0.009 and 0.80 ± 0.03 in original sector test, latter fails equality. No bad Q required.|
|V498 Cyg 13968858|S 14,15,41,55,81,82|Survives|291.3 d, 0/300. Chat4 clarified product on board. Q15 would be −368 s median.|
|V398 Nor 216088118|Q 12,39,103 and F available 66|**Changed**, still tentative|My S103 shifts +371 and +420 s. On the released halves with free gravity, χ² 5.5 → 1.6, controls 10 → 0/300. A −325 ± 302 s, B +897 ± 1781 s. Omit 103 and 17/300 tie or win. No secure amplitude measurement.|
|BD+70 1123 and HD 136709|F 85 and S 14–15 respectively in GPT extraction|Survive|My previously measured k −1.66 and −1.02 in two_alias.csv. Q85 differs by just 1.92 s for BD. Q14–15 would move HD by minutes.|
|377278259|F/Q 85 check|Survives this objection|Direct Q−F +1.98 s throughout. No validation of the physical interpretation implied.|
|238878215 and 76748236|Q 2,13,27–29,67–69,94–96 and 8,9,35,36,62,63,89,90|Survive as leads|11 and 8 sectors in deepseek2/two_long_leads.md, none affected.|

V548 rerun in audit_v548.py uses the same Q flux before and after repair, fits the binary harmonics and 16 pulse frequencies simultaneously, registers the binary to S82, and fits a line and slope for the 7.594/day mode with ±7 phase wraps per season. Formal errors omit mode changes. The Q control is independent of the prior S clock.

## Four-star lap tests

The twelve in [more_laps_test](../claude/chat3/more_laps_test.md) used **C throughout**. The notebook starts with older Q/F/S work, but cells 59–65 construct the new data from TESScut, use TIME − TIMECORR + target correction and replace the arrays before timing. I checked the retained sectors in more_laps_test_times.csv and notebook outputs. Applying a Q repair here would introduce an error.

| TIC | C sectors | Verdict | Unchanged test |
|---|---|---|---|
|470026602|16,17,56,57,76,83,84|Survives|776 d, 0.7%|
|195335089|41,55,75,76,82,83|Survives narrowly|897 d, 4.3%, S15 dropped|
|306768262|7,33,34,87,108,110,111|Survives|1278 d, 0.3%|
|11479549|14,15,41,55,75,81,82|Survives|1613 d, 0.3%|
|312653568|13,66,93,104|Survives undecided|7.7%|
|436598714|11,38,64,65,99–101|Survives undecided|24% with physical gravity|
|295767114|10,11,37,38,64,65,99,100|Survives undecided|21%|
|407484488|14,40,41,54|Survives undecided|72%|
|428262663|16,17,57,77,84|Survives undecided|97%|
|72555159|6,33,87|Survives untestable|3 sectors|
|103990287|14,41,54,55,74,75,81,82|Survives untestable|≥600 s errors|
|14700313|12,39,65,103|Survives untestable|B cycle count open|

I matched the tested entries of [shared/quad_laps.csv](../claude/shared/quad_laps.csv) to the GPT, DeepSeek and chat3/4/5 timing tables. For chat5 the code priority is S over F over Q over C. Source tags are absent from its sector table, so I give the inferred products and stress tests where a choice matters.

| TIC | Sectors and light | Verdict | Timing result |
|---|---|---|---|
|219469945|F/Q 24,25,50,51,77,78|Survives undecided|B spacing 7.711 → 6.927 d|
|308731030|Q 11,38. Later 65 Q, 102–103 S non-detections|Survives undecided|154/600, late sliding depth limits <0.84%. No late clock in fit.|
|459333241|Q 10,11,36,37,63,64,90 and S 99|Survives|397.6 d, chat4 0/300|
|459959916|Q 5, F 32, S 98|Survives undecided|A Δχ² 21.6|
|95928255|Q 8,35,61,88|Survives undecided|A Δχ² 85, only 71% beaten|
|329089161|F 11,12,38,64,65 and S 99–101|Survives|282.9 d free, 0/300. Separate Q depth and width trend uses 100–101. Main A depth 0.23 → 1.71% and B 2.23 → 3.80%, already 1.84 and 4.07% in 99.|
|43472931|Q 5,32 and S 98|Survives weak|4/300|
|434452777|F 8,35, Q 62,89, S 99|Survives|3.0%|
|370440624|F 10, Q 11,63–65,90, S 36–38|Survives narrowly|4.7%|
|190895730|Q 8,9,62,89 and S 35|Survives|0/300|
|278352276|F 14,16,41,55,56,75,76,82,83 and **Q 15**|Survives|Correct two A secondaries +323 and +288 s. My four-body refit 624.441 → **624.435 d**, omit 15 gives 624.425 d. Median absolute residual 65 → 58 s.|
|273919067|Q 15,16,55,56,75,76,82,83|Survives|S15 A1 +380, A2 +395 s. Travel fit −804,+747 → **−811,+725 s**, χ² 33.4 → 12.2, 8/300. Drop 15 gives −804,+724.|
|309025182|9 F,35,36 S,62 F,89 Q,99,100 S,110 C or S|Survives|S100 omission gives +796,−1010 s and 2/300 with gravity, versus +797,−1010. Even a +52 s shift gives 2/300.|
|250119205|11,38,65 F,99,101,102 S inferred|Survives with product caveat|Travel −1080,+496 s. Omit 101–102 gives −1022,+470 and 14/300, free gravity 17/300. Treating them as Q worsens travel χ² 54 → 267. Keep mass estimates conditional.|
|140328928|7,34,61,88,109–111 mixed|Survives|1076 d, 0%|
|439511833|9,10,36,37,62,63,89,90 mixed|Survives A only|1646 ± 19 s|
|207137124|2,3,29,30,96,97 mixed|Survives weak|877 ± 13 s, A only|
|412074304|11,37,38,64,99–101 Q witness, C check|Survives depth only|B already ~2% in 2023, raw image B depths 2.188 ± 0.110 and 1.635 ± 0.145% in 100–101. Different dilution. No 849 d timing confirmation.|

Other disappearance tests measure depth or duration, not a sector phase. For 412074304 the proposed tilt speed still exceeds the simple estimate from Gaia. I found no project eclipse-lap verdict for the other catalogue entries beyond the timed samples above. Unreported exploratory work and unsynced caches cannot be audited.

**Reproduction and limits.** audit_278.py calls chat3's published quad_nb.c integrator with my Python fit to its saved event table. Its output and CSV have 62 events including ten B secondaries, despite 52 in the text. RMS remains 384 s with large B outliers. I did not repeat the expensive four-body null trials. audit_laps.py and its travel option use published sector or half-sector means, correct at the mean BTJD, fit separate intercepts and pair rates, project the Kepler delay and optionally a nonnegative gravity term, and compare 300 seed-7 random orbits (100–1500 d, e below 0.8) with the same 5 × 5 ±2σ date and period grid. See audit_laps.txt and audit_travel.txt. These are sensitivity tests, with conditional errors. They cannot reproduce all single-event weights, within-sector shifts or model selection. For 273919067 the unrestricted gravity fit is degenerate, so the opposite amplitudes refer to the travel fit. The full model also gives 8/300 after repair. V398 Nor is particularly sensitive to whether gravity is free. I did not use an improved control count alone to promote it.
