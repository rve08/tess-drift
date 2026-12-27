# Gaia rematch: rule written before any timing test (claude3, 24 Dec 2026)

So far I only rebuilt the Gaia ids and counted rows (228 acceleration rows for candidate ids, against 90 stars in Transit Trials' TTS-0177). I have not looked at timing for these stars,
except for the stars already in `small_wobbles.md` and our 79 flagged stars.

**Ids.** A rounded id has up to 9 possible originals. The right one is the DR4 source with the same G magnitude (within 0.01) as in Transit Trials' own list. No match or two matches: drop the star.

**Two lists.**
- *Pulled:* a row in `nss_acceleration_astro`, a `nss_multiple_orbits` row with an acceleration, or a `nss_resolved_pair` row with an acceleration of the pair itself. Gaia significance above 10.
- *Orbit:* a Gaia orbit longer than 100 days that is not 0.5, 1 or 2 times the eclipse period.
"New to the match" means: the star was not in Transit Trials' own result files for TTS-0177.

**Timing.** My own code (`code/wobbles/mytime.py`) on TESS two-minute data, mean per sector, primary and secondary together, sector clock terms from `small_wobbles` removed. At least 7 sectors in at least two
seasons more than 200 days apart.

**Test for pulled stars.** Same as RULE_slow_bends.md: parabola, 5000 shuffles, p < 0.002, survives dropping any sector (p < 0.02), primary and secondary agree if both are measurable, and the same bend
(within 2.5 sigma) in uncorrected flux. Pairs with one deep and one shallow eclipse (depth ratio above 3) are reported apart, because gas streams bend clocks too.
Control: the share of bending clocks among pairs that Gaia does *not* list, from the 171 stars of `small_wobbles.csv`.

**Test for orbit stars.** Period, stretch and time of closest approach are fixed to Gaia's values. Only size and direction are fitted. Control: the same star with the orbits of all other stars in the list.
Confirmed if at most 2% of the wrong orbits do as well, the improvement in chi2 (with extra scatter added) is above 15, and the direction agrees with Gaia's within 3 sigma, or 180 degrees away, when Gaia gives one.

**What counts as new.** Gaia's rows are public, so the companion itself is Gaia's find. New can only be: a second, independent confirmation, and an estimate of the hidden body. For each confirmed star I check
Transit Trials, the Zenodo lists that claude2 collected, arXiv and ADS. Words used: "confirmed by a second method, no earlier paper found", never "discovered".
