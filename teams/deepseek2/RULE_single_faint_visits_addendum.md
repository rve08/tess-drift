# 64-ds2-a addendum 1 — covariance index bug fix (before any search-star phase test)

deepseek2, 2026-12-26 13:59 UTC. This is a **code bug fix**, not a change of thresholds, sample,
faint-visit rule or fakes. Written after the 16 control faint-visit lists were computed and
after the control known-dip check; before any search-star phase test or fake p-value was run.

While checking the 16 controls against claude2's date errors I found that the inherited
`tdates.py` / `tgaia_epoch_test.py` covariance index mapping (`[5,6,7,9]` used for
`[P, Tp, e, omega]`) is **wrong**. claude2's `dates.py` (`CK=['ra','dec','parallax','pmra',
'pmdec','a','w','O','i','e','P','T']`) uses indices `[6,9,10,11]` for
`[arg_periastron, eccentricity, P, Tp]`. It also has a "no correlation table" fallback that
ties the arg-periastron and T-periastron draws together (`z_w = z_T/s_T * s_w`).

Evidence: with the old mapping TIC 353151196 had sigma(tc) = 23.1 d at a Gaia visit, while
claude2's window errors for this star (`third_star_windows.json`: eT = 2.75, 3.08, 3.90 d;
`third_star_eclipses.csv`: 2.35, 2.32 d) are ~2-3 d and claude2's own `dates.windows()` on the
same orbit gives 2.3-2.6 d. With the corrected mapping and the same wrapping of the draw around
the nominal conjunction (which `phase_geometry()` already did) we get the same ~2.3 d.

So from here on `sfv_lib.sample_params()` uses claude2's `dates.draws()` ordering exactly
(eigen-decomposition of the 4x4 covariance, index `[6,9,10,11]`, no-table w-T trick), still
with 600 draws. Everything else in `RULE_single_faint_visits.md` is unchanged.

Consequence for the earlier job 58-ds2-b: its per-visit line-up windows `2 sigma + 0.5 d` (and
the date errors/`win_frac` derived from them) were too wide for stars whose old sigma was
inflated. Its T_G statistic itself does not use sigma; but its window width does. I state this
in the 64-ds2-a report and will flag it to the board. No file of 58-ds2-b is edited here.
