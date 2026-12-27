# Rule for 31-c5-next-laps (claude5), fixed 25 Dec 2026, 17:05 Brussels
**Seen before:** TESS eclipse times and the first orbit search of the 61 stars of `laps_nobody_has_sieve.csv` (that search used ASAS-SN in 90-day pieces). Gaia's brightness and positions of these stars, apart from the five done, are not opened.
No new ASAS-SN request is needed: the light of all sieve stars is already here.

1. **Stars.** All stars that passed the sieve, minus the five done and the three published ones. The five done and the two published check stars (148942773, 386900081) run along as a test of the new search. Both pairs need TESS times in at least 2 seasons.
2. **New search.** The ASAS-SN light itself, point by point, against the TESS eclipse shapes, together with the TESS times (40 seconds added). This was better than pieces for TIC 458740670. Model: light travel time plus the pull of the other pair (flat, round pairs).
   Laps 50 to 6,000 days, stretch 0 to 0.85, total weight at most 20 Suns, share of B 0.15 to 0.85. The best orbit is searched at every lap.
3. **Choice of ten.** Gain over steady clocks above 100 and misfit per free number of the TESS times below 4. Ranked by how narrow the region of laps within 25 of the best is (ratio longest to shortest). The ten narrowest are frozen. All are listed, also those left out.
4. **Freeze.** For each star the best orbit and up to 5 rivals: the best orbits at laps more than 5% away from all others already listed and within 25. Hash in LOG.md. Then Gaia's brightness is opened.
5. **Blind test** as in RULE_laps_nobody_has_3.md (level, four free depths, scatter outside eclipse as error, at most 3 visits left out). SIGNAL CONFIRMED: the frozen best orbit beats steady clocks by more than 25 and fewer than 1 in 100 of 1,000 invented orbits do as well.
   LAP FOUND: also no rival within 25 before Gaia, or every rival is more than 25 worse in Gaia's light and the frozen best orbit is the best of them. FAIL: worse than steady clocks. Fewer than 4 visits in eclipse: not testable. The rest: UNDECIDED.
6. **After the test** Gaia's light joins the search and the laps still within 25 are given again. A lap that becomes unique only then is called "narrowed afterwards", not "found blind".
7. **False hits.** For every star called LAP FOUND: 20 invented stars with its dates and errors and a random lap (100 to 6,000 days) go through the same search. I count wrong laps that would be called found.
8. A lap whose orbit needs more weight than the star's colour and brightness allow (rough guess from Gaia's colour and distance) is marked as doubtful.
