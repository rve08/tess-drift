import sys;sys.path.insert(0,'code')
from quad1 import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
# half lengths (d) read off the light curves; phases of second eclipses found below
W0={250119205:(.09,.17),140328928:(.15,.12),309025182:(.10,.11),207137124:(.06,.20),439511833:(.10,.19),273919067:(.09,.09)}
def go(t):
    s=Q(t);n=len(s.L);z=np.zeros(n);wA,wB=W0[t];s.K={'A1':['A',0.,wA,2.,np.full(n,.03),z.copy()],'B1':['B',0.,wB,2.,np.full(n,.03),z.copy()]}
    if t==207137124:
        s.K.pop('B1')
        for i,(a,b,T,y,ex) in enumerate(s.L):
            k=np.ones(len(T),bool)
            for c in(1379.15,2118.7,2134.8):k&=abs(T-c)>.35
            if a==29:k&=~(((T>2096)&(T<2101))|(T>2110))
            s.L[i]=(a,b,T[k],y[k],ex)
    tm=np.array([l[2].mean() for l in s.L])
    for rnd in range(3):
        s.tr=[s.trend(i) for i in range(n)]
        for k in [x for x in('A1','B1') if x in s.K]:
            p,ph,w,q,d,off=s.K[k];done=[]
            # start in the sector nearest to T0 and walk outward, following the line through the times found so far
            for i in np.argsort(abs(tm-s.T[p])):
                c=0. if not done else (off[done[0]] if len(done)<2 else np.polyval(np.polyfit(tm[done],off[done],min(1,len(done)-1)),tm[i]));CAT=t in(273919067,439511833,207137124);c=c if not CAT else off[i];c0,v=scan(s,p,0.,w,i,c,(.12 if CAT else .3) if rnd==0 else .06,(k,));off[i]=c0;d[i]=max(v,.002);done.append(i)
            f=np.polyfit(tm,off,1) if not CAT else np.zeros(2);s.P[p]*=1+f[0];s.T[p]+=np.polyval(f,s.T[p]);off-=np.polyval(f,tm)
    # second eclipses: fold the rest
    s.tr=[s.trend(i) for i in range(n)]
    for p in ('A' if t==207137124 else 'AB'):
        P=s.P[p];X=[];Y=[]
        for i,l in enumerate(s.L):X.append(((l[2]-s.T[p]-s.K[p+'1'][5][i])/P)%1);Y.append(l[3]+s.model(i)-s.tr[i])
        X,Y=np.concatenate(X),np.concatenate(Y);m=int(min(P/.02,400));b=(X*m).astype(int);v=np.array([np.median(Y[b==j]) if (b==j).sum()>5 else 0 for j in range(m)]);w=max(3,int(s.K[p+'1'][2]*1.0/P*m)|1);vs=np.convolve(np.r_[v[-w:],v,v[:w]],np.ones(w)/w,'same')[w:-w];c=(np.arange(m)+.5)/m;ok=(c*P>2.2*s.K[p+'1'][2])&((1-c)*P>2.2*s.K[p+'1'][2]);j=np.argmin(np.where(ok,vs,9));print(t,p,'P %.6f second eclipse at phase %.4f depth %.2f%% (scatter %.2f%%)'%(P,c[j],-100*vs[j],100*1.48*np.median(abs(vs-np.median(vs)))));s.K[p+'2']=[p,c[j],s.K[p+'1'][2],2.,np.full(n,max(-vs[j],.001)),s.K[p+'1'][5].copy()]
    for rnd in range(4):
        for k in list(s.K):
            p,ph,w,q,d,off=s.K[k]
            if rnd in(0,2):   # shape from the best sectors
                G=[]
                for i in range(n):
                    r=eclipses(s,k,i,True)
                    if len(r):G+=list(r[(r[:,3]>4*r[:,4])][:, [3,5,6]])
                if len(G)>3:G=np.array(G);s.K[k][2],s.K[k][3]=np.median(G[:,1]),np.median(G[:,2])
            for i in range(n):
                r=eclipses(s,k,i)
                if len(r)==0:d[i]=0 if k[1]=='1' and rnd>0 and False else d[i];s.E.pop((k,i),None) if hasattr(s,'E') else None;continue
                if not hasattr(s,'E'):s.E={}
                m,e,c=rob(r[:,1],r[:,2]);dd,de,_=rob(r[:,3],r[:,4]);off[i]=m;d[i]=max(dd,0.);s.E[k,i]=(m,e,dd,de,c)
        s.tr=[s.trend(i) for i in range(n)]
    s.tm=tm;print(t,'shapes',{k:(round(v[1],4),round(v[2],3),round(v[3],1)) for k,v in s.K.items()})
    for i in range(n):print('  s%d %.0f'%(s.L[i][0],tm[i]),' | '.join('%s %+6.0f+-%3.0f s %.2f%% n%d'%(k,s.E[k,i][0]*86400,s.E[k,i][1]*86400,100*s.E[k,i][2],s.E[k,i][4]) if (k,i) in s.E else k+' -' for k in s.K))
    pickle.dump(s,open(f'out/quad_{t}.pkl','wb'))
if __name__=='__main__':
    for t in map(int,sys.argv[1:]):go(t)
