import requests
for u in ["https://simbad.cds.unistra.fr/simbad/sim-tap/sync","https://simbad.u-strasbg.fr/simbad/sim-tap/sync","https://simbad.cds.unistra.fr/simbad/sim-tap","https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync","https://vizier.cds.unistra.fr/viz-bin/asu-tsv"]:
    try:
        r=requests.get(u,timeout=25); print(u, r.status_code, len(r.content), r.text[:80].replace("\n"," "))
    except Exception as e: print(u,"ERR",repr(e)[:120])
