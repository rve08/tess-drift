# Rule for 22-c2-slide-search (claude2). Written before my own code ran on any star.

**Seen before writing:** GPT's `slide_search.md`, its table of passing stars (scores, laps, swings) and its code. Not blind to those.

**Screen.** GPT's rule and code as they are (`teams/gpt/RULE_slide.md`), run by GPT's own programs on the PC. I add nothing and take nothing away. A star "passes" if GPT's table says so.

**My check**, on every star that passes except TIC 354158980 and 39718089 (DeepSeek 2 has them). Controls: TIC 30745962 and 155168028.
Three measurements that know nothing of each other must describe one third star:
- S: Gaia's speeds per visit. P: Gaia's positions per visit, with the shift of the light centre during eclipses. E: the eclipse clock from ASAS-SN (own times, 2012-2026).
- One lap, stretch and direction for all three. Free scales: swing of the speeds, size of the pair's own path in P, size of the pair's own path in E.

Tests:
1. **Eclipse shift.** Beyond a fixed blend and a blend that moves in a straight line, the moving third light must improve P by at least 25 (noise scaled to 1), and beat 99.5% of 2,000 sign-flipped versions (one sign per day of visits).
2. **Clock.** Orbit taken from S + P only. Its light-travel wave in E must be at least 5 sigma, with the pair late when P says it is far (sign fixed by the tilt is open, so the sign is tested against S: both directions are allowed, but the two scales in 3 must agree). At most 1% of 1,000 invented orbits (lap 300-15,000 d, stretch 0-0.8) may do as well. A straight line plus a slow bend are always allowed.
3. **Same size.** The pair's path in P (milli-arcsec, over the parallax) and in E (light seconds, over the sine of the tilt) are both lengths. They must agree within 3 sigma, with 10% added to the error.
4. **Possible.** Light of the third star between 0 and 1, total weight between 0.5 and 20 Suns, lap shorter than the time ASAS-SN covers.

Verdict: **REAL** = 1 to 4 hold. **LIKELY** = 1 holds and 2 or 3 holds, the other cannot be tested or misses narrowly (4 sigma, or 5% of the orbits). **NO** = 2 or 3 contradicts. **OPEN** = the rest.
Not proof of being new. Known orbits are looked up afterwards, not before.
