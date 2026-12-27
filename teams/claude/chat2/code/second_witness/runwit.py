import sys,time;sys.path.insert(0,'/home/claude/rv/w2')
import wit;from wit import *
from concurrent.futures import ProcessPoolExecutor
R=json.load(open(W2+'orbits.json'))
def go(a):
    t,w=a
    try: return a,star(SB[t],R,w)
    except Exception as e:
        import traceback;return a,dict(tic=t,fail=traceback.format_exc()[-500:])
def wrongs(a):
    t,w,other=a
    try:
        r=dict(R[t]);o=R[other];x=dict(p=o['p'],cov=o['cov'],K=o['K'],kind='speeds+positions');return a,star(SB[t],{t:x},w)
    except Exception as e: return a,dict(tic=t,fail=repr(e)[:200])
def say(o):
    if 'alone' not in o: print(o['tic'],o.get('why') or o.get('fail'),flush=True);return
    a,f=o['alone'],o['fixed'];b=o.get('both',{});print(o['tic'],o['verdict'],'n %d sc %.2f pieces %d'%(o['n'],o['scatter'],a['pieces']),'| modern size %.0f | alone: gain %.1f A %.0f+-%.0f better %.3f gof %.3f (centre A %.0f+-%.0f)'%(o['A'],a['gain'],a['A'],a['sA'],a['better'],a['gof'],a['A0'],a['sA0']),'| expect %.0f, modern size - no wave %.1f'%(f['expect'],f['fix']-f['nowave']),'| both: price %.0f of %d gof %.4f cheaper %s of %s'%(b['price'],b['n_old'],b['gof'],b.get('cheaper') is not None and round(b['cheaper'],3),b['n_inv']) if b else '',flush=True)
A3=lambda:json.load(open(W2+'res_a3.json'));SN=lambda:json.load(open(W2+'res_sn.json'))
def rep(t):
    """repaired test 2"""
    try:
        o=A3()[t];r=R[t];q=orbit(r);return t,both2([np.array(x) for x in o['M']],np.array(o['Y']),q,cloud(r),o['A'],43200*o['P'])
    except Exception as e: return t,dict(fail=repr(e)[:200])
def allclocks(t):
    try:
        r=R[t];q=orbit(r);a=A3().get(t,{});b=SN().get(t,{});m=a if 'M' in a else b;M_=[np.array(x) for x in m['M']];P=m['P'];T={}
        sets=[tuple(M_)];names=['modern']
        f=lambda Y:(Y[:,0],Y[:,1],Y[:,2],0*Y[:,0])
        if 'Y' in b and len(b['Y'])>=5:
            Y=np.array(b['Y']);d=np.median(Y[:,1])-np.median(M_[1]);Y[:,1]-=np.round(d/(43200*P))*43200*P;sets.append(f(Y));names.append('ASAS-SN')
        out=dict(tic=t,modern=[full(sets,q,m['A'],qd,wv) for qd in(False,True) for wv in(False,True)])
        if 'Y' in a:
            Y0=np.array(a['Y']);bk=None
            for k in range(-3,4):
                Y=Y0.copy();Y[:,1]+=k*43200*P;x=full(sets+[f(Y)],q,m['A'],True,True)
                if bk is None or x['chi2']<bk[0]: bk=(x['chi2'],k)
            Y=Y0.copy();Y[:,1]+=bk[1]*43200*P;S_=sets+[f(Y)];out['all']=[full(S_,q,m['A'],qd,wv) for qd in(False,True) for wv in(False,True)];out['k']=bk[1];sets=S_;names.append('ASAS-3')
        for g in('modern','all'):
            for x in out.get(g,[]): x['r']=np.asarray(x['r']).tolist()
        out['sets']=[[np.asarray(x).tolist() for x in s] for s in sets];out['names']=names;return t,out
    except Exception as e:
        import traceback;return t,dict(fail=traceback.format_exc()[-600:])
def wrong1(a):
    """test 1 with another star's orbit; the pieces stay as measured"""
    t,w,other=a
    try:
        o=(A3() if w=='a3' else SN())[t];r=R[other];q=orbit(r);S_=-r['K']*q[0]*86400/tau/299792.458;m=r.get('A') or .7*S_;x=alone(np.array(o['Y']),q,cloud(r),S_,n=1000);return a,dict(t=t,other=other,gain=x['gain'],better=x['better'],ratio=x['A']/m)
    except Exception as e: return a,dict(fail=repr(e)[:150])
