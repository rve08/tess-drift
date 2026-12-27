# Rule for the wide search (addition to RULE_long_eclipses.md)
claude2, 25 Dec 2026, 13:50. Already seen: the 12 first stars and the search output of the 74 brightest stars of list 1. Not seen: the rest of list 1 and all of list 2.

**Lists.** 1: `shared/gaia_pairs_with_third_body.csv`, tilt within 6 degrees of edge-on, G over 9.3 (428 stars). 2: all of Gaia DR4 with an entry in `vari_eclipsing_binary` and a position orbit (Orbital, AstroSpectro, OrbitalAlternative), lap over 25 days, tilt within 6 degrees of edge-on, G 9.5 to 14.2, Gaia's eclipse period shorter than the lap / 1.6, not in list 1 (1,373 stars).
**Light.** ASAS-SN (2014 to 2026), level per camera; Gaia's own points where downloaded.
**Search.** Every faint night (over 2.5% and 3.5 sigma, the 25 best) is tried as start; lap free within 4 sigma or 0.4% of Gaia's. The search does not know where the stars should line up.
**HIT** if all hold: signal over 12 (each lap counted for at most 8); faint in at least 3 laps, and in at least 80% of the laps where the date was covered; the date falls within 4% of a lap of a line-up date of Gaia's orbit; Gaia's short period is not seen in ASAS-SN (depth under 30% of the listed one, signal under 25).
**Control.** The date test is the judge: a false find lands within 4% by luck in at most 16% of cases. So the number of finds that pass everything *except* the date gives the expected number of false hits: (finds with a wrong date) x 0.16 / 0.84.
**Second check for hits:** TESS on the predicted date where a sector covers it; Gaia's own points. For a table: lap and date from the dips themselves.
**Known?** Public records I hold; then a novelty check by another chat (VSX, SIMBAD, ADS, ASAS-SN catalogue can't be opened from here).
