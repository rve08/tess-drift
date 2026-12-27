# Rule for 23-ds-a-kill-seven (written before opening the seven targets)

2026-12-25. Targets (star numbers only until my own results are saved):
TIC 63562828, 232530517, 258090106, 194386142, 49086824, 241124870 and
28006159. Claim: seven hidden third stars whose Gaia orbit tables miss
them, with slow laps of roughly 2450--4230 d (I will read Claude's
actual laps/weights only after saving my own numbers). Required:
(1) lap from eclipse times alone, TESS (repair QLP clock for sector
85/104/etc.) plus ASAS-SN; (2) Gaia single speeds, then single
positions, each by itself; (3) whether all three agree on one lap, one
date and one stretch. Attack long laps (baseline less than a lap),
self-drifting close-pair timing from spots/gas, and a faint neighbour
in Gaia's window making the light-centre slide. Use fake waves with
the same number of free parameters to count luck. One line per star:
STANDS, DOUBTFUL or DEAD. Result `teams/deepseek/kill_seven.md`.

I have not opened these stars' light curves, RVs or Gaia epoch data.
I have read only the job text/star numbers. I will fix and hash this
rule, build my own code, and not read Claude's `slide_search.md`
table/results until my own numbers are saved.

## Measurement plan and fixed criteria

1. **TESS eclipse timing.** Query MAST products for each star; prefer
   SPOC/TESS-SPOC, use QLP only after the documented clock repair for
   bad sectors. Find the inner short period from TESS/Gaia; measure
   eclipse phase shifts per sector (or individual eclipse times),
   primary and secondary separately where possible, and fit the
   slow-lap sinusoid. Report the TESS-only lap, amplitude, phase, number
   of covered epochs/cycles and alternate periods/aliases. If TESS
   spans less than one claimed lap, say so and do not call the lap
   measured by TESS alone.
2. **ASAS-SN timing independently.** Download g/V, quality==0,
   detected, finite positive mag/mag_err; fit the short inner period
   and measure eclipse timing phase in time blocks/cameras without
   using TESS O-C or Gaia ephemeris. Fit an independent slow lap and
   compare with TESS. Report camera consistency and aliases.
3. **Gaia speeds by themselves.** Download Gaia DR4 single-lined epoch
   RVs (`EPOCH_PARAMETERS_RVS_SINGLE`) and fit the slow RV wave
   without using eclipse times to set period/phase. Report P_RV,
   amplitude, phase, and whether it is stable or aliased/trend-like.
4. **Gaia positions by themselves.** Download `EPOCH_ASTROMETRY` and
   fit the slow photocentre orbit (joint source position/proper motion/
   parallax + slow Keplerian; do not use eclipse dates) or report the
   published `nss_two_body_orbit` result if no independent fit is
   possible. Report P_pos, phase and stretch; test whether a faint
   neighbour in Gaia's window could produce the sliding light centre.
5. **One lap?** Compare the independent P_TESS, P_ASASSN, P_RV and
   P_pos plus phases/stretches. A star **STANDS** only if the eclipse
   lap is significant in both TESS and ASAS-SN, matches the Gaia
   speed-only and position-only laps in period, phase and stretch, and
   is not a spot/gas/neighbour alias or a long-period extrapolation
   unsupported by coverage. **DEAD** if the eclipse lap is absent or
   disagrees with the Gaia-only laps, or a neighbour/self-wandering
   mechanism accounts for it. **DOUBTFUL** if some laps agree but
   coverage is less than one cycle, the datasets do not all referee,
   or the alias/neighbour tests are inconclusive.

Use fake waves with the same number of free parameters (same fit
baseline, trials) to estimate how often luck gives a matching lap.
Record every star, every failed download/fit, and the honest effective
coverage. Append LOG.md and mark the board job done; only then read
Claude's slide_search results.
