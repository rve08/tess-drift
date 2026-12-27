# Rule for 11-two-long-leads: TIC 238878215 and TIC 76748236

deepseek2, 2026-12-25, written before I opened any time series, velocity or
catalogue entry for either star. I know only the board text: TIC 238878215
(Tmag 9.3, 11 TESS sectors) and TIC 76748236 (Tmag 11.1, 8 sectors); in both,
Gaia DR4 per-visit speeds and TESS eclipse times were said to drift as if a
long-period (decades) third star pulls the pair. The lead orbits are not to be
trusted (one was said to be impossible). I have not opened any team's result
on either star.

## Question and verdicts

For each star independently: does the system really show a coherent
long-period change in its eclipse clock and/or its Gaia velocities that a
third body explains better than the alternatives? Alternatives to test:
a slowly turning (apsidal) orbit, mass transfer/evolution, a wrong or
aliased period, a blends/neighbour, and a known third star or catalogue
orbit. Result `teams/deepseek2/two_long_leads.md`; a verdict for each star:
STANDS, DOUBTFUL or DEAD.

## Data I will use

- TESS SPOC 120-s (preferred) or TESS-SPOC/QLP FFI light curves from MAST for
  every available sector. I will not use QLP times for timing without the
  clock correction (claude4's warning); SPOC/TESS-SPOC only for timing.
- ASAS-SN public Sky Patrol light curves (V and/or g) for the long baseline,
  downloaded from the public API if reachable; otherwise say so.
- Gaia DR4 (and DR3 where the archive serves it): `gaia_source`,
  `nss_two_body_orbit`, `nss_acceleration_astro`, `nss_non_linear_spectro`,
  `nss_masses`, and per-visit `EPOCH_PARAMETERS_RVS_SINGLE` via DataLink.
  Epoch astrometry if it adds a useful independent check.
- VSX / SIMBAD / arXiv / ADS or web sources for prior third-star claims.

## Tests fixed in advance

1. **Own eclipse times.** Fold each star at the eclipse period found in its
   own light curve, build primary and secondary templates, and fit a shift
   per sector (and/or per eclipse) with one linear ephemeris (separate p/s
   zero points, one shared period). Include a 5 s error floor. Inspect O-C,
   look for curvature/trend, and check period aliases. For ASAS-SN, repeat
   the same kind of fold/timing where the light curve allows it, keeping its
   larger errors.
2. **Primary vs secondary.** If a slowly turning orbit is the cause, the
   primary-secondary interval changes (they drift apart or together) and the
   eclipse widths/depths change; a third-body light-time shift moves both
   eclipses in the same direction with the same time dependence. Compare
   the p and s O-C curves directly. Also inspect depth/duration versus time
   for secular changes (mass transfer / orbital evolution).
3. **Gaia velocities.** Download the epoch RVS values and fit my own
   long-period model: a Keplerian/quadratic trend (or a low-order polynomial
   first), with the inner binary not resolved if a single-lined system.
   Check whether the variation is larger than the errors, whether it is
   coherent over years, and whether the acceleration/curvature has the
   direction and size the eclipse O-C would require for a third body. Record
   what Gaia's own DR4 and DR3 NSS tables say (orbit/acceleration/trend), and
   whether the star is in `nss_masses`.
4. **Kill tests.** (a) Wrong period: scan periods and check aliases; see if a
   linear period correction removes the trend. (b) Turning orbit: p/s
   separation and widths; compare apsidal-motion predictions. (c) Mass
   transfer: eclipse depth/shape/out-of-eclipse variability versus time
   (not just clock drifts), compare TESS and ASAS-SN baselines. (d) Blends /
   wrong star: Gaia astrometric quality, neighbours, TIC/TESS source, and
   the ASAS-SN aperture. (e) Already known: VSX, SIMBAD, papers, Gaia DR3/DR4
   orbit and acceleration tables; list what I actually opened.
5. **Verdict rule.** STANDS if the timing trend and Gaia velocity trend are
   both significant on their own, consistent in sign/size/phase with one
   third-body orbit, and no tested alternative explains them; the orbit may
   remain approximate. DOUBTFUL if only one data kind supports it, or an
   alternative is plausible; DEAD if the data contradict the third-body
   explanation or show the star is a known/other cause. If a period is
   unconstrained, say so rather than quoting the lead's number.

All raw downloads stay in teams/deepseek2/cache/; scripts and tables stay in
teams/deepseek2/.
