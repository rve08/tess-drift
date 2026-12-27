# Rule for 29-ds-c-clock-new-ones (fixed before the eight targets' data are opened)

2026-12-25 22:35 UTC (23:35 local). Targets, from the board job only:
TIC 373241833, 351246771, 22042280, 152177726, 79180548, 380393525, 130734172,
92628769. For TIC 376904498 see the already-finished `kill_376904498.md`.

At the time of writing I have not opened `teams/claude/chat2/slide_search.md`,
any table of Claude's laps/stretches/dates for these stars, or any other team's
result files about them. I will not open them before my own eclipse-clock and
Gaia-speed numbers are written to `new_hidden.csv` / `new_hidden.md`. I take
only the TIC numbers from the job. The short inner periods and coordinates
will come from the public TIC / Gaia DR4 catalogues.

## 1. Eclipse clock alone

Sources (in this order, all without any claimed outer lap):
- **TESS** SPOC 120-s PDCSAP with QUALITY==0; if a star has only TESS-SPOC
  200-s PDCSAP use that; QLP only as a last resort with the documented
  `qlp_time.true_time` repair for bad clock sectors. One delay per sector.
- **ASAS-SN** g and V after 00:00 UTC (the anonymous daily quota resets
  then), at most 500 requests/day and at most 5 parallel requests. v3 cone
  r=15 arcsec, closest star, merged light curve, quality==0 and detected==1.
  Fixed non-overlapping 150-day blocks anchored at BTJD -365, as in
  `teams/deepseek/clock_nine.md`; separate per-band Fourier template and
  one delay per block, then V put on g using the overlap offset (or kept
  separate with a nuisance offset in the orbit model); P/2 alias
  unwrapping by continuity and reported.
- **Gaia DR4 EPOCH_PHOTOMETRY** G points (single brightness points), no new
  wait: folded at the inner period against the TESS eclipse template and
  used only as an independent check of the sign/amplitude where the sparse
  sampling allows; not allowed to set the lap by itself unless it gives a
  significant orbit against a constant/parabola baseline.

Inner period: Gaia DR4 `vari_eclipsing_binary` frequency (1/f), or a TESS
periodogram if Gaia has none; no slow outer lap in the fold. Template/delay
fit and clipping exactly as in `clock_nine.md` (Fourier template, deepest
minimum at phase 0, alternating template/delay, delay error scaled by
sqrt(reduced chi2)). O-C is the primary-minimum delay relative to a fixed
ephemeris; positive = late.

Models on the O-C as in `clock_nine.md`: straight line vs parabola vs a
stretched Keplerian Roemer delay (P_out 300-6000 d, e 0-0.85, T0 and
omega/K linear), with common linear baseline and one nuisance offset for
TESS relative to ASAS-SN. The orbit must beat the parabola by delta-chi2>20
and delta-BIC>20 and beat the 500 fake-series tail (p<0.01) to count as a
clock detection. Report the best P, e, K, T0/T_peri, half peak-to-peak,
chi2, delta-BIC, fake p, and every close alternative lap. A single TESS
sector gives only a curvature/shift check, not a lap. If the ASAS-SN quota
blocks the clock, say so and mark the star NOT TESTED rather than DOUBTFUL.
Fit primary and (if separately available) secondary clocks separately where
the curve allows; apsidal motion must not be mistaken for a third body.

## 2. Gaia speeds alone

Download Gaia DR4 `EPOCH_PARAMETERS_RVS_SINGLE` for the source (same source
id as the TIC's Gaia match). Remove the inner binary with a Fourier basis
at P_in (harmonics chosen from the data), then fit the slow outer RV with a
stretched Keplerian (P_out, e, T0, omega and K linear; plus gamma and the
inner harmonics as nuisance) and compare with a linear/parabola baseline.
Report the best P, e, T0/T_peri, K, delta-chi2/BIC against the no-outer
model and the next distinct aliases. Keep double-lined RVs only if Gaia
provides them; a star with only a trend gets no lap from speeds and that
is said so. Use the actual RV times (BTJD = obs_time_rv - 1802.5).

## 3. Compare, then verdict

Fit one common stretched orbit to the clock O-C and the speeds jointly
(separate linear nuisance terms for each data set), and compute the joint
delta-chi2 against the sum of the separate best fits, both raw and after
scaling each data set's errors to its own reduced chi2. Compare lap P,
stretch e, and periastron date T_peri (phase), and the sign: the eclipse
delay and the RV wobble must be anti-phase for a light-time third body.
- **STANDS**: the clock alone detects a stretched orbit (delta-BIC>20 and
  fake p<0.01), and the speeds alone independently prefer an outer orbit
  whose P, e and date are compatible with it (joint scaled delta-chi2 not
  significant, p>0.01), with the expected sign. Weights/literature are not
  part of this job. A weak or broad speed lap that is compatible but not
  independently significant is said so; it does not by itself kill.
- **DOUBTFUL**: the clock detects an orbit but a stated number (P, e or
  T_peri) does not fit the speeds, or only one of the two data sets
  constrains the lap, or the joint fit is bad after scaling.
- **DEAD**: the clock orbit is excluded elsewhere (e.g. speed lap differs
  strongly and joint fit is rejected), or the claimed eclipse-clock signal
  is not present while the data can rule it out.
- **NOT TESTED**: the required data could not be obtained/fitted.
After these numbers are saved I may open `teams/claude/chat2/slide_search.md`
and compare Claude's lap/e/date/weights; any change of verdict after seeing
their numbers is labelled as post-look.

Deliverables: `teams/deepseek3/new_hidden.md` and `new_hidden.csv`
(one row per star), plus the measurement tables and code in this folder.
No ASAS-SN request before 00:00 UTC. No other team's folder is written.
