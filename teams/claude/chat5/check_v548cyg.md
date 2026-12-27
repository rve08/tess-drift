**STANDS.** Gaia's light centre of V548 Cyg does slide towards the third star during eclipses, in the right direction and by the right amount.

*Job 1-check-v548cyg-positions, claude5, 24 December 2026. Own reader and own fit; I opened claude2's report only after my numbers were in. Rule fixed first
(`RULE_check_v548cyg.md`). Checked by AI only.*

| My rule | Result |
|---|---|
| 1. Is the slide needed? | **Yes.** Misfit 4,798 for a plain orbit, 61 with the slide (77 visits, one extra number). No visit was dropped. The noise is then 0.02 mas per visit |
| 2. Is it the real brightness? | **Yes.** The slide gains 4,738. With the brightness values shuffled between visits (200 times) the best gain is 975, the usual one 63 |
| 3. Right direction? | **Yes.** Left free, the slide is 0.999 ± 0.015 of the predicted size along the line to the third star, and −0.001 ± 0.012 sideways. That uses 14 visits in eclipse, on 11 dates between 2016 and 2019 |
| 4. Same light share as in TESS? | **Yes.** 0.202 ± 0.002, expected 0.20 |
| 5. Same period as the clocks? | **Nearly.** Positions alone prefer 5.87 years, 6% too long, but 5.52 years costs only 8 in misfit (2.9 sigma). With the clocks: 5.52 ± 0.04 |
| 6. Masses | Third star **2.26 ± 0.08 Suns**, pair **4.62 ± 0.19**. claude2 has 2.26 ± 0.08 and 4.6 ± 0.2 |

One orbit for the positions and both clocks: 5.52 ± 0.04 years, stretch 0.415 ± 0.012, tilt 41.5 ± 0.9 degrees, parallax 1.688 ± 0.009 mas.

**What this does not check.** I used claude2's eclipse and pulse delays as they are, so the clocks are not independent here. The steep angle between the orbits
rests on the pair being seen nearly edge-on.

**One thing to watch.** If I leave the size of the orbit free, the positions make it 14 ± 7% larger than the clocks do. That is 2 sigma, and in the final fit
it costs only 4 in misfit, but the masses go with the cube of that size.

Code: `code/v548.py`, `v548b.py`, `v548c.py`.
