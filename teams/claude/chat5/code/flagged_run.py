import sys,time,json;sys.path.insert(0,'code')
from judge import *
from multiprocessing import Pool
CL=dict(zip(FL.tic,FL['class']));ST=dict(zip(FL.tic,FL.strong));PD=dict(zip(FL.tic,FL.period_d));NT=dict(zip(FL.tic,FL.note))
def job(t):
    try:
        use='ps' if CL[t]=='T' else 'p';r,o,res=judge(t,use,seeds=(1,2),keep=True);r.update({'class':CL[t],'strong':int(ST[t]),'period_d':PD[t]})
        if o is None:return r
        Y,s=yearly(o);r.update(scale_p=round(s[0],3),scale_s=round(s[1],3) if use=='ps' else None)
        for y in Y:
            k=y['year'];ok=y['n'] and y['n_in']>=2 and y['alt']>9
            r.update({f'n{k}':y.get('n_in',0) if y['n'] else 0,f'delay{k}_s':round(y['d'],1) if y['n'] else None,f'err{k}_s':round(y['e'],1) if y['n'] else None,f'good{k}':int(bool(ok)),f't{k}':round(y['t'],1) if y['n'] else None})
        # Gaia RP as a cross-check
        q=star(t,use,'rp')
        if q is not None and len(q['t']):
            for y in yearly(q)[0]:
                if y['n'] and y['n_in']>=2 and y['alt']>9:r[f"rp{y['year']}_s"]=round(y['d'],1);r[f"rperr{y['year']}_s"]=round(y['e'],1)
        for w,nm in(('mid','tess'),('X','both')):
            X=res['W'][w];P=np.percentile(np.exp(X[:,0]),[16,50,84]);e=np.percentile(X[:,1],[16,50,84]);K=np.percentile(np.hypot(X[:,8],X[:,9]),[16,50,84]);r.update({f'Pout_{nm}':round(P[1],1),f'Pout_{nm}_lo':round(P[0],1),f'Pout_{nm}_hi':round(P[2],1),f'e_{nm}':round(e[1],3),f'e_{nm}_lo':round(e[0],3),f'e_{nm}_hi':round(e[2],3),f'K_{nm}':round(K[1],1),f'K_{nm}_lo':round(K[0],1),f'K_{nm}_hi':round(K[2],1)})
        g=np.arange(-140,4000,20.);r['_curves']={m:np.percentile(curves(res[m],g,'mid'),[2.5,16,50,84,97.5],0).round(1).tolist() for m in 'SDW'};r['_both']=np.percentile(curves(res['W'],g),[16,50,84],0).round(1).tolist();r['_grid']=g.tolist();return r
    except Exception as x:return dict(tic=t,cls='error',err=repr(x)[:200])
if __name__=='__main__':
    T=[int(t) for t in FL.tic if t!=32000625];t0=time.time();R=[]
    if os.path.exists('out/flagged_run.json'):R=json.load(open('out/flagged_run.json'));h={r['tic'] for r in R};T=[t for t in T if t not in h]
    with Pool(int(sys.argv[1]) if len(sys.argv)>1 else 1) as p:
        for i,r in enumerate(p.imap_unordered(job,T,chunksize=1)):
            R.append(r)
            if i%5==4:json.dump(R,open('out/flagged_run.json','w'))
            if i%10==0 or r['cls']=='error':print(i,r['tic'],r['cls'],r.get('err',''),round(time.time()-t0),'s',flush=True)
    json.dump(R,open('out/flagged_run.json','w'));print('DONE',len(R),round(time.time()-t0),'s')
