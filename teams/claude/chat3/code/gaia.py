"""Same test with Gaia DR4 brightness: G, BP, RP per transit, BJD TDB. Same model as asassn.py; one season block because there are only 82 transits."""
from asassn import *
R=[r for r in csv.DictReader(l for l in open('../raw/gaia_phot.csv') if l[0]!='#')]
def gdata(bands=('g','bp','rp'),hide=55):
    T=[];m=[];b=[];v=[];er=[]
    for i,r in enumerate(R):
        for B in bands:
            if r[B+'_mag'] and (int(r['q_'+B])&hide)==0:
                T.append(float(r['bjd_tdb_'+B])-2457000);m.append(float(r[B+'_mag']));b.append(B);v.append(i);er.append(float(r[B+'_mag_err']))
    return tuple(map(np.array,(T,m,b,v,er)))
class G(Fit):
    def __init__(s,bands=('g','bp','rp'),harm=2,model=J,nblock=1):
        T,m,b,v,er=gdata(bands);o=np.argsort(T,kind='stable');T,m,b,v,er=[a[o] for a in(T,m,b,v,er)]
        bl=np.minimum(((T-T.min())/np.ptp(T)*nblock).astype(int),nblock-1)
        Fit.__init__(s,(T,m,b,b,bl),model=model,harm=harm)
        u,s.visit=np.unique(v,return_inverse=True);s.er=er
if __name__=='__main__':
    T,m,b,v,er=gdata();print('usable',{B:int((b==B).sum()) for B in('g','bp','rp')},'span %.0f..%.0f'%(T.min(),T.max()))
    for bands in(('g','bp','rp'),('bp','rp'),('g',),('bp',),('rp',)):
        for harm,nb in((2,1),(2,3)):
            F=G(bands,harm,nblock=nb);one=np.ones(len(F.T))[:,None]
            C=np.hstack([one,(F.w*~F.gap)[:,None],(F.w*F.gap)[:,None]])
            if F.base.shape[1]+2*F.B.shape[1]+3>.6*len(F.T):continue
            F.setnoise(C);x=F.solve(C);bo=F.boot(C,200,x0=x);bo=bo[np.all(np.abs(bo)<5000,1)]
            C1=np.hstack([one,F.w[:,None]]);x1=F.solve(C1);b1=F.boot(C1,200,x0=x1)
            sd=lambda a:.5*(np.percentile(a,84,0)-np.percentile(a,16,0))
            print(bands,'blocks',nb,'n',len(F.T),'scatter',{c:round(float(F.sig[F.cam==c][0]),4) for c in sorted(set(F.cam))},'| c %.0f+-%.0f k_out %.2f+-%.2f k_gap %.2f+-%.2f | k_all %.2f+-%.2f'%(x[0],sd(bo)[0],x[1],sd(bo)[1],x[2],sd(bo)[2],x1[1],sd(b1)[1]),'depths',np.round(F.depth,2).tolist())
