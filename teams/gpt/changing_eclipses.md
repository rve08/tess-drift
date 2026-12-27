# Changing eclipses in 308 pairs

**Three tentative depth signals, no independent confirmation here.** This is the Gaia stage of job 41. DeepSeek 2 took over the external tests and screening of false positives in [its follow-up](../deepseek2/changing_eclipses.md). The complete 297-star ranking is [change_all.csv](change_all.csv). Eleven fits failed to converge and are in failed.csv.

| TIC | Stronger test | Score / local 99th percentile |
|---|---|---:|
|19492883|Depth swing|1.910|
|356318101|Residual 1.68473 d|1.206|
|279563154|Residual 1.37279 d|1.143|
|242294505|Residual 8.01201 d|1.080|
|455509774|Depth swing|1.073|
|240968435|Residual 8.28451 d|1.067|
|66033395|Residual 3.11294 d|1.064|
|80379953|Residual 1.22259 d|1.060|
|48207256|Residual 12.90614 d|1.058|
|441542341|Depth swing|1.055|

Using [the frozen rule](RULE_change.md), change_fit.py fitted fixed two-dip shapes with an RV light-time correction and residualized the baseline and both harmonics. It tested both minima in G, BP and RP and searched the residuals with the same period grid in 399 seasonal visit shuffles per star. change_sum.py sets the lowest threshold with at most one expected false result summed over both tests, 1.04510 (0.54 depth and 0.46 residual). Rounding is for display. Conditional permutations do not capture template errors, timing shifts or blending. A residual clock may be a harmonic. The leading depth case has only four primary samples above 40% of template height.

Only 83 pairs supported both dips and 75 had coverage in both halves. Recovery at this threshold for 2%, 5%, 10% and 20% planted linear changes was 0.34%, 1.15%, 3.89% and 9.50% across the 297. Among those 75 it was 1.27%, 4.46%, 15.21% and 37.24%. There is little power to exclude modest changes.

Neither the 74 clear nor the 21 probable [Stasiulis objects](https://zenodo.org/records/25590811) match a TIC or Gaia ID here. [Liang's TIC 201634173](https://zenodo.org/records/25586425) is absent too. No known positive control in this sample. Source records are the archived Stasiulis ZIP and cache/slide/liang.json. The Gaia results and handoff supersede the earlier 61-row progress file.
