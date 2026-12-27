import pathlib, time, requests
OUT=pathlib.Path(__file__).resolve().parent/'cache'/'contact_weight'/'ground'
RA,DEC=86.38077004716996,58.989389265345146
url='https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves'
dest=OUT/'ztf_lightcurve.csv'
if dest.exists() and dest.stat().st_size>1000: print('cached'); raise SystemExit
params={'POS':f'CIRCLE {RA} {DEC} 0.00014','FORMAT':'CSV'}
t=time.time()
try:
    r=requests.get(url,params=params,timeout=(30,300),headers={'User-Agent':'tess-drift-deepseek2/1.0 (research)'})
    print('status',r.status_code,len(r.content),round(time.time()-t,1),r.text[:160].replace('\n',' | '),flush=True)
    if r.status_code==200 and len(r.content)>1000: dest.write_bytes(r.content)
except Exception as e: print(type(e).__name__,str(e)[:220],flush=True)
