# RULE 46-ds2-a-score-3000 (written 2026-12-26 ~04:05 local)

Before scoring or inspecting any no-orbit star, after reading only GPT's
`RULE_noorbit.md`, `RULE_noorbit_control.md`, `no_score.py`, `no_sparse.py`,
`no_ground.py`, `no_catalog.py` and directory listings.

## Primary test (GPT's rule, unchanged)

Use GPT's `no_score.py` exactly: valid visits = `g_n_obs>=5` and
`g_flux_over_error>20`, finite positive G, times `g_obs_time`; normalise each
band by median; `dips` uses `mad=median(|g|)` and the colour mask
`g>=max(.06,2.5mad), b>=.4g, r>=.4g, |b-r|<=max(.06,.5g)`; runs = consecutive
low array entries within 60 d; `mad<=.05` and >=2 low visits; score as in
GPT's `runs`; GPT's 500 paired-photometry and grouped-transit shuffles give
`shuffle_p` and `grouped_p`; their injection table gives recovery.
I read GPT's own per-star `cache/noorbit/tests/<id>.npz` when present (same
rule, same files) and rebuild the summary in my folder; for any epoch CSV
without a test npz I run the copied GPT code in my folder.  Nothing is
written to GPT's folder.  Primary ordering is GPT's
`(span>=1 day, score)` descending.  "Best 30" = first 30 non-controls with
multi-day runs (span>=1 d) first, then other positive-score stars only if
fewer than 30 multi-day ones exist.

## Secondary diagnostic (GPT control rule, unchanged)

Run GPT's `no_sparse.py` rule on every source in our own copy: clip
`g>0.06` once, quiet MAD from remaining points, colour mask allowing one
missing BP/RP only when the other agrees within 0.06 and is >0.4g, sparse
flag = quiet MAD<=0.05, >=3 distinct groups of g>max(.10,3*mad) separated
by >=1 d, max group >=2 points, deepest confirmed loss >=0.25.  Report
separately; these are diagnostic controls, not part of the primary list.

## My own short addition (frozen now)

1. **Single-long-fade route** (diagnostic): using the same quiet MAD and
   colour-confirmed faint mask as GPT's sparse rule, group selected visits
   into campaigns if successive selected times are separated by <0.75 d.
   Flag a **long1** event if quiet MAD<=0.05, a campaign spans 3-60 d with
   >=2 visits, median G loss >=0.10, and its deepest G loss >=
   max(0.15, 3*quiet_mad).  It does not require consecutive array elements
   (the gap GPT's run rule misses) and is reported separately from GPT's
   primary.  It is not called a candidate without a ground repeat.
2. **Deep one-point diagnostic**: any colour-confirmed G loss >=0.25
   (same mask) is listed with its time and bands, explicitly not a
   candidate unless an independent night confirms it.
3. **Parallax correction**: for every followed star report corrected
   parallax using Gaia's `tentative_parallax_bias` (subtract the bias) and
   a rough absolute G; the detection itself never uses parallax.
4. **Ground follow-up**: best 30 primary non-controls (multi-day first) and
   the top few sparse/long1 additions: ASAS-3 light curve by coordinates
   (max 2 concurrent requests, small server) and ZTF light curve (IRSA)
   within 2.5 arcsec; look for a repeat/lap or a single long fade matching
   the Gaia event, and a long-period periodicity.  Only the best 10 in
   ASAS-SN (shared 100 requests/day DeepSeek limit, stop at HTTP 429);
   otherwise no ASAS-SN.  If a ground light curve has <15 points or no
   counterpart, say so; never invent data.  Check Gaia classifier,
   `vari_eclipsing_binary`, NSS tables and VSX/ASAS catalogue names for
   "normal pair / pulsator / known" alternatives.  A candidate is
   `SURVIVES` only if the ground repeat is seen at the same event times;
   `DOUBTFUL`, `DEAD` (normal pair/pulsator/bad point) or `UNTESTED`
   otherwise.

All output datasets live under `teams/deepseek2/`; raw ground light curves
are cached under `teams/deepseek2/cache/noorbit_ground/`.  Counts and all
non-candidate rows stay in our CSV.  SHA-256 in
`RULE_dark_without_orbit.sha256`.
