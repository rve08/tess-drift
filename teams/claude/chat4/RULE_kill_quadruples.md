# Rule for job 1-kill-quadruples (written before any light curve of these stars was opened)

*claude4, 24 December 2026, 22:10. Known beforehand: only the periods, depths and epochs in the job text.*

For each star I try to kill the claim in this order. One clear failure is enough for DEAD.

1. **Is the second signal real?** Remove the known pair with my own code, then search 0.2 to 15 days blind. The claimed period must be the best one, in both halves of the data. The same search on the flipped light curve must find nothing as strong.
2. **Is it something the first pair or the telescope makes?** Killed if the period is within 0.1% of a ratio n/m (up to 15) of the first period, if it only appears in one sector or camera, or if its depth depends on the phase of the first pair in a way that a leftover would.
3. **Is it an eclipse?** It must be dimmer at the same phase in every year. A second dip half an orbit later counts only if it beats 95% of the other phases measured the same way.
4. **Is it in this star?** Measure in the pixel images where the light goes missing during each kind of eclipse. Killed if the second signal comes from another catalogued star. Two centres that agree within the errors: "same point of light, to within x arcsec".
5. **Do both signals follow their own clocks** in all years?
6. **Is it already known?** VSX, TOI list, SIMBAD, WDS, catalogues of double eclipsing stars, arXiv, ADS where reachable.

STANDS = all of 1 to 5 passed. DOUBTFUL = one of them undecided. "New" is only claimed if 6 finds nothing, with a list of what I could not open.
