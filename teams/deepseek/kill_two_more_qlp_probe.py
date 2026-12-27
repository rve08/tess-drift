"""Find QLP sectors for the two targets through the MAST download endpoint."""
from __future__ import annotations
import concurrent.futures as cf
import pathlib, time
import pandas as pd, requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "kill_two_more" / "qlp_probe"
OUT.mkdir(parents=True, exist_ok=True)
U = "https://mast.stsci.edu/api/v0.1/Download/file"


def quri(sec, tic, ver):
    a = f"{tic:016d}"
    fn = f"hlsp_qlp_tess_ffi_s{sec:04d}-{a}_tess_{ver}_llc.fits"
    return fn, f"mast:HLSP/qlp/s{sec:04d}/{a[:4]}/{a[4:8]}/{a[8:12]}/{a[12:16]}/{fn}"


def probe(args):
    tic, sec, ver = args
    fn, uri = quri(sec, tic, ver)
    try:
        r = requests.get(U, params={"uri": uri}, timeout=90)
        if r.status_code == 200 and r.content[:6] == b"SIMPLE":
            (OUT / fn).write_bytes(r.content)
            return tic, sec, "OK", len(r.content)
        return tic, sec, str(r.status_code), len(r.content)
    except Exception as e:
        return tic, sec, "ERR", repr(e)[:80]


def main():
    jobs = []
    for tic in (170740143, 396654438):
        for sec in range(1, 111):
            ver = "v02" if 74 <= sec <= 79 else "v01"
            jobs.append((tic, sec, ver))
    t0 = time.time(); rows = []
    with cf.ThreadPoolExecutor(max_workers=5) as ex:
        for i, (tic, sec, st, sz) in enumerate(ex.map(probe, jobs)):
            rows.append(dict(tic=tic, sector=sec, status=st, size=sz))
            if st == "OK":
                print("QLP HIT", tic, sec, sz, flush=True)
            if (i + 1) % 40 == 0:
                print(i + 1, round(time.time() - t0, 1), flush=True)
    pd.DataFrame(rows).to_csv(OUT.parent / "qlp_probe.csv", index=False)
    print(pd.DataFrame(rows).status.value_counts().to_dict(), round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
