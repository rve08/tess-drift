"""Download the ASAS-SN v3 light curves for the nine clock targets (25-ds-a-clock-nine).

Cone search at the TIC position, take the closest ASAS-SN star, download its
merged light curve.  At most five concurrent requests.  Results are cached raw
in teams/deepseek/cache/clock_nine/.
"""
from __future__ import annotations
import concurrent.futures as cf
import json
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "clock_nine"
CACHE.mkdir(parents=True, exist_ok=True)
CONE = "https://asassn-v3.ifa.hawaii.edu/v3/stars/cone"
LC = "https://asassn-v3.ifa.hawaii.edu/v3/stars/{sid}/lc"


def get_json(url, params, tries=4):
    last = None
    for k in range(tries):
        try:
            r = requests.get(url, params=params, timeout=(15, 60))
            r.raise_for_status()
            return r.json()
        except Exception as e:  # retry only network/HTTP failures
            last = e
            time.sleep(2 * (k + 1))
    raise RuntimeError(f"cone failed: {last!r}")


def main():
    tgt = pd.read_csv(TEAM / "cache" / "clock_nine_targets_input.csv")
    rows = []
    for _, r in tgt.iterrows():
        tic = int(r.tic)
        j = get_json(CONE, dict(ra=float(r.ra), dec=float(r.dec), r=15))
        (CACHE / f"cone_{tic}.json").write_text(json.dumps(j), encoding="utf-8")
        if not j.get("rows"):
            rows.append(dict(tic=tic, found=False, note="no ASAS-SN cone row"))
            continue
        # closest row to the TIC position
        best = min(j["rows"], key=lambda x: float(x.get("sep_arcsec", 999)))
        rows.append(
            dict(
                tic=tic,
                found=True,
                star_id=best["star_id"],
                name=best["name"],
                asassn_ra=best["ra"],
                asassn_dec=best["dec"],
                sep_arcsec=best.get("sep_arcsec"),
                asassn_mag=best.get("mag"),
                n_epochs_g=best.get("n_epochs_g"),
                n_epochs_V=best.get("n_epochs_V"),
                n_rows=len(j["rows"]),
            )
        )
        print(tic, best["star_id"], best["name"], best.get("sep_arcsec"), flush=True)
    m = pd.DataFrame(rows)
    m.to_csv(CACHE / "asassn_targets.csv", index=False)

    def download(row):
        tic = int(row["tic"])
        sid = int(row["star_id"])
        dest = CACHE / f"asassn_{tic}.csv"
        if dest.exists() and dest.stat().st_size > 20000 and b"bjd" in dest.read_bytes()[:20000]:
            return tic, "skip"
        tmp = dest.with_suffix(".csv.part")
        last = None
        for k in range(4):
            try:
                with requests.get(LC.format(sid=sid), params={"format": "csv"},
                                  timeout=(15, 180), stream=True) as r:
                    r.raise_for_status()
                    with open(tmp, "wb") as h:
                        for ch in r.iter_content(1 << 20):
                            if ch:
                                h.write(ch)
                if tmp.stat().st_size < 20000:
                    raise IOError("short file")
                tmp.replace(dest)
                return tic, "done"
            except Exception as e:
                last = e
                try:
                    tmp.unlink(missing_ok=True)
                except OSError:
                    pass
                time.sleep(2 * (k + 1))
        return tic, f"failed: {last!r}"

    todo = [(tic, sid) for tic, sid in zip(m.tic, m.star_id) if pd.notna(sid)]
    with cf.ThreadPoolExecutor(max_workers=5) as ex:
        for tic, res in ex.map(download, [dict(tic=a, star_id=b) for a, b in todo]):
            print("download", tic, res, flush=True)


if __name__ == "__main__":
    main()
