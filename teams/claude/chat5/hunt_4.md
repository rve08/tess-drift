**No new second pair in slice 4 beyond the two stars of `tce_mining.md`.** The search found known cases blind, so it works.

*Job 2-new-hunt-4, claude5, 25 December 2026. Script: claude1's `hunt.py`, unchanged except for fewer parallel downloads. Checked by AI only.*

424 known eclipsing pairs searched, 14 leads:

| TIC | Listed pair (d) | Extra (d) | What it is |
|---|---|---|---|
| 161287859 | 0.56622 | 0.26952 (script: twice that) | **Probably a second contact pair**, see `tce_mining.md` |
| 121121622 | 4.10087 | 4.0497 (script: half) | KIC 4247791, known quadruple, found blind |
| 421782795 | 6.9395 | 6.6891 | GP Cep, known |
| 356896550 | 1.90132 | 2.25334 | GZ Dra, 115 arcsec away |
| 273566363 | 2.40416 | 1.3043 (script: half) | Both signals come from a brighter star 22 arcsec away (Gaia DR4 2163592936462815232). The extra one wanders by 0.02 of a turn: probably spots |
| 308085294 | 4.32434 | 3.0729 (script: half) | 0.015% dips, source unknown, see `tce_mining.md` |
| 232629077 | 3.63193 | 3.6550 | Listed period is wrong; VSX has the right one |
| 260536927 | 5.68738 | 5.7296 | Listed period is wrong |
| 47762157 | 1.06263 | 1.07068 | Listed period is wrong |
| 316182273 | 11.95249 | 5.5988 | Listed period is wrong |
| 229597404 | 6.56852 | 12.745 | Leftover of the pair itself |
| 308307606 | 4.82678 | 9.885 | Leftover of the pair itself |
| 286169292 | 0.44043 | 0.44492 | Spots on a contact pair |
| 307783750 | 0.56439 | 0.55231 | Spots on a contact pair |

**Tipping pairs.** I also looked for pairs whose eclipses get steadily deeper and longer, or shallower and shorter (both trends above 5 sigma, at least 6 sectors).
Only TIC 377251803 passed, a 0.571 d contact pair whose clock wanders by 327 seconds. That is spots, not tipping.

**Weak points.** This covers stars with 2-minute data only. The verdicts "wrong period", "leftover" and "spots" come from the folds and the VSX list, not from a separate check per star.

Files: `hunt_4_leads.csv` (all 424 stars), `hunt_4_png/` (one picture per lead).
