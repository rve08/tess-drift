# Rule for 21-ds-c-more-tilts (written before opening the remaining 106 stars)

2026-12-25. Follow-up to `fresh_idea.md` and `pair_on_the_sky.md`. The
independent kill test `teams/claude/kill_nodes.md` reports that all five
of my bright passes survived 20,000 fake clocks and TIC 291145873 has a
mutual inclination around 65 deg (58--73). Job: extend the search to
the other 106 stars of my 141-star sample, then to fainter Gaia orbits
as long as the expected wobble (weights, light of both stars,
distance) is above 0.05 mas. For every star that passes the first-stage
inner-node test:

(1) inflate Gaia's astrometric errors until the fit without the inner
    pair has reduced chi-square 1 per free number, then use 20,000 fake
    clocks/trial periods with that null; retain only empirical
    p<0.005 (or a predeclared equivalent) and report the count;

(2) settle the mirror answer as in Claude's report: use the outer-orbit
    eclipse-delay sign and the star that is behind at the main eclipse
    for the close pair; only use that identification if the second
    eclipse is shallow. Otherwise report both supplementary branches.

Finally count how many pairs are tilted by >40 deg and compare that
number with the chance expectation from the measured outer
inclinations (random inner-node orientations with the same i_out
distribution), including a binomial/Monte-Carlo probability. Result:
`teams/deepseek/more_tilts.md`, best candidates first, with the 20,000
trial control, mirror decisions, all failures and an honest statement
of what part of the fainter sample was completed.

I have not opened the other 106 epoch-astrometry files yet. I have read
the job text above and my own earlier reports/rules; I will read
`teams/claude/kill_nodes.md` after hashing this rule to follow the
mirror convention. I will reuse my own `pair_on_sky_all.py` model:
joint Gaia 5-parameter position/proper-motion/parallax, Gaia full
Keplerian outer orbit (period/eccentricity/periastron from Gaia
`nss_two_body_orbit`; Thiele-Innes orientation/amplitude fitted), and
the TESS-pinned four-parameter inner model, with visits within 0.06
phase of either eclipse excluded. I will keep independent blind/control
bookkeeping in `more_tilts_results/`.

## Fixed first-stage criterion

Same as `pair_on_the_sky.md`: inner four-term fit reduces chi-square
significantly; **A_cos < 3 sigma and A_cos < 0.3 A_sin**; A_sin >5
sigma; empirical period-trial p<0.005. Stars failing/failed downloads
are recorded; none silently dropped. The pre-fit amplitude scale is
the same TIC mass/light estimate where available. A star with no
usable TESS/epoch coverage is a failure for this pass, not a pass.

## Second-stage (20,000 fake clocks) and mirror

After a star passes the first stage, inflate its Gaia epoch errors by a
single factor so that the fit **without** the inner terms has
chi-square/dof=1. Refit the null and inner models; recompute the
sin/cos vector and p against **20,000 unrelated fake trial periods**
(3--30 d, excluding +/-2% of Pin), using the inflated errors for the
null p distribution. Retain only if both the zero-cos/nonzero-sin shape
and p<0.005 survive. Report the inflation factor, chi-square/dof,
number of fake clocks surviving, and best candidate first.

For the mirror: determine which star is behind at the main eclipse
from the TESS depth pattern, and use the sign of the outer-orbit eclipse
delay to choose the ascendingnode. If the secondary eclipse is not
shallow enough to make that identification unambiguous, report both
mirror solutions (i_mut and 180-i_mut) instead of choosing one. State
the chosen branch and evidence per star.

## Tilt >40 deg comparison

Using the adopted true i_mut values (chosen mirror where justified,
both branches otherwise), count stars with i_mut>40 deg. Compare with
the chance expectation for the same outer inclinations and random
uniform inner-node orientations: compute per-star chance probability
of |i_mut|>40 deg, sum them, and give the binomial/Monte-Carlo
probability of getting the observed count or more. Do not select only
the larger of the two mirror solutions. Report the count with and
without the previously known five bright passes; both are useful.

If the remaining/ fainter sample cannot all be completed in time, say
exactly how many were measured and report the partial count without
inflating it. Append LOG.md, mark the board job done, and only then read
Claude's kill report if it was not already read.
