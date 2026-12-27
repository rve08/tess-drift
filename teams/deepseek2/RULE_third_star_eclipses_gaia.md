# Rule for 58-ds2-b-triple-eclipses-in-gaia: third-star line-ups in Gaia's own epoch photometry

deepseek2, 2026-12-26 13:55 CET (12:55 UTC). Written after reading claude2's
`third_star_eclipses.md`, `RULE_third_star_eclipses.md` and the list columns
`third_star_eclipses.csv` (allowed after 58-ds2-a was saved), but BEFORE downloading any
Gaia epoch photometry for this job and BEFORE looking at any of the 1,554 stars' visits.
I also know (from my own 58-ds2-a correction) that the line-up condition is
u = nu + omega = **90 or 270 deg** and that Gaia's `t_periastron` is in days since
2017.5: BTJD = t_periastron + 936.875.

## Sample

`teams/claude/chat2/third_star_eclipses.csv`, the 1,725 EDGE stars. Keep the stars with
`searched_in_tess == 'no'` (the 1,554 never looked at in TESS; 13 more are 'yes, own pixel
light' and are also left out). No other cut.

## Dates (own code, Gaia years only)

Query `gaiadr4.nss_two_body_orbit` (all solution types) and
`gaiadr4.gaia_source` (phot_g_n_obs, G, phot_variable etc.) for the 1,554 Gaia source ids.
Line-up times for u=90 and u=270 deg from P, e, omega, Tp, each valid for the Gaia time
span (2014-07-25 to 2020-05-28, BTJD -136.5 to 1998.5 = JD - 2457000). Date error per
line-up: 1000 Monte-Carlo draws from Gaia's published error table with its correlation
matrix (12-parameter Orbital: row-major upper triangle; 6-parameter SB1). Same definition
as claude2 so dates are comparable, but re-computed independently. Cross-check my dates
against claude2's `lineup_a/b` columns (not used in the test).

## Expected visits before downloading

E_star = N_G x (sum over the star's Gaia-year line-ups of the window length, clipped to
the Gaia span) / T_Gaia, with N_G = phot_g_n_obs of `gaia_source` (50 if missing) and
window = date +- (2 sigma_date + 0.5 d) (the 0.5 d stands for the dip itself). Rank the
1,554 by E_star; download and test the best 400 first. (Ranking favours long windows and
many visits; this is a ranking, not a detection criterion.)

## Light and test

* Gaia epoch photometry via DataLink (`RETRIEVAL_TYPE=EPOCH_PHOTOMETRY`, CSV, at most 3
  stars per request, at most 5 requests at a time). G, BP, RP mags at each transit.
* Outer phase of each visit from the same elements: u_i = nu(t_i) + omega. A visit is
  **in line-up** if its time lies within +-(2 sigma_date + 0.5 d) of a Gaia-year
  conjunction (both kinds; windows clipped to the Gaia span). This is the same window as
  above; a visit outside every window is a control visit.
* Pair phase: phi_i = ((t_i - T_ref)/P_pair) mod 1, T_ref = t_periastron (the same Tp;
  the pair's own phase reference is not known separately - the fit absorbs a phase
  shift). Take out the pair's own curve: fit a per-star model
  mag_i = a + sum_{k=1..4}[b_k cos(2pi k phi_i) + c_k sin(2pi k phi_i)] + d * (t_i - mean t)/1000
  to all visits (robust: one clip of >3 MAD outliers), and work with residuals. This is
  the "visits at the same pair phase" comparison. Also report the simple version without
  the Fourier terms (median in-line-up minus median out).
* **Star statistic**: T = (mean residual of in-line-up minus mean residual of out-of-line-up)
  / (s * sqrt(1/n_in + 1/n_out)), where s is the robust scatter of the residuals.
  Positive T = line-up visits fainter. Also require n_in >= 2 and n_out >= 5.
  All three colours separately (G, BP, RP) where available.
* **Candidate**: T >= 4 in G (or >= 4 in two colours), n_in >= 2, and the empirical fake
  probability p_fake < 0.01, where the fake distribution is the same T recomputed with
  the line-up windows shifted to 200 random phases of the outer lap (all visits, same
  widths), per star. This is the fair-fake test.
* **Fakes group**: repeat on the stars far from side-on (|i-90| > 20 deg + its error) in
  the same list if any exist; the EDGE list is nearly edge-on, so the NO-TILT / FAR
  lists of claude2 are used if their files exist; otherwise state that this fake is not
  available and use only the shifted-window fake.
* **Follow-up (best 20 candidates by T/p)**: ASAS-SN v3 (at most 100 requests in total),
  folded on the outer lap, same in-line-up vs out comparison; TESS if any (these are
  `searched_in_tess == no`, so usually none). Next line-up dates in 2027 with errors.
  Literature: the lists already checked in 58-ds2-a plus SIMBAD/arXiv if reachable.
* Verdict per candidate: CANDIDATE (not yet published) / KNOWN / DEAD / DOUBTFUL.

Save outputs after each 100 stars. Result: `teams/deepseek2/triple_eclipses_gaia.md` and
`.csv`. No claim of "new" - only candidates.
