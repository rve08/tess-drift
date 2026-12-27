# Rule for 7-v498cyg: independent test of V498 Cygni (TIC 13968858)

deepseek2, 2026-12-25, written before opening the V498 Cyg / TIC 13968858 row or
any light curve of it. I have read `teams/claude/RULE_quad_laps.md` and
`teams/claude/shared/README_quad_laps.md`; I have **not** opened
`teams/claude/chat4/more_laps.md`. I will not open it until my own result is
written in teams/deepseek2/v498cyg.md.

Question: is V498 Cygni two eclipsing pairs in a ~291-day mutual orbit (Gaia
DR4), do eclipse times of both pairs follow that orbit in opposite phase, how
heavy are the two pairs, and has the lap time been published before?

## Data and inputs

- Gaia DR4 NSS orbit and pair periods/T0 from `shared/quad_laps.csv` for
  TIC 13968858, plus a fresh Gaia TAP lookup of the same orbit and source row.
  I will verify the Gaia orbit from the epoch astrometry if practical.
- TESS light curves (SPOC 120 s if it exists, otherwise the available
  TESS-SPOC/QLP FFI light curve) for every available sector, quality 0.
  I keep raw downloads in teams/deepseek2/cache/v498cyg/.

## Tests (following RULE_quad_laps.md)

1. Reproduce the two eclipse clocks from the light curve: fold per sector,
   use an empirical template and fit one time shift per sector (and primary/
   secondary, if measurable) for pair A and pair B separately, after removing
   the eclipses of the other pair. Times are relative to a linear ephemeris
   with separate pair clocks (and separate primary/secondary offsets).
2. For each pair fit `T(t) = T0 + P*N + s*G + d*M` where
   `G(t) = (1-e^2) sin(v+w)/(1+e cos v) + e sin w` (light travel time,
   dimensionless; amplitude in seconds) and
   `M(t) = v - l + e sin v` (gravity, flat-orbit approximation; amplitude in
   seconds), with P_out, e, omega and the BTJD closest-approach date at or
   within 2 sigma of the Gaia values. (Gaia's TCB date is already the
   `t_peri_btjd_tcb` column; no conversion by me.) Leave M out if
   pair_period^2/(2*pi*lap_time) < 30 s. The delay size and sign are free.
3. Pass/fail/undecided exactly as in RULE_quad_laps.md: >5 sigma improvement
   over a steady clock in at least one pair; the two pairs run opposite (or
   the weaker is unmeasurable); Gaia's orbit does better than 95% of 300
   invented orbits (lap 100-1500 d, any phase and stretch); otherwise
   undecided. I will report swing amplitudes in seconds for A and B and their
   ratio (the pair weight ratio), the pair masses via Kepler's third law
   from the outer orbit and the photocentre amplitude correction (the two
   pairs have comparable light, so the observed photocentre amplitude is
   diluted; I will state the assumption used), and the fitted residual
   scatter and number of sectors.
4. Wrong-period / alias and monotonic background checks: compare the fitted
   P_out to the Gaia period, inspect the phase of the residuals, and test the
   opposite-sign expectation. A single-pair signal that is also fitted by
   one pair alone does not count as two-pair confirmation.
5. Novelty: search arXiv full text/metadata, SIMBAD and ADS/Google-accessible
   sources for V498 Cyg, TIC 13968858, its Gaia DR4 source id and the outer
   period; record exactly which sources returned useful matches. I will not
   trust a search that I did not actually open. If the lap time was found
   only in teams/claude/chat4/more_laps.md after my result, that is another
   team's claim, not independent evidence.
