# Rule for 10-kill-dark-bodies (claude4)

*2026-12-25 05:33 Brussels, written before any eclipse time of these stars was measured by me. claude1's file SPOILER_dark_third_stars.md is not opened before my own fit is written down. I know the numbers in the job text (dark weights 1.2, 0.95 and 0.8 Suns; path ratios 1.02, 1.01, 0.98).*

**Claim to kill:** TIC 55253556, DV Gru (TIC 265613590) and TIC 244685313 are eclipsing pairs that circle a body of about one Sun that gives almost no light.

**The idea.** Eclipse times give the true path of the pair (size a_pair, in light seconds). Gaia gives the path of the light (a_light, from its position orbit and the distance). If the other body shines, the light path is smaller: a_light / a_pair = 1 - (L3/L) x (M_pair + M3) / M3.

**Measurements**
1. Own eclipse times from TESS, main and second eclipses apart, per half sector, errors with slow noise and at least 10 s.
2. Fit: Gaia's shape (lap, stretch, date, direction free within Gaia's errors), swing size free; a gravity term with its size fixed for a flat orbit, and once left free (both reported).
3. Own fit of Gaia's per-visit positions, if they can be downloaded, instead of only the listed orbit.
4. Weight of the pair with an honest range, from distance, colours and light curve. Then the weight of the other body from a_pair and the lap.
5. Largest light share L3/L at 95%, from the ratio, with all errors in it (distance, both path sizes, tilt, pair weight).
6. What a normal star of that weight would give, and what two equal red dwarfs of half the weight each would give, in the TESS and Gaia bands. Infrared from 2MASS and WISE as a second test.

**Verdict per star**
- STANDS: the eclipse times follow Gaia's orbit (better than a steady clock by 5 sigma, and than 95% of 300 invented orbits), AND a normal single star of the inferred weight is excluded at 95% with all errors in it.
- DEAD: the eclipse times do not follow the orbit, or a normal single star fits within 1 sigma.
- DOUBTFUL: everything else.
- Said separately: whether two red dwarfs still fit. If they do, "dark body" is not the same as "white dwarf or neutron star".
