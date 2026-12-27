"""Vet top-30 no-orbit primary candidates: fetch ZTF and ASAS-3 light curves."""
import concurrent.futures as cf
import csv, pathlib, re, time
import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "noorbit_ground"
(OUT / "ztf").mkdir(parents=True, exist_ok=True)
(OUT / "asas3").mkdir(parents=True, exist_ok=True)
D = pd.read_csv(TEAM / "dark_without_orbit.csv")
top = D[(D.control == False)].sort_values("primary_rank").head(30).copy()
top.to_csv(TEAM / "dark_without_orbit_top30.csv", index=False)
S = requests.Session()
S.headers.update({"User-Agent": "tess-drift-deepseek2/1.0 (research)"})


def ztf(r):
    sid = int(r.source_id); ra = float(r.ra); dec = float(r.dec)
    dest = OUT / "ztf" / f"{sid}.csv"
    if dest.exists() and dest.stat().st_size > 100:
        return sid, "ztf", "cached", dest.stat().st_size
    try:
        resp = S.get("https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves",
                     params={"POS": f"CIRCLE {ra:.6f} {dec:.6f} {2.5/3600:.8f}",
                             "FORMAT": "CSV", "BAD_CATFLAGS_MASK": 32768}, timeout=120)
        if resp.status_code == 200 and resp.text.lstrip().startswith("oid,"):
            dest.write_bytes(resp.content)
            return sid, "ztf", "ok", len(resp.content)
        return sid, "ztf", f"bad HTTP {resp.status_code} {resp.text[:80]!r}", 0
    except Exception as e:
        return sid, "ztf", "ERR " + repr(e)[:100], 0


def asas3(r):
    sid = int(r.source_id); ra = float(r.ra); dec = float(r.dec)
    dest = OUT / "asas3" / f"{sid}.txt"
    if dest.exists() and dest.stat().st_size > 500:
        return sid, "asas3", "cached", dest.stat().st_size
    try:
        resp = S.post("https://www.astrouw.edu.pl/cgi-asas/asas_cat_input",
                      data=dict(source="asas3", coo=f"{ra/15:.6f} {dec}",
                                equinox="2000", nmin="4", box="30", submit="Search"), timeout=120)
        html = resp.text
        links = re.findall(r'href=["\']?(/cgi-asas/asas_variable/[^"\'>\s]+)', html)
        if not links:
            dest.write_text("# no ASAS-3 match in 30 arcsec\n", encoding="utf-8")
            return sid, "asas3", "no match", 0
        aid = links[0].split("/")[-1].split(",")[0]
        resp2 = S.get(f"http://www.astrouw.edu.pl/cgi-asas/asas_cgi_get_data?{aid},asas3", timeout=120)
        if resp2.status_code == 200 and "HJD" in resp2.text:
            dest.write_bytes(resp2.content)
            return sid, "asas3", f"ok {aid}", len(resp2.content)
        return sid, "asas3", f"bad {aid} HTTP {resp2.status_code}", 0
    except Exception as e:
        return sid, "asas3", "ERR " + repr(e)[:100], 0


def work(args):
    kind, r = args
    if kind == "ztf" and float(r.dec) > -33:
        return ztf(r)
    if kind == "asas3" and float(r.dec) < 28:
        return asas3(r)
    return int(r.source_id), kind, "skip by declination", 0


def main():
    log = []
    # ZTF can run two at a time; ASAS-3 must be sequential (server mixes concurrent answers).
    with cf.ThreadPoolExecutor(max_workers=2) as ex:
        for x in ex.map(work, [("ztf", r) for _, r in top.iterrows()]):
            log.append(x); print(x, flush=True)
    for _, r in top.iterrows():
        x = work(("asas3", r)); log.append(x); print(x, flush=True)
    pd.DataFrame(log, columns=["source_id", "kind", "status", "bytes"]).to_csv(
        TEAM / "dark_without_orbit_ground_fetch_log.csv", index=False)


if __name__ == "__main__":
    main()
