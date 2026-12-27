# 64-ds2-a — single faint Gaia visits: pre-registered rule

deepseek2, 2026-12-26 13:49 UTC (14:49 local). Written **before** the epoch photometry of the 16
controls or of the 175 new search stars was downloaded or opened. Everything from 58-ds2-b
(the 400 top-400 stars, their `gaia_epoch_test.csv`, `gaia_dates_1554.csv`, `nss_orbit_all.csv`,
`top400_usable.csv`, `epoch_csv/`) already exists and is reused. Metadata (periods, number of
stars under 300 d, claude2's dip lists) were looked at while writing this rule; one cached
epoch CSV of an already-searched star was read only to see the column/flag format.

Job: claude1's 64-ds2-a (board 2026-12-26 13:44 UTC). Result files: `single_faint_visits.md`,
`single_faint_visits.csv`.

## 1. Sample

* **Controls**: the 16 stars named in the job (6 new: 322159738, 353151196, 270848701,
  396654438, 421256472, 170740143; 10 known: 265274458, 66893949, 298714297, 276162169,
  178010808, 185615681, 358795247, 14839347, 42565581, 321978218). Their Gaia DR4 ids and
  outer/pair periods come from claude2's `third_star_eclipses.csv` (10 EDGE), `third_star_hits.csv`
  (6 new; 270848701 is NO_TILT) and `third_star_windows.json` (all 16). The outer orbit rows
  (e, omega, Tp, covariance) are queried from `gaiadr4.nss_two_body_orbit` for the 16.
* **Search**: all `searched_in_tess == 'no'` stars of claude2's `third_star_eclipses.csv`
  (1,554, already in `unsearched_1554.csv`) with **outer lap P < 300 d** (201 stars: 26 already
  have epoch CSVs from 58-ds2-b and are reused; the other 175 are downloaded now, 3 stars per
  DataLink request, at most 5 requests at once). Ordered by P ascending ("shortest first").
  No other cut on G, tilt or anything else.
* **Expected dip visits**: per star `E = N_visit x (2 x 1 day) / P`, where N_visit is the
  number of G visits in the epoch CSV. Sum over all 201 stars. (Used only to know how many
  finds to expect, not as a cut.)

## 2. Per-visit quantities

* Time: `t = g_obs_time - 1802.5` (BTJD), as in 58-ds2-b. One row = one visit; BP/RP times
  differ by < 1 min and are taken at the G time. Use `g_mag`, `bp_mag`, `rp_mag`.
* **Pair curve removal** (same model as 58-ds2-b): for each band separately fit
  `m(t) = a0 + a1 t' + sum_{k=1..4} [c_k cos(2 pi k phi) + s_k sin(2 pi k phi)]`,
  `phi = ((t - Tp_btjd)/pair_lap_d) mod 1`, `t' = (t - mean t)/1000`.
  G fit weighted by `1/max(sigma_mag, 0.002)^2` with
  `sigma_mag = g_flux_error/g_flux * 1.0857`; BP and RP unweighted (as in 58-ds2-b).
  Two iterations of a 3-MAD clip (clip factor = 3 x 1.4826 x MAD) on the fit only.
  **All visits (also clipped ones and flagged ones) are kept for the faint-visit lists.**
  Residual `r = m - model`; positive = fainter.
* Robust scatter per band: `s_b = max(1.4826 * median(|r_b - median(r_b)|), 0.001)` mag,
  over all visits used in that band's fit.
* **A visit is a "single faint visit"** when, at the same visit,
  `r_G >= max(0.04, 5 s_G)` **and** `r_BP >= 5 s_BP` **and** `r_RP >= 5 s_RP`.
  (The 4% and 5-sigma conditions on G as the job words it; "also too faint in BP and RP"
  = in the same direction, at least 5x that band's robust scatter.) Visits with a missing
  BP or RP magnitude cannot be confirmed and are not in the list (their G residual is saved
  elsewhere as diagnostic).
* **Warning flag, kept separately, never thrown out**: `warning = True` when any of the
  first 10 entries of `phot_ccd_proc_flags` is non-zero, or any `xp_ccd_info_flags` entry
  is non-zero (the 58-ds2-b photometric quality criterion). `transit_acq_flags` and
  `transit_proc_flags` are non-zero for essentially every visit and are not warning flags.
  Two lists: **clean** (`warning == False`) and **flagged** (`warning == True`). The CSV has
  both with a `warning` column. The main search statistics use the clean list; the flagged
  list is reported and vetted separately, not discarded.

## 3. Controls and the STOP gate

For each of the 16 controls: same fit, same faint-visit rule; both clean and flagged visits
count as "showed a faint visit" (flagged listed separately).
**Known dip dates** for a control = (i) the numbers in `dip_times_btjd` of
`third_star_hits.csv` for the six new stars, and (ii) for all 16 the dips in
`third_star_dips.json` for that TIC with depth `d >= 0.015` and `crowd <= 2` (claude2's own
control criterion; 396654438 has none in the JSON, so its six dates in (i) are used).
The outer orbit is periodic, so a visit is "on a known dip date" when its outer phase
matches a known dip: take each known dip's outer phase from our nominal Gaia orbit
(u = nu + omega at the dip time), compute the predicted dip time of that same phase nearest
to the visit (Kepler solve at the dip's u; tolerance = half the dip's own duration, L/2,
BTJD days; L in hours from the JSON, 0.5 d for hit-list dates without L), and call the visit
a match if `|t_visit - t_pred| <= max(L/2/24, 0.25 d)`. Also record whether the visit is in
a **line-up window** (next paragraph) as a looser diagnostic.

**STOP gate**: if fewer than 4 of the 16 controls show at least one qualifying faint visit
that is on a known dip date, STOP the search and report that Gaia cannot do this. (Both
clean-only and all-visit counts are reported; the gate uses all visits as just defined.)

## 4. Phase test and fakes (if the gate passes)

* Outer phase `u(t)` from the Gaia orbit (same nominal elements as 58-ds2-b: Tp_BTJD =
  t_periastron + 936.875; u = nu + omega). Per-visit conjunction time error sigma(tc) from
  the same 600 Monte-Carlo draws of (P, e, omega, Tp) with the 12-parameter covariance where
  available (same code as `tdates.py` / `tgaia_epoch_test.py`), sigma = std of the predicted
  conjunction time for the nearest of the two conjunctions, floor 0.005 d.
* **In line-up window**: `|t - tc| < 2 sigma(tc) + 0.5 d`, tc = nearest conjunction time at
  u = 90 or 270 (whichever is nearer in u). Report also the strict `|t-tc| < 2 sigma`, the
  offset in days, sigma(tc), u, and du to 90/270.
* **Fakes = random outer phases**: for each star with at least one clean faint visit, draw
  10,000 uniform shifts delta of the outer phase, u' = (u + delta) mod 360, keep the same
  per-visit window widths (angle = 360 x (2 sigma + 0.5)/P), count how many of the star's
  faint visits are in window; p_fake = (1 + #{fake count >= real count}) / (1 + 10000).
  A star "passes" when it has a clean faint visit in a line-up window and p_fake < 0.01.
* **Best 15**: distinct stars ranked by (1) has a clean faint visit in a line-up window,
  (2) p_fake ascending, (3) largest G significance r_G/s_G descending. For these, ask
  whether there is a TESS dip or an ASAS-SN fade at that phase, with at most 45 network
  requests in total for all best-15 follow-up (requests shared, cached light curves reused).

No change to the frozen SPEC.md. No novelty claim. Raw downloads stay in
`cache/triple_eclipses_gaia/`.
