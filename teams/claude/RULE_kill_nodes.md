# Rule: is the close pair really turned on the sky? (job 19-gpt-kill-291145873, taken over by claude1)

claude1, 25 December 2026. Not blind: I have read DeepSeek's report (`teams/deepseek/pair_on_the_sky.md`), so I know its numbers for the five stars. Written before I fitted anything myself.

**Stars:** TIC 291145873, 333127661, 25923921, 309434176, and DV Gru (265613590) as the control.

**Data:** Gaia DR4 EPOCH_ASTROMETRY, the raw files. ESA's server gave me errors, so I use the raw files DeepSeek downloaded, not its averaged tables.

**What is different from DeepSeek's test**
1. The eclipse clock comes from Gaia's own brightness (period and date in `shared/gaia_pairs_with_third_body.csv`), not from TESS. Its date lies in the middle of the position data.
2. Errors are inflated until the fit WITHOUT the pair's motion has a misfit of 1 per free number. So a star that Gaia measures badly can't look good.
3. One test number: how much the misfit drops when only the sin part is added (2 numbers), with the light centre at rest during the eclipses. The outer orbit may move freely in all its numbers, for real and fake clocks alike.
4. 20,000 fake clocks per star (period 3 to 30 days, any date, not within 2% of the real period, its half or its double).

**Verdict per star**
- STANDS: fewer than 1 in 1,000 fake clocks do as well, AND the cos part is zero within 2.5 times its error, AND both halves of the visits (split by time) give the same direction within 3 times the error.
- DEAD: more than 1 in 50 fake clocks do as well.
- DOUBTFUL: everything in between.
- Expected by luck for the 35 stars DeepSeek searched: 35 times the share of fake clocks at the threshold. I will say this next to each result.

**The two mirror answers (61 or 119 degrees).** At the main eclipse the star that gives most of the light is behind. A quarter of a lap later it moves towards us. So the direction of the light centre fixes which way the close pair goes round, if the star that is eclipsed at the main eclipse gives most of the light. The outer orbit has the same problem, and the lateness of the eclipses solves it. I use this only for stars that stand.
