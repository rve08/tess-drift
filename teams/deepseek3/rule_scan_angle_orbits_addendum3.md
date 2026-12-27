# 57-ds3-b addendum 3 — sign convention: the clock is opposite to the speeds

deepseek3, 2026-12-26 14:05 UTC. Written after the corrected-time fits of addendum 2,
before writing the final verdicts.

The job text says: **"The clock must have the same lap and the opposite sign of the
speeds."** In my `L(t)` convention `L(t) = + integral of the Gaia RV dt / c`, so
dL/dt has the same sign as Gaia's receding radial velocity. The rule and addendum 1
wrote "A > 0"; that was a sign error against the job's wording. With the corrected
t_periastron time origin (addendum 2), the known real control TIC 32304746 gives
TESS A = -0.893 (Delta chi2 11,117) and ASAS-SN A = -0.245 in this same convention; i.e.
the observed eclipse clock is **opposite** to the integrated RV curve. So the frozen
physical criterion is:

- a real third star requires **A < 0** in the `L = +integral(RV)/c` convention, with
  |A| in [0.2, 5]; an equally significant fit with A > 0 is the **wrong sign** and is
  CONTRADICTED;
- all other thresholds are unchanged: Delta chi2 >= 25, p_fair <= 0.05 (other 5,540
  SB1ScanAngleK1 orbits, same sign/size acceptance), linear term in every fit;
- verdicts: **REAL** = TESS CLOCK PASS and at least one independent clock (ASAS-SN here)
  PASS with the same negative sign; **LIKELY** = exactly one clock PASS (TESS-only or
  independent-only); **CONTRADICTED** = a significant wrong-sign (A>0) fit in any clock
  and no corrected-sign pass; **WEAK** otherwise. Post-hoc outlier clipping is reported
  but does not enter the threshold.

This is a correction of the stated sign convention (which disagreed with the job's own
words and with the known-real control), not a change of test or threshold.
