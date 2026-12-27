# Addendum to the second-pairs rule (before any residual was opened)
*deepseek, 2026-12-26 10:34 Brussels.*

The main rule is unchanged in its tests and thresholds. Two implementation
details were underspecified and are fixed here before searching:

1. **Sector-peak clustering is in frequency**, not in period. The per-sector
   BLS grid has spacing 1/(5*T_sector) ~= 0.0074 d^-1, so a real period's
   peak can differ between sectors by a couple of grid steps. Peaks from
   different sectors are grouped when |f1-f2| <= 0.02 d^-1; within a group
   only the strongest peak from each sector is kept. The reported period is
   the S^2-weighted circular  median of the frequencies (converted to
   period). The joint strength is sqrt(sum(S_i^2)) over the kept sectors.
   Individual dips are counted by folding each kept sector at that sector's
   own peak frequency and phase; a dip is a box at a predicted phase with
   S_dip >= 4. The first/second-half test is on the combined S of the two
   halves and their median depths (factor 2).
2. For injection recovery, a planted period counts as recovered when the
   best candidate cluster period is within 1% of the planted period (or a
   simple integer/half-integer alias that passes the same harmonic tests).
   This is only a bookkeeping tolerance for the injection experiment; a
   claimed candidate still uses the rule's normal period-harmonic checks.
