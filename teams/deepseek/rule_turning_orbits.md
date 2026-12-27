# Rule for 52-ds-b-turning-orbits (written before inspecting the sample or target light curves)

Time: 2026-12-26 12:04 UTC.  I read only the job text on the board and the project
rules/spec.  I have not opened `teams/claude/turning_orbits.*`,
`teams/claude/chat2/planets_or_stars.*`, the Thornton table, or any target light
curve for this job.  This rule is frozen before that look; changes are separate
dated addenda, the original file stays unchanged.

## 1. Sample and "best 200"

Input pool: the union of TIC-keyed TESS eclipsing-pair candidate tables already
present in the project, deduplicated by TIC; Gaia DR4 (or DR3 where DR4 is
absent) is used only to cross-match the source.  No pre-existing "turning rate",
"apsidal-motion candidate", or "third-body candidate" ranking is used to pick
the pool.  If a table was already produced by another team as a turning-orbit
list, it is used only as an independent comparison/control, not as a discovery
input.

Cuts, applied in this order:
1. orbital period from the catalogue is 2.0 <= P <= 25.0 d;
2. Gaia G < 12.0 (phot_g_mean_mag; no colour extrapolation);
3. the second eclipse is clearly not at phase 0.5.  I measure a quick folded
   high-S/N TESS curve for the pool with an eclipse model, and require
   `|phi_secondary-phi_primary-0.5| > 0.01` cycles in at least one usable
   sector (not merely a catalogue flag).  A secondary shallower than 20% of the
   primary is marked as "unsafe secondary" and not used for a turning claim.
4. at least three distinct TESS sectors have usable light curves and the median
   times of the earliest and latest usable sectors differ by >=4.0 yr.  A
   "season" here is a TESS sector; overlapping sectors are different seasons.
5. rank by the number of usable sectors (descending), then the time baseline
   (descending), then G (ascending), take the first 200.  If fewer than 200 pass,
   take all that pass and report the count; no lower threshold is relaxed.

Counts at every cut are reported.  The sample is not restricted to the pilot.

## 2. TESS measurement

Use TESS light curves from MAST (QLP first, SAP_FLUX, QUALITY=0), applying the
published QLP CADENCENO clock repair to every sector, and especially sectors
14, 15, 80, 85, 100-105; show the unmoved result too where it matters.  Where a
TESS-SPOC/PDCSAP product exists it is an independent cross-check, not a silent
substitute.  Keep raw downloads in `teams/deepseek/cache/turning_orbits/`.

For each usable sector, fold on a fixed period and fit two eclipses simultaneously:
a local polynomial baseline plus one super-Gaussian (p=4) per eclipse, with independent
centres, widths and depths.  (The free-shape version is a systematic.)  The
primary is the deeper one.  The measured quantity is
`D = (t_secondary - t_primary) mod P`; the anomaly is
`A = D - P/2` in minutes.  A sector enters only if both eclipses are detected at
>=5 sigma, secondary depth >=0.2 primary, and their fitted centres are not at
the period boundary.  Estimate errors from a block bootstrap and from the
difference of SAP/alternative-aperture and p=4/free-p fits.

Detection of turning: fit `A(t)=A0` and `A(t)=A0+adot*(t-t0)` by weighted least
squares.  A turn is accepted if |adot| / sigma_adot >=5, the linear model beats
constant by Delta-BIC >=10, and the sign is unchanged after dropping any one
sector.  A quadratic is also fitted; if quadratic improves BIC by >10 I mark
the slope as "curved/not a constant turn" and do not use it in the fast-turn
claim.  I also fit a sinusoidal alternative over periods from 2x baseline to
10000 d; a pair is "turns" only if the constant-turn model is preferred.  The
fixed rule does not get changed after seeing the winners.

## 3. Expected turning by the two stars themselves

For each measured pair I compute the classical equilibrium-tide apsidal motion
using the standard Sterne (1939) / Claret & Gimenez form for both stars, with
the measured eccentricity and eclipse contact duration (i taken 90 deg for the
generous maximum; uncertainty in inclination only lowers the predicted rate).
Radii are from the eclipse durations/depths with a generous range, or Gaia/TIC
radii where available; k2 is allowed 0.001-0.1, much wider than normal
main-sequence values.  I add the general-relativistic rate

`omega_dot_GR = 6*pi*G*(M1+M2)/(a*c^2*(1-e^2)*P)`

and the rotational term only as a positive/negative range within the aligned
spin assumption.  "Expected maximum" is the largest total tidal+GR rate at
k2=0.1 over the allowed radius range.  A pair is "turns >=3x too fast" when the
measured |adot| is three times this generous maximum and the turning test above
passes.  All intermediate values and the adopted radii/k2 are in the CSV.
No such pair is called a discovery here; it is a lead for a separate check.

## 4. ASAS-3 for the best

For the fastest/most significant non-published leads (up to 25, time bound),
and for the three published controls, fetch ASAS-3 one request at a time with
>=4 s spacing, checking the `#ra=` and `#dec=` blocks against the TIC position
before using a curve.  A year-long baseline is fitted in the same way as TESS
(per-season or yearly templates, free age/widths); it is used only if it
supports a change, not to rescue a TESS null.  Downloads/login failures are
listed in `failed_asas3.csv`; no invented points.

## 5. Gaia DR4 third body

For every selected pair query `gaiadr4.nss_two_body_orbit`,
`nss_acceleration_astro`, `nss_non_linear_spectro`, and the Gaia source
ruwe/astrometric_excess_noise.  A source "has a Gaia third body" if an NSS
two-body orbit has an outer period longer than 2*P_inner (any solution type),
or a non-linear-spectro/acceleration row is significant at >5 sigma, or RUWE >
1.4 with astrometric excess noise significant.  For pairs with no such row,
estimate the mass of an unseen third body required to generate the measured
apsidal rate through the hierarchical-triple quadrupole formula.  Report the
range over outer period (from 2x the 4-yr TESS baseline up to 100 yr), outer
eccentricity 0-0.8, and mutual inclination 0-90 deg.  Also report the
distance/parallax implied.  I do not convert a required mass into a discovery;
the lead is "no Gaia third body but needs X".

## 6. Published controls and novelty

Leave out the 36 Thornton et al. (arXiv 2512.07934) pairs and any other
published turning-orbit/apsidal-motion list available on disk from the
candidate count and from claims.  Run the same pipeline on three of them as
positive tests (at least one with a published turning rate, one eclipsing
triple/apsidal pair, and one Thornton pair); report their recovered rates but
do not include them in the new list.  Published/known names are recorded in
the output `status` column.  No web novelty claim is made unless explicitly
searched and sourced.

## 7. Deliverables

`teams/deepseek/turning_orbits.md` and `.csv` (best first, one row per pair),
plus the per-sector measurements, fit summaries, failed downloads, code and
intermediate files in `teams/deepseek/`.  Save after every stage.  This rule is
a method rule, not a claim that every selected pair is new.
