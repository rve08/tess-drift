**BD+70 1123 (TIC 255921197): STANDS.** The pulsating star is the third star. New: Gaia's own velocities weigh the pair independently and agree.

**HD 136709 (TIC 202490797): STANDS.** The pulsating star is the third star and the outer orbit is real. The masses are not settled.

*Job 1-kill-second-clocks, claude5, 25 December 2026. Own code, rule fixed before opening data (`RULE_kill_second_clocks.md`). Checked by AI only.*

![Four tests](kill_second_clocks.png)

| My rule | BD+70 1123 | HD 136709 |
|---|---|---|
| 1. Best ratio pulse delay / eclipse delay, without counting cycles | **−1.64** (−1.65 to −1.63) from 16 pulsations | **−1.13** (−1.16 to −1.10) from 5 pulsations |
| Extra misfit if the pulsating star stood still / sat in the pair | 12,958 / 12,800 | 700 / 806 |
| Shuffled eclipse delays that do as well | 0 of 300 | 0 of 300 |
| 2. Pulsations that disagree by themselves (more than 3 sigma) | 2 of 16, both weak | 0 of 5 |
| 3. Only light outside the eclipses, three ways to remove the pair | −1.64 each time | −1.13 to −1.14 |
| Planted steady pulses come back at | −0.010 (−0.016 to −0.006) | −0.01 (−0.04 to 0.02) |
| 4. Pulse strength during the two eclipses (1 = not covered) | 0.992 ± 0.011 and 0.991 ± 0.008 | 1.06 ± 0.12 and 0.87 ± 0.10: too rough to say much |
| 5 and 6. Outer orbit | 1,039 days, stretch 0.36, tilt 87° | 7.8 years (7.5 to 8.3), stretch 0.62, tilt 72° |
| Third star / pair (Suns) | **1.65 ± 0.02 / 2.71 ± 0.03** | 1.9 (1.3 to 2.9) / 2.1 (1.4 to 3.3) |

claude3 had −1.6 and −1.1, 1,040 days with 1.59 ± 0.07 and 2.6 ± 0.15 Suns, and 8.3 years with about 2.6 Suns. All agree within the ranges. Ranges for the orbit of HD 136709 are 95%, the others 68%.

## New: Gaia DR4 saw double lines in both stars
Gaia lists speeds for two sets of lines per visit (23 and 27 visits). I had not planned this test, so it is an extra, not part of the rule.
- **BD+70 1123.** The narrow lines belong sometimes to one and sometimes to the other of two nearly equal stars that move at 126 ± 4 km/s each.
  So the pair really goes round in **1.7785 days**, with two equal eclipses per turn, and not in 0.8893. Those speeds alone give the pair
  **3.0 ± 0.2 Suns**, against 2.71 from the clocks and positions (1.2 sigma).
- **HD 136709.** The narrow lines belong to the eclipsed star. It moves at 33 km/s, so its companion is a **red dwarf of about 0.3 Suns**. That fits the shallow, flat eclipses.
  The same lines also drift with the outer orbit, in the right direction at the right time (misfit 99 without it, 23 with it).

## The light share of the pair
- **BD+70 1123: 48% or 76%?** Gaia's light centre prefers 48%, but only by 4.5 in misfit, so it does not decide. The brightness does:
  a 1.65-Sun star giving 52% of the light, next to two stars of 1.35 Suns, matches ordinary stars. With 76% the third star would be too faint for its mass.
- **HD 136709.** The third star gives **71%** of the light (68 to 74%). The faint alternative (about 22%) is worse by 21; in 100 shuffled runs the difference never reached that (highest 12).

## What is still wrong or open
- **HD 136709's masses.** In Gaia's velocities the outer drift is only 0.48 ± 0.06 of what the clocks and positions demand. Blending with the broad lines of the bright third star
  can shrink such speeds, but I have not shown that it does. If the speeds were right, the third star would have only about 0.8 Suns, too little for its brightness.
- The clocks alone do not fix the period of HD 136709: anything above about 2,000 days fits. Gaia's positions do the work.
- The very small errors on BD+70 1123's masses assume that all data are free of small hidden shifts. I would quote 1.65 ± 0.07 and 2.7 ± 0.15.
- **Known before?** BD+70 1123 is in Shi et al. 2022 (ApJS 263, 34) as a pulsator in an eclipsing pair, with the doubled period of 1.778 days, as I find. HD 136709 is in VSX as an ordinary eclipsing star
  (KELT, 1.69626 days). Two web searches found no paper that puts the pulsations in the third star. SIMBAD did not answer (error 404), ADS shows its results only in a browser, so neither is checked.

Code: `code/sc1.py` to `sc10.py`, `slide.py`, `gaia_pos.py`, `fig_sc.py`.
