# Rule: old ASAS-3 light around Gaia DR4 line-up dates (deepseek, 2026-12-26)

Job `46-ds-a-old-asas-discs`.  Written and hashed **before** the Gaia DR4 sample
count was queried, before any ASAS-3 catalogue or light curve of a sample star
was requested, and before any sample light curve was inspected.  Only the
table schema (from earlier cached Gaia rows) and the ASAS-3 query form/parser
from earlier jobs were read.  The three named controls and their previously
reported facts are known because they were published in this project; they
are not used to tune any number here except that all three are forced into
the test even if they fall outside the top 1,500.

## 1. Sample and ordering (Gaia DR4)

Source: `gaiadr4.nss_two_body_orbit AS n` joined to `gaiadr4.gaia_source AS gs`
on `source_id`.  Rows satisfying, all inclusive:

- `n.period` between 50 and 2000 d;
- `n.inclination` between 80 and 100 deg (seen from the side);
- `gs.phot_g_mean_mag` between 8.0 and 12.5;
- `gs.dec < 28.0` (south of +28 deg, the ASAS-3 sky).

No cut on variability class, published eclipsing list, solution type, or
significance.  Fetch all matching rows with the orbital elements and their
errors (period, t_periastron, eccentricity, arg_periastron, inclination,
significance, gof, bic, period_error, t_periastron_error,
eccentricity_error, arg_periastron_error, inclination_error), Gaia
position, parallax and G/BP/RP, `solution_type`, `mass_function`.

If several rows exist for one Gaia source, keep the one with the largest
`significance` (tie: smaller `period_error/period`, then smaller
`solution_id`).  Count and report: rows, unique sources, usable unique
sources, and the number falling below the top-1,500 cut.

For each usable row compute the two line-up (conjunction) epochs in the
edge-on approximation: `f + omega = 90 deg` and `f + omega = 270 deg`,
where `f` is the true anomaly.  Convert `f` to mean anomaly
`E = 2 atan2(sqrt(1-e) sin(f/2), sqrt(1+e) cos(f/2))`,
`M = E - e sin E`, and `t_conj = t_periastron + P M/(2 pi)` expressed on the
Gaia reference epoch J2016.0 (BTJD 388.5 = JD 2457388.5).  (This convention
was checked on the cached Gaia orbit of TIC 150085705: the fade is ~0.04 P
before one conjunction, matching its published report.)

"Surest lap and line-up date first": for each branch propagate to the fixed
ASAS-3 reference epoch **BTJD -3629.5 (2005.0)** with
`t_ref = t_conj + P * round((t_ref_ASAS - t_conj)/P)` and compute

`sigma_ref^2 = sigma_tp^2 + (dt/domega sigma_omega)^2
             + (dt/de sigma_e)^2 + ((t_ref_ASAS - t_conj)/P)^2 sigma_P^2`.

The derivatives are central differences of the conjunction formula.
Ranking uses `min(sigma_ref of the two branches)`, ascending (best first);
ties: larger significance, then smaller source_id.  Rows with a missing or
invalid element (or zero/NaN error making `sigma_ref` non-finite) rank after
all finite rows.  Take the first **1,500 unique stars**.  The three controls
TIC 150085705 (Gaia DR4 5593826360487373696), TIC 135917659 (Gaia DR4
5404908173836312448) and V339 Cas are additionally tested if they are not in
the 1,500 (they do not displace any ranked star).  TIC 150085705 and TIC
135917659 are expected to pass the cuts; V339 Cas probably lies north of
+28 deg and is then reported as **not covered by ASAS-3**, not as a failure.

## 2. ASAS-3 matching and good points

For every sample star query the ASAS-3 catalogue form
`https://www.astrouw.edu.pl/cgi-asas/asas_cat_input` with
`source=asas3`, `coo="RA_hours Dec_deg"` (RA in decimal HOURS), equinox
2000, `nmin=4`, `box=30`, `submit=Search`.  Choose the returned ASAS-3 star
with the smallest angular separation within 30 arcsec as the cross-match.
Record every returned ASAS-3 star within 30 arcsec, the match separation and
whether another returned ASAS-3 star within 30 arcsec lies within 2 mag of
the match (a blend flag).  No ASAS-3 match within 30 arcsec -> status
`no_asas3`.

Download the matched light curve from
`http://www.astrouw.edu.pl/cgi-asas/asas_cgi_get_data?<asas_id>,asas3`
(POST `desig=<asas_id>&GetData=GetData`), keep the raw text under
`teams/deepseek/cache/old_asas_discs/asas3/`, parse all `#dataset=` blocks
and keep only blocks whose `#desig=` equals the matched id.

Good ASAS-3 points (fixed as in rule_old_plates.md): GRADE A or B only;
`MAG_0` finite and not 29.999; `MER_0` finite and > 0; `HJD` finite.
No magnitude clipping, no error cut beyond this.  `BTJD = HJD_column - 7000`.
(ASAS-3 times are therefore around BTJD -5500 to -1900.)  A star with fewer
than 30 good points (or fewer than 20 outside any trial window) is reported
as `too_few_points`, not tested.

Server etiquette: at most 2 concurrent requests, a pause between requests,
stop all ASAS-3 requests at the first refusal/timeout that persists after a
retry, save state after every star, and resume from the saved state.

## 3. Per-star test

For a star with good ASAS-3 points `(t_i, m_i)`, use the two Gaia
conjunctions and scan a local ephemeris grid that allows for the errors of
the lap and of the epoch:

- period `P = P0 + k sigma_P`, k in {-2,-1,0,+1,+2};
- conjunction epoch `T = t_conj + l sigma_T0`, l in
  {-1.5,-0.75,0,+0.75,+1.5}, where
  `sigma_T0^2 = sigma_tp^2 + (dt/domega sigma_omega)^2 + (dt/de sigma_e)^2`;
- both conjunction branches (`f+omega=90` and `270 deg`): **both are tested
  and count as two chances** (positions cannot tell which is which).

For a trial `(P,T,branch)` fold the times:
`phi = ((t - T)/P + 0.5) mod 1 - 0.5` (wrapped phase relative to the
line-up).  The fade window is symmetric around `phi=0` and has full phase
width `D(P)/P` where the full duration is fixed as
`D(P) = clip(0.10 P, 3, 40) days` (3-40 days; 0.10 P in between).
Thus `|phi| <= D(P)/(2P)`.  A window is valid only if it has at least 3
in-window points and at least 20 out-of-window points.

Statistic for a valid trial: `depth = mean(m_in) - mean(m_out)` (mag, positive
= fainter at line-up), `s_out = sample sd of m_out`,
`S = depth / (s_out sqrt(1/n_in + 1/n_out))`, and S=0 when depth<=0.
`S_obs` is the maximum of S over the two branches and the 5x5 grid; the
winning period, branch, offset, depth, its error, n_in/n_out, and the
phase-window fraction are recorded.  Also record the nominal-ephemeris
S (k=l=0) for both branches.

With the winning ephemeris count distinct lap indices
`n_lap = round((t_i - T)/P)` among in-window points.  `n_laps_in` is the
number of distinct laps with at least one in-window good point;
`n_laps_positive` the number whose mean in-window magnitude is fainter than
the global out-of-window mean.  "In several laps" means **n_laps_in >= 2 and
n_laps_positive >= 2**.  Also compute `s_drop1` by removing the single
faintest in-window point and repeating S, as a check against one outlier.

### Null: 1,000 wrong dates and laps

For each star draw 1,000 null ephemerides: **500 wrong dates** keep the
star's period P0 and draw a random line-up phase uniformly in [0,P0);
**500 wrong laps** draw P uniformly in [50,2000] d and a random phase
uniform in [0,P).  Each null realisation is treated like the real one:
two branches at +0 and +P/2 (two chances), the same 5x5 local grid in
sigma_P and sigma_T0 around the random (P,T), the same window D(P), and
the same validity rules and S.  `S_null` is the maximum over that grid.
`p = (1 + #{S_null >= S_obs})/(1 + 1000)`.  Separately record
`p_date` over the 500 wrong-date draws and `p_lap` over the 500 wrong-lap
draws (each with its own +1 correction).

**Flag (candidate)** = `p < 0.01` (i.e. at most 9 of 1000) AND
`depth >= 0.05 mag` (at least 4.7% flux drop) AND several laps
(n_laps_in >= 2, n_laps_positive >= 2).  **Strong** = flag AND
`p <= 0.002` AND `p_date <= 0.02` AND `p_lap <= 0.02`.
All tested stars, including non-flags and failures, stay in the CSV;
"no result" is a result.  The expected number of chance flags from the
1,000-null p is at most ~0.01 x the number tested, reported.

## 4. Controls and injections

Controls: TIC 150085705, TIC 135917659, V339 Cas (if ASAS-3 covers them).
They go through exactly the same code and thresholds; their rows and
whether they are recovered are reported.  Known prior ASAS-3 results are
stated next to them (TIC 135917659 fade seen; TIC 150085705: prior report
saw no dip in ASAS-3 2000-2009 and no period change was searched then; this
job searches the lap error).

Injections: use real ASAS-3 good light curves of tested sample stars (not
controls, chosen by a fixed seed from tested stars with >=30 good points),
plant box fades at the predicted line-up dates of branch 1 at nominal P0
and T0, with flux depths **5, 10 and 30%** (magnitude offsets
`-2.5 log10(1-f)`) and full durations **3, 10 and 30 days** (all 9
combinations, each on the same chosen real curves).  Re-run exactly the
per-star test + null; recovery = flag (same thresholds).  Report recovery
fraction for every depth-duration cell and the number of injected curves.
A fade whose duration is shorter than the window is diluted; this is the
stated sensitivity limit of the job.

## 5. Best ten follow-up

Sort all flagged stars (strong first) by `p`, then `S_obs`, then depth; take
the best ten.  If fewer than ten flag, take the ten smallest-p tested stars
and say so.  For these:

1. Fetch Gaia DR4 `EPOCH_PHOTOMETRY` (DataLink, at most 3 ESA requests at a
   time, sequential/resumable), save raw, and ask whether the Gaia points
   are fainter around the predicted line-up phase than outside (same window
   idea; report depth, error, n_in/n_out and phase coverage).  Gaia's
   single brightness points are a check, not a second discovery.
2. Resolve on ASAS-SN Sky Patrol v3 by `DR4 <source_id>` and fetch the
   light curve only if the quota allows; at most 100 requests for this
   chat per day and stop at a 429.  Report what the light curve does on the
   Gaia lap (depth, number of fades, phase).
3. **Normal-eclipse duration.**  For each star estimate the maximum
   duration a normal pair of stars could produce on this orbit: from the
   Gaia period and inclination compute the relative orbit size using a
   primary mass estimated from Gaia G/BP-RP and the corrected parallax
   (or state the assumed mass), take the contact/Roche-lobe limit
   `R1+R2 <= a * 0.76` as the absolute generous ceiling, hence
   `T_max ~ (P/pi) arcsin((R1+R2)/a)`, and also the duration for a
   main-sequence companion that contributes < a few per cent of the light
   (its radius is then only a few Rsun).  Translate each observed fade
   duration to the radius of the object in front using the transverse
   speed `2 pi a/P`; values much larger than a normal star's radius (or
   larger than the primary) are "too long/too large for a normal eclipse".
   Report both the generous ceiling and the physically relevant radius.
4. State for each of the ten: flag tier, depth, laps, p, what Gaia and
   ASAS-SN show, duration verdict, and what remains open.  Never call
   anything a discovery.

## 6. Honesty and files

- Write only under `teams/deepseek/` (plus LOG.md by appending lines if
  used).  Raw data in `teams/deepseek/cache/old_asas_discs/`.
- Save the sample, ASAS-3 state, per-star results and injection results
  after every step so that a crash/quota stop loses nothing.
- Never invent data.  Failed downloads and non-covered stars appear in the
  result CSV with a status/reason, and in the report.
- Final result: `teams/deepseek/old_asas_discs.md` and
  `teams/deepseek/old_asas_discs.csv`, best first.
