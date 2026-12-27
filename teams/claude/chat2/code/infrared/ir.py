
import csv,json,os,glob,numpy as np
D='/home/claude/rv/wise/';CL=dict(vela=(2457533.39,583.64),cas=(2457619.90,240.452))
g=lambda x:float(x) if x not in('',None,'null') else np.nan
def rows(f): return list(csv.DictReader(open(f))) if os.path.exists(f) else []
def exps(R,b):
    """good single exposures of band b (1 or 2): mjd, mag, err, ra, dec"""
    o=[];why={}
    for r in R:
        t=[('no value',np.isfinite(g(r[f'w{b}mpro'])) and np.isfinite(g(r[f'w{b}sigmpro']))),('frame',g(r['qual_frame'])>0),('image',g(r['qi_fact'])>=.5),('saa',g(r['saa_sep'])>0),('moon',(r['moon_masked'] or '00')[b-1]=='0'),('artefact',r['cc_flags'][b-1]=='0'),('nb',g(r['nb'])==1),('chi',g(r[f'w{b}rchi2'])<5)]
        bad=[n for n,k in t if not k]
        if bad: why[bad[0]]=why.get(bad[0],0)+1;continue
        o.append((g(r['mjd']),g(r[f'w{b}mpro']),g(r[f'w{b}sigmpro']),g(r['ra']),g(r['dec'])))
    return np.array(sorted(o)).reshape(-1,5),why
def visits(E,n0=5):
    if not len(E): return np.zeros((0,4))
    k=np.split(np.arange(len(E)),np.where(np.diff(E[:,0])>10)[0]+1);return np.array([(E[i,0].mean(),np.median(E[i,1]),max(np.std(E[i,1],ddof=1),np.median(E[i,2]))/np.sqrt(len(i)),len(i)) for i in k if len(i)>=n0])
def phase(n,mjd):
    T,P=CL[n];return ((mjd+2400000.5-T+P/2)%P)-P/2
def target(n): return sum([rows(D+f'T_{n}_{t}.csv') for t in('allsky_4band_p1bs_psd','allsky_3band_p1bs_psd','allsky_2band_p1bs_psd','neowiser_p1bs_psd')],[])
def where(n,x):
    if n=='vela': return 'IN' if abs(x)<=10 else 'edge' if abs(x)<=17 else 'out'
    p=(x/CL[n][1])%1;return 'NARROW' if abs(x)<=3.5 else 'near' if abs(x)<=7 else 'wide' if .12<=p<=.46 else 'out'
