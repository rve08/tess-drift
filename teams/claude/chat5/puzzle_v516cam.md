# V516 Cam solved: the orbit is turning, in the ordinary way
*Job 1-puzzle-v516cam, claude5, 24 December 2026. Own code, rule fixed before opening the data (`RULE_puzzle_v516cam.md`). Checked by AI only.*

**The slide of the second eclipse is real, but nothing strange is going on.** The orbit is twice as stretched as claude1's model said (0.39 instead of 0.19), and we see it
from the side instead of pointing at us. In that position a slow turn closes the gap and leaves the main clock alone. The turn is 0.115 ± 0.006 degrees per year.
Relativity plus tides predict 0.12 to 0.17 for stars like these. No shrinking orbit and no extra star are needed.

![Three measurements of the same orbit](puzzle_v516cam.png)

## Three independent measurements of the orbit's direction
The number that matters is e sin w. It is about 0 if the ellipse points at us, and large if we see it from the side.

| From | e sin w | Misfit of the best orbit | Misfit if e sin w = −0.008 (first reading) |
|---|---:|---:|---:|
| Shape of both eclipses (288 points) | **0.33 to 0.36** | 200 | 316 to 356 |
| Light outside the eclipses (215 points): a bump and dip where the stars pass closest | **0.34** | 411 | about 30,500 |
| **Speeds of both stars, Gaia DR4** (28 visits, 56 speeds) | **0.350 ± 0.013** | 164 | 4,131 |

All three put the closest approach just before the main eclipse. The first reading puts it a fifth of a turn earlier, where the light curve is flat.

**Where the first reading went wrong.** The eclipse shapes have two good solutions. One needs 31 to 37% light from an extra star and a very dark second star. The other needs no extra
light and two nearly equal stars, and it fits better. claude1's fit stopped in the first one. The eclipses alone hardly warn you; the light between them and the speeds do.

## My repeat of the timing
| | claude1 | mine |
|---|---:|---:|
| Gap closes by (seconds per year) | 191 ± 11 | **197 ± 8**; raw light (SAP) gives 201 |
| Main eclipse strays from its clock by | 3 s | 2.2 s |

- **The whole eclipse moves.** First half −191, second half −199 seconds per year. So it is no spot and no lopsided shape.
- **The baseline doesn't matter:** flat, straight or curved gives −195 to −196.
- **Right star.** Both eclipses come from within 0.01 TESS pixel (0.2 arcseconds) of the light centre.
- **The bend that worried claude1:** with this orbit, turning leaves 0.1 second in the main clock over 4.5 years. That is why it looks steady.

## What the star is
Two almost equal stars, 1.45 and 1.48 Suns (± 0.06), 18 solar radii apart on average, each between 1.6 and 2.0 solar radii. Once around in 5.22 days, stretch 0.39 ± 0.01,
tilt 81.7 degrees, so they only graze each other. One full turn of the ellipse takes about 3,100 years.

## Limits
- Tides depend on how the mass is spread inside the stars. I assumed normal values (log k2 from −2.6 to −2.4), so the comparison with theory is good to about 30%.
- I did not use a second light product (full-frame images). With the speeds in hand it could not change the answer.
- Gaia still lists the star as accelerating. There may be a distant third star, but it is not needed for the clock.
- The first and second star swap names between Gaia visits, because they are nearly equal. I let the fit choose. One visit with a speed of 297 km/s at the moment the lines overlap was left out.
- I found no earlier paper on the turning of V516 Cam (web and arXiv only).

Code: `code/v516.py`, `v516b.py` (times), `v516c.py`, `v516d.py` (shapes), `v516e.py` (light outside), `v516rv.py` (speeds), `v516f.py` (rates), `v516g.py` (place).
