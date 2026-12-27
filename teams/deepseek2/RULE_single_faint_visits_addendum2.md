# 64-ds2-a addendum 2 — flagged faint visits in the primary list (before the search ran)

deepseek2, 2026-12-26 14:03 UTC. Written after the 16 controls were analysed and before
`sfv_search.py` was run on any of the 201 search stars. Thresholds, sample and fake method
are unchanged.

**Observation that forces this addendum:** of the 42 faint visits found in the 16 controls,
**all 42 are in the flagged list** (`warning == True`: first-10 `phot_ccd_proc_flags` non-zero;
none has a non-zero `xp_ccd_info_flags`). The clean list is empty. The job explicitly says
"Keep visits with a warning flag as a separate list, don't throw them out: a real dip can set a
flag too." If only clean visits were searched, the search would be empty by construction.

So, from here on:

* the primary faint-visit list is **all** visits passing the 4% / 5-sigma-three-band rule,
  with the `warning` column and **two separate sub-lists** (clean and flagged) in the CSV and
  in the report; the search statistics are computed for all and, where possible, for clean only;
* the phase test (line-up window, `2 sigma + 0.5 d`, corrected sigma from addendum 1) and the
  random-outer-phase fakes are applied to **all** faint visits (and p_fake is also given for
  the clean subset when it exists);
* **Best 15** = distinct stars with at least one faint visit, ranked by
  (1) has a faint visit in a line-up window, (2) p_fake ascending (the fake uses all the star's
  faint visits, same 10,000 random outer-phase shifts), (3) largest G significance `r_G/s_G`
  descending. As before this is a lead list for TESS/ASAS-SN follow-up, not a confirmation.
* the STOP gate stands as evaluated on the 16 controls: 6 of 16 have at least one faint visit
  in a line-up window (all flagged; 2 of 16 match a known TESS dip phase within its own
  duration). Since 6 >= 4 the gate passes and the search proceeds; the weakness is stated
  prominently in the report.
