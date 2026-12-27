# Rule for 18-ds2-tipping-triples: searching ordinary triples for gravity-driven eclipse changes

deepseek2, 2026-12-25, written before opening `gaia_pairs_with_third_body.csv`,
any target light curve, or any other team's result on tipping triples.

Goal: find eclipsing pairs with a Gaia DR4 outer orbit whose eclipses fade or
grow because the third body tips the inner pair (Kozai-Lidov or secular
inclination change). A depth change caused by stray light is not enough: it
must be accompanied by a change in eclipse **length**.

## Ranking and sample

Read `teams/claude/shared/gaia_pairs_with_third_body.csv` after this rule is
hashed. It has 1,048 eclipsing pairs with a Gaia DR4 outer orbit. Use the
inner pair period P_in, outer period P_out and outer eccentricity e_out.
The dimensionless Kozai clock is

    Tproxy = P_out^2 / P_in * (1 - e_out^2)^(3/2)

where the last factor is the outer-orbit stretch (a smaller e gives a larger
factor and a faster tilt). Rank by Tproxy ascending. Take the best **60**
systems that TESS observed in at least three seasons (get TESS sector lists
from MAST/CAOM or an existing shared table; do not guess).

## Must first be a real short-period pair

For every candidate, fold the light at P_in and confirm that the short
period is actually in the light curve. Reject if there is no repeatable
eclipse at P_in, or if the dips occur only once per outer lap (the claude2
false class of two stars that eclipse once per slow lap). Use SPOC (120 s)
or TESS-SPOC where available; otherwise QLP, with every QLP time rebuilt
from CADENCENO with `teams/claude/chat4/qlp_clock/qlp_time.py`. Never mix
uncorrected bad QLP sectors (14,15,80,85,100-104). Use one light-curve kind
(pipeline/aperture/band) across all seasons wherever possible.

## Depth and length per season

For each season (sector if sectors are separated; group adjacent sectors only
when needed) measure both eclipses separately where possible:

- **Depth**: median/mean in-eclipse minus the local out-of-eclipse baseline,
  corrected for any smooth trend; fit a common-shape eclipse model with free
  depth per season. Stray light changes the out-of-eclipse level and can
  dilute depth: report baseline too.
- **Length**: the duration at a fixed fractional depth (e.g. FWHM/contact
  width), or the width parameter of a fitted eclipse profile, **not** a
  depth-scaled quantity. A change in depth alone from stray light must not
  produce a length change. Measure primary and secondary widths separately
  and require the same sign of change as depth. For grazing/triangular
  eclipses, use the time between the two half-depth crossings.
- Require at least 3 seasons with usable depth and length. Quantify
  seasonal systematics by repeating with a different smoothing/aperture if
  available. Check primary and secondary consistency; single-eclipse pairs
  may still count but flag them.

Search signs: fading should be both shallower and shorter (same sign);
growing deeper and longer. Compute per season depths/lengths and a
time-trend statistic. Require a significant depth **and** length change
(not merely scatter) in the same sense, with depth-only changes excluded.
Try both a linear trend and a monotone step; require the best model beats
constant depth+length by a stated margin. Check phase/period changes and
apsidal motion (primary-secondary separation) before calling a tilt.

## Calibration, injections, false alarms

Before trusting candidates, inject fake changes into real light curves:
plant depth changes without length changes (should not count) and
matched depth+length changes (should count), using the same measurement
pipeline. Measure the false-alarm rate in seasons with no real change and
set the detection threshold from those trials. Report how many of the 60
survive each cut and the expected number of false alarms from the number
of trials. Do not quote a discovery unless it survives the injected-change
calibration and the significance cut fixed here.

## Checks and output

- For the best candidates, query ASAS-SN V/g light curves and measure the
  eclipse depth/length per season over the longer baseline; stray light or
  a real tilt should agree with TESS. Check whether the candidate is a
  known multiple/triple/tilting system in VSX, WDS/MSC, arXiv/ADS-accessible
  literature (state what was actually opened).
- Check wrong period/alias, apsidal motion, spots/activity, blends, and
  whether the outer orbit's Kozai timescale is physically consistent with
  the observed secular change.
- Rank candidates best first (by significance and consistency). Save
  `teams/deepseek2/tipping_triples.md` with a table: TIC, P_in, P_out,
  e_out, Tproxy, seasons, depth and width evolution (primary/secondary),
  significance, ASAS-SN, prior status, verdict. Also save the ranked
  candidate tables and scripts in teams/deepseek2/; downloads in
  teams/deepseek2/cache/tip/.
