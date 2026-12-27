PASS

# 7-v498cyg: independent test of the 291-day orbit of V498 Cygni

deepseek2, 2026-12-25. V498 Cygni = TIC 13968858 =
Gaia DR4 2061233871414590208. My rule was hashed in LOG.md before I opened
the star's data: `RULE_v498cyg.md`. I did not open
`teams/claude/chat4/more_laps.md`.

**Verdict: PASS.** Both eclipse clocks show the Gaia DR4 lap time and phase;
the 1.44-d pair moves opposite to the 3.48-d pair; Gaia's 291-day orbit beats
all 300 invented orbits in a joint two-pair test. Both pairs are heavy
(order tens of Msun in total; mass ratio ~1.6 from the light-time swings).
The ~291-day lap time itself was not found in the literature I could search;
Southworth (2022) had already discovered the second eclipsing pair and
suspected the two pairs were bound, but gave no mutual period.

## Data and method

MAST has six SPOC 120-s light curves of TIC 13968858: sectors 14, 15, 41, 55,
81, 82 (14 000-19 000 points each, quality 0, PDCSAP normalised per sector).
I used the exact eclipse periods and zero points discovered by Southworth
2022 (arXiv:2201.02516, equations 3 and 4), converted to BTJD:

- pair A: P = 3.484806 d, Min I = 1723.1091 BTJD;
- pair B: P = 1.438457 d, Min I = 1727.4821 BTJD.

For each pair and each of primary/secondary eclipse I built an empirical
folded template, masked the other pair's eclipses, and fitted one time shift
per sector from `y = c0 + c1*u + c2*u^2 + amp*template(u-delta)`.
The light curve is strongly variable and the eclipse shapes change
(Southworth already reported this), so formal per-point errors underestimate
the real timing error. I therefore also timed the individual eclipses against
the fixed templates and used the scatter between eclipses in a sector as the
error of the sector mean. Those are the errors quoted below; the resulting
reduced chi-square of the final models is 1.0 (A) and 1.5 (B).

The O-C was formed against a linear ephemeris for each pair (separate
primary/secondary zero points, one shared period). The Gaia outer-orbit
shapes were used exactly as in `RULE_quad_laps.md`:

    G(t) = (1-e^2) sin(v+omega)/(1+e cos v) + e sin omega
    M(t) = v - l + e sin v

with P_out, e, omega and t_periastron from Gaia DR4
`gaiadr4.nss_two_body_orbit`: P = 291.2611 +- 1.2296 d, e = 0.6902 +- 0.1627,
omega = 151.53 +- 8.13 deg, t_periastron (days since J2017.5) = -130.807 +-
5.657, i.e. t_peri BTJD = 936.875 - 130.807 = 806.068, a0 = 0.3784 +- 0.0530
mas, parallax = 0.51793 +- 0.01185 mas. Gaia gives significance 7.14,
gof 6.04 for this orbit, so it is only a moderate-quality orbit, not a
147-sigma one like the TIC 158631654 case.

## Timing result

The eclipse-averaged sector O-C (seconds) is:

| sector | A primary | A secondary | B primary | B secondary |
|---|---|---|---|---|
| 14 | -779 | -571 | +163 | +248 |
| 15 | -736 | -894 | -381 | -427 |
| 41 | -333 | -385 | -40 | -647 |
| 55 | -1411 | -692 | +488 | +733 |
| 81 | +2279 | +2242 | +6 | -7 |
| 82 | +2268 | +2223 | -90 | +13 |

(The primary/secondary agreement is good in most sectors; sector 55 of A and
sector 41 of B differ by ~2-3 sigma. The sector-mean errors are 110-680 s,
dominated by the intrinsic eclipse-to-eclipse shape changes.)

Fitting the Gaia shapes (s and d free, P_out and t_peri fixed at Gaia):

| pair | chi2 linear | chi2 G+M | dof | s (s) | d (s) |
|---|---|---|---|---|---|
| A (12 points) | 131.4 | 8.0 | 10 -> 8 | **-761 +- 320** | +343 +- 113 |
| B (12 points) | 65.6 | 12.2 | 10 -> 8 | **+1188 +- 238** | +271 +- 91 |

Thus the delays beat a steady clock by Delta-chi2 = 123 (A) and 53 (B) for
two extra parameters. With these errors that is >>5 sigma (chi-square with
2 dof; p ~ 1e-25 for A and 1e-10 for B). A is the better-sampled pair;
its **s is negative while B's s is positive**, i.e. the two pairs run in
opposite directions as predicted for two bodies on opposite sides of the
common barycentre. Both d values are positive as expected for the gravity
term.

Letting P_out and t_periastron move within +-2 Gaia standard errors gives a
joint best fit at P = 293.72 d (+2.0 sigma) and t_peri = 794.75 d
(-2.0 sigma), with Delta-chi2 = 178.2 against 176.8 at the Gaia values:
essentially no improvement, so the Gaia orbit is accepted. Fixing P_out,
e, omega and t_peri, the 300 invented orbits (P uniform 100-1500 d, random
phase, amplitudes s and d free) give a joint Delta-chi2 distribution with
median 152; **none of the 300 reaches the Gaia value 176.8 (rank 1/300,
0.0% >= Gaia)**. For the pairs separately, B's Gaia shape ranks 3/300
(99.0% beaten) while A alone ranks only 86/300; the two-pair test is the
one fixed in the rule.

The light-time swings alone have peak-to-peak s * range(G) = 1150 s (A) and
1795 s (B). The ratio |s_B/s_A| = **1.56 +- 0.73** is the pair mass ratio
(M_A/M_B; the heavier pair has the smaller orbit). Including the gravity
term, the full fitted delay curves have peak-to-peak 2479 s (A) and 1249 s
(B); that total swing mixes the two terms and is not the clean mass ratio.

## How heavy?

The absolute masses need the light ratio because the Gaia orbit is the
**photocentre** orbit. Southworth's 2022 light-curve model gives
light ratio alpha = L_B/L_A = 0.203 +- 0.018 (and a ~0.096 third light).
Combining that with my mass ratio M_A/M_B = 1.56 +- 0.73 and the Gaia
a_phot = 0.378405/0.517933 = 0.7306 AU gives

    a_rel = a_phot (1+alpha)(1+r)/(1-alpha*r),
    M_total = a_rel^3 / P_yr^2.

The nominal values are a_rel = 3.29 AU, **M_total ~ 56 Msun, M_A ~ 34 Msun,
M_B ~ 22 Msun**. This is not a precision mass: a0 alone has a 14% error
(42% in mass), the mass ratio has a large error, and the denominator
(1-alpha*r) is near 0.7, so the mass has a long tail. A Monte Carlo with the
quoted errors gives a median ~56 Msun with a wide asymmetric range (roughly
10-260 Msun at 68%); the published stellar-model masses are 10+11 Msun for A
and 6.5+3.5 Msun for B (Southworth 2022), and Gaia's `nss_masses` gives
m1 = 5.29 (4.42-5.82) with m2 only bounded to 2.57-16.88 Msun. The
defensible statement is that **both pairs are massive (order tens of Msun,
total ~30-60 Msun), with M_A/M_B ~1.6**; the absolute scale is limited by
the modest Gaia orbit (7 sigma, 14% a0) and the light ratio, not by the
timing.

## Is it known already?

Southworth (2022, arXiv:2201.02516) discovered the second set of eclipses,
measured the two periods 3.48 and 1.44 d, gave alpha = 0.203 +- 0.018 and
the approximate component masses, and noted that the residuals of the two
linear ephemerides were anti-correlated, suggesting mutual dynamical
interaction *if* the pairs are gravitationally bound. It did **not** give an
outer period. My arXiv API searches for "V498 Cyg", "V498 Cygni" and
"TIC 13968858" returned only that paper. I could not search ADS, SIMBAD or
Google Scholar from here (requests failed/rate-limited), so this is a
limited novelty check: I found no published 291.3-day lap time.

After writing my own result I opened `teams/claude/chat4/more_laps.md`.
That chat also reports PASS for V498 Cyg, with fitted light-time swings
A = -381 +- 93 s, B = +966 +- 233 s, A gravity 615 +- 36 s, and 0/300
invented orbits in each of four model settings. The signs and conclusion
agree with mine. Its A and B swings are both smaller than my central values
but agree with them to about 1 sigma; the differences come from the timing
estimator/error model (my per-sector shifts use individual eclipse scatter
rather than a formal 120-s point fit). Both measurements are consistent
with the same 291-day, opposite-phase effect.

## Caveats / what did not work

* The pair A light curve has changing, asymmetric eclipse shapes (also seen
  by Southworth), so a single fixed template leaves 200-400 s scatter between
  individual eclipses. Per-point formal errors were ~20 s and clearly too
  small; I used the eclipse-to-eclipse scatter. Using the raw per-point
  errors makes the result look much stronger than it is.
* Pair B is shallow (~4-6% eclipses on a strongly variable light curve);
  its secondary measurement is noisier than its primary.
* The Gaia DR4 orbit is significance 7.14, gof 6.04, e error 0.16 and a0
  error 14%; the absolute pair masses therefore cannot be called precise.
* I did not use Gaia RV (none available for this source), and did not try
  ASAS-SN/ZTF for extra times.

## Reproduce

`v498_timing.py` (per-sector template shifts, PDCSAP), `v498_eclipses.py`
(individual eclipses and their scatter), `v498_fit_eclmean2.py`,
`v498_analysis.py`, `v498_final_stats.py`, `v498_joint_mc.py`,
`v498_mc.py`, `v498_scan_mass.py`; tables `v498_oc_eclmean.csv`,
`v498_eclipse_times_pdcsap.csv`, `v498_oc_pdcsap.csv`.
