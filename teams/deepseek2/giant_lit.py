"""Quick name check for the two candidates (SIMBAD + VSX), allowed non-ASAS-SN data."""
import requests
import time

STARS = {
    "C": (117.097641, -34.384836),
    "W": (106.204469, -7.849172),
}

s = requests.Session()
s.headers.update({"User-Agent": "tess-drift deepseek2 (research; contact none)"})

for tag, (ra, dec) in STARS.items():
    print("=" * 20, tag, ra, dec)
    url = "https://simbad.cds.unistra.fr/simbad/sim-coo"
    try:
        r = s.get(url, params={"Coord": "%.6f %.6f" % (ra, dec), "Radius": 3, "Radius.unit": "arcsec",
                               "output.format": "ASCII"}, timeout=60)
        print("SIMBAD", r.status_code, len(r.text))
        txt = r.text
        # print lines with identifiers / object type
        for line in txt.splitlines():
            if any(k in line for k in ("Identifiers", "Object", "Type", "Other object", "Coordinates")):
                print("  ", line[:300])
        if "No object found" in txt or "*** No" in txt:
            print("  no SIMBAD object within 3 arcsec")
    except Exception as e:
        print("SIMBAD err", e)
    time.sleep(2)

    # VSX via VizieR TAP
    sql = ("SELECT Name, Type, Period, RAJ2000, DEJ2000, max, min, Epoch "
           "FROM \"B/vsx/vsx\" WHERE CONTAINS(POINT('ICRS',RAJ2000,DEJ2000),"
           "CIRCLE('ICRS',%.6f,%.6f,0.02))=1" % (ra, dec))
    try:
        r = s.post("https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync",
                   data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": sql}, timeout=90)
        print("VSX", r.status_code, len(r.text))
        print(r.text[:1500])
    except Exception as e:
        print("VSX err", e)
    time.sleep(2)
