import io,zipfile,requests,pathlib,time,numpy as np
from astropy.io import fits
out=pathlib.Path("cache/odd_eclipses/seven_dips/cut")
tasks=[(176615103,87.54028,-0.61168,33),(176615103,87.54028,-0.61168,98),(430002604,323.64904,58.86047,57),(430002604,323.64904,58.86047,16)]
for tic,ra,dec,sec in tasks:
 dest=out/f"{tic}_s{sec:04d}.fits"
 if dest.exists() and dest.stat().st_size>10000: print("exists",dest.name); continue
 for k in range(3):
  try:
   r=requests.get("https://mast.stsci.edu/tesscut/api/v0.1/astrocut",params={"ra":ra,"dec":dec,"x":15,"y":15,"units":"px","sector":sec},timeout=600)
   if r.status_code!=200 or r.content[:2]!=b"PK": raise RuntimeError(r.text[:100])
   z=zipfile.ZipFile(io.BytesIO(r.content)); n=[n for n in z.namelist() if n.endswith(".fits")][0]; dest.write_bytes(z.read(n))
   d=fits.open(dest)[1].data; print(dest.name,len(d),round(float(d['TIME'].min()),2),round(float(d['TIME'].max()),2));
   break
  except Exception as e: print("retry",tic,sec,repr(e)[:100]); time.sleep(4)
