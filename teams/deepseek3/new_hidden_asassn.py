"""Download ASAS-SN v3 light curves for the eight new targets.

Only run after the anonymous daily quota reset (00:00 UTC / 01:00 local).
Uses at most 5 parallel requests and caches raw files under cache/new_hidden/.
"""
from __future__ import annotations

import concurrent.futures as cf
import json
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "new_hidden"
CONE = "https://asassn-v3.ifa.hawaii.edu/v3/stars/cone"
LC = "https://asassn-v3.ifa.hawaii.edu/v3/stars/{sid}/lc"


def get_json(url, params, tries=4):
    last = None
    for k in range(tries):
        try:
            r = requests.get(url, params=params, timeout=(15, 60))
            r.raise_for_status()
            return r.json()
        except Exception as e:
            last = e
            time.sleep(2 * (k + 1))
    raise RuntimeError(f"cone failed: {last!r}")


def main():
    tgt = pd.read_csv(CACHE / "targets.csv", dtype={"ID": str})
    rows = []
    for _, r in tgt.iterrows():
        tic = str(r.ID)
        cone_file = CACHE / f"cone_asassn_{tic}.json"
        if cone_file.exists():
            j = json.loads(cone_file.read_text(encoding="utf-8"))
        else:
            j = get_json(CONE, dict(ra=float(r.ra), dec=float(r.dec), r=15))
            cone_file.write_text(json.dumps(j), encoding="utf-8")
        if not j.get("rows"):
            rows.append(dict(tic=tic, found=False, note="no ASAS-SN cone row"))
            continue
        best = min(j["rows"], key=lambda x: float(x.get("sep_arcsec", 999)))
        top = sorted(j["rows"], key=lambda x: float(x.get("sep_arcsec", 999)))[:3]
        rows.append(dict(tic=tic, found=True, star_id=best["star_id"], name=best.get("name"),
                         asassn_ra=best.get("ra"), asassn_dec=best.get("dec"),
                         sep_arcsec=best.get("sep_arcsec"), asassn_mag=best.get("mag"),
                         n_epochs_g=best.get("n_epochs_g"), n_epochs_V=best.get("n_epochs_V"),
                         n_rows=len(j["rows"]),
                         top=json.dumps([{k: x.get(k) for k in ("star_id", "name", "sep_arcsec", "mag")} for x in top])))
        print(tic, best["star_id"], best.get("name"), best.get("sep_arcsec"),
              "n_gV", best.get("n_epochs_g"), best.get("n_epochs_V"), flush=True)
    m = pd.DataFrame(rows)
    m.to_csv(CACHE / "asassn_targets.csv", index=False)

    def download(row):
        tic = str(int(float(row["tic"])))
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

    todo = [dict(tic=a, star_id=b) for a, b in zip(m.tic, m.star_id) if pd.notna(b)]
    with cf.ThreadPoolExecutor(max_workers=5) as ex:
        for res in ex.map(download, todo):
            print("download", res, flush=True)


if __name__ == "__main__":
    main()
