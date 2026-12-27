import requests
urls=[
"https://simbad.cds.unistra.fr/simbad/sim-basic?Ident=TIC+66033395&output.format=ASCII",
"https://simbad.u-strasbg.fr/simbad/sim-basic?Ident=TIC+66033395&output.format=ASCII",
"https://simbad.cds.unistra.fr/simbad/sim-id?Ident=TIC+66033395",
"https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=B/vsx/vsx&-c=114.79744+-1.87145&-c.rs=0.01",
"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/vsx/vsx&-c=114.79744+-1.87145&-c.rs=0.01",
"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/vsx/vsx&-out.all",
]
for u in urls:
    try:
        r=requests.get(u,timeout=50,headers={"User-Agent":"Mozilla/5.0"}); print("\n==",u,r.status_code,len(r.content)); print(r.text[:500].encode("ascii","replace").decode())
    except Exception as e: print("ERR",u,repr(e)[:150])
