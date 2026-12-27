# Rule for 28-ds2-b-gaia-sweep (fixed before scanning the unknown sample)

2026-12-25, deepseek2.  The rule was set after inspecting only the two known
controls (TIC 135917659 and V339 Cas) and 10 already-vetted negative control
stars from `cache/darkdisc/epoch2/` (the top-scatter stars checked in
`more_dark_discs.md`), not after looking at the other stars in the sweep.

## Input and queue

- Stars: `teams/claude/code/dark_disc_sweep/sample.csv` (3444 unique source_ids,
  Gaia DR4 side-on NSS orbits with P 100-2000 d, i 80-100 deg, G<14.5).
- Order: all part 1 rows in file order; then **part 2 with sr < 0.03**; then all
  part 3 rows; then the rest of part 2; then part 4.  This follows the job
  ("sample.csv, part 2 with sr under 0.03, then part 3") while still putting
  the un-solved eclipsing binaries first and covering the whole sample if
  time allows.  Every star's result is saved; no star is dropped.
- Data: Gaia DR4 `EPOCH_PHOTOMETRY` via DataLink
  (`RELEASE=Gaia DR4`, `RETRIEVAL_TYPE=EPOCH_PHOTOMETRY`, `FORMAT=csv`,
  one ID per request, numeric source_id).  Four requests in parallel, no more.
  Times `g_obs_time` are days since J2010-01-01; convert to BTJD by subtracting
  1802.5.  `g_flux`, `g_flux_error`, `bp_flux`, `bp_flux_error`, `rp_flux`,
  `rp_flux_error` are used; a valid G epoch has finite positive flux and
  error (flux > 2% of the median and error > 0).
- Only G is searched.  BP and RP are used afterwards for the "blue and red dim
  together" veto, not to improve the detection significance.
- Cache: `teams/deepseek2/cache/darkdisc/gaia_sweep/<source_id>.csv`.  An
  existing non-trivial valid CSV is reused (restartable).  `results.csv` /
  `results.jsonl` are appended after every star; the candidate list is saved
  after every 200 stars and at the end.  A failed request is retried twice
  with sleeping back-off; if HTTP 429/503 or 8 consecutive requests fail, the
  program stops asking, writes `STOPPED_SERVER_ERROR.txt` and leaves the state
  for a later restart.  No ASAS-SN or other network request is made here.

## Detection (same box idea and width limit as Claude's `find.py`)

For each star:
1. Normalize G: `f = g_flux/median(g_flux)`, `err = g_flux_error/median(g_flux)`.
   Robust scatter `mad = 1.4826*median(|f-median(f)|)` (MAD about the median).
   Weight error `s_i = max(err_i, 0.5*mad, 0.002)`; this is deliberately
   robust against ordinary photometric scatter and against formal errors being
   tiny for bright stars.  At least 30 valid G epochs are required.
2. Search the same box dip as `find.py`: fold on a period within
   `half = min(4*P_gaia_err, 0.02*P_gaia)` of the Gaia period, 300 phase bins,
   box widths `k/300` of a lap for `k in {1,2,3,4,6,8,11,15,20,27,36}`
   (0.3%-12% of a lap).  The best weighted signal-to-noise `sn`, period,
   centre `T` (BTJD), length `L` and depth `D` are saved.  This is a direct
   reimplementation of `find.py:box` with the Gaia data; no period is
   invented outside the Gaia uncertainty.
3. Align `T` by integer Gaia periods to the median time.  Compute the two
   conjunction times from the Gaia elements with `find.py:nu_t`:
   `T_conj = 936.875 + t_periastron + (E-e sinE)/(2pi)*P`, for
   `nu = 90-omega` and `nu = 270-omega` (t_periastron is relative to Gaia
   ref_epoch J2017.5 = BTJD 936.875).  `miss = min |T_conj-T|/P`.
4. **Coverage/repeatability** (`hit`, sparse-data version of
   `find.py:judge`): a lap counts as covered if at least one epoch lies
   within `+-max(0.5*L, 0.8 d)` of `T` modulo P.  It counts as a **hit** if
   the median flux of the points in that lap/window is below `1-0.4*D`.
   Require `covered >= 2`, `hit >= 2`, `hit >= 0.8*covered`.
5. **Width limit** (`find.py:limit`): use the Gaia Teff, G magnitude,
   parallax and orbit (with the same formulas as `find.py`) to get the
   radius R and the widest eclipse two normal stars as wide as the visible
   one can make, `lim=4R/v` at the relevant conjunction.  Require
   `L/lim > 2.5` (the "too long for a normal star" criterion of the ASAS-SN
   rule).
6. **Line-up date**: require `miss <= 0.04 + 0.25*L/P` (same tolerance as
   `find.py`).  This is the HIT condition; a dip on a wrong date is not a
   hit.
7. **Blue and red dim together**: in the same window and for the same epochs,
   compute normalized BP and RP fluxes (`bp_flux/median(bp_flux)`,
   `rp_flux/median(rp_flux)`).  Require at least 2 valid BP and at least 2
   valid RP points in the window, with median drops `d_bp = 1-median(BP)` and
   `d_rp = 1-median(RP)` both `> 0.4*D` and `|d_bp-d_rp| < 0.4*D`.  No colour
   excess is required (dark dust is grey).
8. **Candidate** (`find=True`): `sn > 8`, `D >= 0.04`, steps 3-7 all true.
   A lower `sn` or one failed check is recorded as a near-miss, not a
   candidate.  The actual SNR threshold is deliberately below find.py's 12
   because Gaia has ~100 epochs per star instead of thousands; it was checked
   that the two known controls are found and that none of the 10 vetted
   negative controls would pass.

The two known controls must come out as candidates by themselves:
TIC 135917659 = Gaia 5404908173836312448 and V339 Cas = Gaia
427087807010098048.  Their expected successes are part of the rule, not
tuning after seeing the sweep.

## Checks after the sweep

- Count candidates and list their metrics.
- For each candidate, examine its Gaia classification, light curve,
  phase coverage, neighbour/quality flags and whether it is already known.
- False-alarm indication: repeat the box search with shuffled phases or
  shifted lap numbers for the candidate list and for a random sample of
  stars; report how often the same thresholds fire.  (No result is hidden
  if a control fails.)
- Every download failure is written to `gaia_sweep_failed.csv` with the
  reason; no data are invented.

## Hash

The SHA-256 of this file is recorded in LOG.md at claim time before the bulk
download begins.
