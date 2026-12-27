# RULE for 63-ds4-a: second-dip test of the seven candidates

DeepSeek4, 2026-12-26 14:42 local. Written before opening any ASAS-SN, ASAS-3, or Gaia
epoch-photometry measurement, or any new TESS reduction, for these seven stars. The
job-61 TESS tables and Gaia DR4 `nss_two_body_orbit` rows already in my folder may be
used. The seven stars are fixed: 441738417, 170185718, 387107961, 176615103,
187261476, 430002604, 431878376. I will save a row after finishing each star.

## Outer lap and pair trap

Use the longest-period Gaia DR4 `Orbital` solution as the outer orbit:
`P0 = period`, `sigma = period_error`, so the allowed lap is `P0 - 3 sigma` to
`P0 + 3 sigma`. The start is the reported TESS dip centre `t0` (BTJD). For 387107961
the two sub-dips are one event; test both sub-dip centres and a depth-weighted centroid.
Other-branch conjunctions are computed from the saved Gaia `t_periastron`,
`eccentricity`, `arg_periastron`, and `P`; a repeat on either branch is allowed, but a
period-fit must identify one branch plus an integer cycle number.

Before any external light curve, audit the pair trap in the existing TESS data. For
each inner-pair period returned with the star's Gaia `vari_eclipsing_binary` row, and
for `P_pair/2` and `2 P_pair`, compute the phase of the TESS event(s), compare it with
Gaia's `derived_primary_ecl_phase` and `derived_secondary_ecl_phase`, and inspect the
phase-folded TESS curve in every sector around those phases. Also inspect the same
phases for `P_outer` and for the event at every other sector. A period explanation
must reproduce the event at its phase in the other observed cycles with compatible
depth and duration. A phase coincidence alone is not enough; an ordinary inner-pair
eclipse is the same feature as the other eclipses at that phase, not a new one.
Record whether a Gaia `vari_eclipsing_binary` pair at that lap exists at all.

## Events, independent data, and thresholds

An additional eclipse is accepted only if it is:

1. at an independently observed time (different TESS sector, or a different
   observatory) within `max(0.20 d, 0.5 L_orig)` of a conjunction predicted for a
   permissible `P` (same branch, or the other computed branch), and
2. a significant low state with depth at least
   `max(0.01, 0.25 D_orig, 5 sigma_local)`, and
3. not one of the inner-pair eclipses after its pair model is removed.

For a TESS event also require a contiguous dip with duration between `0.5 L_orig`
and `2 L_orig`, at least four binned points, and no gap/edge explanation. For a
ground-based or Gaia event, use the observed in-window points: at least two points
below the local baseline when the cadence allows it, or one point that is a >5 sigma
outlier and is independently supported by a second photometric band/aperture method
when only one point falls in the window. Compare the observed points with point by
point bootstrap/random-start folds, not only a single minimum. A single weak outlier
is a hint, not a second event.

For an ASAS-SN, ASAS-3, or Gaia scan, remove the outer conjunction by evaluating the
offset from the median/local baseline at the predicted times. Scan every permissible
period on a grid fine enough that phase drift across the observed time span is no
more than `max(0.10 d, L_orig/4)`; use the same number/density of trials for null
tests. Search both the anchor branch and the other Gaia branch. Report the best lap,
number of predicted returns that fall on data, number of in-window points, mean depth,
and its significance. No post-hoc broadening outside `P0 +/- 3 sigma` is allowed.

The two-dip lap is the weighted fit to the accepted event times with one integer `k`
per event (same branch); report `P_fit` and its timing error. Predict all returns of
that branch in the observed TESS sectors, list which sectors have full phase coverage
and which do not, and check the light there. A missing predicted dip in a covered,
sensitive sector is a contradiction (DEAD); a missed sector/gap or a shallow expected
depth is not. Ground-based coverage is judged by injecting the original dip profile
at the predicted times into the actual observation times: if at least 80% of
permissible periods would have yielded an accepted second event, absence is a
contradiction; at lower recovery the result stays LIKELY rather than DEAD.

`REAL`: the original event survives the pair audit and at least one additional
independent event is accepted, with a lap inside `P0 +/- 3 sigma`; all covered
predictions for that lap are consistent. `DEAD`: the event is shown to be an ordinary
pair eclipse/alias, or a sensitive, covered repeat is ruled out for every permissible
lap, or a second event only fits outside the allowed range. `LIKELY`: one event
remains unexplained, but independent coverage is insufficient or only a hint supports
a repeat. Report exactly which of these applies and do not call an absence a
detection.

## External queries and random-start test

Use at most 100 HTTP requests in total for this job; log every request (time, service,
star, URL/query label, HTTP status, bytes, rows) in `second_dip_requests.csv`.
ASAS-SN is one light-curve request per star per photometry method needed (aperture
first; a saturated-star method only if the acquisition flags it, at most one extra
method per star). Query ASAS-3 only for stars bright enough for it, one request at a
time with a pause; check that the returned coordinates `#ra=` and `#dec=` match the
target before using the curve. Gaia's own single-star brightness (`phot_g_mean_mag`)
is read from the saved/local Gaia data; Gaia epoch photometry, if available, is one
DataLink request per star. Record failures with the reason; never fill in missing
photometry.

For each dataset with at least one usable fold, draw 1000 random start dates uniform
within the dataset time span at its best lap and compute the identical in-window dip
statistic without moving the lap. Report the share at least as strong as the
TESS-anchored start (`p_start`, add-one). Also report how many random starts land on
observed times. This tests whether the claimed start date is special; it is not a
replacement for the second-dip test.

## Shape and Gaia weights

Extract the Gaia `vari_eclipsing_binary` light ratio, temperature ratio, primary and
secondary eclipse depths/phases, and (if present) NSS `semi_major_axis`, parallax,
eccentricity, inclination, and `t_periastron`. From the astrometric angular
semi-major axis and parallax, compute the projected physical scale; from period and
`t_periastron/eccentricity` compute the orbital speed at each conjunction. Compare
the observed TESS dip depth with the two allowed light fractions (the inner
components' flux shares) and the duration with the time for a third star of radius
`R3` to cross the eclipsed component. State the minimum/likely `R3` and whether it
requires a giant/subgiant; quote the uncertainties and the assumptions. If the Gaia
row has no `semi_major_axis`, use the orbit's angular separation only if present and
otherwise report that a mass/radius inference is unavailable rather than invent one.
Also report the Gaia single-star G magnitude for each star and compare it with the
TESS/ASAS brightness scale.

All numbers and per-star evidence go to `second_dip.csv`; the narrative, failures,
request count, and verdicts go to `second_dip.md`.
