# Rule for 65-ds-a: wrong fast laps in Gaia DR4 vari_eclipsing_binary

deepseek, 2026-12-26, written **before** any cross-match query result or any TESS look for this job.
Frozen; practical measurement details may be added in an addendum written before final counts.

## Sample and periods

* **Sample.** All `gaiadr4.vari_eclipsing_binary` sources joined on `source_id` to
  `gaiadr4.gaia_source` with `phot_g_mean_mag < 14.5`, that have at least one row in
  `gaiadr4.nss_two_body_orbit` (any `solution_type`). One line per source; all NSS rows of the
  source are kept.
* **Fast lap** `P_eb = 1/frequency` from `vari_eclipsing_binary` (the period that the eclipsing-pair
  table reports). `frequency_error` gives its formal error.
* **Orbit lap** `P_nss = period` from each NSS row. For each (source, NSS row) compute
  `q = P_nss / P_eb`.

## Groups (source level, precedence same > simple multiple > other)

1. `same`: some NSS row has `|q - 1| <= 0.01`.
2. `simple_multiple`: no `same` row, but some NSS row has `q` within 1 per cent of an integer
   `k = 2..10`, or within 1 per cent of `1/k` for `k = 2..10` (i.e. P_eb is 2..10 times P_nss or
   P_nss is 2..10 times P_eb).
3. `other`: everything else. This includes real outer third-body orbits around an inner eclipsing
   pair and possibly wrong fast laps. **Not called wrong.**

The matched NSS row for a `same`/`simple_multiple` source is the row giving the closest relative
match (smallest |q-1| or |q-k|/k). For an `other` source the **slow row** is the longest-period NSS
row of that source; its `solution_type` is the orbit type used in the counts.

The 1 per cent tolerance is reported alongside 0.3 per cent and 2 per cent as a robustness check;
the classification itself is not changed.

* **Counts** will be given by group, by NSS `solution_type` of the matched/slow row, and by number
  of Gaia visits. Visits = `phot_g_n_obs` of that NSS row (number of G photometry measurements
  considered); for SB1/SB2 rows `rv_n_obs_primary` is shown separately. Visit bins: sample
  quartiles of `phot_g_n_obs` (cut points fixed from the full sample before looking at TESS).

## Random samples

* **Sample A (200):** uniformly random 200 sources from group `other`, numpy
  `default_rng(20261226)`, one draw, sorted by `source_id`. Written to `wrong_laps_sample200.csv`
  **before** any TESS data are opened for it. Each star gets a TESS verdict.
* **Sample B (100):** uniformly random 100 further `other` sources not in sample A, numpy
  `default_rng(20261227)`, written to `wrong_laps_sample100.csv` before its TESS look. Sample B is
  used only to test a mark chosen on sample A (and the mark threshold is fixed before sample B is
  opened).

## TESS verdict for a sampled source

For each sample-A/B star download TESS light curves (SPOC 2-min PDCSAP first; TESS-SPOC or QLP
FFI where no SPOC exists), quality-good points only, one median-normalised curve per sector.
At most 3 downloads at a time; save every 50 stars. Fold every sector at (i) `P_eb` and (ii)
`P_nss`; search all phases for a repeating eclipse-shaped dip, with the significance calibrated by
shuffling the phase order of the same light curve (and by injected dips of known depth, where a
light curve is quiet). A period is **present** when a dip repeats at that period with >=5 sigma
phase-folded significance and the same phase in more than one cycle or a single cycle with
>=8 sigma and multiple points in the dip; otherwise **not seen** when the light curve has enough
coverage to have seen the Gaia eclipse depth (Gaia `derived_primary_ecl_depth`, and for the slow
lap a geometric estimate), else **cannot tell**.

Verdicts, one per star:
* `both` — fast and slow both present: a real triple (two eclipsing clocks / two eclipses), not a
  wrong EB period.
* `fast_only` — fast pair present, slow not seen: the EB row's pair is real.
* `slow_only` — no fast pair, slow present: the EB table's fast lap is false (a wrong lap).
* `neither` / `cannot_tell` — separately recorded; not counted as false.

The point estimate of the false fraction is the `slow_only` share among classifiable sample-A
stars (and among all 200 with the unclassifiable kept out, reported both ways); the error is the
binomial standard error (Wilson interval reported). The same is done within the Gaia-mark groups.

## Mark and second sample

From Gaia's own columns only (no TESS), look for a mark that separates sample-A `slow_only` from
the rest: `frequency_error`, the frequency's quality columns (`global_ranking`,
`classification_score`, `model_type`), Gaia eclipse depth/duration, `phot_g_n_obs`,
`rv_n_obs_primary`, `astrometric_n_obs_al`, NSS `solution_type`/`subtype`, `significance`, `gof`,
`bic`, `flags`, NSS inclination/eccentricity, and closeness of `P_eb` or a frequency to a beat
with Gaia's 6-hour turn or 63-day rhythm. One simple threshold/rule is chosen on sample A, then
applied unchanged to sample B (100 fresh `other` stars) for its sensitivity, specificity and
false-lap count. Any rule fitted after seeing sample B is labelled exploratory.

## Claude2's 1,725

Cross-match `teams/claude/chat2/third_star_eclipses.csv` (1,725 EDGE stars) to the Gaia DR4 join by
`gaia_dr4` (= source_id). Report how many have EB `frequency` lap class `other` (with slow row
longer than the EB lap), how many are `same`/`simple_multiple`, and how many of the `other` ones
carry the frozen sample-A mark; list the marked stars with TIC/Gaia ids. The 83 slow eclipsers of
my previous report are checked explicitly.

## Files

`rule_wrong_laps_in_gaia.md` (this file), SHA-256 in `rule_wrong_laps_in_gaia.sha256`,
`wrong_laps_in_gaia.md/.csv` and the sample/light-curve files; raw Gaia and TESS responses under
`teams/deepseek/cache/wrong_laps/`.
