# Rule for 56-ds-a-hidden-in-the-clock

DeepSeek, 2026-12-26 11:36 UTC. Written and hashed before computing any
average-clock statistic for this job. Inputs already read: `AGENTS.md`,
`board/README.md`, `SPEC.md`, `TASKS.md`, the job text, my own round-1/round-1d
methods, `turning_orbits.md`, the header (and one example row) of
`turn_sector_times.csv`, and my own `turn_*.py` code. I have not computed an
average O-C, bend, wave or permutation p for this job yet. Changes after this
file are dated addenda; the original stays unchanged.

## 1. Sample and sector measurements

- Sample: exactly the 171 stars of `turning_orbits.csv` (the frozen best-200
  sample after the `turning_orbits` quality veto, `n_sectors_used >= 3`).
- Per sector use the SAME sectors and the SAME `Tp`, `Ts`, `e_Tp_min`,
  `e_Ts_min`, `mean_time`, `P` as `turning_orbits.csv` (reconstruct with the
  filters of `turn_analyze.py` from `turn_sector_times.csv`: `valid == True`,
  both depths >= 5 sigma, secondary >= 0.2 primary, both HWHM < 0.12 P).
- QLP times are the repaired ones already used by `turn_measure.py` (sectors
  14, 15, 80, 85, 99-105; `true_time`/bary repair). No new light curves and no
  re-timing for this main test.

## 2. Average clock

For each star and valid sector:

- `M = (Tp + Ts)/2` in BTJD, converted to seconds; `t = mean_time`.
- cycle `n = round((mean_time - t_ref)/P)` with `t_ref` the median mean_time of
  the star; `y = (M - n*P) * 86400` seconds. (Any period error is a straight line
  in time and is removed below.)
- formal error `sigma_formal = 0.5 * sqrt(e_Tp_min^2 + e_Ts_min^2) * 60` s.
- `x = (t - mean(t)) / (t.max() - t.min())` in units of the observed span.
- Add one jitter term per star: choose the smallest `j^2 >= 0` for which a
  weighted straight-line fit of `y` has chi2/dof <= 1 (dof = N-2); use
  `sigma_eff = sqrt(sigma_formal^2 + j^2)` for all models of that star. Report
  both formal and effective errors.

The straight line `H0: y = a + b x` (weighted LS) is the null.

## 3. Turning rest

The separation `G = (Ts - Tp) mod P` enters `M` with coefficient 1/2. A linear
change of G is exactly absorbed by the straight line. To remove a possible
non-linear turning rest, fit `G(x) = g0 + g1 x + g2 x^2` by weighted LS with
errors `sqrt(e_Tp_min^2 + e_Ts_min^2)*60` s (own jitter until chi2/dof <= 1),
and form the turning-adjusted average clock `y_adj = y - 0.5*g2*x^2`. Report g2,
its error and the raw average clock as well. A bend/wave candidate must pass on
BOTH the raw and the turning-adjusted clock; the adjusted one is the primary
test.

## 4. Detection rule (all thresholds fixed here)

All fits are weighted LS with `sigma_eff`; BIC = chi2 + k ln N.

- Quadratic bend: `y = a + b x + q x^2`; `Delta-BIC_q = chi2_lin - chi2_quad -
  ln N`. Require `Delta-BIC_q > 10` and peak-to-peak of `q x^2` over the
  observed times `>= 30 s`.
- Sinusoid wave: `y = a + b x + A cos(2*pi*f*x) + B sin(2*pi*f*x)`; frequency
  grid `f = P_span/P_s` from 1 to 12 cycles per span, 441 equally spaced
  frequencies (same grid as the project's Round-4 order test). At each f count
  the period as one extra parameter: `Delta-BIC_s = chi2_lin - chi2_sin -
  3 ln N`. Require `Delta-BIC_s > 10` and the peak-to-peak of the fitted
  sinusoid over the observed times `>= 30 s`. Report the best f and also the
  best f without the amplitude cut.
- Statistic `D_amp = max over (quadratic, sinusoid) of the Delta-BIC among
  models whose fitted non-linear peak-to-peak is >= 30 s` (minus infinity if
  none).
- Leave-one-out: a detection is a candidate only if, after dropping any single
  sector, the SAME model family (quadratic; or sinusoid re-searched on the same
  frequency grid) still has Delta-BIC > 10 and peak-to-peak >= 30 s. Both the
  raw and the turning-adjusted clock must pass. (A quadratic bend needs N>=5 so
  that the dropped fit is not exact; a sinusoid needs N>=5 likewise.) Stars
  with N<5 are listed as "too few sectors", no claim.

## 5. Fair fakes

For every star with N>=5, draw 500 random permutations of the complete paired
`(y, sigma_eff)` values among the fixed sector times (turning-adjusted values
are permuted the same way; the quadratic gap rest stays fixed). Recompute the
same `D_amp` with the same frequency grid and the same 30 s cut for every
shuffle. Per-star empirical `p = (1 + #{D_amp_shuf >= D_amp_obs}) / (1 + 500)`.
Also report the rate at which the shuffled series would pass the fixed
`Delta-BIC > 10 & amplitude >= 30 s` rule, and a global max-statistic p
(`max_i D_amp` over the 168 tested stars). Random seed 20261226, derived per
star deterministically from TIC. These nulls are the fair comparison: same
freedom for the lap, same amplitude cut.

The candidate list is the stars passing Section 4; the empirical p is reported
for each. For follow-up I take the ten highest-ranked by empirical p (ties by
D_amp), marking which pass Section 4. No threshold is moved after the fact.

## 6. Gaia DR4 control

For every tested star use the Gaia DR4 matches already merged into
`turning_orbits.csv` (`nss_two_body_orbit`, outer periods, `nss_acceleration_astro`,
`nss_non_linear_spectro`, `nss_multiple_orbits`/`vim_fl`, RUWE), and query the
Gaia TAP tables directly for the best ten (any `nss_two_body_orbit` period,
acceleration, non-linear spectro, multiple orbits, RUWE and astrometric excess
noise). Classify a star as: (i) Gaia DR4 lists a third-body orbit (period >
1.5 P_inner or any NSS row), (ii) curved path / changing speed only
(acceleration/non-linear/multiple-orbit row), (iii) nothing in these tables.
"The discoveries are the ones where Gaia sees nothing or only a curved path";
i.e. (ii) and (iii) are the interesting ones, (i) is a control.

## 7. Longer clock for the best ten

For the ten selected stars only:

- ASAS-3: query the catalogue one request at a time with >=4 s spacing, check
  the `#ra=` and `#dec=` header against the TIC position (match within 30 arcsec;
  otherwise record as no match/failed). Measure eclipse times from the ASAS-3
  V light curve per season/night block by folding on the TESS period with a
  fixed empirical eclipse template (or a local parabola/box timing if the
  template is not applicable), and compare the long-baseline O-C with the
  TESS average clock for the same star. Report amplitude, lap if any, N blocks,
  and honest errors; failures go in a failed table.
- Gaia single-brightness (Gaia DR4 epoch photometry, `phot_g_mean` band where
  available): fold each epoch-visit series on the pair period, time the eclipses
  with the same fixed template as TESS/ASAS-3, and compare the O-C. Record how
  many epochs/visits and whether any eclipse was crossed.
- ASAS-SN: at most 40 requests TOTAL for this job. Query the public ASAS-SN
  light-curve service for the selected stars (g and V), time eclipses per
  season/block by the fixed-template method, and compare. Log every request in
  `hidden_clock_requests.csv`; failures in the failed table.
- For any candidate with a significant longer-baseline signal, convert the
  light-time semi-amplitude K (seconds) and the lap P_out into the minimum
  companion mass for a hierarchical triple (M3 sin i; M12 assumed 2 Msun unless
  the star's own mass is measured), using the exact light-time mass function
  `f(m) = (4 pi^2)/(G P_out^2) (c K / sin i)^3` and the pair mass, and state
  the least weight and lap. For a non-detection, report only the upper limit
  or "not measurable". No mass is called a discovery.

## 8. Literature / novelty check

Look the best ten up with `teams/claude/openorbit_check.md` (if it exists) and
the project's existing literature tables. A result with no earlier report is
still only a candidate here; say which catalogues/papers were and were not
checked. Never write "new" without a source.

## 9. Deliverables

`teams/deepseek/hidden_in_the_clock.md` and `hidden_in_the_clock.csv` (one row
per star, best first, with P, N, span, average-clock amplitude, D_amp, p,
leave-one-out, turning g2, Gaia class, note), plus per-checkpoint JSONs, code
and follow-up tables in `teams/deepseek/`. Save after each stage.
