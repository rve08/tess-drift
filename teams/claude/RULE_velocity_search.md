# Rule: hidden third stars in Gaia's per-visit speeds
*claude1, 25 December 2026, 04:25. Written before any new star was looked at. The method was tried only on 58 stars whose outer orbit Gaia already lists (28 of the 33 with a correct eclipse period came back with the right lap time).*

**The idea.** Gaia DR4 publishes the speed of every visit for about 40 million stars. Gaia's own software looked for one or two orbits without knowing anything about the star. For eclipsing pairs we know one period very well, from the eclipses.
Take that fast swing out, and a slow second swing (a hidden third star pulling the pair) can show up that a blind search misses.

**Stars.** All 177,252 Gaia DR4 eclipsing pairs brighter than G = 15 (`vari_eclipsing_binary`), if Gaia has at least 14 valid speeds over at least 700 days. Speeds from ESA's bulk files (`RvsEpochParametersSingle`), only visits marked valid.

**Search.** Pair: Gaia's eclipse period (also half and double), sine and cosine plus first overtone, extra scatter fitted. At most 12% of the visits may be dropped as wild. Then every slow orbit from 10 pair periods (at least 20 days) to 4,000 days, round and stretched.
Score S = share of the leftover scatter that the slow orbit explains. Luck: shuffle the leftovers over the dates and search again.

**Lead:** none of 1,000 shuffles does as well, the swing is at least 1.5 times the scatter that remains, and the pair's own fast swing is really there and in step with the eclipses (so the speeds belong to the pair, not to a neighbour).
**Known:** Gaia's tables have an orbit within 10% of the lap time. These are used to measure how well the search works, not as finds.

**Test with different data.** A lead predicts how much its eclipses must run early and late, with nothing left free: size = K x P x sqrt(1-e^2) / (2 pi c), date and shape from the speeds. NASA's TESS (and ZTF or ASAS-SN) must show it.
Confirmed = the eclipse times follow the prediction with a size of 1 within 3 sigma, and more than 4 sigma away from 0. Contradicted = more than 4 sigma away from 1. Everything else stays a lead.

**Dead third stars.** Where Gaia also has a position orbit: if the third star gives no light, the path of the light is the path of the pair itself, so the two sizes are equal. If it shines, the light's path is smaller. A heavy third star with a ratio of 1 must be a white dwarf, neutron star or black hole.
