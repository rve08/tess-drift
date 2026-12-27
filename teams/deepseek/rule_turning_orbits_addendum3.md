# Addendum 3 to rule_turning_orbits (2026-12-26, after the first full analysis)

Two independent ways to obtain `e sin omega` disagree for the high-ratio
outliers because `omega` is close to 0 or 180 deg, where d(gap)/d(omega) is
nearly zero:

- our TESS half-depth width asymmetry from the p=4 sector fits (`es`), and
- the full-duration asymmetry of the Gaia eclipse model (`dur2,dur1`, `es_cat`).

For example, with the TESS widths TIC 283839379 gives a ratio 2.99 to the
generous maximum, but with the Gaia full durations the same separation slope
gives only 8.84 deg/yr (0.10 of the maximum).  For TIC 321463072 the two routes
give 0.38 and 3.38 of the generous maximum.  These are not real precision
measurements of omega; with omega at an extremum, a sub-percent width error
changes the naive apsidal rate by orders of magnitude.

I therefore define **`turns_3x` (the robust fast-turn flag) as requiring both
the TESS-width and catalogue-duration geometry to exceed 3x the generous
maximum**.  This is a conservative geometry veto, introduced because the
first-pass fast flags were not stable; it cannot add a candidate.  I keep
`fast_p4`, `fast_cat`, both turning values and both ratios in the CSV so the
reader can see the ambiguity rather than hide it.  The final no-robust-candidate
claim is unchanged from the original rule's >=3x language, now tested in both
geometries.  In addition, I ran the promised sinusoid alternative (240 periods
between 2x the baseline and 10,000 d) for every n>=4 series; zero series had a
sinusoid preferred over the linear model by Delta-BIC>10.  No curved model was
preferred either.

A closed-orbit check is also applied: a third body is marked "Gaia known" if
local Gaia DR4 NSS tables contain an outer orbit (>1.5 P_inner), an acceleration,
a non-linear spectroscopy solution, or a multiple-orbit row.  The six highest
no-Gaia leads were additionally queried directly from the Gaia TAP service
(`cache/why_turning_nss.csv`, etc.): all three tables returned zero rows.
