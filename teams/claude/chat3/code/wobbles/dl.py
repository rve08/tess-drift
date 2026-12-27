import json,urllib.request,urllib.parse,os,sys
from concurrent.futures import ThreadPoolExecutor
def q(tic):
    p=dict(service='Mast.Caom.Filtered',format='json',pagesize=2000,page=1,params=dict(columns='obs_id,sequence_number,t_exptime,provenance_name,dataURL',filters=[dict(paramName='target_name',values=[tic]),dict(paramName='obs_collection',values=['TESS']),dict(paramName='dataproduct_type',values=['timeseries'])]))
    for k in range(4):
        try:d=json.load(urllib.request.urlopen(urllib.request.Request('https://mast.stsci.edu/api/v0/invoke',data=urllib.parse.urlencode({'request':json.dumps(p)}).encode()),timeout=120))['data'];break
        except Exception as x:print(tic,'query retry',repr(x)[:80])
    return [r for r in d if r['provenance_name']=='SPOC' and str(r['dataURL']).endswith('_lc.fits') and abs(r['t_exptime']-120)<1]
def get(a):
    tic,r=a;f=f"lc/{tic}/"+r['dataURL'].split('/')[-1]
    if os.path.exists(f) and os.path.getsize(f)>1e5:return 0
    for k in range(4):
        try:urllib.request.urlretrieve('https://mast.stsci.edu/api/v0.1/Download/file?uri='+r['dataURL'],f+'.part');os.rename(f+'.part',f);return 0
        except Exception as x:err=repr(x)[:80]
    return (f,err)
jobs=[]
for tic in sys.argv[1:]:
    os.makedirs('lc/'+tic,exist_ok=True);R=q(tic);print(tic,len(R),'sectors',sorted(r['sequence_number'] for r in R),flush=True);jobs+=[(tic,r) for r in R]
with ThreadPoolExecutor(4) as ex:bad=[x for x in ex.map(get,jobs) if x]
print('files',len(jobs),'failed',bad)
