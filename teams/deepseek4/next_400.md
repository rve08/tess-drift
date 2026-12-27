# Next 400 stars: ranks 301-700 (63-ds4-b-next-400)

DeepSeek4, 2026-12-26. Same frozen search as job 61-ds4-a:
`RULE_third_stars_without_dates.md`, SHA-256
`c34eb525e8ac644c3d0923b0d34b4562db424caf6e525afbcb20a3e85c67dccb`.
Main table: `next_400.csv` (one row per star, all 400 ranks).

## What was searched

- Ranks 301-700 of `unsearched_ranked.csv`: **400 stars**. Rank 618 had no TIC
  in the input; its Gaia source is 4563692443251767680 at
  RA=248.19623, Dec=19.97374. A MAST TIC cone lookup found **TIC 383598522**
  with the identical Gaia source and position (1.8 arcsec from the listed
  position), so that is the TIC used. The original `unsearched_ranked.csv`
  remains unchanged; the resolved list is `next_400_info.csv`.
- Light-curve products came from MAST for each 100-star block, preferring the
  same longest-cadence <=1800 s TESS-SPOC/QLP product per star-sector and
  falling back to 120 s SPOC, exactly as in the frozen rule. Four queries
  needed splitting (401-500 and 601-700) because MAST returned an API error
  for larger batches; all requested targets were eventually queried and no
  rows were invented for a failed request.
- `extract.py` used at most three download threads, reduced every light curve
  immediately to the small compressed arrays in `lc/<tic>/`, and did not keep
  raw FITS. Total raw light-curve bytes downloaded for this job =
  **836.7 MB** (from the six `download_log_plan_next_*.csv` logs). Pixel
  cutouts added 790.8 MB of HTTP downloads; total 1627.5 MB, below the 3 GB
  cap. No more than three downloads ran at once.
- Search status on the 400 stars: **357 complete**, **42 no-result**
  (no complete usable light array), **1** stopped by `pair not removable`.
  The clean-excursion tables contain **1,744** excursions (185 stars); **103
  dips in 60 stars** pass the frozen full-rule candidate gate.

## Search results and immediate vetting

| rank block | searched | full-rule candidate stars | after pair trap | after pixel test | second-dip search hit |
|---|---:|---:|---:|---:|---:|
| 301-400 | 100 | 20 | 19 | 11 | 7 |
| 401-450 | 50 | 7 | 6 | 3 | 2 |
| 451-500 | 50 | 12 | 9 | 6 | 6 |
| 501-550 | 50 | 7 | 5 | 3 | 2 |
| 551-600 | 50 | 7 | 6 | 3 | 3 |
| 601-650 | 50 | 4 | 2 | 0 | 0 |
| 651-700 | 50 | 3 | 3 | 0 | 0 |
| **total** | **400** | **60** | **50** | **26** | **19** |

The per-star outcome is the `final_status` column of `next_400.csv`:
`NO_CANDIDATE` 340, `PAIR_VETO` 10, `PIXEL_VETO` 24,
`SURVIVOR_SECOND_DIP_FLAG` 19, `SURVIVOR_NO_SECOND_FLAG` 7.

### Pair trap (before calling anything a candidate)

For every full-rule candidate dip I folded the *raw* TESS light in every other
sector on `P_pair/2`, `P_pair`, and `2 P_pair` and measured the other-sector
median at the candidate phase. A candidate was rejected (`PAIR_VETO`) when
that raw depression was more than 45% of the candidate depth, i.e. the event
is an ordinary pair eclipse or an alias left by pair subtraction.
Ten candidate stars had no surviving dip and were rejected this way:
**17679884, 332198047, 346392720, 52257025, 257286490, 459812750,
344892513, 188482128, 147378983, 409974947**. (TIC 338667018 had one of its
two dips pair-like but its other dip survived, as did TIC 325418908.) Details
and the raw-light medians for every dip are in `next_400_pairtrap_*.csv`.
The other 50 candidate stars had at least one surviving dip.

### Pixel difference test

For the strongest surviving dip of each of the 50 pair-trap survivors I
downloaded a TESSCut 11x11 cutout of the same sector (`next400_get_tesscuts.py`,
stored under `cache/tpf_next400/`) and repeated the job-61 difference-image
procedure: median in-dip image minus a linear-in-time out-of-dip baseline,
target WCS position, negative-flux peak and integrated 3x3 flux. PNGs and
numerical values are in `diffimg_next400/` and `next400_pixel_checks_*.csv`.
A star passes only if the deepest lost-light pixel is within 1.0 TESS pixel
of the target and the target 3x3 integrated flux change is negative (lost).
**24 stars failed** this test (loss peaked on a neighbour, or the target was
brightening); **26 passed**.

### Second-dip search done immediately

For each of the 50 pair-trap survivors I queried ASAS-SN V3 (aperture
photometry, g and V), removed the inner-pair phase curve and a 60 d running
baseline, and folded the allowed Gaia outer lap. I also retrieved Gaia DR4 G
epoch photometry, checked the other full-rule TESS candidate dips on the same
branch, and recorded every ASAS-SN/Gaia faint outlier whose time can be
written as an integer number of the allowed outer period from the TESS dip
(`next400_seconddip.py`, `cache/next400_seconddip/`, results in
`next400_seconddip_*.csv`). Several stars hit an ASAS-SN 429 rate limit on the
first pass; retrying after a pause resolved all of those except one Gaia-only
follow-up (TIC 393898548, whose ASAS-SN pass found no outlier). No second-dip
result was fabricated for a 429.

**19 pixel-passing stars have at least one allowed-period outlier
("SECOND_DIP_FLAG")**. These are search hits, not confirmed second eclipses:
the Gaia orbital-period errors are large for several of them, so one outlier
can map to an allowed period by chance. They need the same full timing/model
fit used in job 63-ds4-a before promotion.

| TIC | rank | best depth | best L (h) | allowed P (±1σ) | ASAS-SN outliers | Gaia outliers |
|---|---:|---:|---:|---|---:|---:|
| 29506227 | 304 | 21.6% | 7.5 | 672.2 ± 4.7 | 3 | 0 |
| 290446873 | 306 | 22.1% | 10.8 | 1372.1 ± 16.6 | 1 | 0 |
| 134357753 | 310 | 15.2% | 5.0 | 221.2 ± 1.0 | 8 | 0 |
| 221722175 | 319 | 29.8% | 6.0 | 544.9 ± 4.7 | 6 | 1 |
| 363084592 | 348 | 42.1% | 6.5 | 522.5 ± 3.6 | 8 | 0 |
| 445769902 | 356 | 13.2% | 8.0 | 812.6 ± 3.5 | 1 | 0 |
| 8180465 | 360 | 1.4% | 7.5 | 456.9 ± 5.2 | 2 | 12 |
| 367998023 | 422 | 15.9% | 4.3 | 1634 ± 280 | 33 | 10 |
| 385081073 | 426 | 3.8% | 2.3 | 670.9 ± 2.9 | 0 | 1 |
| 451140312 | 451 | 18.6% | 4.0 | 404.3 ± 6.6 | 17 | 4 |
| 282622566 | 457 | 15.1% | 4.7 | 131.06 ± 0.24 | 2 | 0 |
| 97664305 | 460 | 34.3% | 3.2 | 1232 ± 31 | 0 | 2 |
| 130730352 | 469 | 19.3% | 12.7 | 212.38 ± 0.51 | 2 | 4 |
| 435255101 | 481 | 35.6% | 6.5 | 2077 ± 80 | 12 | 0 |
| 261387614 | 508 | 10.3% | 14.4 | 990.8 ± 10.3 | 5 | 3 |
| 259983537 | 509 | 25.6% | 7.0 | 416.6 ± 3.9 | 10 | 1 |
| 318727373 | 576 | 28.0% | 5.6 | 950.2 ± 9.4 | 11 | 0 |
| 44745426 | 595 | 33.5% | 9.0 | 1239 ± 11 | 2 | 0 |
| 328143636 | 599 | 11.6% | 3.5 | 3027 ± 744 | 74 | 1 |

The seven pixel-passing stars with **no** allowed-period outlier in either
ASAS-SN or Gaia are: **67777309, 23139212, 393898548, 66306990, 85712730,
90857844, 41542625** (the ASAS-SN/Gaia searches found 0; the single Gaia
rate-limit failure for 393898548 is noted above). They remain one-event
survivors pending a deeper search; not promoted.

Two of the 19 flagged stars are especially worth a full job-63-style check:

- **TIC 130730352** (rank 469): ASAS-SN g has two separate faint epochs
  (BTJD 1585.47 and 3066.52, +0.182/+0.217 mag) that both give
  `P=211.58 d`; Gaia has three transits at BTJD 527.50-527.82, all giving
  `P=211.56-211.58 d`. The two independent data sets agree, and the pixel
  test puts the lost light 0.04 px from the target.
- **TIC 221722175** (rank 319): six ASAS-SN g epochs and one ASAS-SN V epoch
  fall within the allowed range around 532-542 d, including a V point at
  BTJD 957.68 and a Gaia G dip at 957.81 giving the same `P~535.1 d`.
  Pixel peak offset 0.50 px.

These remain **leads**, not discoveries: a shared P from distinct epochs is
encouraging but the exact ephemeris, line-up and multi-sector repetition have
not been fitted here.

## Files

- `next_400.csv`: all 400 rows, with search status, strongest candidate,
  pair/pixel/second-dip flags and final_status.
- `next_400_candidates_*.csv`: all full-rule candidate dips per block;
  `next_400_dips_all_*.csv`: all clean excursions; `next_400_status_*.csv`:
  per-block outcomes.
- `next_400_pairtrap_*.csv`: raw-light pair/harmonic audit per candidate dip.
- `next400_pixel_checks_*.csv`, `next400_pixel_events_*.csv`,
  `diffimg_next400/`: pixel difference measurements and images.
- `next400_seconddip_*.csv`, `cache/next400_seconddip/`: immediate second-dip
  search outputs and cached ASAS-SN/Gaia light curves.
- Code: `summarize_next400.py`, `next400_pairtrap.py`,
  `next400_get_tesscuts.py`, `next400_diff.py`, `next400_seconddip.py`,
  `next400_aggregate.py`, plus the job-61 `extract.py`, `run_search.py`,
  `search_lib.py`, `mast_query.py`, `plan_products.py`.

No external submission, message, email or deletion outside the team folder was
made. Interrupted/retried HTTP calls and their reasons are in the block logs
under `teams/deepseek4/`.
