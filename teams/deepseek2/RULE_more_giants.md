# RULE 43-ds2-b-more-giants (written 2026-12-26 ~02:15 local)

Written after counting the luminous sample (allowed "Count first") and before
downloading or folding any new star's Gaia epoch photometry.  Controls were
already known: TIC 150085705 = Gaia DR4 5593826360487373696 (own 43-ds2-a),
TIC 135917659 = 5404908173836312448 and V339 Cas = 427087807010098048 (prior
work).  Their epoch photometry is already in my cache from the old dark-disc
sweep (`cache/darkdisc/gaia_sweep/raw/`).

## Sample (fixed)

From Gaia DR4 `gaiadr4.nss_two_body_orbit` **all solution_type values**,
joined to `gaiadr4.gaia_source` and `gaiadr4.ap_xp` on `source_id`, with:
- `n.period` 50-2000 d;
- `g.phot_g_mean_mag < 14`;
- `a.absmag_g_gspphot < -1.5` (GSP-Phot absolute G, already extinction
  corrected; "bright after dust").  I will also compute the independent
  `M_G = G - 5 log10(distance_gspphot/10) - ag_gspphot` and report it as a
  consistency check (not an extra cut unless GSP-Phot is missing).
Rows are queried in 24 RA strips of 15 deg (the join is too big otherwise) and
concatenated; the sum of strip counts is the sample count.  A source with
more than one solution is kept as more than one orbit row; downloads are
deduplicated by source_id.  No extra quality/colour/eclipsing-list cut.
The three controls are force-included even if a column is missing; report
whether each passed the sample selection.
Every failed/idiosyncratic download goes to `more_giants_failed.csv` with its
reason; no data are invented.

## Photometric detection (fixed)

Data: Gaia DR4 DataLink `EPOCH_PHOTOMETRY` (G band only for detection; BP/RP
only for a post-hoc colour check of the best).  Valid visit: finite
`g_obs_time`, `g_flux>0`, `g_flux_error>0`; after the median, drop points
with f<0.02 or f>10.  Need >=20 valid visits.  Time is BTJD =
`g_obs_time - 1802.5` (as in the old sweep).

Normalise `f = g_flux/median(g_flux)`, `err = g_flux_error/median`;
`mad = 1.4826 median |f - median(f)|`; weight `w = 1/s^2` with
`s = max(err, 0.5*mad, 0.002)`.

Orbit phase: use Gaia `period`, `eccentricity`, `t_periastron`,
`arg_periastron` exactly (no period search).  `T_conj(nu) = 936.875 +
t_periastron + (E - e sin E)/(2 pi) P`, with
`E = 2 atan2(sqrt(1-e) sin(nu/2), sqrt(1+e) cos(nu/2))`, for the two
conjunctions `nu = 90 deg - omega` and `nu = 270 deg - omega`.
- **With speeds in the NSS row**: if `semi_amplitude_primary` or
  `semi_amplitude_secondary` is finite and >0 (or `rv_n_good_obs_primary`>0),
  the speeds decide the side: the companion is IN FRONT at `nu = 90 - omega`
  (standard Gaia convention: primary's argument of periastron, RV positive
  receding).  Only that conjunction is tested (one chance).
- **No speeds in the NSS row**: test BOTH conjunctions and count both as
  chances.  The same two centres are also used under every null rotation, so
  the p-value already pays the two-chance penalty.

For every allowed centre phase c and every half-width
`h in {0.005, 0.008, 0.012, 0.018, 0.025, 0.035, 0.05, 0.07, 0.09, 0.11, 0.13, 0.16}`
(full width 1%-32% of a lap):
- in-window = wrapped |phase(visit) - c| <= h; out-of-window = all other valid
  visits (the tested window is **left out** of the background);
- require n_in >= 3, n_out >= 10;
- weighted means `fbar_in`, `fbar_out` (weights w);
  depth `D = 1 - fbar_in/fbar_out`;
  `sigma = sqrt(1/Sw_in + 1/Sw_out)/fbar_out`;
  `SN = D/sigma` (D>0 for a dip).
Choose the (centre,width) pair with the largest positive SN.  Record SN, D,
width, centre time, n_in, n_out, number of covered laps and dip laps.
Lap k=round((t-T_c)/P); a lap is covered if it has at least one in-window
visit and is a **dip lap** if its in-window median f < 1 - 0.4 D.  `repeat` =
(covered>=2 and dip_laps>=2 and dip_laps>=0.5*covered).

## Luck: wrong dates and the giant's own ripples (fixed)

For every orbit row with >=20 valid visits, compute the same search with
1,000 random phase rotations of the visit phases relative to the conjunction
set.  Rotations are uniform over a 1,000-point phase grid; for a rotated
centre the same width grid is used and, for a no-speeds row, both centres
c and c+0.5 are used.  This preserves the real dates/cadence, the giant's own
ripple amplitude/autocorrelation, and the two-chance freedom.  Record
`p_rot = (1 + #{SN_rot >= SN_obs})/(1 + n_rot)` and the 95th percentile of the
null SN.  For the best ~30 rows rerun with 100,000 rotations to refine p.
The observed background always leaves the simulated window out (same formula
as above).

## Labels (fixed)

- `raw_hit`: n_in>=3, n_out>=10, D>=0.05, SN>=6, repeat=True.
- `lead`: raw_hit and p_rot < 0.01.
- `best`: raw_hit and p_rot < 0.001 (maybe refined).
All rows are reported in `more_giants.csv`, sorted by p_rot then SN (best
first); the count of raw hits and leads and the expected number by luck
(0.01 x N_leads-eligible rows, etc.) are stated.  No candidate is called
confirmed from Gaia photometry alone.

## Follow-up of the best (fixed order)

For up to the top 12 rows by p_rot (plus the three controls and any lead whose
name is a known published object): retrieve Gaia RV single speeds if available
(`EPOCH_PARAMETERS_RVS_SINGLE`, DataLink), fit the same Keplerian RV model as
43-ds2-a, report K, P, e, omega, mass function and the side predicted by the
speeds; ASAS-SN V/g light curves for up to 10 best new stars (anonymous quota:
<=60 requests this turn, 1 request resolve + 1 light curve per star until 60
used); measure the same box dip/repetition and say whether it confirms the
phase/width.  Also check a few obvious false-alarm causes (short-period EB
solution in `vari_eclipsing_binary`, known variable class, G<14 neighbour).
The controls must show raw_hit: TIC 150085705, TIC 135917659 and V339 Cas.

## Hash

SHA-256 recorded in `RULE_more_giants.sha256` and appended to LOG.md before
any new epoch-photometry download.
