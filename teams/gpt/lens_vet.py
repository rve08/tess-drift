from lens_stats import *
from lens_fit import *
from pathlib import Path
V=L/'vet';V.mkdir(exist_ok=True)
def check(r,binning=False):
    tic=r['tic'];s=r['source_id'];p,ep,w=props(s)
    sep=abs((ep[0]-ep[1])/p);sep=min(sep,1-sep);out=[]
    for item in options(r):
        u,sec,tag,fn=item
        for i,col,t,y,c in curves(source(item),sec,tag,True):
            if binning and c<.016:
                n=round(1/48/c);g=np.rint((t-min(t))/c).astype(int)//n
                count=np.bincount(g);ok=count==n
                t,y=[np.bincount(g,weights=a)[ok]/n for a in [t,y]];c*=n
            for j in [0,1]:
                z=estimate(t,y,c,p,ep[j],w[j],sep,True)
                if z is None:err(s,'length vet',f'{sec} {col} eclipse {j} coverage or fit limits')
                else:out.append(dict(zip('sid sec ap col dip t count dt et width ew depth shape scatter sigma lim'.split(),[s,sec,i,col,j,*z])))
    if not out:return
    f=V/(tic+('_30' if binning else '')+'.csv')
    save(f,out)
    a,seq=reduce(r,f)
    print(tic,binning,a['good_seasons'],a['passed'],np.round([a.get(k,0) for k in ['rank','changeA','changeB','changeA2','changeB2']],3))
    if seq:
        save(f.with_suffix('.seasons.csv'),seq)
        for ap in [0,1]:
            for j in [0,1]:
                b=[r for r in seq if r['ap']==ap and r['dip']==j]
                print(ap,j,np.round([z['width'] for z in b],2))
if __name__=='__main__':
    rows=list(csv.DictReader(open(L/'observed.csv')))
    for r in rows:
        if r['tic'] in ['227590969','303874203','11470093']:
            for m in [False,True]:check(r,m)
