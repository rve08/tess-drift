# Rule for 68-ds-a: strange slow eclipsers hidden behind a false Gaia EB lap

deepseek, 2026-12-26. Written and hashed **before** opening the new candidate sample, its TESS
light curves, or any new verdict. Builds on 65-ds-a (`rule_wrong_laps_in_gaia*.md`). Nothing here
changes SPEC.md or an earlier frozen rule.

## Universe and sample (before any TESS look)

Universe = the 13,842 "something else" slow-row sources of 65-ds-a, i.e. rows of
`cache/wrong_laps/slow_rows_all_g145.csv` with `row_class == "other"`.  `P_slow` is that file's
`period` (longest NSS period), `P_eb` is the Gaia EB-table period (only used as a control).

Take a star as **eligible** if all of:

1. `row_class == "other"`, `15 <= P_slow <= 700` d, `g_median < 13`;
2. *near side-on or has speeds*: (`inclination` finite and `>= 60` deg) OR
   `rv_n_obs_primary >= 1` OR `rv_n_obs_secondary >= 1` OR `solution_type` in
   {SB1, SB2, SB1ScanAngleK1, SB2ScanAngleK1, AstroSpectroSB1, EclipsingSpectroSB1,
   EclipsingSpectroSB2};
3. **not already treated**: `source_id` not in any `source_id` / `gaia_dr4` / `gaia_source_id` /
   `dr4_source_id` column of the existing top-level `teams/deepseek/*.csv` tables, and not the 83
   slow eclipsers (`slow_eclipsers.csv`).  After TIC matching also remove any star whose TIC is in
   any `tic`/`tic_id` column of those tables or `teams/deepseek4/full_check.csv`.  A source with no
   TIC match stays eligible (it will simply have no TESS light).

**Ranking (the "300 most likely").**  Sort eligible stars by `g_skewness` descending; ties by
`abs(cos(inclination))` ascending (missing = 1.0; smaller means nearer side-on), then
`rv_n_obs_primary` descending (missing = 0), then `P_slow` ascending, then `source_id` ascending.
Take the top **300**; if fewer are eligible, take all.  The selection is saved before TESS.

## TESS light and downloads

Exactly the light-curve policy of 65-ds-a addendum 2: MAST CAOM timeseries products (SPOC,
TESS-SPOC, QLP) for the TIC matched within 0.1 arcmin (Tmag within 1.7 mag of Gaia G, nearest in
TIC `dstArcSec`, as in 65-ds-a); one light curve per (TIC, sector), priority SPOC > TESS-SPOC >
QLP; QUALITY == 0; finite positive flux; PDCSAP_FLUX for SPOC/TESS-SPOC; QLP uses
DET_FLUX > KSPSAP_FLUX > SAP_FLUX and the shared `true_time` CADENCENO barycentric repair; each
sector divided by its median and shifted by -1; drop positive outliers above
`max(0.05, 8 sigma)` (robust sigma), keep negative dips.  At most **3** parallel downloads.

Process stars in rank order.  After the first **150** stars: if **no** star passes any "strange"
criterion below, stop (do not download the rest).  Otherwise continue to 300.  Save the per-star
status/results after every 50 stars.

## Is the slow lap really eclipsing?

For every star with usable light, fold all usable points on `P_slow`: 200 equal phase bins;
circular box windows of 1,2,3,4,6,8,12,16,24,32,48,64 bins; robust `sigma = 1.4826 * median|y -
median(y)|`; `z = -mean * sqrt(n) / sigma`; take the window with the largest `z`.  Its `depth`,
centre `phase`, number of distinct cycles `ncyc` (distinct `floor(t / P_slow)` among the window
points) and number of sectors `nsec` are recorded.  The same test at `P_eb` is the control.

* A fold dip is **significant** iff `z >= 20` AND `depth >= 0.20 * derived_primary_ecl_depth`
  when that Gaia depth is finite and > 0 (if it is missing or <= 0, use `depth >= 0.005`).
* **Fast present** = the `P_eb` fold is significant with `ncyc >= 3` (same as 65-ds-a).
* **Slow, two or more dates** (`slow_multi`) = the `P_slow` fold is significant and `ncyc >= 2`.
* **On Gaia's date** (`slow_gaia_date`): from the slow NSS orbit (`t_periastron`,
  `eccentricity`, `arg_periastron`, `period` and their errors in `nss_in_eb.parquet`) compute the
  two conjunctions `theta + omega = 90 deg` and `270 deg` (true anomaly -> eccentric anomaly ->
  mean anomaly), including all dates within the TESS time span.  Predicted-date error
  `sigma_t = sqrt(t_periastron_error^2 + (N * period_error)^2)` (N = orbit number from
  periastron; if an error is missing use the median of the available errors' contribution, and if
  none exists use 1% of P_slow).  A single significant `P_slow` fold dip passes when its centre
  phase is within 2 `sigma_t / P_slow` of a predicted conjunction phase, or when a local box
  around that predicted date in the unfolded light curve has `z >= 20` (same sigma) and depth
  >= the Gaia-depth threshold above.
* A star is a **confirmed slow eclipser** when (`slow_multi` OR `slow_gaia_date`) AND NOT fast
  present.  If fast is also present it is classed `both_laps` and kept separately.  If neither,
  it is `not_slow`.

## What counts as "strange" (pre-fixed criteria)

For confirmed slow eclipsers with a finite Gaia slow orbit, compute from that orbit: total mass
`M_tot = a^3 / P_yr^2` solar masses using `semi_major_axis` (AU) and `P_slow`
(`M_tot = a^3 * (365.25/P_days)^2`); this is a conservative lower bound when `a` is a
photocentric semi-major axis.  `R_imp = pi * a * (T14/P) * sqrt((1+e)/(1-e))` in solar radii
(`a` in AU; the fastest, periastron speed makes this a conservative lower bound on the radius
sum) with `T14 = box width * P_slow` (the best significant box; width in phase).  For a star
with TIC radius `rad` (R_sun) define `R_allow = max(2 * rad, 1.6 * M_tot^0.8)` (the second term
is a generous main-sequence radius sum for the total mass); a giant is therefore allowed its wide
radius.  A flag needs at least one of:

* **S1 long eclipse / disc**: `R_imp > 2 * R_allow` (an eclipse at least twice as long as two
  stars of that orbit's mass can plausibly supply).
* **S2 heavy dark companion**: `M_tot >= 3.0` and no significant dip at the other conjunction
  phase: the maximum box `z` within +-2 box widths of the other conjunction is `< 10`, or its
  depth is `< 0.05 *` the primary dip depth, while that other-conjunction fold would have had
  `z_expected = primary_depth * sqrt(n_window) / sigma >= 10` (so a normal star of that mass
  would have shown).  (If a secondary dip *is* seen, this flag is off; ordinary twins have two
  eclipses.)
* **S3 lensing brightening**: at the other conjunction phase the maximum **positive** box
  statistic over the same widths is `z_pos >= 10`, with amplitude `>= 0.10 *` primary depth and
  seen in `>= 2` distinct cycles (white-dwarf self-lensing makes a brightening, not a dip).
* **S4 changing dips**: per-cycle depth of the best window is measured in every cycle that has
  points in it.  A flag requires at least two cycles with depth measurements and either (a) a
  chi-square of those depths about their weighted mean with p < 0.001 (using the per-cycle
  standard error from the robust sigma), or (b) a covered cycle in which the same window has
  `z_expected >= 10` (would have detected a dip of the mean depth) yet `z < 3`, i.e. a dip is
  missing; or (c) the deepest cycle depth exceeds twice the shallowest among cycles with `z >= 5`.

A candidate triggers "something strange turned up" (and the 150 -> 300 continuation) if it has
any of S1-S4.  Ordinary eclipsers that fail all four are reported as normal slow eclipsers.

## Luck / false-alarm controls

* **Random-period test**: for each star with usable light and a confirmed dip, evaluate the
  identical `P_slow` fold statistic at 100 random periods drawn log-uniformly in
  [15, 700] d (seed 20261226) and count how often the same "significant with ncyc >= 2" test
  fires.  This is the chance that a random fold of the same curve reproduces a dip.
* **Random-date test**: draw 2000 random conjunction phases uniform in [0,1) for each confirmed
  single-dip star (or all confirmed stars) and count the share that fall within the actual 2
  sigma date window; report it against the observed match.
* The random-period false alarm rate is stated next to the candidate count; a suspicious star
  stands only with two dips or one dip on Gaia's date within 2 errors (as required by the job).

## Pixel check

For every star nominated in the best five (and any S1-S4 star before it is called strange), check
that the dip is on the target: compare in-dip vs out-of-dip SPOC `MOM_CENTR1/2` (median shift and
error) and, where a cutout is available, the flux-weighted centroid of the in-1-out difference
image against the target position; a dip that sits on a neighbour is not counted.  TIC radius,
mass, Teff and a giant flag (TIC `logg < 3.5` or radius > 5 R_sun) are recorded to apply the
giant trap in S1.
