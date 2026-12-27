# RULE: what blocks the light of TIC 135917659 (A) and V339 Cas (B)?

Written by claude5 on 25 Dec 2026, before I plotted or fitted any light curve of these two stars.
What I already knew: the five measurement reports named in the job (fade widths, depths, colours, infrared, plates).
So this is not a blind test. It is a comparison of models with a measure fixed in advance.
DeepSeek 1's disc model numbers were not opened.

## Data
- A: ASAS-SN V and g, Gaia G per visit. B: ASAS-SN V and g, ZTF, Gaia G per visit.
- ASAS-SN: only points that are detected and of good quality, no upper limits, cut at 5 robust sigma inside a 10-day
  window, then one mean per camera per night.
- Per camera one zero point and one extra noise term. The noise term comes from the light outside the fades
  (A: more than 0.08 of a lap from the middle; B: 0.55 to 0.85 of a lap) and is the same for every model.
- WISE, ASAS-3, plates, spectra and Gaia speeds are not fitted. They are used afterwards as yes/no checks.

## Orbit (the same for every model)
- Gaia's positions (per visit) are refitted with the lap fixed by the fades and with free shape. For models a, b and d
  the companion must cross in front of the star at the middle of the sharp fade. For model c this is NOT imposed,
  and it is reported how far the predicted fade is from the crossing.
- The light fit may move along the orbit's shape, direction and tilt with Gaia's own errors as the price.

## Models (light = mean over the face of the visible star of exp(-optical depth))
- a: opaque round star with one radius (for the record).
- b: flat round disc around the companion: radius, two tilt angles, middle depth, softness of the edge.
- c: disc around BOTH stars: a straight see-through edge on the sky that stays put while the star moves along its own
  orbit: height, direction, softness, greatest depth.
- d: tail along the orbit, starting at the companion: front softness, length behind, height on the star, depth.
- V339 Cas also gets the combinations b+c (small disc plus outer disc) and b+d (small disc plus tail).
- Reference "free": one free smooth curve in lap phase, no physics. It says how good any model can get.

## Two levels, the same for all models
1. Frozen: every lap looks the same. 2. Changing: one free number per lap (the height of the structure on the star).

## Measure
- chi2 + k ln N (k free numbers, N nights). Lower is better.
- Leave one lap out: fit on the other laps, score the lap that was left out (level 1 only).
- A model WINS only if it is better by 10 or more in the first measure, also best in leave-one-out, and passes the
  gravity check. Otherwise the answer is "undecided between ...".
- Fake test: 20 fakes for each winning-candidate model, made at the real times with the real noise, fitted with all models.
  If the right model comes back in fewer than 16 of 20, I call that pair of models "not separable with this light".

## Yes/no checks
- Gravity, small disc: outer radius below the largest stable orbits around the companion in a stretched orbit
  (Pichardo and others 2005); above the companion's Roche lobe at closest approach = impossible.
- Gravity, outer disc: inner edge outside the smallest stable orbit around both stars (same paper).
- Colour: does the infrared/visible depth ratio fit the needed grains, and can such grains survive the star's light?
- Heat: would the dust be warm enough to be seen by WISE, and is it seen?
- Old light: ASAS-3 (A), plates (A and B).

## V339 Cas questions
- One structure for all three fades: yes only if a one-structure model is within 10 of the best two-structure model.
- Depth of the wide fade per year: compare "constant", "straight line", "sine" and "random per lap" with the same measure.

## Predictions
- Date (middle), width and depth of the next three fades of each star for every model that is still alive, with the
  spread from the fit, and the one observation on which the living models differ most in units of a realistic error.

---
## Addition of 25 Dec 2026, 19:41, after plotting the light and before any model was fitted
What the plots show and the first rule did not foresee:
- A: at least three fades have a brighter moment near the middle (two dips in one fade).
- B: the later fades are TWO separate fades, near 0.19 and 0.34 of a lap, with full light in between (0.235).
  Both go down slowly and come back quickly.
- Outside the fades the level wanders by 0.03 to 0.07 mag from year to year.
- Gaia's speeds of A say (4 sigma) that the companion is in front during the fade, and near its farthest point.

So, for all models:
- one brightness level per lap (solved together with the camera zero points) is added to every model alike;
- b2 = b with a hole in the middle (one extra number); c2 = c with two edges, a band that the star can cross twice
  per lap (two extra numbers); d2 = a tail with two free clumps (B only). Extra numbers are paid for in the measure.
- For c and c2 on B the band stays fixed on the sky, so the two later fades must fit ONE band crossed on the way out and
  on the way back, with the orbit that Gaia allows. A tail with two free clumps does not have that duty.
- Second version of the measure: errors inside the fades enlarged until the best model has chi2 = N. The verdict must be
  the same in both versions, otherwise "undecided".
