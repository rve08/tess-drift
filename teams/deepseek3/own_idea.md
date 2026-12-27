NO CANDIDATE

> **48-ds3-a check, 2026-12-26 09:22 UTC:** I looked here for the
> chi-square normalisation slip found in `kill_slower_pairs.md`. There is
> nothing to correct: this report uses **no chi-square or delta-chi-square
> statistic at all**. Its test is a median magnitude depth compared with 100
> shifted-phase control windows (empirical ranks; `own_idea_scan.py`), with
> no error-scaled quantity involved. Results and the NO CANDIDATE outcome
> are unchanged.

# 91-any-ds-own-idea: shallow outer-conjunction dips in the eight new hidden-star candidates

*deepseek3, 2026-12-26.*  Ideas and choice: `own_idea_three.md`.
Formal rule: `rule_own_idea.md`, SHA-256
`87F5C7ABA3BCD3136AEE94E1C4B4598F6CD1711789F5CC89621435217F1E6340`.
The initial quick look preceded the written rule (disclosed in
`own_idea_three.md`); the rule fixed the two-conjunction, control-rank,
multi-window test.  No new downloads or ESA/ASAS-SN requests were made.

## Question

The eight new hidden-star candidates of job 29 have an outer orbit but
their third star was found only through the *shift* of the inner pair's
eclipses.  If the outer orbit is seen at a suitable angle, the third
star itself might make a shallow, days-long dip when it is in front of
the pair near `t_maxdelay`; if it is luminous, the pair could cover it
near `t_mindelay`.  This is an independent check for its own light or
finite size.

## What was done

For each of the eight stars I used the ASAS-SN C files already in
`cache/new_hidden` (`quality==0`, `detected==1`; 5007, 7829, 2844, 8634,
4053, 4296, 4580, 3798 points).  I subtracted each (band,camera) median
and folded on the outer periods and both conjunction times from
`new_hidden_clock_models.csv`.  For windows |outer phase|<.003, .007
and .015 (0.6--4.5 per cent of each lap) I measured
`median(mag_in) - median(mag_out)`.  Each was compared with the same
quantity at 100 phase offsets in [.05,.95].  Tests with fewer than 10
points or fewer than 50 finite control windows were discarded
(**42** valid measurements out of 48).

## Result

**No candidate passes.**  The largest depths, with empirical ranks
(fraction of 100 shifted control phases at least as deep):

| TIC | conjunction | window | n | depth (mag) | control rank |
|---|---:|---:|---:|---:|---:|
| 373241833 | back / t_mindelay | .015 | 41 | .066 | .033 (3/92) |
| 79180548 | back / t_mindelay | .007 | 12 | .048 | .034 (3/89) |
| 22042280 | front / t_maxdelay | .015 | 28 | .038 | .020 (2/100) |
| 130734172 | back / t_mindelay | .003 | 73 | .035 | .076 (6/79) |
| 79180548 | back / t_mindelay | .015 | 40 | .033 | .050 |

These are the smallest ranks expected from 42 trials (minimum expected
~1/43); none reaches the pre-set p<.002 candidate threshold, and none
is seen at the same phase in two separate bands or cameras with a
consistent depth.  The apparent 0.0664 mag dip in TIC 373241833 at
t_mindelay is not a detection: it is only 3/92 controls deep, the
front-conjunction data are empty at this width, and the neighbouring
width .007 has only 5 points.  TIC 22042280's .038 mag is the only one
with a full set of 100 controls, but its rank .02 is exactly what the
smallest of many trials gives by chance.

Thus the eight existing hidden-star light curves show **no evidence
for an additional shallow outer-conjunction eclipse** at the depth
these data can see.  With the sparse ASAS-SN sampling and unremoved
inner-pair eclipses, this does not exclude a third star of normal
stellar luminosity; it only says it does not produce a detectable
days-long eclipse in these light curves.  The eight stars remain
hidden-star candidates on the clock evidence; this idea adds no new
object and no new light measurement.

## Files

`own_idea_three.md`, `rule_own_idea.md`, `rule_own_idea.sha256`,
`own_idea_scan.py`, `own_idea_scan.csv`, and this report.
