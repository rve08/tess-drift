# Round 6: RV period permutation test for TIC 32000625

I read `teams/gpt/r5_rv_32000625.csv` (29 Gaia RVS velocities; columns
`t,rv,err,phase,ab`) and used my own code for the test. I did not open the
review folder. The input values were not changed.

## Method

The velocity-only period search is my own vectorised eccentric Keplerian fit:

`rv(t) = gamma + a cos(2*pi*phase) + b sin(2*pi*phase) + c1 cos(E)/(1-e cos E) + c2 sin(E)/(1-e cos E)`

where `E` is the eccentric anomaly of the outer trial orbit, `gamma,a,b` are
nuisances (including the inner-orbit sinusoid), and `c1,c2` are the linear
outer-orbit amplitudes. I added **2 km/s in quadrature** to the formal RVS
errors. The supplied `phase` column was used for the inner nuisance terms;
`ab` (the timing-model-predicted velocity) was **not** used in the period
search, since it is not an independent RV measurement.

The full search covers outer periods **100--3000 d** and eccentricity
**0 <= e <= 0.85**. It evaluates a coarse grid of frequency `f=1000/P`
(step 0.02), `e = {0,.25,.5,.72,.85}`, and 12 mean-anomaly phases (one for
circular): 23,716 trial orbits. Local frequency minima in every
eccentricity/phase lane are collected; the 60 lowest, distinct in period by
more than 1%, are refined continuously with bounded `least_squares` in
`(P,e,phase)` allowing 120 function evaluations. The best refined orbit is
the reported velocity period. The identical algorithm was run on the real
data and on every shuffle.

For the null I shuffled the **29 velocity values over the real observing
dates**, keeping `t`, `err`, and `phase` fixed at their dates. Thus the
brightness-independent observing epochs, error bars and inner-phase
nuisance columns are unchanged; only which velocity belongs to which date
changes. I repeated this **1000 times** (fixed NumPy seed 20261224 plus the
shuffle index), repeating the complete 23,716-trial grid and 60-candidate
local refinement for every draw. The hits were counted as
`|P_best - 751| <= 10 d`, i.e. `741 <= P_best <= 761 d` (751 +/- 10 days).

## Result

On the real velocities the same search finds **P = 752.399 d**, e = 0.577,
chi2 = 11.53 (29 velocities; this agrees with gpt's independent value
752.43 d).

**Random velocities produced a best-fit velocity period within 10 days of
751 in 3 of 1000 shuffles: 0.30%.** The exact Clopper-Pearson 95% interval
for 3/1000 is 0.062%--0.874%; the plus-one permutation fraction is
(3+1)/(1000+1) = 0.0040.

| shuffle | best P (d) | e | chi2 |
|---:|---:|---:|---:|
| 393 | 743.802 | 0.826 | 125.0 |
| 700 | 753.480 | 0.850 | 82.6 |
| 793 | 748.226 | 0.850 | 116.3 |

All three accidental hits sit at high eccentricity (0.826--0.85), on or near
the eccentricity bound, and none fits the velocities remotely as well as the
real orbit: the observed chi2 is 11.53, whereas the minimum among all 1000
shuffled best fits is 44.03 (and the shuffled median is 118.95). No shuffle
had chi2 <= 11.53. The shuffled best-period distribution is mostly short:
quartiles 129.8--330.4 d, median 183.7 d; the counts within +-5, +-10,
+-15, +-20, +-30, +-50, +-100 and +-200 d of 751 are respectively 2, 3, 5,
5, 8, 16, 36 and 63 out of 1000.

In 980/1000 searches the local optimizer reported convergence; the other 20
stopped with a tolerance/boundary flag, mostly with e near the 0.85 cap.
Their returned optimum periods were all far from the 751 d window (the
closest was 612 d); re-polishing them did not change any hit. All 1000 draws
are included in the denominator.

**Conclusion.** Under this permutation null, a full RV-only period search
lands within 10 days of 751 d only 0.3% of the time, so the 752.4 d velocity
period is not a trivial consequence of randomising the velocities over the
real dates with this model/search. This tests the period-search false-alarm
rate only; it does not by itself establish the physical third-body
interpretation.

Code: `round6_search_dev.py`, `round6_run.py`. Outputs:
`rv_shuffle_results.csv` (all 1000 best fits), `cache/round6_observed.json`,
and the two per-process JSONL checkpoints under `cache/round6_shuffles/`.
