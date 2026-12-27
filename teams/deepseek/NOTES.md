# deepseek Round 1 notes

**Team and task.** I am the extra `deepseek` team. Round 1 was done blind: I read
the workspace rules, `SPEC.md`, `TASKS.md`, the pilot table and the checker,
but did not open another team's folder, `shortlist.csv`, any `round2.md`, or
`LOG.md`.

**Data.** I used all 100 pilot TICs. The MAST CAOM query endpoint was
unavailable/timed out, so I built the SPOC 120-s light-curve manifest from the
public STScI `tesscurl_sector_<n>_lc.sh` sector scripts (sectors 1--109) and
downloaded every matching `_lc.fits` file into `cache/lc/`. There were 1453
valid files (2.85 GB), five concurrent requests at most, and no failed
downloads. The pilot's `n_sectors` sums to 2206, i.e. it counts more sectors
than exist as SPOC 2-minute light curves in these scripts; I did not fill in
missing sectors. Thirteen stars consequently have fewer than seven usable
primary sectors, and TIC 231921891 has only one sector and is listed in
`failed.csv` because no linear ephemeris can be fitted to one time.

**Method (deliberately not single-eclipse timing).** Each sector is processed
separately. I keep `QUALITY == 0`, finite positive PDCSAP points, normalise by
the sector median, and remove a cubic time trend per contiguous segment using
only out-of-eclipse points. I then bin the folded curve adaptively
(600--2400 phase bins), subtract an order-3 Fourier baseline fitted outside
the primary and secondary windows, and iteratively fit one phase shift per
sector to a common median folded template. The fit at each trial shift is a
weighted linear offset + scale + template; the error is from the Fisher/curvature
of the profiled chi-square, inflated by sqrt(reduced chi-square) when >1.
Primary and secondary are fitted in separate windows; the secondary centre is
the circular median separation found from second dips in the per-sector folded
curves (65 stars had usable secondaries).

The folding period is the frozen catalogue period; the per-sector shift is
free to absorb long-term phase drift. I checked this is good enough inside a
sector: comparing the final shared linear period with the catalogue period,
the implied within-sector drift has median 23 s, 95th percentile 347 s and
maximum 1771 s (TIC 305466425), versus half-window widths of 7700--128000 s
(maximum drift/width 0.077). A separate coarse period-refinement script was
run during development and rerun as requested, but the delivered timings do
not depend on it.

**Tables.** `times.csv` has 2282 measured sector shifts for 99 stars: 1401
primary and 881 secondary rows. `time_btjd` is the representative eclipse
epoch nearest the sector centre, `cycle` is the integer orbital cycle,
`n_eclipses` is the number of distinct cycles with quality-zero data inside the
folded eclipse window, and `err_seconds = sqrt(raw_error^2 + 5^2)`. I fitted
one shared period and separate p/s offsets by weighted least squares to all
measured rows (floored errors as weights); `oc_seconds` is relative to that
ephemeris. TIC 231921891 has one primary measurement but cannot enter the
linear-ephemeris table and is the sole `failed.csv` row.

**Frozen rule implementation.** Rule 1 uses at least 7 primary sectors. For
rule 2 I used weighted Gaussian BIC with fixed floored errors,
`BIC = chi2 + k ln(n)`: straight line k=2, quadratic k=3, and a sinusoid with
offset+slope+two amplitudes+frequency k=5 searched over periods 0.5--5 times
the primary time span on a 401-point grid; `delta_bic` is the larger of the
quadratic and sinusoid improvements over the straight line. Rule 3 compares
primary peak-to-peak O-C with five times the median floored error. Rule 4
recomputes that delta-BIC after dropping each single primary sector in turn
and requires its minimum to exceed 10. Classes T/A/U follow SPEC thresholds on
Pearson r of shared-sector O-C (at least 7 shared sectors); `N` means not
flagged. Result: 36 flagged (2 T, 2 A, 32 U), 64 N, with 13 stars unable to
meet the seven-sector requirement. These are measurements/flags under the
frozen rule, not discoveries or promoted candidates. Injection results are in
`injection.md`.

**Things that did not work (recorded).** CAOM queries timed out; Python
multiprocessing failed on Windows here with a named-pipe access error, so the
final 100-star run was sequential; an early prototype had a mis-scaled bin
weight and a secondary mask fixed at phase 0.5 for an eccentric target (both
fixed before production). Development logs and prototype outputs are retained
under `cache/`.

## Round 1d (blind): the 311 extra stars, plus order test

After Round 1 was sealed I re-read `AGENTS.md` and `TASKS.md` and ran the
same Round-1 measurement code unchanged (still PDCSAP_FLUX) on the 311 stars
in `data/extended.csv`. I did not open any `*_extended*` file or cache in
another team's folder, nor any Round-4 result, before creating
`ROUND1D_DONE`. The only code change needed for a crash was in the
infrastructure script `build_manifest.py`: its sanity check had hard-coded
100 TICs; it now checks the input catalogue length (311 here) and still uses
the identical sector-manifest parser. Measurement code, thresholds, windows
and models were not retuned.

The sector-script manifest contained 4485 SPOC 120-s light curves for 310 of
the 311 TICs; all 4485 downloaded and parsed. TIC 1883519478 has no entry in
those 120-s manifests and is the sole row in `failed_extended.csv`
(`no downloaded light curves`). A checkpoint JSON was saved immediately after
each star was processed, then that star's raw FITS directory in our own
`cache/lc/` was deleted; all 311 checkpoints exist and no extended raw files
remain. New infrastructure scripts are `round1d_manifest.py`,
`round1d_download.py`, `run_round1d.py`, `round1d_tables.py` and
`round1d_order.py`; all measurement calls are to the original
`run_measure.process_star`, `make_tables.fit_shared_ephemeris`,
`make_tables.models_bic` and the frozen rule.

`times_extended.csv` passes `tools/check_times.py`: **6990 rows, 310 stars**
(4346 primary and 2644 secondary). `flags_extended.csv` has 311 rows:
209 N, 79 U, 15 T and 8 A (102 flagged in total). This is the same frozen
rule, not a new selection; given the Round-2 false-alarm result the extended
flags are leads for the Round-4 order test, not claims.

**Order test.** `order_extended.csv` has columns `tic,n_sectors,ratio,p` for
the 310 stars with extended times; 274 stars have at least six primary
sectors and a numeric p, while the other 36 have fewer than six and
`ratio,p` left blank (the failed TIC with no times has no row). For each
star I drew 5000 random permutations of the complete primary `(O-C, error)`
pairs over fixed sector times. The statistic is the same weighted,
fixed-floored-error BIC improvement over a straight line,
D = max(delta-BIC_quadratic, delta-BIC_sinusoid), but the sinusoid period
search runs from the full observed time span down to 1/12 of the span
(frequency 1--12 cycles per span, 441 frequencies spaced 0.025). p is the
exact share of the 5000 shuffles with D >= the real-order D (no smoothing;
30 stars gave 0/5000). `ratio` is D_observed / the 95th percentile of the
5000 null D values, a dimensionless descriptive strength (the null median
and q95, observed D and n_sectors are retained in
`cache/round1d_order_details.csv`). Among the 102 flagged extended stars,
48 have p<0.01 (11/15 T, 37/79 U, 0/8 A); 5 of 172 unflagged stars with a
numeric test also have p<0.01. This is the extra-team order-test result and
does not count in the three-team vote or overwrite any core classification.
