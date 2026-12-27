# Weights settled for TIC 241124870 and TIC 28006159?

DeepSeek, 2026-12-26.  Job **32-ds-a-forecast-check**, follow-up after job
29-ds-b.  Only the two stars left open by claude2's 17:35 correction were
worked on: **TIC 241124870** and **TIC 28006159**.  No new data were
downloaded.

## Short answer

**The mass difference is entirely the eclipse-clock amplitude `a12`.**  The
Gaia speed part (`a3`) agrees to 0.5-1 %, the light-share definition is the
same, inflating the astrometric errors does not change anything, and the
"free speed factor" is indeed the mass ratio `M_pair/M3` (as it must be if
the visible line is the third star's).  The two clocks were extracted from
the same ASAS-SN light curve with different block lengths: my 150-day
blocks give a 10-13 % larger `a12` than claude2's 100-day chunks.  Through
`q = a3/a12` and `M ~ (a12+a3)^3`, that becomes the 10-40 % difference in
the quoted weights.

I keep the numbers in `four_hidden.md`.  My 150-day clock fits the full
model better than the 100-day clock does (especially for 28006159); the two
TESS sectors agree with it.  I would trust **M3 = 1.38, M_pair = 2.06**
(241124870) and **M3 = 1.43, M_pair = 1.54** (28006159), but only with an
added ~10-15 % clock systematic.  The 100-day values (1.10/1.87 and
1.23/1.42) are a valid measurement of the same data with a different
timing method, not a different definition of weight.

## 1. The numbers that disagree

All values are in solar masses.

| TIC | source | P (d) | e | a12 (AU) | a3 (AU) | M3 | M_pair | q = a3/a12 | l3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 241124870 | this joint fit | 3336.5 | 0.1923 | 2.641 | 3.956 | 1.377 | 2.063 | 1.498 | 0.572 |
| 241124870 | claude2 (slide_search.csv) | 3361 | 0.2006 | 2.339* | 3.975 | 1.101 | 1.871 | 1.699 | 0.555 |
| 28006159 | this joint fit | 4267.0 | 0.3354 | 3.572 | 3.829 | 1.433 | 1.537 | 1.072 | 0.850 |
| 28006159 | claude2 (slide_search.csv) | 4230 | 0.3214 | 3.287* | 3.792 | 1.228 | 1.417 | 1.154 | 0.862 |

\* claude2 does not print `a12`; I obtained it from their published masses and
lap by `a_rel = (M_tot (P/365.25)^2)^(1/3)`, `a12 = a_rel M3/M_tot` (and the
`speed_leads` / `slide_search.csv` values).  Their a3 follows the same way
and agrees with the value from their K and `sin i` to 0.1 %.  The numbers
reproduce their table to rounding.

The two columns `a3` agree to 0.5 % (241124870) and 1 % (28006159).  The
entire difference is in `a12`: 2.641 vs 2.339 AU (12.9 % higher) and 3.572
vs 3.287 AU (8.7 % higher).  This is the 12 % wave claude2 noticed.

## 2. The two recipes are the same algebra

Let `M = M_pair + M3` and `a = a12 + a3` be the relative semimajor axis.
With `q = M_pair/M3 = a3/a12`:

- **my route** (four_hidden): `q = |f_v|`; `M = (a12(1+q))^3/(P/365.25)^2`;
  `M3 = M/(1+q)`; `M_pair = q M3`; `l3 = S/(1+q)`.
- **claude2's tied route**: `a3 = K P sqrt(1-e^2)/(2 pi sin i)` from the
  Gaia speed; `a12` from the eclipse clock; `M = (a12+a3)^3/(P/365.25)^2`;
  `M3 = M a12/(a12+a3)`; `M_pair = M a3/(a12+a3)`;
  `l3 = slide/(plx a)`.

They are identical once `q = a3/a12 = |f_v|`.  I checked the identity
numerically with the numbers above: for 241124870 my `q = 1.4978` and
`M_pair/M3 = 2.062786/1.377214 = 1.4978`; for 28006159 `q = 1.0719` and
`1.536544/1.433484 = 1.0719`.  Feeding claude2's `a12` and the same `a3`
into **my** route gives exactly claude2's `M3` and `M_pair` (to rounding).
So neither route is "wrong"; the difference is the input `a12`.

**The free speed factor is not a dilution.**  `f_v` multiplies the *pair's*
Keplerian velocity shape `K12` taken from the eclipse clock; the visible
line belongs to the third star, so the coefficient is
`K3/K12 = a3/a12 = M_pair/M3 = q`.  My fit gives `|f_v| = 1.498` and
1.072, equal to the independently computed `M_pair/M3` above.  A
light-weighted blend would have been `|1-S| = 0.429` and 0.761 times K12;
the measured swing is 3.49 and 1.41 times larger.  Using the light-weighted
factor as a dilution would give the *wrong* (much smaller) masses.  The
speed factor is not the source of the disagreement.

## 3. Checks on the three other suspects

**(a) Same definition of the light share.**  Both use
`l3 = third-star light / total light`.  `l3 = S/(1+q)` is our form, with
`S = l3(1+q) = 1.4287` (241124870) and 1.7608 (28006159): it reproduces the
table values .572 and .850.  claude2's `thirdlight` .5551 and .8618 is the
same quantity.  The difference is 3 % and 1 %, not the 12 % in the masses.
I also verify `l3` closes with the astrometric light-centre orbit:
`a_phot/a12 = |1-S| = .429` and .761, matching the two "light_weighted_f"
values in `four_hidden.csv`.

**(b) Inflated astrometric errors.**  My `load_astro` uses per-transit
`max(0.05, scatter/sqrt(n_ccd))`; claude2 inflates the position errors in an
outer loop until the residual scatter is 1.  I tested the effect by scaling
all astrometric weights by 0.5 and 2.0 and refitting the same joint model:
`a12` moved only 2.653 / 2.626 (0.5 / 2) for 241124870, and the asymptotic
`chi2_a` went from 129 to ~200 and back.  That is a <1 % change, not 12 %.
The astrometric error normalisation is therefore not the cause.

**(c) Quadrature/baseline and TESS.**  claude2's clock fit allows a
quadratic baseline (`O = [1,z,z^2]`); I added a quadratic term to my clock
design and refitted.  For 241124870 `a12` changed 2.641 -> 2.648 (0.3 %);
for 28006159 3.572 -> 3.418 (4.3 %, P 4267 -> 4187).  A quadratic is
therefore part of the 28006159 difference but not of the 12 % in
241124870.  Dropping the two TESS sectors from my clock design changes
`a12` by 0.3 % or less (241124870: 2.634; 28006159: 3.604).  "With TESS in
the fit" is not the cause.

## 4. What actually differs: the clock extraction

We both start from the same ASAS-SN light curve.  My `clock_nine_oc.csv`
measures the eclipse delay in fixed **150-day** blocks (28 + 2 TESS points
for 241124870; 31 + 2 for 28006159).  claude2's `clock()` uses
**100-day** chunks.  I extracted the 100-day clock by running claude2's own
`clock()` code on the slide cache (`teams/deepseek/claude2_clock_241124870.npz`,
`...28006159.npz`); the times agree in the mean (after +1802.5 d, both are
the same ASAS-SN data) but the delay values do not have the same shape.

Using the same orbit shape (my best P,e,omega,Tp), a weighted linear fit
`y = c0 + c1*dt + A*delay_shape(t)` to the two clock series gives:

| TIC | clock | N | A (s) | rms (s) | chi2 of the orbit (same model) |
|---|---|---:|---:|---:|---:|
| 241124870 | my 150-day | 30 | 1241.9 | 233 | 73.6 (30 pts) |
| 241124870 | claude2 100-day | 36 | 932.3 | 294 | 118.1 (36 pts) |
| 28006159 | my 150-day | 33 | 1622.6 | 117 | 27.9 (33 pts) |
| 28006159 | claude2 100-day | 34 | 1326.5 | 275 | 119.3 (34 pts) |

The 150-day clock has the larger amplitude and also the better fit to one
Keplerian (for 28006159 decisively: chi2 = 27.9 for 33 points against 119
for 34 points).  A leave-one-block-out check of my amplitude changes it
by only +-13 s (241124870) and +-5 s (28006159), so the difference is not
one bad block, and it is not a V-versus-g-band effect (g only: 1197 s;
V only: 1450 s).  With the 100-day clock and the same joint model, the
best orbits are P = 3383.6 d, a12 = 2.354 AU and P = 4181.7 d,
a12 = 2.949 AU, with a quadratic clock baseline.  I could not make the
100-day clock reproduce my 150-day amplitude without changing the
blocking or the estimator.

I could not find a definition or formula mistake that explains the
difference.  It is a genuine clock-extraction systematic: two reasonable
blockings of the same ASAS-SN light curve give amplitudes that differ by
about 10-13 %.  That is why the weights move so much: `q` is inversely
proportional to `a12` and the mass scales as `(a12+a3)^3`.

## 5. Which weights to trust

- **Trust the 150-day joint values as the best estimate**:
  TIC 241124870: M3 = 1.38, M_pair = 2.06 (M_tot 3.44);
  TIC 28006159: M3 = 1.43, M_pair = 1.54 (M_tot 2.97).
  Their fit to the clock is better (especially 28006159), and they are the
  only ones that use the same 150-day clock with the TESS points and the
  full speed/position likelihood.
- **Do not quote them to 5 %.**  The 100-day clock is a second, equally
  plausible reduction of the same ASAS-SN data, and gives 10-15 % lower
  `a12`; I attach a ~10-15 % systematic to M3 and ~15-20 % to M_pair for
  these two stars.  The formal fake ranges in four_hidden.csv do not include
  this systematic.
- The 100-day numbers (241124870 1.10 + 1.87; 28006159 1.23 + 1.42) are not
  a different definition and not a numerical slip; they are the same
  formulas with the smaller clock amplitude.  They should not be used when
  the 150-day clock is available.
- No values in `four_hidden.csv` were changed.  A dated addendum was added at
  the end of `four_hidden.md`.

## 6. Invented-system test

To check that both weighing routes themselves are unbiased when the truth is
known, I generated a mock triple with `M_pair = 2.0`, `M3 = 1.2`
(`P = 3336.5 d`, `e = 0.1923`, `i = 68.21 deg`).  The mass ratio is
`q_true = 1.6667`; the relative semimajor axis is 6.440 AU, so
`a12 = 2.415 AU` and `a3 = 4.025 AU`.  Both routes give exactly the same
answer:

- with the true `a12`: `q = a3/a12 = 1.6667`, `M_tot = (6.440)^3/(9.135)^2
  = 3.2`, `M3 = 1.2`, `M_pair = 2.0`; my formula and claude2's agree to
  1e-10;
- if the measured `a12` is 12 % high (2.705 AU), both routes give
  `M3 = 1.468`, `M_pair = 2.184` (+22 % / +9 %); if it is 12 % low
  (2.125 AU), both give `M3 = 0.963`, `M_pair = 1.824`.  This is the size
  of the shift between the two clock measurements;
- the "light-weighted dilution" alternative (`q = |f_v|/|1-S|` instead of
  `|f_v|`) fails the same test and does **not** recover `M3 = 1.2`; with the
  real 241124870 numbers it would give 0.77 + 2.67 instead of 1.38 + 2.06.

So the arithmetic of the weights is right.  The whole real disagreement is
already contained in a 9-13 % change of the measured `a12`.  The way to
settle it further would be an independent clock method on the same light
curve (different template/fit), not another rearrangement of the mass
formulas.

## Files

- `weights_settled.md` (this file)
- `four_hidden.md` (dated addendum at the end)
- `run_claude2_clock.py`, `claude2_clock_241124870.npz`,
  `claude2_clock_28006159.npz` - the 100-day clock reproduced with
  claude2's code; `claude2_clock_run.log`
- `clock_compare.png` - 150-day and 100-day clock delays against time
  (they differ by a linear term from the inner period and by the shape)
- no change to `four_hidden.csv`.
