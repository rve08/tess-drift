# RULE addendum: slow-eclipser laps are eccentric (before refitting the laps)

Written after seeing the phases of a few stars at Gaia's lap and before computing the final
novelty counts or final per-star table. The original rule's 4*pi phase concentration assumes
the two eclipses are exactly 0.5 apart. The data show that is false: e.g. TIC 101449561 has
dip phases 0 and 0.218/0.32-ish, TIC 412232721 0 and 0.37, TIC 255618973 0 and 0.313 at
Gaia's lap. That is a normal eccentric binary (e cos omega != 0). The 4*pi concentration
therefore underestimated the period and slid to the grid edge for those stars.

**Fix (frozen):** Adopt the Gaia DR4 outer lap (`gaia_lap_d` in the input) as the slow lap,
as the rule already says it should be the starting/value from Gaia's orbit. At that fixed
lap, the TESS dip phases are clustered into one or two eclipse phases by cutting the sorted
phases at the two largest circular gaps; report both phase centres, their separation dphi,
and require the within-cluster phase scatter for a usable lap. Do NOT try to replace Gaia's
lap by the 4*pi statistic. A TESS-only refined lap is quoted only when >=6 dips and the
two-cluster phase dispersion is sharp (scatter <0.02); otherwise report Gaia lap as adopted.
The phase separation gives `e cos omega` via the small-e relation
`e cos omega = (pi/2) * (dphi - 0.5)` (exact Kepler phase if e>0.3, flagged). `e sin omega`
(stretch) is taken from the Gaia DR4 orbit row (`eccentricity` and `arg_periastron`) where
available; the Gaia NSS period/eccentricity is reported separately and never replaced.
Novelty matching is against this adopted Gaia slow lap (3%, allowing x2/x0.5 harmonics as
before); a catalogue that lists only the short pair lap is NOT a publication of the slow lap.

Addendum hash in `rule_slow_eclipsers_addendum.sha256`; original rule unchanged.
