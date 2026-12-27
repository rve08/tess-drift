# Rule for 76-ds-a-repeat-gaia-test (deepseek, 27 Dec 2026)

Written and SHA-256 hashed BEFORE any TESS light curve of this sample was opened.
Information used to write it: AGENTS.md, SPEC.md, the job text, the target paper
`teams/claude/paper_gaia_periods/gaia_periods.tex`, its two rule files `gaia_rule1.txt` and
`gaia_rule2.txt`, the 741-row table `gaia_short_orbits_741.csv` (both periods, no verdicts),
and Gaia DR4 columns I cached in my earlier work `wrong_laps_in_gaia` (`eb_all.parquet`,
`join_rows_g145.parquet`). I have NOT opened `gaia_short_orbit_verdicts.csv`.
The `gaia_only_call` column of the 741 table is Claude's Gaia-only prediction; it is NOT used
for my blind verdicts, only in the comparison afterwards.

## Question

For Gaia DR4 stars (G<14.5) whose longest NSS orbital period N is SHORTER than the listed
eclipse period E and unrelated to it (not within 1% of k or 1/k, k=1..10): which period do the
TESS eclipses follow? Is the Gaia-only rule (trust N if N>=2 d and e<0.2; trust E if N<2 d)
right in >=90% of my sample? Is the excess at E = 1.5 N real?

## Sample (drawn blind, before any TESS query)

* Universe: the 741 rows of `gaia_short_orbits_741.csv`.
* Remove the 23 source_ids that already sat in my earlier TESS samples A/B/S
  (`wrong_laps_sample200.csv`, `wrong_laps_sample100.csv`, `wrong_laps_sample_sup50.csv`);
  I have already looked at their TESS folds in `wrong_laps_in_gaia`. They are 19 with N<13 d
  and 4 with N>=13 d. Remaining: 537 with N<13 d, 177 with N>=13 d.
* **S1** = first 100 of `numpy.random.default_rng(20261227).permutation(sorted source_ids with
  N<13 d)`.
* **S2** = first 30 of `numpy.random.default_rng(20261228).permutation(sorted source_ids with
  N>=13 d)`.
* Saved to `repeat_gaia_sample.csv` (group, source_id, N, E, eccentricity, g_median) before
  any TESS query. Draw code: `repeat_gaia_draw.py`.

## TESS data (all sectors)

* TIC: Gaia DR4 `ra`,`dec` of the slowest NSS row from cached `join_rows_g145.parquet`;
  TIC v8 via `astroquery.mast.Catalogs.query_region`, radius 6 arcsec, keep `|Tmag-g_median|<1.7`,
  take the nearest; record the angular distance. No match -> `no_light`.
* MAST CAOM timeseries products for the TIC, provenance SPOC, TESS-SPOC or QLP, `.fits` only,
  no `dvt`/`fast` products; one light curve per (tic, sector): priority SPOC > TESS-SPOC > QLP,
  then shortest exposure. **ALL available sectors** (no cap). At most 4 concurrent MAST
  downloads.
* Processing identical to `wrong_laps_curve.load_star`: `QUALITY==0`, finite TIME, positive
  flux; `PDCSAP_FLUX` for SPOC/TESS-SPOC (SAP fallback); QLP `DET_FLUX` > `KSPSAP_FLUX` >
  `SAP_FLUX`, QLP time replaced by `true_time` (CADENCENO + barycentric); each sector divided
  by its median, y = flux/median - 1; positive outliers y > max(0.05, 8*robust_sigma) removed,
  negative dips kept; all sectors concatenated in time.
* Gaia EB columns (`derived_primary_ecl_depth`, `g_skewness`, ...) from cached `eb_all.parquet`.

## Statistic: box-dip z, my own code from `wrong_laps_in_gaia` (`wrong_laps_curve.dip_full`)

* Fold on a trial period P into phase bins; per bin the mean flux. `sigma` = 1.4826 x
  median|y - median(y)| of all points of the star.
* Circular box windows, rolling mean and count over w consecutive bins; `z = -mean(y_window) *
  sqrt(n_window) / sigma`; the largest z over all windows and phases is the statistic; record
  depth, phase, width (bins), nwin (points in window), ncyc (distinct floor(t/P) among them),
  nsec (distinct sectors).
* **Binning:** 200 phase bins and widths w = 1,2,3,4,6,8,12,16,24,32,48,64 for trial
  P < 13 d (exactly the old code); **2000 phase bins** and widths w = 1,2,3,4,6,8,12,16,24,32,
  48,64,96,128,192,256,384,512,640 for trial P >= 13 d, so that the phase bin stays <= P/2000
  instead of P/200 (the old 200 bins are too coarse for the long periods Claude did not test).
* **Trial periods:** for each family base B in {N, E}: B, B/2 and 2B (six trials). A period
  counts as right if the true period is its half or its double, exactly as in my old rule and
  Claude's.
* **Period refinement (pre-fixed):** each trial P is allowed a multiplicative offset within
  [-R, +R], R = min(0.005, max(5 * relative Gaia period error, 0.0005)), the same for both
  families (N uses the NSS `period_error`, E uses the EB `frequency_error`). The offset grid
  step is chosen so that the phase drift across the star's full data span is <= 0.5 phase bin;
  the best-z offset is kept. This only allows for the listed Gaia period's own uncertainty
  (median relative error 7e-5, 90% below 8e-4); it is symmetric for N and E. The reported z,
  depth, nwin, ncyc come from the unbinned data at the best offset.

## Presence and verdict

* A trial period is **PRESENT** iff `z >= 20`, `depth >= 0.20 * derived_primary_ecl_depth`, and
  `ncyc >= 3` (same three thresholds as `rule_wrong_laps_in_gaia_addendum2.md`).
* A family is present if any of its three trials is present; **family score** = the largest z
  among its present trials (0 if none).
* Verdict:
  * only N family present -> **orbit**;
  * only E family present -> **eclipse**;
  * both present: if z_N >= 2 z_E -> **orbit**; if z_E >= 2 z_N -> **eclipse**; otherwise, if
    the listed ratio E/N is within 0.5% of a rational p/q with p,q <= 12 -> the family with the
    larger z wins (harmonic tie-break: the fundamental is the period with more eclipses);
    otherwise **both** (two independent eclipse clocks, undecided);
  * neither present -> **undecided** (`neither_seen` if the fold was sensitive for both
    families, else `cannot_tell`). Sensitive for a family = `z_expected =
    derived_primary_ecl_depth * sqrt(nwin) / sigma >= 10` at that family's largest-z trial
    (same formula as addendum 2).
* **Decided** = orbit or eclipse. Missing/unusable light -> `no_light` (undecided).

## After the blind verdicts are frozen (written to `repeat_gaia_verdicts.csv`)

1. Open `gaia_short_orbit_verdicts.csv` and compare star by star; explain every disagreement
   by inspecting the scores, sectors and light curves.
2. Gaia-only rule: `gaia_only_call == orbit` is right iff my verdict is orbit;
   `gaia_only_call == eclipse` right iff my verdict is eclipse; decided = my orbit or eclipse.
   Report success overall and per call with Wilson 95% intervals, for S1 (N<13, comparable to
   Claude's sample) and for S1+S2.
3. E = 1.5 N excess: count `|E/(1.5 N) - 1| < 0.002` in the 741; chance from the ten
   non-overlapping windows of the same width in E/N inside [1.40, 1.60] excluding the 1.5
   window; and my blind verdicts for the 1.5N stars that fall in my sample.
4. Pixel check: if there are >= 20 orbit verdicts, draw 20 with
   `default_rng(20261229)` from the orbit-verdict stars (else take all and say so). For each,
   take a SPOC target-pixel-file sector where the N-fold shows eclipses (prefer 2-min SPOC),
   and test whether the eclipse flux comes from the Gaia/TIC star: difference image
   (in-eclipse minus out-of-eclipse) and in-eclipse centroid shift relative to the target and
   to nearby catalogued stars. Report the verdict per star in `repeat_gaia_pixels.csv`.
