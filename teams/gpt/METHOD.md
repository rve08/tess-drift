# Reproducing the blind run

I used Python 3.14.5 in the team virtual environment. From the project root in PowerShell, with the original pilot and cached products present, run

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:XDG_CONFIG_HOME = "$PWD\teams\gpt\tmp"
$env:XDG_CACHE_HOME = "$PWD\teams\gpt\cache"
$env:ASTROPY_CONFIG_DIR = $env:XDG_CONFIG_HOME
$env:ASTROPY_CACHE_DIR = $env:XDG_CACHE_HOME
$python = "$PWD\teams\gpt\.venv\Scripts\python.exe"
& $python teams/gpt/prepare.py
& $python teams/gpt/inject.py
& $python teams/gpt/scan.py
& $python teams/gpt/audit.py
& $python tools/check_times.py teams/gpt/times.csv
```

For a new environment create the venv under `teams/gpt/.venv` and install [requirements.txt](requirements.txt) there. The frozen query result is `cache/obs.json`. Run `fetch.py` to restore missing products from the public MAST TESS bucket. It uses five workers. Only run `inventory.py` to refresh that query if a new archive snapshot is intended. It selects pilot TICs in the TESS collection from SPOC. The downloader keeps 120 s single-sector observations ending in -s and requests their light curves. Multi-sector summaries and fast cadence products are excluded.

## Fit decisions

The fitted flux is a quadratic minus depth times exp(−ln(2) |(t − center)/width|^k). A robust fit to binned phase medians supplies the half-width at half depth and k. No sampled light curve is used as the model. Local timing uses the analytic center derivative, with iterative weighted least squares. The covariance accounts for the fitted baseline and depth. Residual scatter can increase the supplied photometric noise. A sector with at least four hits drops deviations above five times the larger of the robust scatter and median uncertainty. No sector-level O−C values are clipped. [events.csv](events.csv) lists successful event fits before this final averaging cut. [diagnostics.csv](diagnostics.csv) gives per-target fits, phase parameters, full and minimum deletion scores. Its p and s columns are the fitted BTJD intercepts at cycle zero.

The initial catalogue folds smeared some dips. I used the median slope of well-separated sector minima to refine starting periods and initialized flat-bottomed fits from both half-depth crossings. I inspected failed folds and tested local and near-double periods with [periods.py](periods.py). The following adjustments are fixed in [measure.py](measure.py) for original and injected runs. The sample itself stays unchanged.

| TIC | Adjustment and evidence |
|---|---|
| 305466425 | Alternating depths repeat every 6.60 d. The deeper dip defines the primary. |
| 319558164 | Unequal successive spacings repeat near 16.60 d. The fitted period exceeds the catalogue selection limit. Only three primary sectors passed. |
| 280095254 | Recurrent narrow dips align near 10.0903 d at a displaced epoch. |
| 179440289 | The deeper minimum aligns near 2.0467 d. Its timing is noisy and the shallow minimum failed the event cuts. |
| 272672133, 382028425 | Recentered the starting epoch on the dominant dip near catalogue phase 0.49 and 0.636 respectively. |
| 167692429 | The secondary changes phase and fades. A global shape washed it out, so I refit both shapes per sector and required local depth above 1% and half-width between 0.002 and 0.025 cycles. The global shapes in diagnostics are for orientation only. |

These choices were made after inspecting the light curves. Shifted epochs and periods warrant particular care in cross-team matching. The 300932479 period search did not give a reliable individual eclipse signal. I left its times absent. [failed.csv](failed.csv) records failures by type and sector, or at star level when a shape, ephemeris or coverage requirement failed.

## Checks and run history

A guessed sector 1 URL returned 404. Fetching the actual inventory resolved this. The first checksum routine rejected files with CHECKSUM and no DATASUM. I verified the original padded bytes of each primary and light-curve HDU by summing big-endian words modulo 2³²−1. The first trial loop stopped on an empty ephemeris. The completed run retains that case as a miss. [audit.py](audit.py) checks pilot coverage, event counts, time reconstruction, control flags and classifications. It independently recomputes all BIC improvements and deletion minima using direct weighted regression.
