# Addendum 6: phase-coherent global confirmation (after first-star diagnostic)
*deepseek, 2026-12-26 11:12 Brussels.*

The first target showed why a per-sector peak list alone is not a detection:
one deep event per sector produces a broad comb of per-sector periods (13.1
to 14.7 d in TIC 276984693) and the aliases pass the local combination tests
without agreeing on phase. Therefore the per-sector BLS is only a discovery
seed. Every broad family of per-sector peaks (grouped greedily within
|df| <= 1/T_median, keeping the best peak per sector, requiring at least two
sectors and local sqrt(sum S^2) >= 7) is passed to a fine **global** BLS on
the concatenated cleaned residuals of all usable sectors, searching
f_lo/f_hi = the family range plus max(0.003 d^-1, 30% of that range) on each
side, with the same 1-6 h durations and log-frequency step
(1 h)/(4*T_total). The highest red-noise S=depth/sigma_box global trial is
then evaluated by a phase-locked test at its period P and mid-time t0:

- every predicted eclipse t0 + kP that falls in a usable sector is measured
  with a box of the best duration; depth is minus the box mean; sigma_box is
  that sector's own robust scatter for that duration;
- a dip is significant if depth/sigma_box >= 4; a sector's Z is
  sum(depth/sigma_box)/sqrt(n_valid_dips) over its predicted dips;
- **Z_total = sqrt(sum Z_sector^2 with signs combined) = sum(depth/sigma) /
  sqrt(N_valid)** over all sectors; candidate needs Z_total >= 10,
  >= 3 significant positive dips, in >= 2 sectors when >=2 exist, and the
  first/second time halves each need Z >= 4 with mean depths within factor 2;
- the main rule's known-pair harmonic, TESS 13.7-d harmony and all other
  thresholds are unchanged.

This is stricter than the original per-sector combination because a true
period must keep phase across years. The earlier per-sector-only candidates
(including 216 aliases for TIC 276984693) are recorded in the first-star
run log and are not reported as detections. Injection recovery is measured
through this same final pipeline.
