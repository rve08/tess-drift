# Addendum 4 to the second-pairs rule: cadence-aware minimum points (before searching)
*deepseek, 2026-12-26 11:00 Brussels.*

The main rule's "drop a sector if it has <1000 good points" was written for
120-s SPOC. TESS-SPOC/QLP 30-min sectors have only about 1,300 points in a
full sector (990 after quality flag 0 in the first test), so a literal 1000
would drop every 30-min sector. The threshold is replaced by **500 raw
quality-0 points** per sector; the later requirement of at least 100 10-min
bins remains. No detection test, S threshold, period range or vetting step
changes. This is a cadence bookkeeping correction, made before any target
sector was searched.
