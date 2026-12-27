# Addendum 2 to the second-pairs rule (before any target residual was opened)
*deepseek, 2026-12-26 10:41 Brussels.*

A synthetic-box test of the exact pipeline showed that a uniform frequency
grid with spacing 1/(5*T_sector) smears a 2-hour box by many box widths at
P~2.3 d over a 27-d sector (depth recovered 0.0016 for a planted 0.005).
The main rule's test and thresholds are unchanged; only the search-grid
resolution is corrected: use a log-frequency grid with fractional step
df/f = (1 hour)/(4*T_sector). This keeps the phase drift across one grid
step below a quarter of the shortest 1-hour box over the whole sector.
The duration grid, S=depth/sigma_box definition, peak threshold and all
candidate tests stay exactly as written. This was found on synthetic data
only; no target residual has been inspected at the time of this addendum.
