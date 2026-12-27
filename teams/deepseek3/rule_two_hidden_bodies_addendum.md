# Addendum to rule_two_hidden_bodies (post-look diagnostics)

## 2026-12-26 01:34 UTC: clock curvature and near-degenerate solutions

The original rule used the linear clock baseline from the previous joint
analysis.  After seeing the first results I found that the clock allows a
strong one-parameter quadratic curvature.  I therefore added that single
column to the clock model **in both one- and two-orbit fits**, and report
both the original linear-baseline and this quadratic-baseline version.  This
is post-look and is labelled that way in `two_hidden_bodies.md`; it is not
being presented as pre-registered.

The unconstrained two-orbit optimiser also found two solutions in which the
two periods were almost equal (TIC 351246771: 1890.03 and 1890.22 d).  Their
clock/RV coefficients were huge and opposite, i.e. they cancel.  I do not
count near-duplicate periods or huge cancelling amplitudes as two bodies;
they are one-orbit overfitting.  For the physical check I impose the exact
same-orbit light-time/RV relation
`RV = c d(tau)/dt` (with a common sign, -1 in our convention) between the
clock and speed coefficients.

The 500-fake tests in `two_bodies_fakes_summary.csv` use as null the best
one-orbit fit **with the quadratic clock baseline**, add Gaussian noise at
the measured per-dataset scatter, and start each two-orbit refit from the
observed best two-orbit period pair.  Thus the p values are conditional on
that candidate period pair, not a full blind period-search calibration; a
full search can only make a second-orbit p larger.  These limitations are
stated in the report, and the verdict does not rely on the p value alone.
