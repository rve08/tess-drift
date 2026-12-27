"""43-ds2-a supplementary: Gaia neighbours, 2MASS, ALLWISE, SIMBAD/VSX, ASAS-3, DASCH, arXiv."""
import json, pathlib, time, re
import requests
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "giant_solved"
OUT.mkdir(parents=True, exist_ok=True)
RA, DEC = 117.0976536, -34.3848542
SID = "5593826360487373696"

def tap(url, adql, fmt="json"):
    r = requests.get(url, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": fmt, "QUERY": adql}, timeout=180)
    print("TAP", r.status_code, len(r.content), url.split("/")[2], flush=True)
    if r.status_code != 200:
        print(r.text[:300]); return None
    if fmt == "json":
        j = r.json()
        cols = [m["name"] for m in j.get("metadata", [])]
        return pd.DataFrame(j["data"], columns=cols)
    return r.text

def main():
    res = {}
    # Gaia neighbours within 60 arcsec
    q = ("SELECT source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax,pmra,pmdec,ruwe "
         "FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),"
         f"CIRCLE('ICRS',{RA},{DEC},0.0167)) ORDER BY phot_g_mean_mag")
    d = tap("https://gea.esac.esa.int/tap-server/tap/sync", q)
    if d is not None:
        d["sep_arcsec"] = (((d.ra - RA) * __import__("numpy").cos(__import__("numpy").radians(DEC))) ** 2 +
                           (d.dec - DEC) ** 2) ** 0.5 * 3600
        d.to_csv(TEAM / "giant_solved_neighbours.csv", index=False)
        print(d.to_string())
        res["gaia_neighbours_n"] = len(d)

    # 2MASS and ALLWISE via VizieR TAP
    for name, table, radius in (("2mass", "II/246/out", 0.0015), ("allwise", "II/328/allwise", 0.0015)):
        q = (f"SELECT * FROM \"{table}\" WHERE 1=CONTAINS(POINT('ICRS',ra,dec),"
             f"CIRCLE('ICRS',{RA},{DEC},{radius}))")
        try:
            d = tap("https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync", q)
        except Exception as e:
            print(name, "ERR", repr(e)); d = None
        if d is not None:
            d.to_csv(TEAM / f"giant_solved_{name}.csv", index=False)
            print("---", name, len(d), list(d.columns)[:20])
            print(d.head(3).to_string()[:2000])
            res[name] = len(d)
        time.sleep(1)

    # VSX via VizieR TAP
    try:
        q = ("SELECT * FROM \"B/vsx/vsx\" WHERE 1=CONTAINS(POINT('ICRS',RAJ2000,DEJ2000),"
             f"CIRCLE('ICRS',{RA},{DEC},0.01))")
        d = tap("https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync", q)
        if d is not None:
            d.to_csv(TEAM / "giant_solved_vsx.csv", index=False)
            print("VSX", len(d)); print(d.to_string()[:1500]); res["vsx"] = len(d)
    except Exception as e:
        print("VSX ERR", repr(e))

    # SIMBAD by identifier
    try:
        r = requests.get("https://simbad.cds.unistra.fr/simbad/sim-id",
                         params={"Ident": "TIC 150085705", "output.format": "ASCII"}, timeout=120)
        print("SIMBAD", r.status_code, len(r.content))
        (OUT / "simbad_TIC150085705.txt").write_text(r.text, errors="replace")
        print(r.text[:1500])
        text = r.text
        res["simbad_has_HD"] = bool(re.search(r"HD\s*\d+", text))
    except Exception as e:
        print("SIMBAD ERR", repr(e))

    # arXiv API
    for query in ("all:%22150085705%22", "all:%225593826360487373696%22", "all:%22TIC%20150085705%22"):
        try:
            r = requests.get("https://export.arxiv.org/api/query",
                             params={"search_query": query, "max_results": 20}, timeout=120)
            print("arXiv", query, r.status_code, len(r.content), r.text.count("<entry>"))
            fn = OUT / ("arxiv_" + re.sub(r"[^A-Za-z0-9]+", "_", query)[:80] + ".xml")
            fn.write_bytes(r.content)
            res.setdefault("arxiv", {})[query] = r.text.count("<entry>")
        except Exception as e:
            print("arXiv ERR", repr(e))
        time.sleep(1)

    # ASAS-3 catalog search
    try:
        u = "https://www.astrouw.edu.pl/cgi-asas/asas_cat_input"
        data = dict(source="asas3", coo=f"{RA/15:.6f} {DEC}", equinox="2000", nmin="4", box="30", submit="Search")
        r = requests.post(u, data=data, timeout=120)
        print("ASAS3 cat", r.status_code, len(r.content))
        (OUT / "asas3_catalog.html").write_text(r.text, errors="replace")
        links = re.findall(r'href=["\']?(/cgi-asas/asas_variable/[^"\'>\s]+)', r.text)
        print("ASAS3 links:", links[:20])
        res["asas3_links"] = links[:20]
    except Exception as e:
        print("ASAS3 ERR", repr(e))

    # DASCH querycat
    try:
        body = dict(refcat="apass", ra_deg=RA, dec_deg=DEC, radius_arcsec=30)
        r = requests.post("https://api.starglass.cfa.harvard.edu/public/dasch/dr7/querycat",
                          json=body, headers={"accept": "application/json"}, timeout=300)
        print("DASCH querycat", r.status_code, len(r.content), r.text[:300])
        (OUT / "dasch_querycat.txt").write_text(r.text, errors="replace")
        res["dasch_status"] = r.status_code
    except Exception as e:
        print("DASCH ERR", repr(e))

    (TEAM / "giant_solved_surveys.json").write_text(json.dumps(res, indent=2))
    print("saved", res)

if __name__ == "__main__":
    main()
