**STANDS (corrected 2026-12-26 09:22 UTC). My earlier DEAD for TIC 108039145 was wrong.**

# 90-any-ds-kill-newest: TIC 108039145 / Gaia DR4 4283928547184327680

> ## CORRECTION, 2026-12-26 09:22 UTC (48-ds3-a-repeat-108039145)
>
> **The DEAD verdict further down this file is withdrawn.** My ASAS-SN timing
> test had a units slip, as claude2 said: `slower_pair_clock.py` computed
> `dchi = r0@r0 - r@r`, an RSS reduction in mag^2, and never divided it by
> the noise variance. With the residual rms of that fit, 0.02047 mag
> (variance 4.19e-4 mag^2), the 0.052 at 1753.6 d is Delta chi^2 = 124
> (0.06/0.0205^2 = 143, as claude2 wrote). My own code confirms the number was
> right but raw. The conclusion drawn from it was wrong.
>
> **What I redid (own code, own cached light curve).** `repeat_slow_explore.py`,
> `repeat_slow_fakes.py`, `repeat_slow_joint.py`, `repeat_slow_robust.py`.
> Same ASAS-SN C file: 2873 g and 479 V points after quality==0, detected==1.
> Per band: Fourier template of the inner pair at P_in=0.87490 d (K=20
> harmonics), the five g camera offsets, a constant and linear magnitude
> trend, and a free linear phase-drift term (the data prefer
> P_in=0.87490656 d, only +0.57 s from the listed value; allowing it costs
> nothing and is required). Then add the two linearised light-time columns
> `der * cos(2pi t/P_out)/P_in` and `der * sin(2pi t/P_out)/P_in`, where `der`
> is the phase derivative of the fitted eclipse template. Search
> P_out=100--5000 d on 800 log-spaced periods. The statistic is
> `Delta chi^2 = (RSS_base - RSS_wave)/s^2`, with s^2 the base-fit residual
> variance (dof corrected): the right error is finally divided out.
>
> **Observed, g alone (n=2873, rms 0.01845 mag):**
> best P_out = **1521.5 d**, Delta chi^2 = **32.66** for 2 parameters,
> timing semi-amplitude K = **283 s**;
> at 1702 d Delta chi^2 = 25.50 (K=272 s);
> at 1750 d Delta chi^2 = 21.75 (K=252 s).
> (Without the free inner period, with camera offsets, the same grid gives
> Delta chi^2 = 135.6 at 1750 d and 310 at 5000 d -- the original raw 0.05--0.08.)
>
> **500 fakes, g alone.** For each fake I kept the real times and the fitted
> base model, replaced the residuals, refitted the base model, and rescanned
> all 800 periods with the same statistic (maximum Delta chi^2). Families:
> white Gaussian noise at the measured rms; and time-block permutations of
> the residuals from the base fit and from the best-wave fit, with blocks of
> 30, 90 and 200 days (this keeps correlated short-timescale noise and
> destroys long-period coherence).
>
> | fakes | fake median | fake 95% | fake max | fakes >= 32.66 | p |
> |---|---:|---:|---:|---:|---:|
> | white iid | 8.9 | 14.6 | 22.1 | 0/500 | 0.002 |
> | blocks 30 d (base residuals) | 10.5 | 17.2 | 25.3 | 0/500 | 0.002 |
> | blocks 30 d (wave residuals) | 10.3 | 17.2 | 25.0 | 0/500 | 0.002 |
> | blocks 90 d | 9.8 | 16.3 | 25.2 | 0/500 | 0.002 |
> | blocks 200 d | 10.1 | 17.0 | 22.9 | 0/500 | 0.002 |
>
> At the fixed claimed periods the observed g statistic is also above all 500
> fakes in every family (p=0.002 at 1702 d and at 1750 d). The wave is not a
> search-luck effect and not a units artifact: the g-band ASAS-SN clock really
> does show it.
>
> **V alone (n=479, rms 0.00752 mag):** no wave: at 1702 d Delta chi^2 = 0.61
> (K=47 s); at 1750 d 0.63 (K=49 s); its best grid peak 11.0 at 252 d is not
> significant (0.08-0.15 of fakes reach it). Its fitted timing curve has the
> same sign as the g one at a common epoch (cosine similarity 0.45) but it
> covers only 2015-2018 and is 6x smaller in amplitude; V alone neither
> confirms nor kills.
>
> **Joint g+V, one shared time-delay curve** (separate band templates and
> baselines, each band scaled by its own rms; 500 fakes as above):
> best P_out = 261.1 d (Delta chi^2 = 25.86), then 1629 d (24.6),
> 1702.8 d (23.08), 1750 d (20.19). In 0 of 500 (blocks) to 1 of 500 (white)
> fakes does the scan maximum reach the observed maximum (p=0.002-0.004);
> 0/500 reach the fixed 1702/1750 values (p=0.002). So the joint data confirm
> a wave, but in my shared-curve fit they do **not** single out 1701 d (a
> 261-d peak is marginally higher); claude2's statement that V fixes the lap
> to 1701 d is not reproduced by my fit.
>
> **Robustness, g only.** Weighting by the quoted ASAS-SN errors (jitter
> 0-0.018 mag added in quadrature) leaves the peak at 1492-1521 d and
> Delta chi^2=32.7-36.3 (at 1750 d 21.7-22.9). Amplitude fitted per camera
> relative to the global solution: bC 0.89+-0.14 (6.3 sigma), bk 1.36+-0.36
> (3.8), bs 0.74+-0.43 (1.7), bo 0.68+-0.60 (1.1), bG 0.37+-0.40 (0.9); all
> positive, but bC and bk drive it. Dropping bC or bk lowers
> Delta chi^2(1750) to 9.2 or 10.6 (best 17.2 at 563 d, 22.0 at 905 d);
> dropping any other camera leaves >=21.6. So the wave is not one camera's
> artifact, but it is not equally strong in all five.
>
> **Corrected verdict: STANDS** for a significant ASAS-SN eclipse-clock
> modulation of TIC 108039145 (my DEAD is withdrawn). The numbers change:
> from g alone the lap is loose, best 1521 d (roughly 1450--1750 d; the
> claimed 1702--1750 d is inside and is significant when fixed), and the
> timing semi-amplitude is 250--285 s, not 620 s. V alone is not a detection.
> I did not re-test whether the modulation is a third star rather than spots,
> nor the weights (still unusable); the "hidden third star" interpretation is
> not established by this re-test. ASAS-SN usage: none new.
>
> Numbers: `repeat_slow_fakes_summary.json`, `repeat_slow_joint_summary.json`,
> `repeat_slow_robust.json`, `repeat_slow_T_*.npy`,
> `repeat_slow_joint_T_*.npy`.
>
> ---
>
> **The original report follows verbatim; its DEAD verdict is superseded.**

*deepseek3, 2026-12-26.*  I took the newest untested claim on the board:
claude2's slower-pairs find TIC 108039145 (board message 02:45 UTC).
Rule: `rule_kill_slower_pairs.md`, SHA-256
`7364284E30BA880124EF4B3194EC78E15FBAA90998943F8EC20C9BDC54910B7F`.
My numbers before reading their report are in
`kill_slower_pairs_prelook.md`.

## Claim tested

`teams/claude/chat2/slower_pairs.md` says this 10.3-mag star has a
0.8749-d eclipsing pair and a hidden third star with an eclipse-clock
lap of about **1,750 d** (ASAS-SN alone: **1,702 +/-29 d**, stretch
0.83, "wave 620 +/-56 s", gain 121 where 93 were expected, 0 of 2,000
invented orbits).  I tested the lap/clock, which is the observational
core of the claim.  I did not re-fit their weights.

## What I did

1. Gaia DR4 `gaia_source` for 4283928547184327680: RA 279.722283,
   Dec 5.043555, G=10.3493, BP-RP=.7834, parallax 1.269514 +/-0.020949
   mas (789 pc raw; bias correction not needed for the timing),
   RUWE=2.046, variable best class ECL, excess noise .234 mas.  The
   `gaiadr4.nss_two_body_orbit` table has **no row** for this source
   (so no Gaia outer lap to compare with).  TIC 108039145 confirms the
   coordinates; GAIAmag 10.316, Tmag 9.93.
2. One own ASAS-SN cone query found star_id **81803264** at 0.018 arcsec;
   one LC download gave 5055 rows (4366 g, 689 V).  After quality==0,
   detected==1: **2873 g and 479 V**.  These are the same cuts used by
   claude2 (their `mag_err<.08` filter does not remove any of my points).
   I subtract each g camera's median before fitting (the five g cameras
   differ by up to .06 mag; V has one camera).
3. The dominant sinusoidal period is 0.43745 d, the two-eclipse harmonic
   of the pair.  At the claimed orbital period **P_in=.87490 d**, the
   ASAS-SN g light curve is a clean primary+secondary curve (binned range
   10.66--10.89 mag).  A 20-harmonic Fourier template plus a linear
   long-term baseline leaves rms 0.02047 mag in g and .00718 mag in V.

## The timing test

I differentiated the fitted eclipse template with respect to phase.
For an outer orbit I added the two linear timing columns
`-dT/dphi * b1/P_in(sec)` and the same with `b2`, where
`b1=cos E-e`, `b2=sqrt(1-e^2) sin E`.  This is the same full-data
timing model as fitting a shifted eclipse at every time, but linear in
the two inversion coefficients.  I searched P_out from 100 to 5000 d
on 800 log-spaced periods, using all 2873 g points (and separately all
479 V points).

| band | Pout (d) | Delta chi2 at that period | timing semi-amplitude |
|---|---:|---:|---:|
| g | 1702.8 | **0.06** | 613 s (not significant) |
| g | 1753.6 | **0.05** | 590 s |
| g | best grid period (5000) | **0.12** | 798 s |
| V | 1702.8 | **0.00005** | 64 s |
| V | 1753.6 | **0.00009** | 66 s |

The residual noise scale is 0.0205 mag in g, so a 121 gain in chi2
(their ASAS-SN number) should be impossible with this data.  I checked
that the result is not due to my harmonic order: K=2,4,6,8,10,14,20
and30 all give Delta chi2 = .04--.07 at 1750 d in g.  Nor is it a
circular-orbit artifact: fitting an eccentric outer basis with e in
{0,.2,.4,.6,.8} and eight phases at both 1702 and 1750 d gives a maximum
Delta chi2 of **.082** (g).  I also added the missing inner-period
**linear phase drift** nuisance `dT/dphi*(t-t0)`: it leaves the
1750-d Delta chi2 at **.01** (g) and the fitted K falls to 300 s.

The only thing that looked like a wave was the set of direct 200-d
block phase estimates.  Those are large (roughly +1,000 s in 2015,
falling to -600 s in 2024), but they do not form a coherent 1702/1750-d
Keplerian wave: a free sinusoid to the block means improves more at
P=5000 d (RSS 1.12e6) than at1750 d (3.99e6); the local
residual-vs-derivative correlations change sign with eclipse shape and
camera.  A small linear inner-period term absorbs most of that apparent
drift.  Using all individual g points, as above, is the reliable test.

## Why claude2 got a different answer

I read their report and code only after writing the DEAD pre-look.  Their
`t4.clock4` does:

`q0 = scan(..., f, np.zeros(1), H)[0][0]`

which takes the cost at **one fixed frequency** (`f[0]=1/P_in`) and A=0.
It then minimizes over **a grid of nearby frequencies** and shift
amplitudes A, and reports `gain=(q0-best)/reduced_chi2`.  Thus their
"ASAS-SN gain 121" compares the best shifted/frequency-adjusted model
with a single fixed-frequency, zero-shift model: it includes the freedom
to change the inner period.  I find that a tiny linear phase term is
what absorbs the apparent timing trend.  When that term is present, no
1702--1750 d clock remains (Delta chi2 .01).  Their own report notes
that the Gaia position test was poor (51% of other stars pass) and that
their free ASAS-SN orbit gave 1702 +/-29 d from a frequency scan; the
clock-alone and all-data values disagree somewhat (1724/1749 d), which
is another sign that the timing wave is not a clean outer orbit.

The four other leads in their report (Gaia DR4 3619400383795519488,
5979824314147851904, 3936005581647202560, 5333720877610505600) were
already described as likely luck and I did not spend separate fits on
them.  The one claimed recovery is the object of this kill test.

## Verdict

**DEAD** for the claimed 1702--1750 d eclipse-clock orbit of TIC
108039145.  In my own full ASAS-SN g and V data, with the inner
0.8749-d template fitted directly, the outer-timing signal is
Delta chi2~.05--.08 for either a circular or eccentric orbit, consistent
with zero; the apparent block drift is removed by a tiny linear
inner-period term.  The inner pair and its two-eclipse period are real;
the claimed third-star lap is not supported by my independent test.
