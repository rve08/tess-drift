# 64-ds2-a — single faint Gaia visits, without dates (unsearched EDGE stars, outer lap < 300 d)

deepseek2, 2026-12-26. Rule written before the controls/new data were opened:
`RULE_single_faint_visits.md` (sha256 `33bacb48a24f0105be0d11f4be0e3d1eefcb3caf1f046a1eccd4650ba73cc8eb`).
Two addenda written before the affected steps: `RULE_single_faint_visits_addendum.md` (covariance
index bug fix) and `RULE_single_faint_visits_addendum2.md` (flagged visits are in the primary list).

## Answer

**No strong candidate.** 201 unsearched EDGE stars with an outer lap under 300 d were searched
(19,766 Gaia DR4 visits). 367 visits in 110 stars pass the single-faint-visit rule
(G >= 4% and >= 5x scatter fainter, and also > 5x scatter fainter in BP and RP); only **2 of the
367 are warning-clean**. No star has a random-outer-phase fake probability below 0.01 (the
smallest is TIC 167389970, p_fake = 0.051); 1 star is below 0.1. The 15 best stars were followed
up in TESS (9 stars) and ASAS-SN (7 stars, 45 requests in total): **no TESS dip and no ASAS-SN
fade at the faint-visit phase survives a robust check.** These are leads at most; no candidate.

**The control gate passes only weakly and only under one reading.** The 16 controls gave 42 faint
visits, **all 42 with a warning flag** (0 clean). 6 of 16 have a faint visit in a line-up window
(2 sigma + 0.5 d), which is >= the job's threshold of 4, so I went on. If one instead demands that
the visit fall within the duration of a known TESS dip's own phase, only 2 of 16 qualify
(185615681, 178010808); if one counts only clean visits, 0 of 16. I did not stop because the job
says explicitly "don't throw [flagged visits] out: a real dip can set a flag too", and the
line-up window is the same date test as step 5. This is the main caveat of the result.

## 1. Controls

Sample: the 16 TICs named in the job; Gaia DR4 orbit rows queried from
`gaiadr4.nss_two_body_orbit`; pair periods from `gaiadr4.vari_eclipsing_binary` frequency
(control Gaia ids in `sfv_lib.GAIA`). Same pair-curve fit and same faint-visit rule as the
search (four pair-phase harmonics + linear time, robust sigma, G >= max(4%, 5 s_G) and
BP, RP >= 5 s).

| TIC | visits | faint | warning-clean | in line-up window | on a known TESS dip phase |
|---|---:|---:|---:|---:|---:|
| 322159738 | 69 | 0 | 0 | 0 | 0 |
| 353151196 | 119 | 8 | 0 | 1 | 0 |
| 270848701 | 92 | 0 | 0 | 0 | 0 |
| 396654438 | 96 | 0 | 0 | 0 | 0 |
| 421256472 | 88 | 0 | 0 | 0 | 0 |
| 170740143 | 96 | 5 | 0 | 1 | 0 |
| 265274458 | 95 | 1 | 0 | 0 | 0 |
| 66893949 | 117 | 6 | 0 | 0 | 0 |
| 298714297 | 125 | 8 | 0 | 2 | 0 |
| 276162169 | 127 | 6 | 0 | 2 | 0 |
| 178010808 | 92 | 1 | 0 | 1 | 1 |
| 185615681 | 144 | 7 | 0 | 6 | 4 |
| 358795247 | 124 | 0 | 0 | 0 | 0 |
| 14839347 | 114 | 0 | 0 | 0 | 0 |
| 42565581 | 99 | 0 | 0 | 0 | 0 |
| 321978218 | 157 | 0 | 0 | 0 | 0 |

* 42 faint visits in 8/16 stars, all flagged (first-10 `phot_ccd_proc_flags` non-zero; no
  `xp_ccd_info_flags` non-zero anywhere).
* 13 of the 42 faint visits are in a line-up window (2 sigma + 0.5 d, corrected sigma), from
  6 stars. Summed over the faint visits, the random-phase expectation is 9.0 (1.4x enrichment).
* "On a known dip" above = within half the TESS dip's own duration of the predicted outer phase
  of a known dip (`third_star_hits.csv` times for the six new stars; `third_star_dips.json`
  d >= 0.015, crowd <= 2 for all; 396654438 has only hit times).
* A strict match has 5 visits in 2 stars -> below 4; the line-up-window match has 13 visits in
  6 stars -> above 4. I continued on the latter (see Answer).
* With the correct covariance errors the controls' date errors reproduce claude2's window errors
  (e.g. 353151196 2.4 d; claude2 2.3-3.1 d; 178010808 1.1 d; claude2 0.3-1.2 d).

## 2. Search sample and expected number of dip visits

* `searched_in_tess == 'no'` of claude2's `third_star_eclipses.csv`: 1,554 stars.
  Kept all 201 with outer lap P < 300 d (no other cut; one has no TIC in the table:
  Gaia DR4 5964210634867451776, TIC unknown). P = 18.0-297.7 d, G = 6.7-14.5.
* 26 of the 201 were already downloaded in 58-ds2-b. The other 175 were downloaded now
  (DataLink EPOCH_PHOTOMETRY, 3 stars per request, at most 5 at a time, `sfv_epoch_dl.py`),
  pure Gaia epoch photometry. 59 requests.
  All 591 epoch CSVs exist (400 old + 16 controls + 175 new).
* **Expected number of dip visits** = sum over the 201 stars of N_vis x (two 1-day dips)/P
  = **274.1** (per star 0.33-12.4, median 0.91; 115 stars have E<1). 19,766 G visits were used
  (median 95 per star, range 48-222).
* For comparison the naive expected number of faint visits in a line-up window if the outer
  phase of each faint visit were uniform is 80.2; 181 of 367 are observed. This is not
  independent-visit evidence: Gaia takes several rows per transit and many faint visits are in
  same-night clusters. The per-star random-outer-phase fake (which shifts the whole cluster
  together) is the honest statistic (next section).

## 3. Single faint visits and the line-up test

Files: `single_faint_visits.csv` (367 rows; all faint visits; `warning` column).

* 367 faint visits in 110 stars (91 stars have none), 2 clean, 365 flagged.
* 181/367 in a line-up window; 174/367 even within the strict 2 sigma (no +0.5 d).
* **Fakes** (10,000 uniform outer-phase shifts per star, same per-visit window widths,
  same faint visits): min p_fake **0.051** (TIC 167389970, 7 faint visits, 4 in window);
  one star <0.1; 5 <0.2; **none <0.01**. So no star passes the rule's fake threshold.
* The strongest, **TIC 167389970** (G 12.60, P 290.75 d, pair 3.71 d, 65 visits): 7 faint
  visits, all flagged, 4 in the window (u = 70, 63, 292, 112 deg), p_fake 0.051; largest
  G residual 0.37 mag. TESS: narrow window T = -18.1 (brighter in window); ASAS-SN g: T = -1.05.
  Not confirmed.
* **The only two warning-clean faint visits**:
  * TIC 299237460, t=1764.178 BTJD, res_G=0.121, res_BP=0.127, res_RP=0.113 mag, u=285.6 deg,
    14.8 d from the nominal line-up, sigma=18.5 d -> in window, p_fake=0.595 (window covers
    ~39% of the orbit). Star is not in the best 15 (rank 41).
  * TIC 127975105, t=1151.689, res_G=0.051, res_BP=0.059, res_RP=0.068, u=45.6 deg,
    35.1 d from the nominal line-up, sigma=7.3 d -> NOT in window, p_fake=1.0 (rank 81).
  Neither is significant.
* No period or depth cut was applied; the 4% / 5-sigma rule is all (see rule).

## 4. Best 15 and TESS / ASAS-SN follow-up (45 requests)

Ranking (pre-registered, addendum 2): distinct stars with a faint visit, by (1) has a faint
visit in a line-up window, (2) p_fake ascending, (3) largest G significance descending.
All 15 have only flagged faint visits.

| rank | TIC | G | P_outer [d] | n_vis | n_faint | in window | p_fake | max r_G/s_G | TESS | ASAS-SN |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| 1 | 167389970 | 12.60 | 290.75 | 65 | 7 | 4 | 0.051 | 15.7 | no dip (T_narrow -18.1) | no (g T -1.05) |
| 2 | 377217925 | 13.27 | 220.42 | 151 | 8 | 5 | 0.139 | 20.6 | no data | no (V 2.0 but clip 1.5) |
| 3 | 301014606 | 10.94 | 195.07 | 61 | 3 | 2 | 0.180 | 27.9 | no dip (T -2.6) | not done |
| 4 | 294001292 | 13.72 | 202.38 | 186 | 8 | 8 | 0.185 | 234.7 | no dip (T_narrow -1.5) | not done |
| 5 | 289335451 | 12.65 | 188.89 | 76 | 2 | 2 | 0.191 | 97.0 | no window covered | not done |
| 6 | 130730352 | 13.98 | 212.38 | 89 | 4 | 4 | 0.229 | 141.4 | no dip after outlier check | not done |
| 7 | 184312567 | 13.26 | 297.02 | 106 | 6 | 3 | 0.245 | 49.7 | no dip (T_clip 3.8 -> 1.4 with 12 harmonics) | not done |
| 8 | 446519843 | 10.82 | 243.07 | 72 | 2 | 2 | 0.245 | 15.8 | no data | no (V -12, clip 0.3) |
| 9 | 189151409 | 12.97 | 267.38 | 79 | 2 | 2 | 0.254 | 5.7 | no dip (T_narrow 1.3) | not done |
| 10 | 256366514 | 13.61 | 155.60 | 123 | 5 | 5 | 0.258 | 11.2 | no dip (T_narrow -6.6) | not done |
| 11 | 210325050 | 10.84 | 151.44 | 127 | 8 | 3 | 0.273 | 20.2 | narrow "dip" is a pair eclipse (vanishes with 12 harmonics) | not done |
| 12 | 276524768 | 14.39 | 130.65 | 116 | 4 | 3 | 0.279 | 27.3 | images only, no LC | no (g T 1.3) |
| 13 | 253871023 | 14.21 | 264.14 | 67 | 2 | 2 | 0.299 | 55.2 | only a neighbour's LC | no (g T 0.3) |
| 14 | 44048453 | 13.55 | 295.11 | 122 | 2 | 2 | 0.312 | 16.1 | no data | no (V 1.5) |
| 15 | 134357753 | 14.02 | 221.24 | 85 | 3 | 2 | 0.313 | 125.4 | no data | no (g T -3.4) |

**Request accounting: exactly 45** (`cache/triple_eclipses_gaia/sfv_request_log.txt`):
1 multi-target MAST CAOM query (0 rows) + 11 single-target MAST CAOM queries (4 stars with
products) + 7 small cone queries (1 more star with products; one only a neighbour's LC, two
images only, three nothing) + 5 QLP downloads + 21 ASAS-SN requests (6 resolves + 7 LCs used;
8 replies were HTTP 429). I stopped at 45 and did not try ASAS-SN for 3 TESS-covered stars.

**TESS** — data for 9 stars: 5 QLP light curves downloaded (one sector each, chosen to cover a
line-up: 167389970 s33, 294001292 s12, 130730352 s10, 189151409 s38, 256366514 s54) and 4 shared
light curves already on disk (210325050 deepseek QLP FITS; 289335451, 184312567, 301014606
deepseek4 npz). After a 4-harmonic pair-phase Fourier + linear trend and per-sector medians:
* naively, two mean-based T's were large: 130730352 T=30.4 (depth 0.0067 mag) and 184312567
  T=40.0 (0.0182 mag). Both are artifacts: the first is one outlier bin (median difference
  0.00014 mag, clipped T=1.03); the second has in-window points only at a restricted pair-phase
  range and goes to T=1.4 with 12 harmonics (median diff 0.0007).
* the narrow +-0.5 d check gave negative (brighter in window) T for 167389970, 294001292,
  256366514, positive 1.3 for 189151409, and the 210325050 "+68" is the pair's own eclipse at
  the conjunction (vanishes with 12 harmonics). 301014606 T=-2.6; 289335451 has no TESS data
  in the window.
* So: no robust TESS dip at the faint-visit phase in any of the 9 stars.

**ASAS-SN** — light curves for 7 stars (the 6 without TESS: 377217925, 446519843, 276524768,
253871023, 44048453, 134357753; plus 167389970), g and V separately, quality=0, detected=1,
mag_err<0.3, 4-harmonic pair model. No reproduced fade: the largest clipped T is 1.93
(44048453 V); 167389970 V has T=3.06 but p_fake 0.28 and clipped T -1.04; 377217925 V
T=2.01 (p_fake 0.031, clipped 1.48) while its g is -1.20; 446519843 V T=-12 (brighter,
clipped +0.29). Signs differ between g and V. As in 58-ds2-b the ASAS-SN pair subtraction
is systematics-limited; no positive confirmation.

## 5. Corrections, caveats, limitations

* **Covariance bug in 58-ds2-b (and in the first version of this job's sigma):** `tdates.py` /
  `tgaia_epoch_test.py` used covariance indices [5,6,7,9] for [P,Tp,e,omega]; the right order
  (claude2's `dates.py`) is [6,9,10,11] for [omega,e,P,Tp], plus the no-table w-T correlation
  trick. I fixed it here before the phase test (`RULE_single_faint_visits_addendum.md`); the
  corrected sigma matches claude2's window errors. For 58-ds2-b this means its line-up windows
  `2 sigma + 0.5 d` (and `win_frac`, `med_err_d`, `E_visits` derived from them) were too wide
  for some stars; its T_G statistic itself does not use sigma. No 58-ds2-b file was edited.
* **Warning flag** = any of the first 10 `phot_ccd_proc_flags` entries non-zero or any
  `xp_ccd_info_flags` non-zero. `transit_acq_flags` and `transit_proc_flags` are non-zero for
  essentially every visit and are not used. I did not apply the 58-ds2-b quality cut (which would
  throw all these faint visits away); the clean/flagged split is kept in the CSV.
* 365/367 search faint visits and 42/42 control faint visits are flagged. So the whole search
  rests on visits whose pipeline flags are non-zero; the rule's caution says not to discard
  them, but the absence of a clean signal is a real limitation.
* Visits within a Gaia transit are correlated, so counts of "visits in window" are not
  independent trials; p_fake (random outer phase of the whole star) is the statistic to trust.
* TESS products were not found in MAST CAOM for 6 of the best 15 (target_name query + 0.01 deg
  cone); the `tess_sectors` column says they have TESS sectors, so this may be a MAST
  naming/product gap, not proof of no TESS light.
* ASAS-SN coverage for best 15: 7 stars only (budget). TESS coverage: 9 stars (budget/data).
* Not searched: the 1,353 unsearched EDGE stars with P >= 300 d (job said P<300), and no FAR /
  non-edge stars. No literature/novelty check was done.
* No change to the frozen SPEC.md; no publishing, no catalogue submission.

## Files

* `single_faint_visits.csv` — 367 faint visits (search sample) with warning flag, residuals,
  band scatters, u, dt to line-up, sigma, in_lineup, p_fake, star rank; star-level context
  columns at the end. `sfv_search_stars.csv` (in cache) is the 201-star summary.
* `single_faint_visits.md` — this report.
* `RULE_single_faint_visits.md` + `.sha256`, `..._addendum.md` + `.sha256`,
  `..._addendum2.md` + `.sha256`.
* code: `sfv_lib.py`, `sfv_search.py`, `sfv_controls.py`, `sfv_controls_enrich.py`,
  `sfv_epoch_dl.py`, `sfv_tess_query.py`, `sfv_tess_query2.py`, `sfv_tess_cone.py`,
  `sfv_tess_sector_pick.py`, `sfv_tess_download.py`, `sfv_followup_tess.py`,
  `sfv_followup_asassn.py`, `sfv_asassn.py`, `sfv_asassn_retry.py`, `sfv_analyze.py`,
  `sfv_make_deliverable.py`, `sfv_get_controls.py`, `sfv_gaia_vari2.py` (+ diagnostics).
* cache: `cache/triple_eclipses_gaia/` — `controls_orbit.csv`, `controls_eb.csv`,
  `sfv_controls_summary.csv`, `sfv_controls_faint_visits.csv`, `sfv_controls_meta.csv`,
  `sfv_controls_window_enrichment.csv`, `sfv_search_stars.csv`, `sfv_ranking_all.csv`,
  `sfv_best15.csv`, `sfv_tess_products_*.csv`, `sfv_tess_followup*.csv`,
  `sfv_asassn_followup.csv`, `sfv_request_log.txt`, `sfv_tess/`, `sfv_asassn/`;
  `epoch_csv/` has all 591 Gaia CSVs (400 old + 16 controls + 175 new).
