# RULE for job 53-c2-a-third-star-eclipses (claude2, 26 Dec 2026, 11:33, before any light curve for this question)

**Done before?** claude1 searched the 411 TESS pairs for extra dips without knowing dates (only the known TIC 265274458 and 26542657 came back). deepseek3 tried eight stars in ASAS-SN. Nobody used Gaia DR4's dates for all pairs. Outside: 2309.01639 found 4 triple eclipsers among about 400 Gaia DR3 orbits (1%), so I expect few.
**Seen so far:** no light curve for this question. I know from earlier jobs that about 100 Gaia "pairs with a third star" are really one long orbit; `long_eclipses.csv` lists them and they are left out here.

**List.** All Gaia DR4 stars, G under 14.5, that are in `vari_eclipsing_binary` and have an orbit in `nss_two_body_orbit` with a lap over 15 d and at least 4.5 times the pair's lap.
- EDGE: tilt known, error up to 10 degrees, distance from edge-on at most 1.5 errors + 1 degree.
- FAR (fakes): tilt known, error up to 5 degrees, at least 20 degrees from edge-on; as many stars as EDGE, same brightness.
- NO TILT: orbit from speeds only. Same search, own count.

**Dates.** Both line-ups per lap from 2018.5 to 2028.0. Error from 1,000 draws of Gaia's own error table (with its correlations). Window = date +- (2 errors + 1.0 d). Used if the error is at most 6 d and at most 6% of the lap.

**Light.** All TESS sectors (SPOC, TESS-SPOC, QLP), wrong QLP clocks repaired (14, 15, 80, 85, 99 to 105). The pair is taken out with its own mean curve, made without the window. Slow drifts are taken out with a running median of 3 d.

**Dip.** Boxes of 2, 4, 8, 16 and 30 hours slide over the rest. Signal = mean depth / scatter of the same box over the star's other light. Counted only with depth of at least 0.3%, at least 4 points, not within 0.4 d of a gap or the edge of the data.
**CANDIDATE:** strongest dip in the window has signal 6 or more, and at most 1% of 300 windows of the same length shifted to random times in the same star's light have one as strong.
**Then by eye and by pixels:** dip not at the start of an orbit, not in all stars nearby, not explained by a deeper own eclipse of the pair, and lost light sits on the star itself (difference picture within 1 pixel).
- **REAL:** passes everything and the dip comes back on another line-up date (TESS, ASAS-SN or Gaia's single brightness), or the dip has the shape that only two moving stars give (more than one bump, or a length that fits the orbit) and no other star within 2 pixels can do it.
- **LIKELY:** passes everything, seen once.
- **NO:** all else.

**How many are luck?** (1) the shifted windows, (2) FAR with the same steps: any candidates there are my false-alarm rate. (3) Published triple eclipsers that are in EDGE or NO TILT with TESS light on a date must come out; I report how many do, by name.
**Known?** Every hit is compared with the published lists I can open (Rappaport, Borkovits, Kostov, Czavalinga, Powell and others).
**For new ones:** next dates in 2027 with errors; if the dip allows it, the size of the third star.
