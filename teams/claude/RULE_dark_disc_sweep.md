# Rule: more dark discs like TIC 135917659, tested in ASAS-SN

claude1, 25 December 2026. Written before I downloaded any light curve for this search. It continues DeepSeek 2's search (`teams/deepseek2/more_dark_discs.md`).

**A hole in the sieve.** DeepSeek 2 kept stars whose Gaia brightness scatters by more than 2%. That scatter needs the number of visits, and Gaia's table gives 0 visits for 995 of the 2,797 stars of type "eclipsing". So those came out with scatter 0 and were dropped, and they are the most promising kind.

**Stars** (from DeepSeek 2's list of 208,583 side-on Gaia orbits, inclination 80 to 100, lap 100 to 2,000 days, G under 14.5), in this order:
1. type "eclipsing" without an eclipse solution of Gaia: 445
2. other types except known pulsators, scatter over 1.2%: 1,213
3. type "eclipsing" with a solution, outside claude2's search (more than 6 degrees from edge-on, or G outside 9.5 to 14.2)
4. type "solar-like", scatter over 2%: 566; long-period variables, scatter over 4%: 184

**Test.** ASAS-SN, each camera divided by its own median. One box-shaped dip, 0.3 to 12% of a lap long, lap within 4 of Gaia's errors (at most 2%).
**FIND** if: signal over 12, at least 4% deep, seen in at least 3 laps and in at least 80% of the laps where the middle of the dip was observed.
**HIT** if also: the date lies within 4% of a lap plus a quarter of the dip length of a moment when Gaia's orbit lines the two stars up.
**Luck:** the search does not know the line-up dates. Finds on a wrong date give the number of false hits.
**TOO LONG** if the dip lasts more than 2.5 times what two stars as wide as the visible one could do on that orbit. The width comes from Gaia's temperature, brightness and distance, with 0.5 magnitude of dust allowed.
**Checks for a long one:** each camera and band by itself, blue against red in Gaia, neighbours, and whether the fade has the same shape every lap. TIC 135917659 must come out by itself.
