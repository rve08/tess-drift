# Independent check of claude2's eight next hidden third stars (35-ds3-kill-next-hidden)

**One line per star (my own probes, before reading back the claimed outer laps;
see the honesty note below).**

- **TIC 390299306: DOUBTFUL — the date/phase does not fit.** Speeds and the Gaia brightness clock both give the claimed lap (1615 d, e≈0.85) and the same periastron date (BTJD 114 vs 118), but the TESS eclipse clock does not: at this T0 its best 1615-d fit is χ² 21,210 against 8,423 at its own best phase, and its periastron is half a lap away (BTJD 2538). Positions alone prefer stretch 0.41 over 0.9 at the claimed lap (Δχ² 153 raw, χ²_red≈10).
- **TIC 190498704: DOUBTFUL — stretch.** The 2695-d lap is strongly supported by speeds (Δχ² 73.4 vs parabola, permutation p<0.002), positions (Δχ² 19,071, p<0.001) and Gaia brightness (Δχ² 70.5, p<0.002), and the dates agree (BTJD 925, 809, 832). But positions alone at 2695 d prefer stretch 0.29 (χ² 1,279) over the claimed 0.47 (χ² 2,030; Δχ² 747 raw, χ²_red≈15), and the brightness clock prefers 0.85 (e=0.47 costs Δχ² only 3.5 there).
- **TIC 45813458: DOUBTFUL — stretch.** The 1970-d lap is preferred by speeds (Δχ² 136.8 vs parabola; p=0.008 for the speed orbit), positions (Δχ² 1,450) and TESS is consistent. But the speeds strongly prefer stretch 0.85 (e=0.33 is worse by Δχ² 91 at fixed 1970 d; χ²_red≈12) and positions prefer 0.11 (Δχ² 57 raw); the brightness clock prefers 0.85 (Δχ² 2.1 at e=0.33). Dates are compatible once e is refitted (brightness Δχ² 3.2 at the speed T0).
- **TIC 32304746: DOUBTFUL — stretch.** All probes support the 2326-d lap: speeds Δχ² 88.0 vs parabola (p<0.002), positions Δχ² 24,356, brightness Δχ² 22.2 (p=0.006), and the speed/position dates agree (BTJD 1721 vs 1670). Speeds and brightness tolerate e=0.28 (Δχ² 4.1 and 0.4), but positions alone prefer e≈0.05 (χ² 5,312 vs 5,976 at 0.28; Δχ² 663 raw, χ²_red≈66).
- **TIC 144637761: STANDS.** Lap 6498 d is compatible with speeds (Δχ² 17.9 vs parabola, p=0.008), positions (Δχ² 2,739), brightness (Δχ² 23.3, p=0.002) and TESS; no probe has a conflicting lap, stretch (speeds 0.79, positions 0.62, brightness 0.85, claim 0.72) or date (speed T0 1444, positions 1644, brightness equivalent 1853; within ~0.06 lap).
- **TIC 122501841: STANDS.** The outer orbit is strongly present: speeds Δχ² 22.4 vs parabola (p<0.002), positions Δχ² 7,796 (p<0.001), TESS delays are consistent with the claimed 4000–11000-d range; the claimed stretch range 0.3–0.7 contains the speed (0.68) and position (0.45) values. The Gaia-brightness orbit is weak (p=0.036). The absolute orbit size/weights were already called unusable by claude2 and are not confirmed here.
- **TIC 50492743: STANDS.** Speeds give Δχ² 304.9 vs parabola for 1787 d (p<0.002), positions Δχ² 1,432 (best 1536 d, broad), and TESS gives χ² 12.5 for 3 dof at the claimed lap. Dates agree (speed T0 595 vs positions 643). Gaia brightness alone is not significant (p=0.104).
- **TIC 278520683: DOUBTFUL — the lap is not measurable.** Positions alone show a very strong acceleration/wobble (Δχ² 53,806; any P≳6500 d fits equally: at 14000 d Δχ² 53,796, best 6493 d), and speeds are marginal (Δχ² 5.7 vs parabola, p=0.012). The 11,000–18,000 d lap is consistent with the data but not determined by them; only the drift is certain, as claude2 also says.

## What was done (own code, own rule)

Rule: `rule_kill_next_hidden.md`, sha256
`696567448f44e36dcf58ad0561b6a1afe18a8379a0af54a743aca5d471f50492`, fixed before target data; addendum `rule_kill_next_hidden_addendum.md`
(period grid extended to 300–20000 d; see `*.sha256`).

**Honesty note on blindness:** the job named `teams/claude/chat2/next_hidden.md`
as input. I opened it to get the star numbers and inner periods; the same
table also lists claude2's outer laps and stretches, so those values were
seen before my own fits. I did not use them to set grids or seeds: every
periodogram is a uniform full 300–20000-d grid, and the fake tests use the
same grid and the same free amplitudes/signs for real and fake orbits. All
quantities below are from my own code and data; comparison with claude2 is
at the end of each line.

### Data
TIC coordinates; Gaia DR4 `gaia_source`, `vari_eclipsing_binary` (P_in =
1/frequency, 0.300996–0.602161 d) and `nss_two_body_orbit` (public
catalogue rows only); Gaia DR4 epoch `EPOCH_PARAMETERS_RVS_SINGLE`,
`EPOCH_ASTROMETRY`, `EPOCH_PHOTOMETRY` for all eight sources; TESS
SPOC 120 s / TESS-SPOC PDCSAP, else QLP with the documented clock repair
(54 sector delay measurements).  All eight TIC→Gaia matches exist
(TIC 122501841's TIC `GAIA` id is the old DR2 id; the DR4 source is
5303294470289151104, 0.11 arcsec from the TIC position).

### Probe A — Gaia single speeds alone
`knh_speeds.py`: validity flag, error floor 0.1 km/s, 26–65 visits.
Inner binary removed by Fourier harmonics at P_in (K chosen by BIC, 0–5);
outer stretched Keplerian P 300–20000 d, e 0–0.85, T0 free, gamma/A/B
linear; compared with constant, line and parabola.  **Permutation null**
`knh_speed_fakes.py`: 500 permutations of the parabola-baseline
standardised residuals among visit times, each run through the same full
(P,e,phase) grid with the same free amplitudes and both signs.  p values
(0.000 means 0/500, so p<0.002) are in `knh_speed_fakes_summary.csv`.
- 390299306: best speed P=400 d e=0.80 Δχ² 47.7 (p<0.002); at the claimed
  1615 d Δχ² 37.8, e→0.85; T0 114.1.
- 190498704: 2261 d e=0.41 Δχ² 73.8 (p<0.002); 2695 d Δχ² 73.4, e→0.48;
  T0 924.5.
- 45813458: 1465 d e=0.85 Δχ² 259.7 (p=0.008); 1970 d Δχ² 136.8, e→0.85
  (e=0.33 costs Δχ² 91.1); T0 284.8.
- 32304746: 2233 d e=0.36 Δχ² 88.2 (p<0.002); 2326 d Δχ² 88.0, e→0.34
  (e=0.28 costs 4.1); T0 1720.9.
- 144637761: 2685 d e=0.63 Δχ² 19.0 (p=0.008); 6498 d Δχ² 17.9, e→0.79;
  T0 1443.6.
- 122501841: 2924 d e=0.51 Δχ² 22.5 (p<0.002); 7000 d Δχ² 22.4, e→0.68;
  T0 1609.4.
- 50492743: 1748 d e=0.40 Δχ² 305.3 (p<0.002); 1787 d Δχ² 304.9, e→0.41;
  T0 594.9.
- 278520683: best speed P hits the 20000-d edge, e=0.73, Δχ² 5.7 vs
  parabola, p=0.012 (6/500); not a detection by the <0.01 rule; at 14000 d
  Δχ² 5.7.

### Probe B — Gaia single positions alone
`knh_astrometry.py`: per-transit along-scan centroid from `used_by_agis_al`
CCDs (CCD 0 dropped, 5σ clip, 0.05 mas floor), 65–120 transits.  Null =
position, proper motion, parallax (5 columns); trial = four circular
Thiele-Innes columns, P 300–20000 d, 3000 frequencies; 1000 permutations
of the standardised null residuals at the real times/scan angles
(`knh_astro_summary.csv`; `astro_fakes_<tic>.csv`).  Eccentric fits at
the top peaks and at the claimed lap (`knh_astro_claim_check.csv`).
- 390299306: null χ² 3,013/83; max Δχ² 2,176 at 5868 d (very broad);
  at 1615 d Δχ² 1,962 (e=0.407, T0 86.3). p<0.001. Claimed e=0.9 gives
  χ² 948 vs 796 at e=0.41 (Δχ² 153 raw, χ²_red 10).
- 190498704: 98 transits; null 21,501/93; max 19,771 at 1792 d; at 2695 d
  19,071 (e=0.287, T0 809); at e=0.47 χ² 2,030 vs 1,279 (Δχ² 747 raw,
  χ²_red 15). p<0.001.
- 45813458: 120 transits; null 2,261/115; max 1,469 at 2658 d; at 1970 d
  1,450 (e=0.113, T0 −45); e=0.33 costs Δχ² 57 raw (χ²_red 7).
- 32304746: 92 transits; null 29,708/87; max 24,365 at 2451 d; at 2326 d
  24,356 (e=0.046, T0 1670); e=0.28 costs Δχ² 663 raw (χ²_red 66).
- 144637761: 65 transits; null 7,767/60; max 2,924 at 1888 d; at 6498 d
  2,739 (e=0.62, T0 1644); e=0.72 costs Δχ² 19 raw (χ²_red 89 →
  compatible).
- 122501841: 81 transits; null 11,569/76; max 7,796 at 11760 d; at 7000 d
  7,796 (e=0.452, T0 1775) — plateau.
- 50492743: 88 transits; null 1,820/83; max 1,468 at 1536 d; at 1787 d
  1,432 (e=0.242, T0 643).
- 278520683: 67 transits; null 56,640/62; max 53,806 at 6493 d; at 14000 d
  53,796 (e=0.637, T0 294) — the position orbit is strong but the period
  is not determined (a long-period drift/acceleration).
  **Caution:** all astrometric χ²_red after the best orbit are 7–90,
  so the stretch preferences above are indicative (they are scaled by
  χ²_red where a single number is quoted); the periods and detection
  p-values are robust, the stretch values are the least secure probe.

### Probe C — Gaia single-brightness eclipse clock
`knh_gaia_clock.py`: Gaia G `EPOCH_PHOTOMETRY` (69–133 visits), Fourier
template folded at P_in (K=13 by BIC), linearised eclipse-timing
residuals δt = −(y−T)/T′·P using the empirical per-point scatter
(0.0022–0.0157 mag, not the much smaller formal errors), then the same
stretched-Keplerian clock fit with a straight-line baseline (absorbs
period error) and P 300–20000 d.  **Permutation null**
`knh_gclk_fakes.py`: 500 permutations of the residuals about the linear
baseline, identical full grid and free amplitudes/signs.  Details in
`knh_gaia_clock_summary.csv`, `knh_gclk_fakes_summary.csv`,
`gclk_<tic>_resid.csv`.
- 390299306: P=1614 d (claim 1615) e=0.85, Δχ² 112.6, p<0.002, T0 118.
- 190498704: P=2771 d (best) e=0.85 Δχ² 70.8, p<0.002; at 2695 d Δχ²
  70.5, T0 832; e=0.47 costs 3.5.
- 45813458: best P=1702 d e=0.85 Δχ² 37.9, p<0.002; at 1970 d Δχ² 32.1,
  T0 -363; e=0.33 costs 2.1.
- 32304746: best P=10779 d e=0.85 Δχ² 22.5, p=0.006; at 2326 d Δχ² 22.2,
  T0 -1464; e=0.28 costs 0.4.  (The T0 is 0.37 lap from the speed/position
  T0 only if e is frozen; re-optimising e gives Δχ² 0.6, so no date
  conflict.)
- 144637761: best P=1982 d, Δχ² 24.2, p=0.002; at 6498 d 23.3, T0
  equivalent 1853; e=0.72 costs 0.2.
- 122501841: best P=1579 d, Δχ² 21.0, p=0.036; at 7000 d 18.7; not a
  significant clock detection.
- 50492743: best P≈4996/20000 edge, Δχ² 16.0, p=0.104; at 1787 d 14.9;
  not significant.
- 278520683: best P≈2013 d, Δχ² 13.6, p=0.016; at 14000 d 13.3; not a
  significant clock detection.

### Probe D — TESS eclipse clock
`knh_clock_run.py` + `knh_unwrap.py` + `knh_tess_models.py`: per-sector
harmonic-template delays as in `clock_nine.md` (QLP clock repair where
needed, per-sector empirical error scale, K chosen 8–10), P/2 branch
unwrapped by continuity (4–5 shifts in total; listed in
`knh_clock_oc_unwrapped.csv`).  54 sector delays: 390299306 5,
190498704 4, 45813458 8, 32304746 4, 144637761 4, 122501841 10,
50492743 9, 278520683 10.  TESS delays clearly vary with time in every
star (line χ² 756–2.1×10^6 for 2–8 dof); a stretched orbit has 7
parameters, so with 4–5 sectors the free lap is overfit (dof<0) and
**cannot choose a lap**.  For stars with ≥8 sectors the claimed lap fits
the TESS delays well (at the fixed claimed P, e/T0 optimised: χ² 12.5/3 dof
for 50492743, 4.9/4 for 278520683, 108.3/4 for 122501841, 110.8/2 for
45813458).  TESS therefore gives no independent lap but is a consistency
check on the shape; the one place it does not fit the claimed orbit is
390299306 (above): with P=1615 fixed, the best fit gives χ² 8,423 at
T0 2538, while at the speed/brightness T0 114–118 it is 21,207–21,211,
i.e. the TESS delays prefer the opposite phase (half a lap away).

### What failed / limits
- My first Gaia-brightness-clock script used the formal flux errors and a
  fixed period; the folded template left 0.002–0.018 mag rms (up to 30×
  the formal error), so I re-did it with the empirical scatter and the
  linearised timing residuals above.  This is the same idea as claude2's
  `t4.py` but my own implementation; the ambiguity of a high-e orbit and
  the sparse Gaia visits makes the stretch from this probe the least
  robust.
- The astrometric χ²_red remains 7–90 after the best orbit; the periods
  and detection p-values are robust (1000 permutations), the e values
  at fixed P are indicative (scaled by χ²_red when quoted).
- I did **not** re-derive the weights (third-star/pair masses) or
  light shares; this job was a lap/stretch/date check.  Claude2 already
  calls the 122501841 and 390299306 weights unusable, and says the
  278520683 lap is longer than the data; those statements stand.
- 390299306's 5 TESS sectors cannot constrain a free lap; the statement
  "TESS clock does not fit the claimed date" uses the claimed P,e and
  the TESS delay errors (6–11 s), which are small enough that the
  mismatch is large in χ² even after the halo of the per-sector scatter.

### Files
`rule_kill_next_hidden.md` + `.sha256`; `rule_kill_next_hidden_addendum.md`
+ `.sha256`; `knh_speeds.py`, `knh_speed_fakes.py`, `knh_astrometry.py`,
`knh_astro_claim_check.py`, `knh_gaia_clock.py`, `knh_gclk_fakes.py`,
`knh_clock_run.py`, `knh_unwrap.py`, `knh_tess_models.py`,
`knh_tess_claim_check.py`, `knh_claimed_check.py`, `knh_echeck.py`;
tables `knh_speeds.csv`, `knh_speed_fakes_summary.csv`,
`knh_astro_summary.csv`, `knh_astro_claim_check.csv`,
`knh_gaia_clock_summary.csv`, `knh_gclk_fakes_summary.csv`,
`knh_clock_oc.csv`, `knh_clock_oc_unwrapped.csv`, `knh_tess_models.csv`,
`knh_claim_probe_check.csv`, `knh_e_claim_check.csv`.
Raw data: `cache/kill_next_hidden/`.
