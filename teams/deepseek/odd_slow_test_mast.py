import sys, time
sys.path.insert(0, r"teams/deepseek/.venv/Lib/site-packages")
from astropy.coordinates import SkyCoord
import astropy.units as u
from astroquery.mast import Catalogs
import requests, json

row = (85.098098904477, -43.6510550033493)
t0=time.time()
try:
    t = Catalogs.query_region(SkyCoord(*row, unit="deg"), radius=0.006*u.deg, catalog="TIC")
    print("query_region OK", len(t), t["ID"][:3], round(time.time()-t0,1))
except Exception as e:
    print("query_region FAIL", repr(e)[:300], round(time.time()-t0,1))

# direct CAOM cone
req={"service":"Mast.Caom.Cone","format":"json","pagesize":10,"params":{"ra":row[0],"dec":row[1],"radius":0.01}}
t0=time.time()
try:
    r=requests.post("https://mast.stsci.edu/api/v0/invoke", data={"request":json.dumps(req)}, timeout=120)
    j=r.json(); print("caom cone", r.status_code, len(j.get("data",[])), round(time.time()-t0,1)); print(j.get("data",[])[:1])
except Exception as e:
    print("caom cone FAIL", repr(e)[:300])

# direct TIC filtered
req={"service":"Mast.Catalogs.Filtered.Tic","format":"json","pagesize":10,
     "params":{"columns":"ID,ra,dec,Tmag,dstArcSec,Teff,logg,rad,mass",
               "filters":[{"paramName":"ra","values":[{"min":row[0]-0.006,"max":row[0]+0.006}]},
                          {"paramName":"dec","values":[{"min":row[1]-0.006,"max":row[1]+0.006}]}]}}
t0=time.time()
try:
    r=requests.post("https://mast.stsci.edu/api/v0/invoke", data={"request":json.dumps(req)}, timeout=120)
    print("tic filtered", r.status_code, r.text[:500], round(time.time()-t0,1))
except Exception as e:
    print("tic filtered FAIL", repr(e)[:300])
