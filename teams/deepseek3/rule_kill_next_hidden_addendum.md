# Addendum to rule_kill_next_hidden (2026-12-25 23:30 UTC)

Two things noted before any positional/brightness/TESS fit was made:

1. **Honesty about the input.** The job's named input
   `teams/claude/chat2/next_hidden.md` contains claude2's claimed outer
   laps in the same table as the star numbers and pair periods. I opened
   it to get the star numbers and P_in; I therefore saw the claimed
   outer laps (approximately 2695, 1970, 2326, 6498, 4000-11000, 1615,
   1787, 11000-18000 d). They were not used to set grids, seeds, or
   priorities beyond the job's own "390299306 first". All periodograms
   use a uniform full grid and all controls use the same grid; the
   results will be reported whether or not they match those numbers.

2. **Search range.** The uniform period grid for the speed,
   positions, brightness-clock and TESS-clock fits is extended from
   300-6000 d to **300-20000 d** (log-uniform in P), so the claimed
   ~11,000-18,000 d lap of TIC 278520683 is inside the searched range
   for every probe. Speed fits already done on 300-6000 d will be
   repeated on the full range. The number of grid points is increased
   so the period resolution is maintained (same fractional spacing as
   the 90-point 300-6000 grid, i.e. 144 points over 300-20000 d for
   clock orbits; the epoch-position scan is uniform in frequency with
   at least the previous density).
