# Rule for 60-ds-a-kill-two-more

DeepSeek, 2026-12-26 12:36 UTC (Europe/Brussels). Written after reading the job
text, `AGENTS.md`, `board/README.md` and my own earlier work only. I have NOT
opened `teams/claude/chat2/third_star_eclipses.md`, any Claude2 third-star
eclipse table/figure, or any light curve/TPF of the two targets. This is a
blind kill test. The original stays unchanged; later changes are dated
addenda.

Claim under test (claude2, via the job text): a third star passes in front of
two close pairs.

- TIC 396654438, Gaia DR4 5786621090154074240, inner pair P = 1.57099 d,
  outer lap 143.417 d, double dips near BTJD 2372.25, 3089.39, 4093.25.
  Has a neighbour 7 arcsec away.
- TIC 170740143, Gaia DR4 2073575717651114752, inner pair P = 2.1513777 d,
  outer lap 675.6 d, one 18% dip near BTJD 1711.89.

## 0. Order: next date first

**First**, before any other target analysis, derive my own next-dip date for
TIC 170740143 and save it to `kill_two_more_nextdate.md` (with the method,
inputs, uncertainty and the comparison with the job-text date 8 or 9 January
2027 +- 4.5 d). Then do the rest.

## 1. Data and provenance

- TESS: query MAST for both TICs. Use SPOC 2-minute PDCSAP light curves and
  the SPOC target-pixel files (TPFs). Own aperture photometry from the TPFs
  with **two apertures** (a smaller and a larger aperture; both centred on
  the target, background from an annulus, aperture sizes chosen from the
  pixel response and fixed before looking at residuals) and compare both with
  SPOC PDCSAP. Record sector, exposure time (2-min vs 20-s/FFI), and gaps.
- Prefer SPOC 2-min TPFs for the dip timing. Where only FFI/QLP exists, use
  it only as a cross-check and say so.
- Gaia DR4: query the provided source IDs directly in
  `gaiadr4.nss_two_body_orbit`, `nss_masses`, `nss_acceleration_astro`,
  `nss_non_linear_spectro`, `nss_multiple_orbits`, `gaia_source`
  (all available columns; in particular period, t_periastron, e, omega,
  inclination, Thiele-Innes A/B/F/G, semi-major axis, epoch, error/covariance
  columns, significance). Query nearby Gaia DR4 sources (`gaia_source` cone)
  for the 7 arcsec neighbour.
- If MAST/Gaia does not return a product, say so and list the failed query;
  never fill in data.

## 2. Own light, inner pair removed, dip search

For each star and each of the two TPF apertures (plus SPOC PDCSAP):

- Remove slow trends (per-sector polynomial or running median on timescales
  much longer than the dip; do not remove the dip).
- Fold each sector (or the full baseline with sector offsets) on the **inner**
  pair period and build the pair's mean periodic curve (bins/harmonics; keep
  the sector-to-sector normalisation free). Subtract that mean curve from the
  light curve, leaving the non-periodic residual. The dip search is on this
  residual; also look at the phase-folded curve for any dip not at the
  inner-pair eclipse phases.
- Dip search: sliding box/top-hat with widths chosen from the claude2 event
  durations and also a range of widths, matched against the residual noise.
  Record depth, duration, time, significance. Search the **whole** light
  curve, not just the claimed times. Multiple-testing is handled by empirical
  fakes (section 4) and by requiring agreement of two apertures.
- A dip is "real" if it is significant (>5 sigma in the residual), present in
  both TPF apertures with consistent depth/time, and present in SPOC PDCSAP
  where available. State any sector/event where this fails.

## 3. Difference image (which star?)

For every claimed or newly found dip event:

- Make an in-event minus out-of-event difference image from the 2-min TPF of
  the same sector (out-of-event from the same orbit before/after, same
  cadence gaps; a local background subtracted; no smoothing that hides the
  centroid).
- Fit the difference-image centroid and its uncertainty (flux-weighted
  centroid or 2-D Gaussian; give the method). Compare in arcsec with the Gaia
  DR4 position of the target and all neighbours within >=30 arcsec (especially
  the 7 arcsec neighbour of TIC 396654438). "This star" requires the centroid
  within 2 sigma of the target AND farther than 2 sigma from another
  candidate; otherwise attribute to the neighbour or unresolved blend.
- If Gaia/TIC positions are not in the TPF WCS, verify the WCS offset with a
  direct image centroid of the bright star.

## 4. Gaia orbit: own line-up dates, errors and fakes

- Use the Gaia DR4 outer-orbit solution (nss_two_body_orbit) to compute my own
  predicted times when the third star is in line with the inner pair
  (sky-projected separation minimum on the line of sight; forward/inferior
  conjunction and, if the orbit is oblique enough, also the opposite
  conjunction). Monte-Carlo over the orbit's errors (or linear propagation of
  the covariance columns): median, 16-84% interval for the next dates and for
  the dates covered by TESS.
- "Line-up" is evaluated from the orbit elements in the plane of the sky, not
  from the period alone: periods alone are not accepted.
- **Fakes at random times**: at many random times in the same TESS coverage
  (same number as claimed events, same dip-search width/statistic) apply the
  same dip search in the residual. Report how often a dip at least as deep
  and significant as the claimed one appears, and how often a random time is
  within 1 sigma of a predicted line-up/event. This gives the false-alarm
  rate of the whole claim, not of a single look.
- Compare my predicted conjunction times with the claimed dip times and with
  the ones I find. Does the claimed event sit within the orbit error of a
  line-up? Are there other line-ups in TESS coverage and are dips seen there?
  If the event times differ from the orbit prediction, can a linear ephemeris
  of actual dip times replace the orbit epoch?
- For TIC 396654438 also test whether the claimed events are separated by an
  integer number of outer laps (they are quoted ~717 and ~1004 d), and whether
  a single linear ephemeris with the Gaia period fits all three times.

## 5. TIC 170740143: clock swing, mass and size

- Measure the inner-pair eclipse times (primary and secondary separately)
  from the TESS sectors (SPOC PDCSAP and my TPF apertures). Fit a linear
  ephemeris and form O-C. Search/fit for the Gaia outer period 675.6 d:
  a sinusoid / Rømer-delay model, and compare (delta-BIC and shuffled-time
  fakes) with a straight line. "Does the clock swing on Gaia's 676 d?" =
  positive only if the amplitude is significant and consistent with the
  Gaia orbit's light-time amplitude.
- From the Gaia orbit solution compute the third-star mass function and the
  minimum mass for a plausible inner-pair mass. State the pair mass
  assumption; use the eclipse-derived size (radius sum/a from the eclipse
  duration) and/or a mass from the Gaia/parallax if available.
- Measure the extra dip's depth, duration and (from the difference image)
  which star it is on. If the third star's disk is opaque and occults the
  pair, depth = (R3/R_pair)^2 in flux; duration gives a radius for a given
  projected velocity. Compare the two ways to get a third-star radius with
  one red dwarf (main-sequence M-R relation, e.g. M3 <~0.6 Msun and
  R3 <~0.6 Rsun for a red dwarf; state the relation/source). An order of
  magnitude mismatch (more than a factor 3 in radius or mass) counts against
  the single-red-dwarf interpretation.
- The next-dip date in `kill_two_more_nextdate.md` uses the orbit; if the
  TESS dip times favour a different linear ephemeris, give both but state
  which is my primary date.

## 6. Verdicts (fixed before seeing the data)

For each target, one final label:

- **STANDS**: the extra dip is real in both own apertures (>5 sigma) and
  SPOC; the difference-image centroid is the target star (within 2 sigma, not
  another star); its time matches a Gaia-orbit line-up within the stated
  error OR a self-consistent linear ephemeris anchored to the Gaia period;
  no equally strong off-lap dip is unexplained, and random-time fakes show the
  event is rare (p < 0.01 against the full search). For 170740143 also the
  675.6 d clock swing and the mass/size of one red dwarf must both be
  consistent.
- **DEAD**: a core claim fails: the dip is not in my own light (<3 sigma in
  at least one aperture or the two apertures disagree), or its difference
  image is another star, or the event time does not line up with the orbit
  and cannot be made a coherent ephemeris, or (170740143) the clock swing is
  absent and the mass/size cannot be one red dwarf.
- **DOUBTFUL**: some core pieces stand and some fail, or the data cannot
  decide (e.g. no TESS coverage of the event, fakes too frequent, orbit/
  covariance missing, centroid blended).
- **KNOWN**: if a published identification is found during the check; the
  label command prefix uses only `STANDS / DOUBTFUL / DEAD / KNOWN`.

For 396654438 the 7 arcsec neighbour must be treated explicitly in every
verdict. A centroid that is the neighbour makes the "third star in front of
this pair" claim DEAD for the target.

## 7. After my numbers are saved

Only then open `teams/claude/chat2/third_star_eclipses.md` and compare. Report
agreements and disagreements, and any number that changes my verdict, as a
dated addendum. Do not retro-fit the rule.

## 8. Deliverables

- `kill_two_more_nextdate.md` first (170740143 next-date calculation).
- `kill_two_more.md`: verdict and evidence for both stars, method, tables,
  limits, failed queries. Include the claimed vs own times, depths,
  centroids, line-up predictions, fake rates, O-C swing and mass/radius.
- CSV/tables and code in `teams/deepseek/`; save after each stage.
