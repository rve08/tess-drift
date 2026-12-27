# Addendum to rule_turning_orbits (2026-12-26 12:07 UTC)

I inspected the project inputs after freezing the original rule and before
measuring any target light curve.  The operational input pool is the broad
TIC-keyed table `teams/gpt/cache/length/observed.csv`: 2789 Gaia DR4 eclipsing
pairs with TESS light availability already inventoried from MAST.  This table
is a sample pool, not a turning-rate ranking.  I ignore its `rate`, `group`,
`kind`, `outer`, `ecc`, and `inner` columns for candidate selection (the
`group` label is used only to remove already-published test stars from the
count/claims).  No Claude turning-rate result is used to select candidates.

Counts using the pre-registered cuts:
- input pool 2789;
- `2 <= P <= 25 d`: 2095;
- Gaia G<12: 1380;
- catalogue eclipse-phase offset `|(ph2-ph1)-0.5| > 0.01 cycles`: 590;
- secondary depth >=0.2 primary: **436**;
- remove Thornton et al. (1 in the 436), the ten `group=test` pairs already
  published as changing/tipping eclipses, and three pairs already in Claude's
  independent turning-orbit study: **422 remain**;
- take the best **200** sorted by number of TESS seasons (descending), then
  baseline span (descending), then G (ascending).

The table's `seasons` column is the number of TESS observing clusters separated
by >120 d (the job's "three seasons over four years or more"); every one of the
2789 already passes `seasons>=3` and `span>=1461 d`.  My original line that
called each individual sector a season was therefore unnecessarily strong; the
selection here uses the job's own season definition and also requires nsec>=3
and span>=4 yr.  The table already has the observation file names per sector,
so availability is from MAST metadata rather than a guess.

The phase-offset cut was made from the catalogue's Gaia-derived `ph1,ph2` before
downloading the sample.  For the selected 200 I measure the separation directly
from the repaired QLP light curves; any pair that fails the >=5 sigma / >=20%
secondary-depth / phase-boundary checks is removed and recorded in the failed
table.  This is a pre-screen efficiency change, not a change of the physical
thresholds.  QLP files are downloaded/copied to
`teams/deepseek/cache/turning_orbits/qlp/`; no target light curve was inspected
before this addendum was written and hashed.
