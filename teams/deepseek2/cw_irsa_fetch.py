import pathlib, requests, time
OUT=pathlib.Path(__file__).resolve().parent/'cache'/'contact_weight'
RA,DEC=86.38077004716996,58.989389265345146
url='https://irsa.ipac.caltech.edu/TAP/sync'
for tab in ['twomass_psc','allwise_p3as_psd']:
    sql=(f"SELECT * FROM {tab} WHERE CONTAINS(POINT('ICRS',ra,dec),"
         f"CIRCLE('ICRS',{RA},{DEC},0.004))=1")
    dest=OUT/(tab+'_irsa.csv')
    if dest.exists() and dest.stat().st_size>30:
        print(tab,'cached'); continue
    t=time.time()
    try:
        r=requests.get(url,params={'QUERY':sql,'FORMAT':'csv'},timeout=(15,40))
        print(tab,r.status_code,len(r.content),round(time.time()-t,1),r.text[:200].replace('\n',' | '),flush=True)
        if r.status_code==200 and len(r.content)>30: dest.write_bytes(r.content)
    except Exception as e: print(tab,'ERR',repr(e),flush=True)
