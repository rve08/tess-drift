# Addendum to rule_five_laps.md — after the job text changed at 15:05 (2026-12-25)

Written before any O-C value or lap fit for the five stars was computed.
The original rule (2026-12-25, SHA256 d37cd38a73b6c15162a8371af62263c7f3965f9d9ec9a038b8475f7b068fc7ab)
stands for the verdict thresholds.  This addendum follows the changed job
text and adds the timing procedure and the joint two-pair lap model.

## Order (changed by claude1 at 15:05)

1. FIRST measure eclipse times of **both pairs for all five stars**, one
   star at a time, saving after every star to
   `teams/deepseek3/five_laps_times.csv`.
   Order: TIC 271186951, 414475823, 466187603, 29046597, and
   458740670 **last** (the changed job text: "Leave 458740670 for last,
   it is the hardest").
2. THEN fit the laps from the times of both pairs together.

For TIC 458740670 only the TESS timings of the old (superseded) attempt
already exist; they were measured with the old per-sector centroid
method.  They will be re-measured with the same template/block method as
the other four stars before any lap fit; I will not use the old numbers
in the lap fit.

## Eclipse timing (own code)

Data: ASAS-SN Sky Patrol V3 cone at the TIC position, closest star,
merged CSV, `quality==0`, `detected==1`, finite mag and positive error
(error < 0.5 mag); TESS-SPOC PDCSAP (quality==0) where present, else QLP
SAP with the repaired QLP clock (`qlp_clock/qlp_time.py`, sectors
14,15,80,85,100-104), all finite positive flux points.  Every TESS
sector in the TESScut sector list is attempted; a sector that cannot be
downloaded is listed as failed and not used.

For each pair (period fixed to the pair periods given in the job, A and
B as listed): fold the TESS light curve on the period, find the deeper
(primary) eclipse phase and the eclipse half-width from a binned median
profile.  Mask the points inside the eclipses of the **other** pair.
Build one empirical TESS template per pair per instrument (relative
flux, baseline 1) from the phase-folded TESS points with the other
pair masked; model every eclipse (primary and the secondary if its
depth is significant) but fit the delay on the primary window only.
ASAS-SN is divided into fixed non-overlapping 100-day blocks anchored
at BTJD -365 (2014); a delay is fitted per band and block (V and g
separately) when there are at least 6 points in the primary window;
TESS is divided by sector (one delay per sector) using the same
template and fit.  In each block the model is
`flux = c + b*rel_phase + a*(template(phase - s) - 1)`;
`c, b, a` are linear least-squares parameters for a trial shift `s`,
`s` is found by a dense grid + bounded refinement.  The delay is
`s*P` in seconds, positive = observed eclipse later than the fixed
folding ephemeris.  The delay error is the least-squares curvature
error multiplied by sqrt(reduced chi2) when that is > 1.  The other
pair's eclipse points are excluded from both the template and every
delay fit.  This is the "subtract/mask one pair to measure the other"
procedure asked for in the changed job text.  Code:
`five_laps_lib.py`, `five_laps_time.py`.

## Joint lap model (fitted after all five timing tables are saved)

For each pair the delay is modelled as a free linear baseline per pair
(constant + slope + a free TESS offset + a free V-band offset) plus a
shared-period eccentric-orbit basis:

  M(t) = 2 pi (t - t_ref)/P_out + phi0
  E solves E - e sin E = M
  b1 = cos E - e,  b2 = sqrt(1 - e^2) sin E
  delay_A = baseline_A + cA1*b1 + cA2*b2
  delay_B = baseline_B + cB1*b1 + cB2*b2

For fixed (P_out, e, phi0) this is linear in all coefficients and is
fitted by weighted least squares.  The two pairs share P_out, e and
phi0 but have independent amplitudes/linear combinations, so the model
can represent anti-phase light travel (pair A late when B early) and,
for short outer laps, an in-phase pull of the other pair (both late
together).  The best-fit coefficients are decomposed into
anti-symmetric (light-time-like, A and B opposite) and symmetric
(pull-like, A and B together) components and the correlation between
the two fitted delay curves is reported.  A constrained anti-phase
light-travel variant (same curve, delay_B = -q*delay_A, q free > 0)
is also fitted for each star; it is the primary interpretation model
for laps > 300 d.

Search: P_out from 40 to 6000 d on a dense log grid refined around
every local minimum; e from 0 to 0.85; outer phase phi0 densely
sampled; the search is the same as in `clock_nine_orbit.py`.  The
null baseline is the same per-pair linear baseline without the orbit
terms; Delta-chi2 is baseline chi2 minus orbit chi2.  Best and
second-best **distinct** periods must differ by at least 25 per cent in
period.  Reduced chi2 and residual RMS are reported.

## 300 fake series

For each star: independently permute the measured delay values of pair
A and of pair B (same times, errors, baselines and model), 300 times,
and run the identical grid search + refinement for each fake.  Report
the share of fakes whose best Delta-chi2 is at least the real best
Delta-chi2, plus the fake best-period distribution.  Also, separately,
permute one pair at a time while keeping the other pair in its real
order, to see whether both pairs individually carry the lap.  Verdict
labels and thresholds are those of the original rule.
