from e4_search import *
from datetime import datetime
# measured trains, with approximate event timing scatter in days
def fit(i):
 g,pools,ts=prepare(i);t=np.array(events[i]);p=[133.63573,42.95529,143.42,1175.5][i]
 two=i in [0,2];x=g[0] if two else t[1 if i==1 else 0]
 a=np.rint((g-x)/p);b=np.rint((t-(t[0] if two else x))/p)
 use=abs(g-x-a*p)<[1.1,.55,2,.9][i]
 v=np.r_[g[use],t];n=np.r_[a[use],b];A=np.c_[n,np.ones(len(v))]
 if two:A=np.c_[A,np.r_[np.zeros(use.sum()),np.ones(len(t))]]
 err=np.r_[np.full(use.sum(),[.55,.31,.85,.48][i]),np.full(len(t),[.25,.13,.14,.08][i])]
 inv=np.linalg.inv((A.T/err**2)@A);c=inv@((A.T/err**2)@v)
 scale=max(1,np.sum(((v-A@c)/err)**2)/max(1,len(v)-len(c)))
 return c,inv*scale
def gaia(i,x,u):
 r=orb[i];names=['period','eccentricity','t_periastron','arg_periastron'];idx=[10,9,11,6]
 if i==1:idx=[0,3,5,4]
 a=np.array([float(r[k]) for k in names]);s=np.array([float(r[k+'_error']) for k in names])
 n=6 if i==1 else 12;C=np.eye(n);C[np.tril_indices(n,-1)]=np.fromstring(r['correlations'][1:-1],sep=',');C+=np.tril(C,-1).T
 cov=C[np.ix_(idx,idx)]*s*s[:,None]
 rng=np.random.default_rng(7633)
 p,e,tp,w=rng.multivariate_normal(a,cov,30000).T
 v=np.deg2rad(u-w);E=2*np.arctan2(np.sqrt(1-e)*np.sin(v/2),np.sqrt(1+e)*np.cos(v/2))
 tj=936.875+tp+p*(E-e*np.sin(E))/(2*np.pi)
 dt=(x-tj+p/2)%p-p/2
 return np.percentile(dt,[16,50,84])
def save(f,rows):
 with open(f,'w',newline='') as h:
    w=csv.DictWriter(h,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
if __name__=='__main__':
 windows=[];future=[]
 for i in range(4):
    c,V=fit(i);p=c[0];print('fit',i,np.round(c,5),np.round(np.sqrt(np.diag(V)),5))
    g=read(D/f'g{i}.csv');r=orb[i];e=float(r['eccentricity']);w=float(r['arg_periastron'])
    for u in [90,270]:
        main=[90,270,270,90][i];other=(u!=main)
        if other and len(c)==2:
            x=c[1]+((epoch(i,u)-epoch(i,main)+p/2)%p-p/2);mode='geometry only'
        else:x=c[1]+(c[2] if other else 0);mode='measured'
        ph=np.deg2rad(u-w);a=215.032*(3*(p/365.25)**2)**(1/3);b=a*(1-e*e)/(1+e*np.cos(ph))*abs(np.cos(np.deg2rad(float(r['inclination'] or 90))))
        speed=2*np.pi*a/p*(1+e*np.cos(ph))/np.sqrt(1-e*e)
        print(u,'x',round(x,3),'Gaia OC',np.round(gaia(i,x,u),2),'impact speed',np.round([b,speed],2))
        H=[1,.72,1.8,.85][i] if not other else [.65,.72,.56,.85][i]
        for n in range(int((-2200-x)/p)-1,int((4900-x)/p)+2):
            mid=x+n*p
            if len(c)==3:vec=np.array([n,1,int(other)])
            else:vec=np.array([n,1])
            err=np.sqrt(vec@V@vec)
            if mode=='geometry only':err=np.hypot(err,np.std(gaia(i,mid,u))*1.22)
            stamp=Time(2457000+mid,format='jd',scale='tdb').iso[:16] if 4330<mid<4800 else ''
            row=dict(tic=T[i],longitude=u,mode=mode,btjd=round(mid,4),err_d=round(err,4),half_window=H)
            if stamp.startswith('2027'):future.append(dict(row,date_TDB=stamp,planning_halfwidth_d=round(H+2*err,2)))
            hits=[l for l in g if abs(float(l['t'])-mid)<H]
            for band in sorted(set(l['b'] for l in hits)):
                q=[l for l in hits if l['b']==band];best=max(q,key=lambda l:float(l['y']))
                windows.append(dict(row,survey=band,count=len(q),closest_d=round(min(abs(float(l['t'])-mid) for l in q),3),peak_time=round(float(best['t']),4),peak_mag=round(float(best['y']),4),exposures=best['n'],flag='loss' if float(best['y'])>[.045,.025,.055,.09][i] else 'no clear loss'))
        for f in D.glob(f'lc{i}_*.npy'):
            j=int(f.stem.split('_')[1]);t,_,y,z,*_=np.load(f);n=round((np.mean(t)-x)/p);mid=x+n*p
            if min(abs(t-mid))>H:continue
            v=np.array([n,1,int(other)]) if len(c)==3 else np.array([n,1]);err=np.sqrt(v@V@v)
            if mode=='geometry only':err=np.hypot(err,np.std(gaia(i,mid,u))*1.22)
            q=abs(t-mid)<H;sel=(abs(t-mid)>H)&(abs(t-mid)<H+1.6)
            baseline=np.median(z[sel]) if sel.any() else 0
            sm=median_filter(z,max(3,int(.07/np.median(np.diff(t)))//2*2+1));m=np.where(q)[0][np.argmin(sm[q])]
            depth=baseline-sm[m]
            flag='event' if j in [[81],[35,36,62,63],[39,65,100],[88]][i] and mode=='measured' else 'partial or no clear loss'
            if mad(z)>.2:flag='unusable'
            windows.append(dict(tic=T[i],longitude=u,mode=mode,btjd=round(mid,4),err_d=round(err,4),half_window=H,survey='TESS'+str(j),count=sum(q),closest_d=round(min(abs(t-mid)),3),peak_time=round(t[m],4),peak_mag=round(-2.5*np.log10(1-depth),4) if depth<1 and flag!='unusable' else '',exposures='',flag=flag))
 save('e4_windows.csv',windows);save('e4_2027.csv',future)
