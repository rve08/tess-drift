# third search: physical model for every pair, see RULE_depth_changes.md
import sys,time,json;sys.path.insert(0,'code')
from tiltfit import *
from fine_search import slope_p
from multiprocessing import Pool
def job(t):
    t0=time.time()
    try:
        F=Fit(t);a=F.fit('none');r=dict(tic=t,P=F.P,n=a['n'],chi0=a['chi']);p=dict(zip(F.names('none')[0],a['x']));r.update({k:float(v) for k,v in p.items()});r['nS']=len(F.S)
        r['sec']=F.persector(a);C={}
        for ty,sc_,t_,v_,e_,A_,n_ in r['sec']:C.setdefault(sc_,[]).append((t_,v_,e_))
        X=np.array([(np.mean([q[0] for q in C[k]]),sum(q[1]/q[2]**2 for q in C[k])/sum(1/q[2]**2 for q in C[k]),1/np.sqrt(sum(1/q[2]**2 for q in C[k]))) for k in sorted(C) if all(np.isfinite(q[2]) and q[2]>0 for q in C[k])])
        r['p_quick']=slope_p(X[:,0],X[:,1],X[:,2],2000,1)[0] if len(X)>=6 else 1.
        # the five rival explanations are only needed where the tilt has a trend or one geometry does not fit
        if len(F.S)>1 and (r['p_quick']<=.02 or a['chi']/a['n']>=3):
            for m in('tilt','light','turn','J','size'):r['chi_'+m]=F.fit(m,a['x'])['chi']
            b=F.fit('tilt',a['x']);r['season_tilt']=[0.]+[float(-np.degrees(x)/np.sqrt(1-p['ci']**2)) for x in b['x'][10:]];r['season_t']=[float(F.ts[q]) for q in F.S]
        r['sectime']=time.time()-t0;return r
    except Exception as e:return dict(tic=t,err=repr(e)[:120])
if __name__=='__main__':
    W=pd.read_csv('out/width.csv');c=W.groupby(['tic','type']).agg(n=('t','size'),a=('t','min'),b=('t','max')).reset_index();c=c[(c.n>=8)&(c.b-c.a>=700)];z=c.groupby('tic').size();T=[int(t) for t in z[z==2].index];fl=set(FL.tic);T.sort(key=lambda t:(t not in fl,t))
    if len(sys.argv)>1:T=[int(x) for x in sys.argv[1:]]
    t0=time.time();R=[]
    if len(sys.argv)<2 and os.path.exists('out/tilt_all.json'):
        R=json.load(open('out/tilt_all.json'));h={r['tic'] for r in R};T=[t for t in T if t not in h]
    print(len(T),'pairs to do,',len(R),'done before',flush=True)
    with Pool(2) as p:
        for i,r in enumerate(p.imap_unordered(job,T,chunksize=1)):
            R.append(r)
            if i%20==0 or 'err' in r:print(i,r['tic'],r.get('err',''),round(time.time()-t0),'s',flush=True)
            if i%5==0:json.dump(R,open('out/tilt_all.json' if len(sys.argv)<2 else 'out/tilt_some.json','w'))
    json.dump(R,open('out/tilt_all.json' if len(sys.argv)<2 else 'out/tilt_some.json','w'));print('DONE',len(R),round(time.time()-t0),'s')
