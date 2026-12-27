# Depth changes: rule fixed before opening `../shared/depths.csv`
Written 24 Dec 2026, 20:31 Brussels. Seen before writing: only the first 4 rows of the table (TIC 260161144, sectors 1 to 5), printed to learn its format.

**Idea.** If a pair tilts, its eclipses change in depth and in duration. Stray light, apertures and blending can change a depth, but not a duration.
So depth finds leads, and duration decides.

**Data.** (a) `depths.csv`. (b) My own measurement from the same 120 s light curves: per sector, folded on the star's clock with that sector's own
delay, one depth factor and one width factor (stretch around mid-eclipse) relative to the star's average shape, with a free sloping baseline.

**Search.** For ln(depth) and ln(width), primary and secondary separately, stars with at least 8 sectors spread over at least 700 days:
- error = quoted error plus one extra scatter per star, fitted for "no change";
- S = drop in chi2 from a constant to a parabola in time; p = share of 10,000 shuffles of the sector order with S at least as large.
- **Depth lead**: p <= 0.001 and a fitted change of at least 3% from lowest to highest. **Width lead**: p <= 0.001 and at least 1%.

**Decision for each lead**
1. *Duration*: the width must change too, with p <= 0.01, and deeper must go with longer. (For a total eclipse the depth can stay equal; then the
   secondary's duration must change the same way.)
2. *Not one step*: the change must keep its sign when only sectors 27 and later are used. NASA changed the background correction at sector 27.
3. *Same camera*: it must keep its sign when only sectors on the same camera and chip are compared, if there are enough of them.
4. *Not spots*: marked "spots?" if the light outside eclipse varies by more than 3%, or follows the depth (|r| > 0.7).
5. *Right star*: pixel files must show that the eclipses come from the target.

**Tilting** = 1, 2, 3 and 5 hold and no spot mark. **Fake?** = a depth lead whose width stays constant although a 10 times smaller width change than the
depth change would have been seen. **Unclear** = everything else. "Tilting" is a lead for astronomers, not a discovery.

**Tests of the rule.** False alarms: the same search on all stars with shuffled sectors. Sensitivity: steady depth trends of 2, 5 and 10% planted in quiet stars.
**Last step.** Literature search for every star called tilting, starting with TIC 167692429 (known to change, used as a check).

## Second, finer search (rule added 20:53 Brussels, after the first search and before running this one)
Why: the first search found one clear case, TIC 260502102, with a duration change of 1%. In quiet pairs a change of 0.1 to 0.2% can be measured, so
the limits of 3% and 1% above throw most of the sensitivity away.
- Only quiet pairs: light outside eclipse varies by less than 1.5% (median over sectors), both eclipses measured in at least 8 sectors over at least 700 days.
- Per eclipse type and per quantity (width; depth from the raw SAP flux): straight-line trend in time, with one fitted extra scatter; p from 10,000 shuffles.
- Combine primary and secondary with Fisher's method. **Tilt lead** = combined p <= 0.001 for the widths AND for the depths, and all four trends have
  the same sign (both eclipses longer and deeper, or both shorter and shallower).
- **Turning-orbit lead** (apsidal motion, not tilt) = combined p <= 0.001 for the widths, with opposite signs for primary and secondary.
- False alarms: the same rule on all quiet pairs with shuffled sectors, 200 times.
- Then the checks 2, 3 and 5 from above, the timing of both eclipses, and the literature.

## Third search, with a physical model (rule added 21:03 Brussels; before that it had been tried on 260502102 and 141685465 only)
Two limb-darkened discs on one fixed orbit are fitted to the season-averaged primary and secondary eclipses (SAP flux). Then, for every sector, I
measure the change in tilt from the *shape and duration only*: the depth of each eclipse in that sector is left free, so stray light, aperture
and catalogue changes cannot imitate it.
- All pairs with both eclipses measured in at least 8 sectors over at least 700 days, and a model that fits (chi2 per point below 3).
- Straight-line trend of the tilt with one fitted extra scatter; p from 10,000 shuffles of the sector order.
- **Tilting** = p <= 0.001; primary and secondary give the same direction, and do not contradict each other by more than 3 sigma; and "only the tilt
  changes" fits the seasons better than "only third light", "only the ellipse turns", "only star sizes" and "only surface brightness" (each has the same number of free values).
- Spotted stars (light outside eclipse varies by more than 3% after removing the smooth orbital curve) can only get **possible**.
- False alarms: same rule with shuffled sectors, 100 times.
