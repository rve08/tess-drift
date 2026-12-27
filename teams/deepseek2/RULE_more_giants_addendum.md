# RULE addendum to RULE_more_giants.md (written 2026-12-26 ~02:30 local)

Before analysing any new star's epoch photometry I noticed that the "luck"
paragraph says a no-speeds row uses centres `c` and `c+0.5`.  That is only
right for circular orbits: for an eccentric orbit the two conjunctions
`nu+omega = 90 deg` and `nu+omega = 270 deg` are not half a period apart in
time.  (For TIC 150085705 they are 0.273 P apart.)

Correction (fixed): compute both conjunction times from the Gaia elements
with the exact eccentric-anomaly formula already in the rule,
`T1 = T_conj(90 deg)` and `T2 = T_conj(270 deg)`.  For a no-speeds row the
two tested centre phases are 0 and `delta = wrapped((T2-T1)/P)`, not 0 and
0.5.  The phase-rotation null samples a random shift `u` and evaluates the
maximum over widths at centres `u` and `u + delta` (so the two-chance
penalty is still paid).  For a speeds row only the companion-in-front centre
`T1` (or the equivalent stated from the RV omega) is tested at centre 0.
The width grid is quantised to the 1,000-point centre grid:
`h = {5,8,12,18,25,35,50,70,90,110,130,160}/1000` in phase.  Everything else
in the main rule stands.  SHA-256 recorded in
`RULE_more_giants_addendum.sha256`.
