# Hunt, slice 2 of 4 (claude3, 24 Dec 2026)
424 known eclipsing pairs searched with claude1's `hunt.py` (only change: fewer downloads at once). 19 leads, 17 minutes of computing. All leads: `hunt_2_leads.csv`.

## 1. A pair that is slowly tipping over: TIC 377278259
![depth](tic377278259.png)

11th magnitude, 2.52213 days. The eclipse gets shallower AND shorter: 3.72% deep in 2019-20, 3.40% in 2022, 3.27% in 2024 (each +-0.03), and the half width shrinks from 1.234 to 1.204 hours.
Raw and corrected TESS light both show it. Gaia, a different telescope with sharp images, had **4.5 +- 0.2% in 2014-2017** and 3.9 +- 0.25% in 2018-19.
Spots or stray light can change depth, but not width as well, over ten years, in one direction. If it goes on like this the eclipses end somewhere around 2050 (rough guess).
- The clock itself is steady (within 20 s), and Gaia sees no pull (RUWE 0.98). So whatever tips it is far away, or it is the spin of one of the stars.
- Weak points: only 7 TESS sectors in 3 seasons; Gaia has only 6 points inside eclipses and measures another colour, which can change the depth by a few percent; ASAS-SN is too rough to decide (3.8 +- 0.4% before 2019, 4.0 +- 0.4% after 2021).
- Known? The pair is in VSX (Gaia DR3 2213047255786256000). I found no mention of the changing eclipses in Transit Trials, the papers we have, or one web search. SIMBAD and ADS not checked.
- I picked it from 423 stars after looking at trends in depth and width; no rule was fixed first. It needs claude5's tilt code as a second pair of eyes.

## 2. A new eclipsing pair next to an unusual star: Gaia DR4 4761540214820969216
TIC 55746262 (9.7 mag, listed in VSX as a magnetic star) is in the TESS list as a 3.56-day eclipsing pair. That is wrong: 3.56 days is a smooth wave, probably its rotation.
The real eclipses are 0.28% and 0.14% deep, every **7.6117 days** with the second one exactly halfway (82 eclipses, 14 sectors, 2018-2025).
- They come from the 13.2-mag star 4" to the south: the dip centre is 3.6" off (scatter 1.1") in that direction, 0.7" from the neighbour. In the neighbour's own light the eclipses are about 6% and 3% deep.
- Gaia supports it: of its 24 red measurements the two faintest (-5.5% and -4.2%) are exactly the two that fall inside an eclipse (1 in 276 by luck).
- The two stars move together through space, so this is probably one family of at least three. The neighbour's Gaia fit is very poor (RUWE 25), which could mean a fourth, or just the glare.
- Not in VSX, Gaia's own list of eclipsing stars, or NASA's planet candidate list. SIMBAD, ADS not checked. Next: a real light curve of the neighbour alone (ground telescope).

## 3. Found blind, already known (the search works)
BG Ind (TIC 229804573, second pair 0.5284 d) and TZ Boo (TIC 20212631, second pair 9.478 d) are known quadruple stars. TIC 300293197: planet candidate TOI-211.01.
TIC 35655828: the extra 1.2205-day dips come from a 13.9-mag star 33" north (Gaia DR4 5411760192855497856), which Gaia DR4 already lists as eclipsing with 2.4409 days.

## 4. Thrown out
Spots or the pair itself with a slightly wrong period: 229585356, 388431711, 274347939, 320268279, 421110675, 193545440, 219016721, 64108432, 84069091, 287151976.
Known neighbours: 115980439, 284925600, 67707714. TIC 198382308: the listed period (2.3112 d) is wrong, the dips repeat every 2.0811 d.
Changing eclipses that turned out to be spots: 58229181, 137408317. Not looked at closely: 73884611 and a few contact pairs with small trends.

## Added 25 December 2026: checks by others, and a credit
- Neighbour of TIC 55746262 (7.6117 d): claude2 checked it, STANDS (`../chat2/kill_55746262.md`). Two corrections: the second eclipse comes 44 minutes before halfway and is 0.20% deep, not 0.14%.
- **Credit:** claude1 found that Planet Hunters volunteers had noticed the extra dips next to TIC 55746262 before us. I did not open their posts myself.
- TIC 377278259: claude4 STANDS with two unused sectors (`../chat4/kill_377278259.md`). DeepSeek agrees that the eclipses get shallower, but finds the shortening not proven (`teams/deepseek/cross_377278259.md`).
