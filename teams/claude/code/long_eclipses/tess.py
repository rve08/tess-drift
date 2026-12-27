"""TESS on dates that come from ASAS-SN alone (asfit.csv). Rule: teams/claude/RULE_check_long_eclipses.md"""
import pandas as pd, numpy as np, requests, json, os, time, io, warnings, concurrent.futures as cf
from astropy.io import fits
warnings.filterwarnings('ignore'); W='/home/claude/tess-drift/bulk/le/'
R=pd.read_csv(W+'asfit.csv',dtype={'g':str,'tic':str,'tic2':str}).set_index('g'); R=R[np.isfinite(R['P'])]
def mast(req):
    for k in range(5):
        try: r=requests.post('https://mast.stsci.edu/api/v0/invoke',data={'request':json.dumps(req)},timeout=90); r.raise_for_status(); return r.json()['data']
        except Exception as e: time.sleep(4*k+3)
    return None
def tid(r):
    for v in (r.tic,r.tic2):
        if isinstance(v,str) and v.replace('.0','').isdigit(): return v.replace('.0','')
def sectors(g):
    t=tid(R.loc[g]); f=W+f'lc/{g}.json'
    if os.path.exists(f): return json.load(open(f))
    if not t: return {}
    d=mast({'service':'Mast.Caom.Filtered','format':'json','params':{'columns':'provenance_name,sequence_number,t_min,t_max,t_exptime,dataURL','filters':[{'paramName':'target_name','values':[t]},{'paramName':'dataproduct_type','values':['timeseries']}]}})
    S={}
    for x in d or []:
        u=x['dataURL'] or ''; p={'SPOC':0,'TESS-SPOC':1,'QLP':2}.get(x['provenance_name'],9)
        if p>2 or not u.endswith('.fits') or 'dvt' in u or 'fast' in u or x['t_exptime']<100: continue
        s=str(int(x['sequence_number']))
        if s not in S or p<S[s][0]: S[s]=(p,u,x['t_min']-56999.5,x['t_max']-56999.5)
    if d is not None: json.dump(S,open(f,'w'))
    return S
def dates(r,a,b,pad):
    n=np.arange(np.floor((a-pad-r['T'])/r.P),np.ceil((b+pad-r['T'])/r.P)+1); c=r['T']+n*r.P; return c[(c>a-pad)&(c<b+pad)]
def get(a):
    g,s,p,u=a; f=W+f'lc/{g}_{s}.npz'
    if os.path.exists(f): return
    for k in range(4):
        try:
            q=requests.get('https://mast.stsci.edu/api/v0.1/Download/file',params={'uri':u},timeout=90); q.raise_for_status(); d=fits.open(io.BytesIO(q.content))[1].data; n=d.columns.names
            y=d['SAP_FLUX'] if 'SAP_FLUX' in n else d[n[1]]; k=(d['QUALITY']==0)&np.isfinite(y)&np.isfinite(d['TIME']) if 'QUALITY' in n else np.isfinite(y)
            if k.sum()<200 and p==2: k=((d['QUALITY']&4096)==0)&np.isfinite(y)&np.isfinite(d['TIME'])
            t=d['TIME'][k].astype(float); y=y[k].astype(float); np.savez(f,t=t,f=y/np.nanmedian(y),p=p); return
        except Exception as e: time.sleep(3)
if __name__=='__main__':
    t0=time.time()
    with cf.ThreadPoolExecutor(5) as ex: Z=dict(zip(R.index,ex.map(sectors,R.index)))
    J=[]; rng=np.random.default_rng(5)
    for g,S in Z.items():
        r=R.loc[g]; hit=[s for s in S if len(dates(r,S[s][2],S[s][3],.5*r.L))]; rest=[s for s in S if s not in hit]; rng.shuffle(rest)
        hit=sorted(hit,key=int); hit=hit if len(hit)<=12 else [hit[i] for i in np.linspace(0,len(hit)-1,12).astype(int)]
        J+=[(g,s,S[s][0],S[s][1]) for s in hit+list(rest[:3])]
    print(len(Z),'stars; without TESS light',sum(not S for S in Z.values()),'; sectors to get',len(J),round(time.time()-t0),flush=True)
    with cf.ThreadPoolExecutor(5) as ex: list(ex.map(get,J))
    print('done',round(time.time()-t0))
