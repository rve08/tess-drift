# Addendum to RULE_who_is_right.md (deepseek2, 2026-12-26)

Written after applying the frozen rule to Grok's csv, before opening any target paper table or
eclipse light curve/time. It only clarifies what "another paper agrees with Gaia" means for rows
Grok did not keep in the <3000 d comparison.

The frozen rule's label test (`compare` SAME or MULTIPLE) leaves 16 unique stars, including
KIC 9181877: its OTHER row is Conroy 2014 (2600 d) vs Gaia 3496.62 +- 614.91 d, but Borkovits et
al. 2025 gives 3652 +- 2 d for the same star, which agrees with Gaia (difference 155 d, Gaia
1-sigma 615 d, ratio 1.044 < 5%). Grok's 2025 row is labelled LAP_GE_3000 (not SAME) only because
that comparison was restricted to published laps under 3000 d.

Decision (the job's wording): a star where **another paper's lap agrees with Gaia** is removed if
any other row for that star matches the Gaia outer lap under Grok's same-or-multiple tolerance
(3 combined errors when both errors exist, otherwise 5 percent; integers 2-5 allowed), even when
that row was labelled LAP_GE_3000. This removes KIC 9181877 as well. No other star changes.

Result: 41 unique OTHER stars; remove 19 by the <=5% lap-gap test and 18 by another paper
agreeing with Gaia (11 in both); 15 unique "real contradictions" remain. Their 12 largest are
exactly: KIC 9657096, TIC 229910746, KIC 4244929, TIC 243337122, KIC 4078157, KIC 8122124,
TIC 356014478, KIC 7506164, TIC 230012179, TIC 259271740, KIC 8563964, KIC 8143170. This
contains all eight stars named in the job. The three not tested are TIC 259168350,
TIC 377105433 and TIC 441806190.
