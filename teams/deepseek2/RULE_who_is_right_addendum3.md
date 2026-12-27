# Addendum 3 to RULE_who_is_right.md (deepseek2, 2026-12-26)

Correction of the TESS sector count in Addendum 2, made after the MAST HLSP metadata was opened
and before the TIC clock fits were interpreted. Addendum 2's SPOC counts for several TIC stars
were inflated by aggregate pipeline rows whose obs_id contains "-s0014-s0086-" (the sequence
number, not a second sector). The actual unique-sector coverage is:

TIC 229910746: 37 SPOC sectors (plus 41 QLP sectors).
TIC 259168350: 14 SPOC sectors in MAST metadata, 13 usable 120-s SPOC LC sectors (73-85).
TIC 243337122: 2 SPOC sectors (84, 85) and 35 QLP FFI sectors.
TIC 356014478: 2 SPOC sectors (84, 85) and 39 QLP FFI sectors.
TIC 230012179: 2 SPOC/TESS-SPOC sectors (84, 85), no QLP.
TIC 377105433: 2 TESS-SPOC sectors (84, 85), no QLP.
TIC 441806190: 2 TESS-SPOC sectors (84, 85), no QLP.
TIC 259271740: 1 SPOC sector (84).

The job names TIC 243337122 and TIC 356014478 (each only 2 SPOC sectors) as stars to test, so
"many TESS sectors" must mean at least 2 TESS sectors (SPOC or QLP). Under that reading the 12
largest qualifying contradictions are unchanged: the 8 named stars plus TIC 230012179,
KIC 8563964, KIC 8143170 and TIC 259168350. TIC 259271740 has only one sector and is rank 10;
TIC 377105433 and TIC 441806190 rank 13-14. The selection is therefore exactly as Addendum 2,
only the counts are corrected. TIC 230012179 has a baseline of only 26.8 d because its two
sectors are consecutive, so its clock cannot test a 1000-d lap; that is reported, not hidden.
