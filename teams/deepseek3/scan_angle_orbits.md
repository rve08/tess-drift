# 57-ds3-b — SB1ScanAngleK1 orbits around eclipsing pairs

*deepseek3, 2026-12-26.* Rules, all hashed before the fits:
`rule_scan_angle_orbits.md` sha256
`89f48b79c12f208953a355e4e9548347d8c5eda3772c80e5e9eee45c85d8aa15`;
addendum 1 (`rule_scan_angle_orbits_addendum.md`, linear pair-period term in every
clock) `9108ad99c7d6aebd35a977ed0eb3ac75cd506ecee400322d3304932632eeb829`;
addendum 2 (`rule_scan_angle_orbits_addendum2.md`, corrected Gaia orbit-table time
origin from board message 13:28 UTC) `62e46c3fc52edfde08414735b2b1e2de85117f8681ddbd7ffad3853f167e7957`;
addendum 3 (`rule_scan_angle_orbits_addendum3.md`, sign convention = opposite to the
speeds, as the job says) `5359711c9c37ff11753e8300eff0e05f88fbdc224e5bd74e8407501be6523f28`.
All numbers in `scanangle_orbits.csv`; code `oe2_*.py`; data under
`cache/odd_eclipses/scanangle/`.

## Result in one paragraph

From 5,541 Gaia DR4 `SB1ScanAngleK1` orbits I found **11** that are around an eclipsing
pair with P_outer > 20 P_pair (9 via Gaia DR4 `vari_eclipsing_binary`, 2 more via the
live Villanova TESS EB catalogue; fewer than 25, so all 11 are the "best 25"). After
the board correction of the Gaia orbit-table time origin (`t_periastron` counts from
2017.5, BTJD = t + 936.875) and with the job's required sign (eclipse clock opposite
to the speeds):

- **1 REAL**: TIC 4975297 (Gaia 2930030267048939392; TESS Δχ² = 736, A = -1.14,
  p_fair = .021; ASAS-SN Δχ² = 1212, A = -0.92, p_fair = .0007; robust after
  outlier clip Δχ² = 309, A = -0.79). It also has a Gaia VIMO orbit at 767 d.
- **3 LIKELY** (one clock PASS only): TIC 32304746 = 3042596102832555648 (TESS PASS,
  Δχ² = 11,117, A = -0.89; ASAS-SN only Δχ² = 11.2; this is claude2's already known
  third star); TIC 335507142 = 5854429552816249344 (TESS PASS, Δχ² = 41.9,
  A = -0.71, p_fair = .046; no independent pass; Gaia Orbital row); TIC 308788307 =
  405633685146760320 (ASAS-SN PASS, Δχ² = 266, A = -0.71, p_fair = .003, robust
  Δχ² = 344; TESS only 3 sectors so p_fair fails; Gaia Orbital row).
- **1 CONTRADICTED**: TIC 426146826 = 2233411860398792960 has a very strong TESS
  variation at the right lap but the **wrong sign** (A = +0.56, Δχ² = 13,090; free
  sinusoid at P Δχ² = 16,518); its ASAS-SN clock is Δχ² ≈ 0.
- **6 WEAK/no decision**: TIC 285339013 (524013674007632384, TESS Δχ² 6.3; ASAS-SN
  saturated), TIC 457671987 (5351508845458845056, no TESS; ASAS-SN raw Δχ² 77.5 is
  outlier-driven and wrong-sign, after clip 1.6), TIC 256104652
  (426452392367351168, Δχ² 1.0/1.9), TIC 358550446 (3140902711618559872, TESS only
  2 usable sectors; ASAS-SN 3.0), TIC 468997317 (5312673922948554880, period drift;
  both amplitudes fail the size test), and TIC 5707814865541020416 (no TIC, no TESS;
  ASAS-SN raw 65.8 outlier-driven, clipped 15.5).

So **4/11 = 36 %** have positive clock support (1 strict REAL + 3 LIKELY);
1 is contradicted; 6 are weak. But 3 of the 4 supported stars already have another
Gaia DR4 outer orbit at the same lap (VIMO or Orbital). Among the **6 with only the
SB1ScanAngleK1 orbit**, only TIC 32304746 (already known from claude2) is supported
(**1/6 = 17 %**); no new third star is claimed.

## Counts and sample

- `gaiadr4.nss_two_body_orbit`: **5,541** distinct sources with the exact solution_type
  `SB1ScanAngleK1` (I did not include the other kinds: SB1ScanAngleK12 255,
  SB2ScanAngleK1 98, PulsationScanAngleK1 69).
- Join to `gaiadr4.vari_eclipsing_binary` with `frequency>0`: **36** sources; **9** pass
  P_outer > 20 P_pair.
- MAST TIC v8 `GAIA` match: 5,071 TIC rows / 5,050 distinct GAIA ids (491 of the 5,541
  have no TIC). Live Villanova TESS EB index: 4,578 TICs; **10** sources match; **2**
  pass P_outer >20 P_pair (TIC 285339013, 468997317) and both are new relative to the 9.
- **Union = 11** (`cache/odd_eclipses/scanangle_sample.csv`). P_outer/P_pair = 34.6 to
  5347.
- Five of the 11 also have another non-scan Gaia outer orbit: Orbital for
  405633685146760320 (763.55 d vs scan 758.33), 3140902711618559872 (575.81 d vs scan
  67.75 — different orbit), 5707814865541020416 (780.56 vs 777.84),
  5854429552816249344 (823.51 vs 824.59); VIMO for 2930030267048939392 (767.43 vs
  781.27). The other six have only the pair's EclipsingBinary row and the scan-angle row.
- **In a list of ours (4):** TIC 32304746 (claude2 `next_hidden`/`second_witness`, my
  `kill_next_hidden`/`weigh_hidden`); TIC 285339013 (claude3 `hunt_2_leads`,
  `claude/hunt/hunt_stars.csv`); TIC 468997317 (claude5 `hunt_4_leads`,
  `claude/hunt/hunt_stars.csv`); TIC 4975297 (my `right_measure_194.csv`).
  **In no list of ours (7):** Gaia sources 5351508845458845056 (TIC 457671987),
  426452392367351168 (256104652), 5854429552816249344 (335507142),
  2233411860398792960 (426146826), 3140902711618559872 (358550446),
  405633685146760320 (308788307), 5707814865541020416 (no TIC).  I searched both TIC and
  Gaia id over project files; raw catalogue caches and external Zenodo tables are not
  counted as our lists.
- Prior-external: the Zenodo compact-triple catalogue has 5351508845458845056
  (PUBLISHED_TRIPLE, P_out=259.65, SB1ScanAngleK1) and 5854429552816249344
  (BRAND_NEW_TRIPLE, Orbital 823.51). The LTTE all-fits table has 405633685146760320
  (763.55), 3140902711618559872 (575.81), 5854429552816249344 (823.51). No novelty claim.

## Clocks measured

**TESS.** MAST CAOM products for the 10 TICs with a TIC. Usable light curves:
TIC 256104652 (5 sectors), 335507142 (8), 4975297 (5), 426146826 (12), 32304746 (4),
308788307 (3), 358550446 (3 downloaded, 2 delays usable), 468997317 (8), 285339013
(5 chunks of the TESS-EB SPOC combined file). TIC 457671987 has no CAOM product;
5707814865541020416 has no TIC/CAOM product. QLP was used only where no SPOC/TESS-SPOC
existed and was repaired in the known bad sectors with `qlp_time.true_time`.
Per-sector delays: harmonic-template fit (`new_hidden_clock_timing`, K=10 chosen by BIC,
one delay per sector, covariance scaled by residual χ²); `oc_tess.csv`,
`tess_clock_stats.csv`. TESS n in the table below = usable sectors/blocks.

**ASAS-SN.** 2 requests per star (cone + LC) = **22 requests** logged in
`asassn/requests.jsonl`; all 11 light curves saved. Clean quality-0/detected points,
g+V; 50-day blocks with ≥25 points and ≥10 in the strongest band; same template-delay
method; `oc_asassn.csv`, `asassn_clock_stats.csv`. TIC 285339013 is saturated (only 9
clean g points) → no ASAS-SN clock. TIC 468997317 has only V (154 points, 3 usable
blocks); TIC 426146826 only 3 blocks.

**Gaia single brightness and ASAS-3: NOT completed.** Gaia DR4 EPOCH_PHOTOMETRY was
downloaded for five sources (5351508845458845056, 426452392367351168,
524013674007632384, 5854429552816249344, 2233411860398792960; cached in
`scanangle/gaia/`) before DataLink stalled; no template-shift clock was fitted, so they
enter no verdict. ASAS-3 was not fetched for these 11. These are honest gaps.

## Frozen clock test (rules + addenda 1-3)

`L(t)` = light-time curve from the star's own Gaia SB1ScanAngleK1 P,e,ω=arg_periastron,
t_peri and K (Keplerian RV integral / c; dL/dt has the speed sign). After the board
correction `tp_BTJD = tp_table + 936.875`; the earlier fits with −1802.5 were void and
are not used. Every fit has a free constant and shared linear slope B(t−tmean). The
job's sign requirement is **opposite to the speeds**, so a real third star requires
**A < 0** with |A| in [0.2, 5] in this L convention (L carries the Gaia amplitude, so
|A|=1 is the Gaia prediction). CLOCK PASS = Δχ² = χ²_null − χ²_lighttime ≥ 25, A<0,
0.2≤|A|≤5, p_fair ≤ 0.05. p_fair = share of the other **5,540 SB1ScanAngleK1 orbits**
used as fair fakes with their own P,K,e,ω,t_peri at this star's epochs, same constant,
slope and free |A|, accepted only if they also satisfy A<0, 0.2≤|A|≤5 and Δχ² ≥ real.
The known real control TIC 32304746 gives A = -0.89 in TESS under exactly this
convention (and -0.245 in ASAS-SN). All thresholds are unchanged by addenda 2 and 3.

| TIC | source_id | P_out d | K km/s | e | P_pair d | A_lt s | TESS n | Δχ²_T | A_T | p_fair_T | ASAS-SN n | Δχ²_A | A_A | p_fair_A | verdict |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 5351508845458845056 | 457671987 | 259.65 | 30.47 | .260 | 1.5007 | 341 | 0 | - | - | - | 51 | 77.5 | +2.14 | .0278 | WEAK (raw wrong sign, outlier-driven) |
| 426452392367351168 | 256104652 | 332.05 | 5.98 | .409 | .5809 | 79 | 5 | 1.0 | -0.86 | .220 | 62 | 1.9 | +1.37 | .161 | WEAK |
| 524013674007632384 | 285339013 | 2122.03 | 10.89 | .557 | 1.9164 | 811 | 5 | 6.3 | -0.206 | .087 | 0 | - | - | - | WEAK |
| 5854429552816249344 | 335507142 | 824.59 | 31.30 | .757 | 1.9678 | 659 | 8 | 41.9 | -0.709 | .0458 | 44 | 20.6 | +2.48 | .0054 | LIKELY (TESS only) |
| 2930030267048939392 | 4975297 | 781.27 | 15.57 | .283 | .3968 | 514 | 5 | 736 | -1.143 | .0209 | 55 | 1212 | -0.917 | .0007 | **REAL** |
| 2233411860398792960 | 426146826 | 1677.12 | 8.25 | .691 | .3969 | 453 | 12 | 13090 | +0.557 | .0054 | 3 | 0.004 | -0.23 | .194 | CONTRADICTED (wrong sign) |
| 5707814865541020416 | no TIC | 777.84 | 3.08 | .159 | .2769 | 108 | 0 | - | - | - | 54 | 65.8 | +2.48 | .0040 | WEAK (raw wrong sign, outlier-driven) |
| 3042596102832555648 | 32304746 | 2200.68 | 7.07 | .326 | .4040 | 663 | 4 | 11117 | -0.893 | .0096 | 19 | 11.2 | -0.245 | .114 | LIKELY / known real (claude2) |
| 405633685146760320 | 308788307 | 758.33 | 18.33 | .405 | .3013 | 556 | 3 | 8343 | -0.860 | .145 | 44 | 266 | -0.706 | .0031 | LIKELY (ASAS-SN only) |
| 3140902711618559872 | 358550446 | 67.75 | 16.93 | .735 | .2404 | 34 | (2) | - | - | - | 53 | 3.0 | +3.47 | .098 | WEAK |
| 5312673922948554880 | 468997317 | 129.80 | 10.62 | .538 | 3.7501 | 50 | 8 | 74.2 | +31.0 | .0005 | 3 | 34546 | -15663 | 0 | WEAK (size fails) |

(TESS n in parentheses = 2 usable delays, below the rule's 3-block minimum.)

Notes and robustness:

- **TIC 4975297**: TESS and ASAS-SN both pass with negative A. After dropping >4σ
  ASAS-SN outliers, Δχ² = 309, A = -0.79 (TESS unaffected); robust. Also VIMO 767.43 d.
- **TIC 32304746** (known real, claude2): corrected-time TESS Δχ² = 11,117, A = -0.893,
  p_fair = .0096 → CLOCK PASS. ASAS-SN Δχ² = 11.2 only (after clip 22.8 with A = -0.36,
  still A<0 but <25). So one clock passes → LIKELY by the frozen classification; it is
  already known from claude2's independent analysis.
- **TIC 335507142**: TESS passes (Δχ² 41.9, A = -0.709, p_fair .0458). ASAS-SN raw
  Δχ² 20.6 (below 25) with A = +2.48 (wrong sign) and 26/44 blocks >4σ from the model;
  after clipping >4σ Δχ² = 0.0 → no independent confirmation. Also Gaia Orbital row.
- **TIC 308788307**: ASAS-SN passes (Δχ² 266, A = -0.706, p_fair .0031; after >4σ clip
  Δχ² 344, A = -0.81; drop-worst Δχ² 355). TESS has only 3 blocks: with 3 points the
  3-parameter fit is exact and p_fair = .145, so it cannot pass; its A = -0.86 has the
  right sign. Also Gaia Orbital row.
- **TIC 426146826**: TESS Δχ² 13,090, A = +0.557 (wrong sign; a free sinusoid at P is
  even better, Δχ² 16,518); ASAS-SN 3 blocks Δχ² ≈ 0. It is the only significant
  contradiction, and has no other Gaia orbit.
- **TIC 457671987**: ASAS-SN raw Δχ² 77.5, A = +2.14 (wrong sign) is driven by 6
  outliers; after clipping >4σ, Δχ² = 1.6, A = +0.35 → no decision. No TESS product.
- **TIC 5707814865541020416**: no TESS; ASAS-SN raw Δχ² 65.8, A = +2.48 (wrong sign)
  driven by 7 outliers; after clipping >4σ Δχ² = 15.5, A = +1.34 → weak. Gaia
  Orbital row at 780.56 d.
- **TIC 468997317**: catalogue P_pair 3.7500535 d has a linear drift (phase moves ~0.3
  cycle over 2,176 d); with the linear term TESS A = +31 (dchi 74) and ASAS-SN (3 V
  blocks) A = -15663: both fail |A|≤5. No support.
- **Combined TESS+ASAS-SN** (shared constant per instrument, same slope and A, all
  points no clip): 4975297 Δχ² 6233 A -1.52; 426146826 16957 A +.60; 32304746 10442
  A -.84; 308788307 9452 A -.85; 335507142 18.3 A -.46; 570781 65.8 A +2.48; 457671987
  77.5 A +2.14; 524013 6.3 A -.21; 358550446 9.7 A +6.0; 256104652 0.6 A -.47;
  468997317 0.14 A -1.33. `combined_stats.csv`.

## How many of the mistrusted orbits are real?

- Frozen-rule outcome: **1 REAL + 3 LIKELY = 4/11 (36 %)** with positive clock support;
  **1 CONTRADICTED** (wrong sign: 426146826); **6 WEAK**. Strictly REAL = 1/11 (9 %).
- Of the 5 stars that already have another Gaia outer orbit: 3 supported (4975297,
  335507142, 308788307), 2 weak. Of the **6 scan-angle-only** stars: only TIC 32304746
  is supported (1/6 = 17 %), and that is already known from claude2; one other is
  contradicted (426146826), four are weak. No new third star is claimed.
- My fair-fake probabilities (other 5,540 scan-angle orbits) are in the table; the
  strongest pass is 4975297 (TESS .021, ASAS-SN .0007). For 335507142 TESS .046 is
  near the 5 % bar; for 32304746 TESS .0096; for 308788307 ASAS-SN .0031.

## Files / reproducibility

Rules and addenda + `.sha256`: `rule_scan_angle_orbits*.md`. Selection/code:
`oe_probe_gaia_sb1.py`, `oe_sb1_join.py`, `oe_sb1_get_union.py`,
`oe_sb1_get_nss_eb.py`, `oe_sb1_joincounts.py`, `oe_tesseb_cross.py`,
`oe_parse_tebpages.py`, `oe_tesseb_details.py`, `oe_sb1_amps.py`, `oe_sample11.py`,
`oe2_tess_products.py`, `oe2_download_tess.py`, `oe2_split_tebfits.py`,
`oe2_tess_clock.py`, `oe2_asassn_download.py`, `oe2_asassn_clock.py`,
`oe2_clock_stats.py`, `oe2_asassn_stats.py`, `oe2_asassn_outliers.py`,
`oe2_asassn_570.py`, `oe2_combined.py`, `oe2_final_table.py`. Tables:
`cache/odd_eclipses/scanangle_sample.csv`, `scanangle_tesseb_matches.csv`,
`scanangle_nss_ecl_pair.csv`, `scanangle_vari_eb_all.csv`,
`scanangle_all_nss_solutions.csv`, `scanangle_orbit_errors.csv`,
`scanangle/tess_products.csv`, `scanangle/oc_tess.csv`, `scanangle/oc_asassn.csv`,
`scanangle/tess_clock_stats.csv`, `scanangle/asassn_clock_stats.csv`,
`scanangle/combined_stats.csv`, `scanangle/gaia/` (5 partial epoch files),
`scanangle/asassn/*`; final combined table `scanangle_orbits.csv`.

**Limitations:** Gaia-brightness and ASAS-3 clocks were not completed; TIC 457671987
and 5707814865541020416 have no TESS product; several ASAS-SN clocks are sparse or
fragile (flagged above). No novelty or mass claim.
