# the sieve of RULE_laps_nobody_has.md on the times made by nob.py
import glob,pickle,numpy as np
from scipy.stats import chi2,norm
def sig(c,n):return float(norm.isf(chi2.sf(c,n)/2)) if n>0 and chi2.sf(c,n)>1e-300 else (37. if n>0 else 0.)
def seas(S,e,floor=60.,rel=.10):
    """season means of one eclipse kind: time, value s, error s, depth"""
    o=[]
    for g in S['sea']:
        i=[k for k in g if np.isfinite(e[k,0]) and e[k,2]>4*e[k,3] and e[k,1]*86400<400]
        if not i:continue
        v,s=e[i,0]*86400,np.maximum(e[i,1]*86400,1);w=1/s**2;m=(w*v).sum()/w.sum();sc=np.sqrt((w*(v-m)**2).sum()/w.sum()/max(len(i)-1,1)) if len(i)>1 else 0
        o.append((np.mean([S['tm'][k] for k in i]),m,max(np.sqrt(1/w.sum()),sc,floor),np.mean(e[i,2]),len(i)))
    return np.array(o).reshape(-1,5)
def line(x,v,s):
    A=np.c_[np.ones(len(x)),(x-x.mean())/1000]/s[:,None];p=np.linalg.lstsq(A,v/s,rcond=None)[0];r=v-A*s[:,None]@p;return r,((r/s)**2).sum()
def judge(S):
    o={'tic':S['t'],'pass':[]};R={}
    for k in(0,1):
        m=seas(S,S['E'][k,0]);o[f'n{k}']=len(m)
        d2=seas(S,S['E'][k,1]) if (k,1) in S['E'] else np.zeros((0,5))
        if len(m)>=3:
            r,c=line(m[:,0],m[:,1],m[:,2]);R[k]=(m[:,0],r,m[:,2]);o[f'sig{k}']=sig(c,len(m)-2);o[f'amp{k}']=abs(r).max();agree=None
            j=[(a,b) for a,x in enumerate(m[:,0]) for b,y in enumerate(d2[:,0]) if abs(x-y)<30]
            if len(j)>=3:
                a,b=np.array(j).T;df=d2[b,1]-m[a,1];es=np.hypot(d2[b,2],m[a,2]);rr,cc=line(m[a,0],df,es);agree=sig(cc,len(a)-2)<4;w=1/es**2;mu=(w*df).sum()/w.sum();cs=(w*(df-mu)**2).sum();o[f'slide{k}']=sig(cs,len(a)-1);o[f'range{k}']=np.ptp(df)
                if o[f'slide{k}']>6 and np.ptp(df)>300:o['pass'].append('b'+'AB'[k])
            o[f'agree{k}']=agree
            if o[f'sig{k}']>6 and o[f'amp{k}']>150 and agree is not False:o['pass'].append('a'+'AB'[k])
    if len(R)==2:
        j=[(a,b) for a,x in enumerate(R[0][0]) for b,y in enumerate(R[1][0]) if abs(x-y)<30]
        if len(j)>=4:
            a,b=np.array(j).T;c=np.corrcoef(R[0][1][a],R[1][1][b])[0,1];o['corr']=c
            if c<-.8 and min(o['sig0'],o['sig1'])>3:o['pass'].append('c')
    return o
def all_(d='nob/fit'):return {int(f.split('/')[-1][:-4]):pickle.load(open(f,'rb')) for f in glob.glob(d+'/*.pkl')}
