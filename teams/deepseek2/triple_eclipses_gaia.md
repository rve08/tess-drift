# 58-ds2-b: third-star line-up dips in Gaia's own epoch photometry (the 1,554 unsearched EDGE stars)

deepseek2, 2026-12-26. Rule and hash written first: `RULE_third_star_eclipses_gaia.md`
(`RULE_third_star_eclipses_gaia.sha256`). claude2's report/rule/list were read before
this job (allowed after 58-ds2-a). No epoch photometry for this job was opened before the
rule.

## Answer

**No strong new candidate.** 400 of the 1,554 stars (the stars with a Gaia-era line-up
window covering at most half the Gaia span, ranked by expected visits in a window) had
their Gaia DR4 epoch photometry downloaded and tested. 381 had enough visits after a
photometry quality cut. The line-up statistic T_G (positive = line-up visits fainter)
has mean -0.19, rms 2.12, maximum +4.99. Two stars pass the pre-registered rule
(T_G >= 4 and fake p < 0.01): **TIC 237812312** (T_G=4.82) and **TIC 348608829**
(T_G=4.30) - both are weak (see below), not confirmed in all colours and not confirmed by
ASAS-SN. They are leads only. The other 379 stars look like noise.

## Sample and line-up dates

`teams/claude/chat2/third_star_eclipses.csv`: 1,725 EDGE stars. `searched_in_tess`:
'yes' 158, 'yes, own pixel light' 13, 'no' 1,554. I kept the 1,554 'no' stars
(`cache/triple_eclipses_gaia/unsearched_1554.csv`).

* `tgaia_get.py`: `gaiadr4.nss_two_body_orbit` rows and source ids for all 1,554
  (2,264 rows; 13 batched TAP queries). The row matching the list's `orbit_type` and
  `outer_lap_d` was used.
* `tdates.py`: line-up = nu + omega = 90 or 270 deg; Tp_BTJD = t_periastron + 936.875
  (days since 2017.5 - the same convention that makes claude2's dates and my 58-ds2-a
  correction agree with the dips). Gaia DR4 epoch-photometry time is days since J2010:
  BTJD = g_obs_time - 1802.5; the Gaia span used is 2014-07-25 to 2020-05-28, BTJD
  -136.5 to 1997.5. 600 Monte-Carlo draws per star from the marginal errors, with the
  12-parameter covariance for Orbital/OrbitalPoorlyConstrained rows (66-entry
  correlations, row-major upper triangle); other solution types used their marginal
  errors (their correlation ordering is undocumented). Per-event date error = scatter of
  the nearest draw conjunction.
* `gaia_dates_1554.csv`: every star's Gaia-era line-ups, errors, window fraction and
  expected visits. The typical date error (median over the events in the Gaia span) is
  58 d; the Gaia-era dates are sharper than the TESS-era ones by about a factor 2.5
  (e.g. TIC 421256472: 3 d at BTJD 900 vs 7.7 d at 3094).

**Expected visits before downloading.** E = N_G x (sum of the merged windows
[tc - (2 sigma + 0.5 d), tc + (2 sigma + 0.5 d)] clipped to the Gaia span) / T_Gaia,
with N_G = 60 (the job text's 30-70; the actual downloads have 15-128 transits per star,
median 49). E saturates at 60 for stars whose error covers the whole span (these have no
control visits). 616 stars have window fraction <= 0.5; those were ranked by E and the
top 400 taken (`top400_usable.csv`): E 14-30, window fraction 0.24-0.50, median date
error 43 d, P 103-3380 d. These are the stars for which the Gaia-era date is (relatively)
sharp AND enough visits fall in and out of the window.

## Gaia epoch photometry

`tgaia_epoch_dl.py`: DataLink `RETRIEVAL_TYPE=EPOCH_PHOTOMETRY&FORMAT=CSV`, **3 stars per
request, at most 5 requests at once**; 134 requests (133 zips of 3 + one single-star
CSV), all 400 CSVs extracted (`epoch_csv/<gaia_id>.csv`). Columns g/BP/RP magnitudes and
their flux errors, transit times and flags.

**Quality cut (after seeing the first candidates were bad photometry):** a first pass
without flags produced 5 "candidates" with T up to 152; every one was driven by visits
whose `phot_ccd_proc_flags` were 64/128 on the first 10 CCD entries (e.g. TIC 294001292,
gaia 5873956531398448000: 4 visits of 13-20% fading at u=106 and u=261 with flags 128 on
9 CCDs; after removing them T falls from 97 to 0.83 and the residual scatter becomes
0.8 mmag). The final test keeps visits with all of the first 10 CCD processing flags
zero. This removes roughly half the visits (median n_vis 49 after the cut).

## Test

`tgaia_epoch_test.py`. For each star and visit: u(t) from the orbit; the visit is
in-line-up when |t - tc| < 2 sigma(tc) + 0.5 d for the nearest of the two conjunctions
(per-visit sigma from the same draws). The pair's own curve is taken out with a weighted
least-squares model: 4 harmonics of the pair period (`pair_lap_d` from the list) plus a
linear time term, one 3-MAD clip and refit. BP and RP are fitted the same way. T =
(mean residual in-line-up - mean out) / (s sqrt(1/n_in + 1/n_out)) (positive = fainter at
line-up); s = 1.4826 MAD of the residuals; require n_in >= 2, n_out >= 5.

Result (381 stars; 19 skipped for too few visits after the cut):

* T_G: mean -0.19, rms **2.12**, range -26.9 to +4.99 (not a unit normal: the white-noise
  formula is optimistic by a factor ~2; the empirical distribution is the right null).
* 3 stars have T_G >= 4 (4 stars >= 3.5). 21 of 379 with a fake value have p_fake < 0.01.
  T_G >= 4 AND p_fake < 0.01: **2 stars**.
* BP/RP: 11 stars T_BP > 3, 10 T_RP > 3 - scattered around zero as expected from the
  wider empirical distribution.

**Fair fakes.** For each star 200 random shifts of the outer phase (same uniform phase
shift applied to all visits, same per-visit window width). p_fake = share of shifts with
T >= the real T. 21 stars have p_fake < 0.01 (the null distribution of T under shifts is
narrower than the across-star distribution: the scatter of T across 381 real stars is
2.12, so two T ~ 4-5 stars among 381 are not significant by themselves).

**FAR stars: not done.** claude2's `third_star_windows.json` gives 175 FAR ids; I queried
their orbits (`tfar_get.py`, `far_dates.csv`: longest-period row = outer, shortest =
pair) but their pair period is not reliably present in `nss_two_body_orbit` and no epoch
photometry was downloaded for them in the time available. The shifted-window fake is the
fake used. Stated as a limitation.

## Two weak candidates (T_G >= 4, p_fake < 0.01)

| TIC | Gaia DR4 | G | outer lap [d] | date err [d] | n_vis (in/out) | T_G | T_BP | T_RP | 2027 line-ups (u, UTC, +-err) |
|---|---|---|---|---|---|---|---|---|---|
| 237812312 | 3128223079105385472 | 13.37 | 641.709 | 23.1 | 58 (13/45) | **4.82** | 1.72 | -0.07 | u=90: 2027-02-13 06:01 +-23 d; u=270: 2027-05-27 07:48 +-23 d |
| 348608829 | 458468246824340992 | 14.21 | 1345.765 | 59.8 | 80 (45/35) | **4.30** | 0.09 | **5.38** | u=270: 2027-04-16 01:46 +-60 d |

* TIC 237812312: the G signal comes from 2-3 faint visits (largest residuals +0.010 and
  +0.015 mag) at u=80-87; BP and RP show nothing. Not confirmed.
* TIC 348608829: G and RP positive (RP 5.38), BP zero; the G residuals are positive out
  to du~15 deg (+0.009 mag near u=90, n=4) and negative far from line-up (-0.004 mag at
  du 60-90). Weak.
* Neither is in the 18 triply-eclipsing papers checked in 58-ds2-a (searched TIC numbers
  and Gaia ids in the source tarballs: no hit). arXiv title/abstract too. Not checked in
  SIMBAD (unreachable).

## ASAS-SN follow-up (top 20 by T_G; 40 requests = 20 resolve + 20 light curves)

`tgaia_asassn.py`: ASAS-SN v3 resolve by Gaia DR4 id worked for all 20 (after fixing a
float64 id-rounding bug - the first resolve attempt used rounded ids for 12 stars and
returned nothing). Light curves: quality 0, detected, mag_err < 0.3 (n = 1941-8166).
Folded on the outer lap with the same windows and the pair curve removed first with a
3-harmonic Fourier fit, then with a 100-bin pair-phase template
(`gaia_epoch_asassn_top20.csv`, `..._bin.csv`). **The ASAS-SN T values are not usable:**
they scatter from -37 to +49 with both signs (e.g. TIC 411419191 (gaia 6075909437026519552) +49, TIC 237812312
-37), dominated by the pair-eclipse/subtraction systematics and camera offsets, not by
the conjunction. No ASAS-SN confirmation or refutation. No TESS light was searched for
these stars (they are precisely the 1,554 not searched in TESS; the few with any TESS
sectors were `searched_in_tess = yes`).

## Limitations

* Dates: only the 616 stars with window fraction <= 0.5 are testable; the other 938 were
  not downloaded. For the 400 tested the window still covers 24-50% of the Gaia span, so
  a line-up dip is diluted by a factor ~5-50 in the in-window mean; the test is sensitive
  only to large dips (roughly >5-20%) or lucky coverage. This is why 400 stars give only
  a few T ~ 4-5.
* Quality cut: without it 5 false candidates appear; the cut was chosen after seeing that
  every first-round candidate was flagged. It removes ~half the visits. The bit meanings
  of `phot_ccd_proc_flags` could not be read (Gaia TAP returned 503 all evening).
* FAR-star fake not run. BP/RP use the same visit flags (their times differ by <1 min).
* No novelty claim. No SIMBAD/VizieR.

## Files

* `RULE_third_star_eclipses_gaia.md` (+ `.sha256`)
* `triple_eclipses_gaia.csv` - 381 tested stars, T_G/T_BP/T_RP, p_fake, candidate flag
* `cache/triple_eclipses_gaia/gaia_dates_1554.csv`, `top400_usable.csv`,
  `nss_orbit_all.csv`, `unsearched_1554.csv`, `far_dates.csv`, `gaia_epoch_test.csv`,
  `gaia_epoch_asassn_top20*.csv`, `epoch_csv/` (400 CSVs), `epoch_zip/` (134 requests)
* scripts: `tgaia_get.py`, `tdates.py`, `tgaia_epoch_dl.py`, `tgaia_epoch_test.py`,
  `tgaia_asassn.py`, `tfar_get.py`, `tfar_dates.py`
