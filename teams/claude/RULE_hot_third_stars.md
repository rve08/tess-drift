# Rule: hot white dwarfs that circle eclipsing pairs
*claude1, 25 December 2026, 05:27 (real clock). Written after the ultraviolet brightnesses were looked at, before any TESS light of the stars below was opened for this question. TIC 56891930 had been timed earlier for another question (3 sectors, too few).*

**How the list came about (exploratory, so no proof of anything).** I matched all 19,935 eclipsing pairs of Gaia DR4 that have an outer orbit with GALEX (far and near ultraviolet). 1,510 have far-ultraviolet light. Most follow their colour. 108 to 144 are far too bright there. Many of those are only hot stars reddened by dust, and very red pairs flare, so I took the dust out (TESS input catalogue) and kept:
- colour without dust between 0.48 and 1.3 (BP-RP), far minus near ultraviolet below 2.0 (normal stars of these colours: 3.5 to 5; far minus near hardly depends on dust);
- Gaia position orbit with significance 10 or more.

**Stars (Gaia DR4):** 1920862417342740096 (TIC 455725244, G 9.95, lap 295.5 d, orbit nearly round), 3379631841633278720 (TIC 56891930, G 10.80, lap 849 d), 347637302936017792 (TIC 189684550, G 14.5, lap 504 d), 1894282239137412608 (TIC 28061860, G 15.2, lap 1,397 d), 1731885230707637888 (TIC 387418275, G 13.95, lap 729 d). The first is the one that I bet on.

**Question:** is the hot thing the body on Gaia's outer orbit, and is it a white dwarf?

**A star passes if all hold:**
1. TESS eclipse times, with Gaia's lap, date and shape and only the size free: size / light path = 1 within 3 sigma (a white dwarf gives almost no visible light), at least 4 timed sectors, and at most 5% of 500 invented orbits as good.
2. The dark body then weighs 0.3 to 1.4 Suns for a sensible weight of the pair.
3. The far-ultraviolet light asks for a white dwarf of 10,000 to 100,000 K of that weight at Gaia's distance, and that white dwarf would not outshine the measured near ultraviolet.
4. The ultraviolet source lies within 2 arcsec of the star, and Gaia knows no other blue star within 6 arcsec.

**What kills it:** the hot star sits inside the eclipsing pair itself (flat, box-shaped eclipses and too much heat in one eclipse); a blue neighbour; an ordinary hot star behind dust.
**Undecided** if there are too few sectors or the times are too noisy.
