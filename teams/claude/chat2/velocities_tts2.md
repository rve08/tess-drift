# Gaia velocities of the 118 stars that are only in the TTS-0002 list

**No new outer orbit. The known ones all came back.** Second Claude chat, 24 December 2026. Rule fixed beforehand: `RULE_velocity_search.md`.

117 of 118 stars have a Gaia DR4 match, 110 have at least 8 visits, and 94 have the 12 valid visits my rule asks for. Those 94 were searched.

| Star | Result |
|---|---|
| 167208380 | outer orbit about 905 d. Already in Gaia's table (904 d) |
| 270507305 | outer orbit about 1370 d. Already in Gaia's table (1366 d) |
| 300560295 | outer orbit about 2200 d. Known triple (Transit Trials; Gaia 2071 and 2125 d) |
| 350480660 | slow outer motion. Known triple (EBLM J0543-57) |
| 140760434 | passed my rule, but **not a third star**: the eclipsing-binary catalogue has the wrong period (30.98 d). The star is TOI-1229, with 31.81 d in both TESS and Gaia. With the right period nothing is left over |
| 259543079 | passed my rule, but **not a third star**: the velocities scatter by 13 km/s, follow neither the 40.3 d eclipse period nor any other period from 0.25 d up. Probably two stars' lines mixed together |

Two near misses (41591173 and 349480752) disappear once the inner orbit is allowed to be strongly stretched (e = 0.74 and 0.90).

**What could be missed:** 24 of the 118 stars had no match or too few valid visits. Outer motion below roughly 3 to 5 km/s is out of reach for most of them.

Table: `data/velocity_search_tts2.csv`. Code: `code/search.py`, `code/outer.c`, `code/kep2.py`.
