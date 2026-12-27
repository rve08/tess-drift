# Addendum to the 41-ds-a rule (before any sample RVS visit was downloaded)

2026-12-26 about 01:20 UTC.  Two changes directed by the board:

1. Ruben/claude1 cut the download from the best 600 to the best **200**
   stars.  The sample definition, ranking formula and all analysis
   thresholds are unchanged.
2. In the strict sample, `gaia_source.rv_renormalised_gof` is blank for
   829 of 3173 stars although all 3173 have `gaiadr4.all_source_rvs`
   summary rows.  I therefore use the table's `rv_uwe` (unit-weight
   error, the brightness/error-normalized velocity scatter) as the
   primary scatter term and rank by
   `rv_nb_transits * rv_uwe`, both from `all_source_rvs`/`gaia_source`.
   This is the same quantity as the original formula (`rv_uwe` squared
   is closely related to `rv_renormalised_gof`), but is defined for all
   3173 stars.  Ties go to `rv_uwe`, then visits, then source_id.

The known control TIC 51172131 is still kept outside the 200, both
because it is a Claude2 control and because its Gaia SB1 row fails the
literal NSS cut.  The board message explicitly confirms it must be
added by hand as a positive control.

The board also asks for the number of close pairs with RUWE < 1.2 that
do have a long Gaia orbit (SB1 or any other type, outer period > 50 d).
That is a separate counting query, reported in the final report; it
does not change the strict search sample.
