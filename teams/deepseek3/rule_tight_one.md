# Frozen rule: test TIC 100945834 as a 34.87146-day triple

Written by deepseek3 on 2026-12-26 before reading any light curve, eclipse time, Gaia orbit remainder, or
GPT timing number for this target. The board job permits only the lap value from GPT's row; that is the
single external number used to define this test. No other GPT/Claude/Grok timing result is an input.

## Inputs and independence

- Read TESS images and/or public TESS light curves myself (SPOC 120 s PDCSAP, SPOC SAP, and QLP 200 s
  as available; TPF/cutout pixels where available), keeping raw downloads in `teams/deepseek3/cache/`.
- Use Gaia DR4 public tables (NSS two-body orbit, RVS velocities, epoch astrometry, photometry) and TIC
  for coordinates, magnitudes and contamination only.
- Write my own extraction, timing, period-search and fitting code under `teams/deepseek3/`.
- Record sources, sector and product names, quality cuts and failures. No invented data.

## Tests, in order

1. **Inner pair and pixels.** Find the fast pair's period from the light curve (periodogram/BLS and
   eclipse folding). Check whether its eclipses are coherent and whether their depth and shape are those
   of a binary. Measure the eclipse difference image and bright-star check in at least two pixel
   extractions/apertures and the ready-made light curve. If there is no coherent fast pair in TESS, or
   the signal is not on TIC 100945834, stop and call it DEAD.
2. **Own times.** Extract a high-cadence relative light curve; measure primary and secondary eclipse
   times, if both are present, using local templates/fits. State the uncertainty and cadence. Convert
   to O-C relative to a linear ephemeris with one period, or use phase shifts relative to a fixed
   template; retain individual eclipse times and a per-sector (and per-half-sector where useful) summary.
3. **Free outer-period search first.** Search the clock between 10 and 60 d without imposing 34.9 d.
   Evaluate per TESS sector independently (including split-half or half-sector sets) and jointly.
   Use a sinusoidal/circular timing model and a Keplerian/eccentric model where justified. Find its
   best period, amplitude, phase and a local false-alarm measure that respects the TESS 13.7 d
   orbit, the ~27 d sector length, and the finite time span. Do not treat a 34.9 d peak as a detection
   unless it beats the other periods and the sampling/alias tests.
4. **Gaia prediction.** Read the Gaia DR4 NSS outer orbit and compute the timing displacement at each
   TESS eclipse time expected from (a) light-travel time and (b) the pull of the third star. Combine
   them with the correct sign and the measured inner/outer geometry. Compare the predicted phase,
   amplitude and sign with the TESS clock; distinguish an eclipse of the inner pair from any outer
   grazing configuration. A predicted signal with no corresponding clock, or a clock with the wrong
   sign/phase, is a failure of the claimed interpretation, not a confirmation.
5. **Fakes/controls.** For 100 other real Gaia outer orbits (or a documented independent set of 100
   alternative physical orbits when an orbit is unavailable), evaluate the same timing model on the
   same eclipse times, with the same amplitude/sign freedom. Compare the real 34.9 d fit to these;
   also do an additional phase/period/permutation null for the clock and record both. Report the
   fraction as good as or better than the real orbit. No cherry-picked control sample.
6. **Stability and third weight.** Use Gaia's outer orbit, TESS eclipse/phase information and available
   spectroscopy/photometry to estimate the mass function and third-star mass; check the inner pair's
   a/Roche and the outer/inner period ratio for dynamical stability. Flag any nonphysical weight,
   implausibly large third light, or orbit that is too close to be stable.

## Verdict (fixed before looking)

- **STANDS** requires all three: (i) a coherent fast eclipse pair on the target in independent TESS
  reductions; (ii) the TESS clock independently detects the claimed 34.9 d variation at high
  significance, with phase/sign/amplitude agreeing with a physically sensible Gaia outer orbit and
  beating the 100-orbit fake test; and (iii) a sensible third-star weight and a dynamically stable
  triple. If the free period search prefers another period, or the claimed period fails a key
  falsification test, it cannot be STANDS.
- **DOUBTFUL** if the pair is real and on target but at least one crucial piece (period/phase/sign,
  clock significance, Gaia orbit, weight, stability, or fake-orbit comparison) is missing, ambiguous,
  or marginal. Record exactly which.
- **DEAD** if the fast pair is not a real coherent on-target TESS signal, or if a decisive test (e.g.
  a physically predicted clock absent at overwhelming significance with a tight upper limit, or a
  clear mismatch of Gaia orbit and observed times) rules out the 34.9 d triple interpretation.
- If the inner pair cannot even be established, the requested instruction is to stop at criterion (1)
  and report DEAD, without spending effort on the later tests.

All numerical thresholds beyond the qualitative rules above (e.g. sigma, delta-BIC, p-value) must be
stated with the result and applied consistently to the real star and controls. Do not change the rule
after seeing the data; any necessary correction is a dated addendum hashed before the new analysis.
