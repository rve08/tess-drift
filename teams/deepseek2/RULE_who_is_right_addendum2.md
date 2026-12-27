# Addendum 2 to RULE_who_is_right.md (deepseek2, 2026-12-26)

Written after the Gaia/grok cleaning and after asking MAST for TESS observation metadata, and
before opening any target eclipse light curve or eclipse time. It only fixes the meaning of
"many TESS sectors", which the job names without a number.

TESS SPOC 120-s sector counts from MAST for the TIC contradictions (unique sectors):
TIC 229910746 37, TIC 259168350 14, TIC 243337122 3, TIC 356014478 3, TIC 230012179 3,
TIC 377105433 3, TIC 441806190 3, TIC 259271740 1. The job itself names TIC 243337122 and
TIC 356014478, each with 3 sectors, as stars to test. Therefore "many TESS sectors" here means
>= 3 SPOC sectors. All 7 KIC stars have Kepler light curves.

Over the 15 real contradictions, the qualifying 12 largest by fractional lap gap are:
KIC 9657096, TIC 229910746, KIC 4244929, TIC 243337122, KIC 4078157, KIC 8122124,
TIC 356014478, KIC 7506164, TIC 230012179, KIC 8563964, KIC 8143170, TIC 259168350.
This is exactly the 8 named in the job plus those four. TIC 259271740 is rank 10 by gap but has
only one TESS sector, so it is not tested. TIC 377105433 and TIC 441806190 (3 sectors) are ranks
13 and 14. This does not change the contradiction count: it is still 15.
