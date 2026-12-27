# full-frame cutouts from MAST TESScut: cut_get.py TIC RA DEC size sector...
import sys,requests,zipfile,io,time,os
t,ra,de,n=sys.argv[1:5]
for s in map(int,sys.argv[5:]):
    f=f'cut/{t}_{s}.fits'
    if os.path.exists(f):continue
    for k in range(4):
        try:
            r=requests.get('https://mast.stsci.edu/tesscut/api/v0.1/astrocut',params=dict(ra=ra,dec=de,y=n,x=n,sector=s),timeout=500)
            if r.status_code==200 and r.content[:2]==b'PK':
                z=zipfile.ZipFile(io.BytesIO(r.content));m=z.namelist();open(f,'wb').write(z.read(m[0]));print(s,m,os.path.getsize(f),flush=True);break
            print(s,r.status_code,r.text[:200],flush=True)
        except Exception as e:print(s,repr(e)[:200],flush=True)
        time.sleep(8)
