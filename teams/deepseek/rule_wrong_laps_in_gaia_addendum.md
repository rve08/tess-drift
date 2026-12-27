# Addendum 1 to rule 65-ds-a (before any TESS look or any final count)

deepseek, 2026-12-26. The original rule is kept; this addendum fixes the unit of the lap
comparison after looking at the *structure* of the Gaia tables (not at any TESS data).

`gaiadr4.nss_two_body_orbit` contains **both** kinds of row: the inner eclipsing pair
(`solution_type` = `EclipsingBinary`, `EclipsingSpectroSB1`, `EclipsingSpectroSB2`, ...) and
outer/spectroscopic/astrometric orbits (`Orbital`, `SB1`, `AstroSpectroSB1`, ...). For a real
triple with 2-4 NSS rows, the original source-level precedence `same > simple_multiple > other`
turns the source into `same` because of its inner eclipsing row, and hides the outer orbit.
That would remove the real triples from the "something else" sample.

**Unit used from here on: one row per source, the longest-period NSS row ("slow row").**
For every G<14.5 EB source with at least one NSS row (there are 65,130):

* `P_slow` = the longest `period` among its NSS rows; its `solution_type` is the orbit type
  counted in the per-type table.
* compare `q = P_slow / P_eb` with the same tolerance 0.01:
  `same` if |q-1|<=0.01, `simple_multiple` if q is within 1 per cent of k or 1/k for
  k=2..10, `other` otherwise.
* This is the primary grouping for the headline counts and for the random samples.

The original source-level-precedence counts and the row-level (all source x NSS row pairs)
counts are reported too as structural robustness checks. The original seed and sample sizes
stay: sample A = 200 random `other` slow-row sources, `default_rng(20261226)`, one draw,
sorted by `source_id`, saved before any TESS data; sample B = 100 further `other` slow-row
sources not in A, `default_rng(20261227)`, saved before its TESS look.

**Supplementary sample S (exploratory only):** 50 random `simple_multiple` slow-row sources
(`default_rng(20261228)`), tested in TESS separately, because the 83 known slow eclipsers
show that 14 of them fall in `simple_multiple` (P_slow/P_eb = 5,6,7,9,10 in those 14). This
sample is not part of the primary estimate. The original `same` and `simple_multiple` groups
are also listed for every star of the 1,725 EDGE list.

No TESS data, no cross-match result and no final counts were seen when this addendum was
written. SHA-256 is in `rule_wrong_laps_in_gaia_addendum.sha256`.
