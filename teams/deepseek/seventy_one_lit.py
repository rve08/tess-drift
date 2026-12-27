"""Literature cross-match for the 71 turning stars (56-ds-b step 3).

Downloads the small apsidal-motion catalogues that VizieR exposes and matches
them by position (10 arcsec) or, where no coordinates exist, by period.
Also cross-checks against Claude1's independent 318-pair turning table.
"""
from __future__ import annotations
import io, pathlib, re
import numpy as np, pandas as pd, requests

TEAM = pathlib.Path(__file__).resolve().parent
V = TEAM / "cache" / "turners_lit" / "vizier"
V.mkdir(parents=True, exist_ok=True)
BASE = "https://vizier.idia.ac.za/viz-bin/asu-tsv"

CATS = [
    ("claret2021", "J/A+A/654/A17/stars"),
    ("baroch2021", "J/A+A/649/A64/stars"),
    ("zasche2012", "J/AcA/62/97/stars"),
    ("zasche2014", "J/A+A/572/A71/stars"),
    ("zasche2020", "J/A+A/640/A33/stars"),
    ("hong2016", "J/MNRAS/460/650/stars"),
    ("petrova1999", "J/AJ/117/587/table1"),
]


def fetch(name, src):
    p = V / f"{name}.tsv"
    if p.exists() and p.stat().st_size > 100:
        return p
    r = requests.get(BASE, params={"-source": src, "-out.max": "999999"}, timeout=180)
    p.write_bytes(r.content)
    print(name, r.status_code, len(r.content), flush=True)
    return p


def parse_tsv(p):
    lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    hi = None
    for i, l in enumerate(lines):
        if l and not l.startswith("#") and not l.startswith("---") and "\t" in l:
            hi = i
            break
    if hi is None:
        return pd.DataFrame()
    # the line before hi is the units line; skip it
    hdr = lines[hi].split("\t")
    rows = []
    for l in lines[hi + 2:]:
        if not l.strip() or l.startswith("#"):
            continue
        rows.append(l.split("\t"))
    d = pd.DataFrame([r[:len(hdr)] + [None] * (len(hdr) - len(r)) for r in rows],
                     columns=[h.strip() for h in hdr])
    return d


def hms_to_deg(s):
    try:
        a, b, c = [float(x) for x in re.split(r"[:\s]+", str(s).strip())[:3]]
        return (a + b / 60.0 + c / 3600.0) * 15.0
    except Exception:
        return np.nan


def dms_to_deg(s):
    try:
        t = re.split(r"[:\s]+", str(s).strip())
        a, b, c = abs(float(t[0])), float(t[1]), float(t[2])
        v = a + b / 60.0 + c / 3600.0
        return -v if str(s).strip().startswith("-") else v
    except Exception:
        return np.nan


def sep_arcsec(ra1, dec1, ra2, dec2):
    c = np.cos(np.radians(0.5 * (dec1 + dec2)))
    return 3600.0 * np.hypot((ra1 - ra2) * c, dec1 - dec2)


def main():
    t = pd.read_csv(TEAM / "turning_orbits.csv")
    tt = t[t.turns == True].copy().reset_index(drop=True)
    matches = []
    period_coincidences = []
    for name, src in CATS:
        try:
            p = fetch(name, src)
            d = parse_tsv(p)
        except Exception as e:
            print("ERR", name, e, flush=True); continue
        if not len(d):
            print(name, "empty"); continue
        # identify coordinate columns
        racol = next((c for c in ["RAJ2000", "_RA", "RA"] if c in d.columns), None)
        decol = next((c for c in ["DEJ2000", "_DE", "DE", "DEC"] if c in d.columns), None)
        n = 0
        if racol and decol:
            def is_sexa(v):
                s = str(v).strip()
                return (":" in s) or (" " in s.strip("-+"))
            ra = d[racol].map(hms_to_deg if is_sexa(d[racol].iloc[0]) else lambda x: pd.to_numeric(x, errors="coerce"))
            de = d[decol].map(dms_to_deg if is_sexa(d[decol].iloc[0]) else lambda x: pd.to_numeric(x, errors="coerce"))
            for i, r in tt.iterrows():
                s = sep_arcsec(r.ra, r.dec, ra.values, de.values)
                j = int(np.nanargmin(s)) if np.isfinite(s).any() else -1
                if j >= 0 and s[j] < 10.0:
                    m = dict(cat=name, tic=int(r.tic), P_d=float(r.P_d), turn=float(r.turn_deg_yr),
                             sep_arcsec=float(s[j]), cat_period=str(d.iloc[j].get("Per", "")),
                             cat_rate=str(d.iloc[j].get("dome", "")),
                             cat_name=str(d.iloc[j].get("Name", d.iloc[j].get("Star", ""))))
                    matches.append(m); n += 1
        elif "Per" in d.columns:
            perf = pd.to_numeric(d.Per, errors="coerce").values
            for i, r in tt.iterrows():
                drel = np.abs(perf / r.P_d - 1.0)
                j = int(np.nanargmin(drel)) if np.isfinite(drel).any() else -1
                if j >= 0 and drel[j] < 5e-3:
                    period_coincidences.append(dict(
                        cat=name, tic=int(r.tic), P_d=float(r.P_d),
                        turn=float(r.turn_deg_yr), sep_arcsec=np.nan,
                        cat_period=str(d.iloc[j].get("Per", "")),
                        cat_rate=str(d.iloc[j].get("dome", "")),
                        cat_name=str(d.iloc[j].get("Name", ""))))
        print(name, "rows", len(d), "matches", n, flush=True)
    mm = pd.DataFrame(matches)
    mm.to_csv(TEAM / "seventy_one_lit_matches.csv", index=False)
    pc = pd.DataFrame(period_coincidences)
    pc.to_csv(TEAM / "seventy_one_petrova_period_coincidences.csv", index=False)
    if len(mm):
        print(mm.to_string(index=False))
    print("position matches", len(mm), "period-only coincidences (not identifications)",
          len(pc))

    # Claude1's independent turning table
    c = pd.read_csv(TEAM.parent / "claude" / "turning_orbits.csv")
    c = c.rename(columns={"tic": "tic"})
    m = tt.merge(c, on="tic", how="inner", suffixes=("_ds", "_cl"))
    m = m[m["turn_deg_yr"].notna() & m["turning_deg_per_yr"].notna()]
    m["diff_sigma"] = (m.turn_deg_yr.abs() - m.turning_deg_per_yr.abs()) / np.hypot(m.turn_err_deg_yr, m.turning_err)
    m["ratio_cl_ds"] = m.turning_deg_per_yr.abs() / m.turn_deg_yr.abs()
    m.to_csv(TEAM / "seventy_one_vs_claude.csv", index=False)
    print("\nClaude overlap", len(m), "of 71")
    print("agree within 3 sigma:", int((m.diff_sigma.abs() <= 3).sum()),
          "median ratio", float(m.ratio_cl_ds.median()),
          "ratio 10-90%", np.round(m.ratio_cl_ds.quantile([.1, .9]).values, 2))
    print(m[["tic", "P_d", "turn_deg_yr", "turn_err_deg_yr", "turning_deg_per_yr",
             "turning_err", "diff_sigma", "ratio_cl_ds"]].sort_values("diff_sigma", key=abs,
             ascending=False).head(10).to_string(index=False))


if __name__ == "__main__":
    main()
