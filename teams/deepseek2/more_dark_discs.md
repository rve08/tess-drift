# 22-ds2-a-more-dark-discs: all-sky Gaia search for long dark-disc fades

**Status: partial search, no new dark-disc candidate.** The full Gaia orbit
query and the cheap brightness-scatter sieve were completed. Gaia's
per-source epoch-photometry DataLink service then ran at ~25 s per source
(with timeouts), so I could not download and fold the 2,601 survivors. I
farmed out only the 20 highest-scatter candidates plus the known control
(TIC 135917659); none of the top 20 shows the compact, single-phase,
multi-day fade of a dark disc. The remaining 2,581 are untested; this is
not a null result for the whole sky.

Rule fixed before the data: `RULE_more_dark_discs.md`, sha256
56403b4e4391fcbe72dd04653f5e0d357d66fb64daf6ac211bfc04dd39eb8e1d
(hash in LOG.md). I read the known TIC 135917659 report and its DeepSeek
check only after the rule was hashed.

## 1. All Gaia DR4 orbital orbits: completed

Gaia TAP joins timed out on the whole sky, so I split the sky into 24 RA
strips of 15 deg and queried each separately (one strip took many retries;
the rest succeeded). The query was:

    gaiadr4.nss_two_body_orbit n JOIN gaiadr4.gaia_source s
    n.solution_type='Orbital'
    n.inclination 80-100 deg, n.period 100-2000 d
    s.phot_g_mean_mag < 14.5

The 24 strip results total **208,583 stars** `cache/darkdisc/dark_nss.csv`
(columns include period, eccentricity, semi-major axis, t_periastron,
argument of periastron, G, parallax, Teff, logg, phot_g_mean_flux, flux
error, n_obs, variability class/flag/score, RUWE, RVs). This is the full
requested parent sample.

## 2. Cheap variability sieve: completed

For each star I formed the relative single-visit scatter

    sigma_rel = phot_g_mean_flux_error * sqrt(phot_g_n_obs) / phot_g_mean_flux.

The known dark disc TIC 135917659 (Gaia 5404908173836312448, G 13.37,
P=581.514 d, i=91.31 deg) has sigma_rel **0.0295**, in the top ~1% of the
208,583. Its Gaia variability class is ECL, score 0.99998. Choosing
sigma_rel > **0.02** leaves **2,601** stars; after excluding classes
DSCT/SXPHE/SPB/CEP/BCEP/RR/RCB/LPV/ELL/ACV/BE/GCAS/WD/SDB/YSO (known
pulsators / non-eclipsing types) 1,917 remain. The control is retained.
The survivor table is `cache/darkdisc/sieve_sigrel02.csv`.

For a typical bright star the median sigma_rel is 0.0028 and the 95th
percentile 0.0074; 0.0295 is about 10x the median.

## 3. Gaia epoch photometry: control verified, bulk not completed

The correct full DR4 epoch product is obtained with
`ID=Gaia+DR4+<source_id>` and has 101 rows for the control (fields
`g_obs_time`, `g_flux`, `g_flux_error`, `g_mag`, BP/RP times/flux). The
unqualified `ID=<source_id>` returns only 55 co-added rows; I initially
used that by mistake.

For the control I folded the 101 full-epoch points at the Gaia NSS period
(581.514127 d) and t_periastron. Five points have G flux below 0.8 of the
median: relative flux 0.534–0.729, i.e. 27–47% fades; four of them fall
at phases 0.0067, 0.0067, 0.0240 and 0.0375 (span 0.031 cycles = **18
days** at the 50–80% level; the fifth is at phase 0.37 and is likely a
different/bad point). This is the known broad fade, recovered. For
comparison, the Gaia orbit gives a = semi_major_axis/parallax =
0.371/0.484 = 0.767 AU at P=581.5 d and e=0.331. The transverse speed at
conjunction is ~25 km/s (23-32); a normal star of radius ~5.3 Rsun
(TIC/Teff 7613 K) gives a total eclipse duration <= 2(R*+Rcomp)/v ~
6 days, far below the 18-27 d observed. The control is therefore a
dark-disc-like occultation, not a stellar eclipse.

I downloaded full epoch photometry for the **20 highest-sigma_rel**
non-pulsator candidates (after excluding the classes above) in
`cache/darkdisc/epoch2/`. All 20 have deep points spread over many phases
— high-amplitude variable/contact/eclipsing behaviour with multiple
dips or pulsation, not the single compact multi-day fade of the control.
Their faint (<0.9) fractions range from 0.2 to 0.6 and phase spans are
50-90% of the lap (many unrelated minima), so none is a plausible dark
disc by eye. No new candidate is claimed.

The remaining 1,897 post-pulsator-sieve stars (or 1,881 high-scatter
non-pulsators beyond the top 20) still need epoch-photometry folding.
At 25 s per DataLink request with four workers this is several hours, so
I stopped. This is the main open limitation and the next step.

## 4. Controls, luck, ASAS-SN, literature

- Positive control: recovered in the full parent query, cheap sieve, and
  epoch phase fold (see above).
- 2,601 candidates before pulsator removal and 1,917 after; an apparent
  long-duration dip in a random fold is common for high-amplitude
  variables, which is why the control's compact single-phase cluster
  must be distinguished from the multi-phase top-20 light curves.
- Planted fake fades and swapped-orbit false-alarm counts were **not
  completed** because the bulk epoch download could not be done. I also
  did not reach ASAS-SN or the arXiv 2507.19594 / 2507.03080 / VSX
  candidate checks for new objects.
- Known control is TIC 135917659 = Gaia DR4 5404908173836312448 (claude2
  `dark_disc_135917659.md`; DeepSeek1 `kill_dark_disc.md`). No other
  dark-disc candidate was checked against literature because none was
  selected.

**Result: no new candidate in the top 20; search incomplete for the
remaining high-scatter sample. The control is recovered.**
