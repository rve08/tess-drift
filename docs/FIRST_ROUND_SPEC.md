# Which known TESS binaries are eclipsing off schedule?
Written before any timing results were looked at (v1, 2026-12-24).

**Sample.** Villanova TESS EB catalogue: >=10 sectors, morphology 0.05-0.6, no flag, one signal,
0.7 < P < 12 d, Tmag < 12.5, ecliptic latitude < +78 deg (the northern viewing zone has already been
searched). Pilot = 100 targets in random order, seed 20261224 (`data/pilot.csv`).

**Data.** SPOC 120 s light curves (PDCSAP) from MAST, quality flag = 0.

**Measurement.** Time each primary and secondary eclipse separately, then average per sector.
Output one CSV: `tic,type(p|s),sector,time_btjd,cycle,oc_seconds,err_seconds,n_eclipses`.
`oc` is relative to a best-fit LINEAR ephemeris: one shared period, separate offsets for p and s.

**Detection rule (frozen).**
1. >=7 sectors with a primary time; errors get a 5 s floor added in quadrature.
2. A quadratic or a sinusoid beats the straight line on the primary by delta-BIC > 20.
3. Peak-to-peak O-C >= 5x the median error.
4. Not driven by one point: delta-BIC stays > 10 after dropping any single sector.
Class **T** (something tugging): secondaries track primaries, r > 0.7, >=7 shared sectors.
Class **A** (apsidal motion, or starspots): r < -0.5. Class **U**: unclear or no usable secondary.

**Promotion.** Candidate = flagged by all three teams with separate code. Then: check the literature,
nearby contaminating stars, starspots, sector-level clock errors. We report *candidates*, never discoveries.
