# Scope note for RULE_more_giants.md (written after the count, before seeing any new-star detection result)

The full sample count is **41,561 orbit rows / 41,379 unique source_ids**
(24 RA strips, see `more_giants_sample.csv`).  Gaia DataLink EPOCH_PHOTOMETRY
takes about 20-30 s per source; a 100-request parallel test achieved only
~3.3 source/s (100-150 worker loads; see logs).  A full pass over 41k sources
would therefore take roughly 3.5-5 hours of wall time.  This turn's practical
discovery pass is therefore:

- test **all** sources already cached from the first 6 strips (41,379 source
  pool; 1,040 epoch files already on disk) — about 1,000 rows;
- plus the **high-variability priority** subset with
  `phot_variable_score > 0.99998` (2,768 rows / 2,757 unique), plus the three
  controls force-included (TIC 150085705 is in the sample and in the
  priority subset; TIC 135917659 and V339 Cas are not in the luminous
  selection and are added from `dark_nss.csv` only for the control check);
- the priority subset is 6.7% of the sample and keeps all three controls
  (their scores are 0.999987, 0.999983 and 0.999992).  It is a **practical
  post-count restriction, not part of the pre-registered detection rule**;
  the full-sample result is therefore incomplete and any frequency of hits is
  conditional on this variability-selected subset.
- Every other source is reported in `more_giants.csv` as `no_epoch` if its
  epoch file is not downloaded before the report is closed.  No result is
  hidden; the count, priority definition, overlap and missing number are in
  the report.

All detection thresholds, rotations, widths and p-values are unchanged from
RULE_more_giants.md and its addendum.  SHA-256 recorded in
`RULE_more_giants_scope.sha256`.
