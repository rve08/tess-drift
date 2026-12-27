# Addendum 2 to rule_turning_orbits (2026-12-26, after the first light-curve pass)

The first pass over the selected 200 showed one clear fit-quality failure: a
broad, low-depth sector fit of TIC 364537633 (sector 65: HWHM 28 and 32 h on a
7.16-d orbit, depths ~0.5%) was marked usable by the provisional
`depth>0.002` test and produced an apparent 100x-too-fast turn.  It disappears
when the pre-registered >=5-sigma eclipse requirement is actually applied and
when fits wider than the orbit allow are rejected.  I therefore make the
following **quality veto**, after that look and before any final list:

- both eclipse depths must be >=5 times their fitted covariance errors;
- both half-widths must be <0.12 P (and the eclipse centres must not be at a
  bound; the out-of-bounds solutions are already excluded by the fit);
- a star still needs >=3 qualifying sectors spanning >=4.0 yr after these cuts;
- I did not lower the old selection thresholds to recover stars lost by the
  quality veto.  One sector per star cannot carry a steep slope: the original
  rule only required sign survival after drop-one, but the final table reports
  `drop_min_sig` and identifies curved/drop-one-fragile solutions explicitly;
  I will not call a candidate a discovery where the fit is carried by one
  sector.

Fits are rerun with the per-sector depth covariance saved
(`e_dp`, `e_ds`); the first-pass file is retained as
`turn_sector_times_v1.csv` for audit.  The original rule and addendum 1 are
unchanged.  The selection of the 200 and the 422-candidate count are unchanged;
only bad measurements are vetoed.
