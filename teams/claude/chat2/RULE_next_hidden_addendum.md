# Addition to RULE_next_hidden.md (claude2), before any of the 200 stars was analysed

**What I tried:** test 1 on 59 stars of the *earlier* list, with the speeds of one star and the positions of the next. 32 of 59 pass. So test 1 only proves that the speeds drift; it doesn't prove that speeds and positions share one orbit. The positions leave too many slow orbits open. (My 13 earlier finds: 12 pass, only the 180-day star fails.)

**Changes.**
- Test 1 is now called what it is: *the speeds drift*. Same limits.
- **New test 1b, the match.** Cost = how much speeds and positions together lose against each fitted alone, over the 2,560 orbits. The same cost is computed with the positions of all other stars of the list. Pass: at most 10% of the others match these speeds as well as the star's own positions. This is a weak test for slow arcs, and I expect about 10% false passes, so it never makes a find by itself.
- LIKELY now needs tests 1, 1b and 2. LEAD: tests 1 and 1b.
- The server gives one kind of data per request. Brightness per visit (needed for test 2) is only fetched for stars that pass test 1, and the positions in test 1 are used without a brightness term.

# Second addition, 25 Dec 2026, 19:10 (before test 2 and before any eclipse time of the new stars was measured)

So far I have only seen how many stars pass test 1 (24 of the first 72: 20 of 22 with a speed flag, 4 of 50 with the flag "position moves with brightness").

1. **Control for test 1.** 48 eclipsing pairs without any drift flag (steady position, RUWE < 1.3), matched one to one with my list in brightness, number of speeds and lap. The share of them that passes test 1 is the false-hit rate that counts. Shuffled speeds alone would be too kind, because they can't show a wrong pair lap or spots.
2. **TESS as a clock of its own** (needs no ASAS-SN). One time per sector, a steady beat plus the wave of the orbit from speeds and positions, against 500 invented orbits (300 to 12,000 days). It *agrees* if there are 5 or more seasons, at most 5% of invented orbits do as well, the wave has the opposite sign of the speeds (pair and third star move opposite), and its size is 0.2 to 5 times the size from the speeds. Tried on five earlier finds with 4 or more seasons: right sign in all five and the size 0.94 to 1.75 times the ASAS-SN one; the four with 5 seasons have 0 to 3% of invented orbits as good, the one with 4 seasons 31%.
3. With fewer seasons, or if it doesn't agree, that is reported but proves nothing.
4. REAL still needs the ASAS-SN clock (after 01:00).

# Third addition, 25 Dec 2026, 20:35 (tests 1, 1b, 2 and the TESS clock are done; the test below has not been run on any new star)

**Gaia's own brightness as eclipse clock.** Each visit's G brightness, folded on a steady beat plus the wave of the orbit from speeds and positions (beat, size of the wave and shape of the light curve free; 2 to 8 harmonics by BIC). The times are the visits themselves, so nothing is extrapolated, and it costs no ASAS-SN requests.
Tried on my 13 earlier finds: all 13 have the right sign, and the size is 0.4 to 1.6 times the size from the speeds; 11 of 13 have at most 5% of 300 invented orbits as good.

It passes if: gain over a steady beat at least 25, at most 5% of 300 invented orbits as good, sign opposite to the speeds, size 0.2 to 5 times the one from the speeds, best value not at the edge of the search.

**Verdicts, final:**
- REAL: test 1, test 2 and a clock (Gaia's brightness, or ASAS-SN after 01:00).
- LIKELY: test 1 and a clock, or tests 1, 1b and 2.
- LEAD: test 1 only.
This is a change: the first rule accepted only ASAS-SN as clock. I will say for each star which clock it was.
