# Control: eclipse times of star A with velocities of star B (never the same star). Everything else identical to joint_all.py.
import sys,json,csv,numpy as np;sys.path.insert(0,'claude');import joint_all as ja,rvs_search as rs
from multiprocessing import Pool
R=json.load(open('data/joint_all.json'));OK=[r['tic'] for r in R if 'P' in r]
real=rs.load
def run(pair):
    a,b=pair
    old=dict(ja.TM);d=real(b);P=rs.P0[b]
    class S(ja.Star):pass
    rs.load=lambda t:d;keep=rs.P0[a];rs.P0[a]=P
    try:
        o=ja.analyse(a);o['rv_of']=b
    except Exception as x:o=dict(tic=a,rv_of=b,note=repr(x)[:80])
    finally:rs.load=real;rs.P0[a]=keep
    return o
def physical(r):
    """allowed masses: pair and third star each below 20 suns (times sin^3 i) if Gaia sees the third star"""
    if r['ratio']>=0:return True
    q=-r['ratio'];mc=r['fm']*(1+q)**2;return mc<20 and q*mc<20 and q<8
if __name__=='__main__':
    n=int(sys.argv[1]);rng=np.random.default_rng(5);J=[]
    for k in range(n):
        while True:
            p=rng.permutation(len(OK))
            if (p!=np.arange(len(OK))).all():break
        J+=[(OK[i],OK[j]) for i,j in enumerate(p)]
    with Pool(2) as p:C=p.map(run,J,chunksize=2)
    json.dump(C,open('data/joint_control.json','w'),default=float);C=[c for c in C if 'P' in c]
    ag=[c for c in C if c['agree']];ph=[c for c in ag if physical(c)];t=[c for c in C if c['dBIC_t']>20 and c['dBIC_v']>10]
    print('scrambled pairs',len(C),'| pass rule',len(ag),'| pass rule and masses possible',len(ph),'| both data sets show a wave',len(t))
    rr=[r for r in R if 'P' in r];a2=[r for r in rr if r['agree']];print('real stars',len(rr),'| pass',len(a2),'| pass and masses possible',sum(physical(r) for r in a2),[r['tic'] for r in a2 if not physical(r)])
    for c in ag:print(' ',c['tic'],'+',c['rv_of'],'P %.0f e %.2f ratio %.2f+-%.2f cost %.1f dBIC %.0f %.0f'%(c['P'],c['e'],c['ratio'],c['sratio'],c['cost'],c['dBIC_t'],c['dBIC_v']),physical(c))
