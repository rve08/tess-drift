import requests, os, time
sid=427087807010098048
out='cache/disc_spectra/gaia/%d_EPOCH_PHOTOMETRY.csv'%sid
if not os.path.exists(out):
    u='https://gea.esac.esa.int/data-server/data'
    r=requests.get(u,params=dict(ID=str(sid),RELEASE='Gaia DR4',RETRIEVAL_TYPE='EPOCH_PHOTOMETRY',FORMAT='csv'),timeout=(30,180))
    print(r.status_code,len(r.content),r.headers.get('content-type'))
    if r.status_code==200: open(out,'wb').write(r.content)
    else: print(r.text[:500])
print('exists',os.path.exists(out),os.path.getsize(out) if os.path.exists(out) else 0)
