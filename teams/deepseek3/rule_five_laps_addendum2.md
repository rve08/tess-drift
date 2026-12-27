# Addendum 2 to rule_five_laps.md — permutation null corrected 2026-12-25 ~15:40

Written after a 10-fake pilot exposed a flaw in the literal "permute the
delay values while keeping the errors fixed" null, and before any
production (300-fake) run.  The rescue is logged in the report as a
failed first attempt.

## What failed

The timing errors are strongly heteroscedastic: some ASAS-SN blocks have
errors of tens of seconds, others of thousands, and the TESS points are
much more precise than most ASAS-SN blocks.  Permuting the raw delay
values while leaving `err_s` attached to the time rows therefore pairs
large delays with tiny errors by chance.  For TIC 458740670 the real
baseline chi2 is 455.8, while the fake baseline chi2 became 1,400 to
52,700, and 10/10 (then 20/20) fakes beat the real Delta-chi2 = 424.
That null is invalid, not evidence against the lap.

The Round-4 order test shuffles the `(value, error)` pairs together.
Doing that literally makes the weights of every fake different and would
need a full weighted grid per fake; the baseline (constant, slope, TESS
offset, V offset) would also have to stay the same.  We instead use the
heteroscedastic-safe equivalent (standardized-residual permutation
around the fitted baseline):

    for each pair separately:
        fit its linear baseline B*co on the real delays (same B: constant,
        slope, TESS offset, V offset);
        z_i = (y_i - (B*co)_i) / err_i ;
        for each of the 300 fakes draw a random permutation of z over
        the same times and set  y_fake(t_i) = (B*co)_i + err_i * z_perm(i).

This keeps the times, the error bars and the fitted baseline of the
real star, removes any time ordering beyond the baseline, and preserves
the weighted baseline chi2 exactly (sum z^2 is unchanged).  It is the
standard permutation test of the residuals about the null (no-orbit)
model.  Then the identical shared-period grid search (P 40-6000 d,
e 0-0.85, phi 24 values) is run for every fake, and its best grid
point is refined with the same `refine_joint` as for the real data.
The reported p_ref is the share of the 300 fakes whose refined
Delta-chi2 is at least the real refined Delta-chi2; p_grid is the same
comparison on the pre-refinement grid minima.

For the record: a first 10-fake and 20-fake pilot with raw-value
permutation is preserved in the report; those numbers are not used.
