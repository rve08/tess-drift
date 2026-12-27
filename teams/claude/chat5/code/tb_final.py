# Final numbers from the chains with positions
import sys,glob;sys.path.insert(0,'code')
from tb_pos import *
import tb_post
from tb_future import evo,window,ecl,yr
def get(f,burn=.4,di=.3,n=4000,seed=0):
    d=pickle.load(open(f,'rb'));o=d['chain'];o=o[int(len(o)*burn):];P=np.concatenate([x[0] for x in o]);L=np.concatenate([x[1] for x in o]);I=np.concatenate([x[2] for x in o]);w=np.exp(-.5*(P[:,4]/di)**2) if di else np.ones(len(P))
    rng=np.random.default_rng(seed);k=rng.choice(len(P),n,p=w/w.sum());return d,P[k],L[k],I[k],w.sum()**2/(w**2).sum()
def table(f,di=.3):
    d,P,L,I,ne=get(f,di=di);x=tb_post.derive(P,I,d['i0']);t=int(f.split('_')[1]);V=ap.load(SID[t]);pos=ap.Pos(V,floor=d['floor']);S=TBP;A=[]
    for j in range(0,len(P),20):
        q=outer(P[j]);i=q[4] if d['mir']>0 else np.pi-q[4];c,a,O=pos.tied(q[0],q[1],q[2],q[3],i);lin,le=pos.plx(q[0],q[1],q[2],q[3],i);A.append((a[0],lin[2],a[0]/lin[2]/x['pair_orbit_au'][j],O[0]))
    A=np.array(A);print(f,'effective draws %.0f'%ne,'floor %.3f D %.1f'%(d['floor'],d['D']),'mirror' if d['mir']<0 else 'direct')
    for k,v in x.items():
        if k=='i_deg' and d['mir']<0:v=180-v
        print('  %-14s'%k,np.array2string(np.percentile(v,[2.5,16,50,84,97.5]),precision=3,suppress_small=True))
    for k,j in(('light centre mas',0),('parallax',1),('size ratio',2)):print('  %-14s'%k,np.array2string(np.percentile(A[:,j],[2.5,16,50,84,97.5]),precision=3,suppress_small=True))
    print('  third-star share of light if on the pair side: %.2f, if on its own side: %.2f'%(np.median(x['f3'])*(1-np.median(A[:,2])),np.median(x['f3'])*(1+np.median(A[:,2]))));return d,P,I,x
if __name__=='__main__':
    for f in sys.argv[1:]:table(f)
