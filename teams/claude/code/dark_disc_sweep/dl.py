import pandas as pd, requests, json, os, time, sys, concurrent.futures as cf
W=os.path.dirname(os.path.abspath(__file__))+'/'; B='https://asassn-v3.ifa.hawaii.edu/v3/stars/'
q=pd.read_csv(W+'sample.csv'); q=q[(q.part>=int(sys.argv[1]))&(q.part<=int(sys.argv[2]))]
S=requests.Session()
def one(a):
    g,ra,de=a; g=str(int(g)); f=W+f'as/{g}.csv'
    if os.path.exists(f) and os.path.getsize(f)>300: return 'have'
    e=''
    for i in range(3):
        try:
            j=S.get(B+'cone',params=dict(ra=ra,dec=de,r=12),timeout=60).json(); L=(j.get('rows') or j.get('stars') or j.get('data') or []) if isinstance(j,dict) else j
            if not L: open(W+f'as/{g}.none','w').write('x'); return 'none'
            c=S.get(B+f"{L[0]['star_id']}/lc",params=dict(format='csv',cols='full'),timeout=120); c.raise_for_status()
            import io
            x=pd.read_csv(io.BytesIO(c.content),comment='#'); x=x[(x.quality.astype(str)=='0')&(x.detected.astype(str)=='1')]; x[['bjd','mag','mag_err','camera','band']].to_csv(f,index=False,float_format='%.5f'); return 'ok'
        except Exception as x: e=repr(x)[:100]; time.sleep(3+4*i)
    return 'FAILED '+e
t0=time.time(); n={}
with cf.ThreadPoolExecutor(5) as ex:
    for i,x in enumerate(ex.map(one,q[['source_id','ra','dec']].itertuples(index=False,name=None))):
        n[x[:6]]=n.get(x[:6],0)+1
        if i%100==0: print(i,n,round(time.time()-t0),flush=True)
print('END',len(q),n,round(time.time()-t0))
