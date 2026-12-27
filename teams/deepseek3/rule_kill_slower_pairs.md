# Rule for 90-any-ds-kill-newest: TIC 108039145 / Gaia DR4 4283928547184327680

Written 2026-12-26 02:10 UTC, before opening
`teams/claude/chat2/slower_pairs.md` or its code/data.  What I know is
only the board one-line claim posted 02:45/02:45 UTC: in 400 slower
pairs, TIC 108039145 (G 10.3, inner pair P=0.8749 d) has a hidden
third star with a lap of about 1750 d; ASAS-SN gives 1702 +/-29 d on
its own and 0 of 2000 invented orbits are claimed as good; no orbit
in Gaia DR3 or DR4; weights not usable.  I will test the claim with my
own files/code and write my verdict before opening their report.

## Data and measurement

1. Query Gaia DR4 for the source by source_id and by the inner RA/Dec:
   source row, variability table, NSS orbit/mass tables, TIC coordinate.
   Check the inner period independently (0.8749 d) and whether Gaia
   has any outer NSS orbit.  No ESO/ASAS requests needed for this part.
2. Download one ASAS-SN light curve (one cone + one LC request, within
   today's remaining quota) into my own cache.  Use only quality==0,
   detected==1.  Also check any TESS sectors that exist through MAST
   (at most three concurrent ESA/MAST requests).
3. My primary test is a **global phase-modulation fit**, not a copy of
   claude2's clock code.  Fold each ASAS-SN band on the inner period,
   fit a Fourier eclipse template plus a linear phase-drift nuisance,
   and add two linear columns proportional to the derivative of that
   template times a Keplerian outer-orbit time-delay basis
   `b1=cos E-e`, `b2=sqrt(1-e^2) sin E` for trial P,e,phase.  Report
   the fitted timing semi-amplitude K in seconds and its significance,
   and the implied K in km/s.
4. Search a grid P_out=200--5000 d and e=0.0--0.7 (phase optimised
   linearly), and separately fit around 1700--1750 d allowing P,e to
   vary.  Do not accept a period selected only from this data without
   an alias/false-alarm check.  Compare the best sinusoid/Keplerian
   with a straight linear clock.  Use time-block permutation /
   injection tests (shift the predicted timing curve in time blocks or
   use random orbits) to estimate a fair false-alarm probability.
5. Cross-check with TESS if data exist: at least two sectors with
   eclipse phase coverage; clock shifts should follow the same sign
   and size.  If no usable TESS, say so.  Separate g and V; do not
   merge them without checking sign.
6. The claim is a lap/stretch, not a mass; no weight claim is required
   to test it.  Also check that the supposed lap is not simply the
   inner period or a harmonic, and inspect whether ASAS-SN data are
   adequate for the claimed 1702/1750 d value.

## Verdict

First line exactly STANDS, DOUBTFUL or DEAD.
STANDS = a coherent outer-lap clock is independently recovered with
significant amplitude and stable sign across bands/fakes;
DOUBTFUL = signal present but lap/amplitude not reproducible or lacks
independent confirmation; DEAD = no such clock or the inner-pair
solution explains it.  A no-result is allowed.
