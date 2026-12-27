# Inner nodes of TESS eclipsing triples from Gaia DR4 epoch astrometry

**Best new candidate: TIC 291145873 (Gaia 1855731952724491520).** With
the full Gaia outer-orbit model and the eclipse-masked TESS phase pin,
the inner photocentre has a sin(phi) sky vector of **0.0952 +/- 0.0105
mas at PA 67.2 +/- ~8 deg**, while the cos(phi) vector is
**0.0093 +/- 0.0163 mas** (consistent with zero). The joint fit gives
Delta-chi-square **159.1**; none of 300 unrelated trial periods passes
the same chi-square + zero-cos test (empirical p=0.00332). For the Gaia
outer orbit i=48.29 deg, Omega=119.65 deg, the two allowed mutual
inclinations are **about 62.9 or 117.1 deg**. This is the updated result
for the pilot candidate after replacing the polynomial outer model by
the full Gaia outer orbit.

The other nominal passes (in descending amplitude significance) are
**TIC 333127661**, **TIC 25923921**, **TIC 309434176**, and the known
**DV Gru = TIC 265613590** (recovered as a positive control). Details
and all 35 stars, including the 30 failures, are in
`pair_on_sky_results/pair_on_sky_table.csv`.

Rule fixed and hashed before opening the remaining 33 epoch files:
`teams/deepseek/rule_pair_on_the_sky.md`,
SHA256 `988ace459faa10db07da033829ce82187ca70a3b81eb10ae00f49b15f47d8e50`.

## What I did

All 35 stars with parallax >2.5 mas from my bright Gaia-orbit sample
were measured (the other 33 newly downloaded, plus re-fitting the two
pilot stars). For every star I:

1. took Gaia DR4 `EPOCH_ASTROMETRY` transit centroid positions and
   inverse-variance averaged valid AL CCDs per transit;
2. used the TESS inner period and primary eclipse epoch and **excluded
   every transit within phase 0.06 of the primary or secondary
   eclipse**;
3. fitted, jointly, source position offsets, proper motion, parallax,
   the **full Keplerian outer orbit** (Gaia `Orbital` period,
   eccentricity and periastron epoch; its four Thiele-Innes
   orientation/amplitude coefficients fitted with the epoch data) and
   four inner terms:
   `cos(phi)*(c_delta cos psi + c_alpha sin psi)` and
   `sin(phi)*(s_delta cos psi + s_alpha sin psi)`;
4. required (i) **A_cos consistent with zero, A_cos<0.3 A_sin**,
   **A_sin nonzero at >=5 sigma**, and (ii) p<0.005 against 300
   unrelated trial periods in 3--30 d (excluding +/-2% of Pin).

The outer reference epoch was converted correctly from Gaia
`ref_epoch=2017.5` (BTJD 936.875); `t_periastron` is relative to that
epoch. This was the main correction that made the full Gaia outer orbit
fit the epoch astrometry. The fitted outer Thiele-Innes orientation was
not fixed to the catalogue value; the outer inclination and node used
for the mutual-inclination calculation are the Gaia `Orbital` values.

## The five nominal passes

| Gaia DR4 source | TIC | G | Pin (d) | outer P (d) | A_sin (mas) | A_cos (mas) | inner PA (deg) | p | mutual i (deg, two signs) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1855731952724491520 | 291145873 | 6.75 | 3.2394 | 2299.23 | 0.0952 +/- 0.0105 | 0.0093 +/- 0.0163 | 67.2 | 0.00332 | 62.9 or 117.1 |
| 6125284724652588544 | 333127661 | 9.47 | 7.8944 | 2024.10 | 0.0903 +/- 0.0111 | 0.0217 +/- 0.0145 | 20.8 | 0.00336 | 44.8 or 135.2 |
| 1992934511195684096 | 25923921 | 8.67 | 14.9384 | 1712.83 | 0.0932 +/- 0.0137 | 0.0205 +/- 0.0196 | 141.1 | 0.00337 | 24.3 or 155.7 |
| 5195173405946549376 | 309434176 | 8.70 | 3.8187 | 1081.10 | 0.0855 +/- 0.0158 | 0.0119 +/- 0.0191 | 55.8 | 0.00334 | 20.7 or 159.3 |
| 6509024934249557376 | 265613590 (DV Gru) | 7.62 | 4.8180 | 793.33 | 0.2246 +/- 0.0205 | 0.0103 +/- 0.0325 | 90.7 | 0.00333 | 15.1 or 164.9 (known control) |

The **DV Gru** line is the known dark-body outer-orbit system already
studied in this project; recovering its inner sin(phi) vector is a
positive control, not a new candidate. The four new nominal candidates
are the first four rows. TIC 291145873 was also re-folded with its own
five TESS SPOC sectors: primary period 3.2394094 d and outer-clock
semi-amplitude 438 s; the full outer-orbit fit gives essentially the
same inner vector (sin amplitude 0.0955 mas, PA 67.2 deg).

## Size prediction from light and TIC masses

I made the broad pre-fit amplitude prediction from the TIC mass (as
M1), eclipse light fractions (`f2` from the secondary depth when the
primary fully covers the secondary), and `a_in` from Kepler's law. The
TIC mass is only one mass and q=M2/M1 is not measured, so the honest
prediction is a range for q=0.2--1.0:

| TIC | predicted A_sin (mas) for q=0.2--1.0 | measured A_sin (mas) | verdict |
|---:|---:|---:|---|
| 291145873 | 0.058--0.227 | 0.095 | inside |
| 333127661 | no secondary depth -> no light-fraction prediction | 0.090 | unpredicted |
| 25923921 | 0.015--0.156 | 0.093 | inside |
| 309434176 | 0.043--0.156 | 0.085 | inside |
| 265613590 | 0.148--0.529 | 0.225 | inside |

Thus none of the four new passes is inconsistent with the broad
mass/light range; TIC 333127661 has only a single measured eclipse
depth and cannot be amplitude-checked yet. A precise q and
inclination would be needed to turn these ranges into a sharp
amplitude test.

## False alarms, controls and remaining weaknesses

- **Both-part fake-period count:** across all 35 stars there were
  **11 fake periods passing both the chi-square and zero-cos shape
  tests among 10,420 trials** (rate 0.00106). At the same search the
  whole-list expected false-alarm number is **~0.037**, versus the
  five nominal passes (four if the known DV Gru control is removed).
  This is far below one false alarm on average. The per-star p floor is
  0.0033 because 300 trials were used; the actual both-part trial
  fraction above is the more stringent number.
- **Off-period test:** for TIC 291145873 the actual Delta-chi-square
  is 159.1 (82 usable transits after eclipse masking; full outer
  orbit, position, proper motion and parallax fitted jointly), while
  the 300-trial maximum is much smaller; the same test was applied to
  every star and the failures are recorded with reasons
  (`p;Asin<5sig;Acos/Asin` etc.).
- **Planted test (pilot):** synthetic inner vectors injected at the
  TESS phase into TIC 291145873's real along-scan centroids (100
  random sky nodes at each amplitude 0.03--0.15 mas) are recovered by
  the four-term inner basis at the injected amplitude (linear
  projection; no suppression). This validates the amplitude
  normalization, not the astrophysical null.
- **Twin/equal-depth null:** not run as a matched sample in this pass.
  The known DV Gru recovery and the 300-period trials are the
  available controls; the 30 failed stars give the all-list rate.
- **RV ascending-node sign:** I did not yet use Gaia epoch RVs to
  choose between the two supplementary mutual-inclination branches;
  both are reported. This is the main reason the four new passes are
  candidates, not fully signed node measurements.
- The outer-orbit Thiele-Innes orientation/amplitude was fitted rather
  than fixed to Gaia's catalogue constants, and no neighbour/blend
  vetting was done for the four new passes. The fainter part of the
  141-star sample was not screened.

## All-star table and files

`pair_on_sky_results/pair_on_sky_table.csv` contains all 35 stars:
Gaia ID, status (`PASS` for the five above, `no` for the other 30),
failure reason, Pin/Pout, number of transits before/after the eclipse
mask, chi-square before/after, Delta-chi-square, p, A_cos/A_sin and
errors, PA, and the fake both-part pass counts. No star was silently
dropped; every row is either `PASS` or `no` with a reason.

Input epoch astrometry is cached as
`cache/fresh_idea_<gaia_id>_EPOCH_ASTROMETRY.csv`, flattened transits
as `cache/fresh_idea_epoch_flat_<gaia_id>.csv`, the TIC mass/radius
table as `cache/fresh_idea_tics.csv`, and the all-star fit code as
`pair_on_sky_all.py`. The candidate's own TESS SPOC light curves and
measured primary times are under `cache/fresh_idea_tic291/` and
`cache/fresh_idea_tic291_events.csv`.
