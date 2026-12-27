# Files for the other chats: flagged stars, folded eclipse shapes with reference clocks, eclipse depth per sector. From my local 120 s light curves.
import sys,csv,json,pickle,os,time,warnings,numpy as np;warnings.filterwarnings('ignore');sys.path.insert(0,'claude');import pipeline as p,analyze as a
from multiprocessing import Pool
O='/mnt/user-data/outputs/tess-drift/teams/claude/shared/'
R={**pickle.load(open('data/claude_raw.pkl','rb')),**pickle.load(open('data/claude_raw_ext.pkl','rb'))}
E={r['tic']:r for r in csv.DictReader(open('data/all_eligible.csv'))};G=json.load(open('data/gaia_dr4_all.json'))['dr4']
F={r['tic']:r for f in('claude/flags.csv','claude/flags_extended.csv') for r in csv.DictReader(open(f))}
S={x['tic']:x for x in json.load(open('data/round4.json'))};SL={r['tic'] for r in csv.DictReader(open('/mnt/user-data/uploads/tess-drift/shortlist.csv'))} if os.path.exists('/mnt/user-data/uploads/tess-drift/shortlist.csv') else set()
def clock(tic):
    """T0,P per eclipse type such that oc_seconds in times*.csv = time - (T0+N*P)"""
    r=R[int(tic)][1];tab=a.table(r);o={}
    for ty in 'ps':
        q=[x for x in tab if x[0]==ty]
        if len(q)<2:continue
        n=np.array([x[3] for x in q]);y=np.array([x[2]-x[4]/86400 for x in q]);c=np.polyfit(n-n.mean(),y,1);o[ty]=(c[1]-c[0]*n.mean(),c[0],{x[1]:x[4] for x in q},{x[1]:x[5] for x in q})
    return r,o
def star(tic):
    st,r0=R.get(int(tic),(None,None))
    if not r0:return tic,None,None
    try:
        r,ck=clock(tic);z=dict(np.load(f'/home/claude/tess/lc/{tic}.npz'));hw=r['hw']/24;T=[];D=[]
        for ty,off,pts in(('p',0,r['pri']),('s',r['cs'],r['sec'])):
            if ty not in ck:continue
            T0,P,oc,er=ck[ty];W=min(2.2*hw,.22*P);X=[];Y=[];Sx=[]
            for s in sorted(oc):
                m=z['s']==s;t,f=z['t'][m],z['f'][m];x=p.ph(t,T0+oc[s]/86400,P);q=np.abs(x)<W;x,f,t=x[q],f[q],t[q];o=np.abs(x)>1.25*hw
                if o.sum()<30:continue
                k=np.round((t-T0)/P).astype(int);g=np.full(len(f),np.nan)
                for c in np.unique(k):                       # local straight baseline for every single eclipse
                    i=k==c;j=i&o
                    if (x[j]<0).sum()>=4 and (x[j]>0).sum()>=4:g[i]=f[i]/np.polyval(np.polyfit(x[j],f[j],1),x[i])
                h=np.isfinite(g);X.append(x[h]);Y.append(g[h]);Sx.append(np.c_[np.full(h.sum(),s),k[h]])
            if not X:continue
            X=np.concatenate(X);Y=np.concatenate(Y);Sx=np.concatenate(Sx);n=121;ed=np.linspace(-W,W,n+1);i=np.clip(np.digitize(X,ed)-1,0,n-1);c=(ed[1:]+ed[:-1])/2
            md=np.array([np.median(Y[i==b]) if (i==b).sum()>4 else np.nan for b in range(n)]);g=np.isfinite(md)
            if g.sum()<60:continue
            T+=[(tic,ty,round(T0,7),round(P,10),round(q_*24,4),round(float(v),6)) for q_,v in zip(c[g],md[g])]
            d=1-np.interp(X,c[g],md[g]);depth=float(np.nanmax(1-md[g]))
            for s in np.unique(Sx[:,0]):
                m=Sx[:,0]==s;A=[]
                for e in np.unique(Sx[m,1]):
                    j=m&(Sx[:,1]==e)
                    if d[j].max()<.7*depth or (d[j]**2).sum()<=0:continue
                    M=np.c_[np.ones(j.sum()),X[j],d[j]];b=np.linalg.lstsq(M,1-Y[j],rcond=None)[0];A.append(b[2])
                if len(A)<3:continue
                A=np.array(A);md2=np.median(A);k2=np.abs(A-md2)<5*1.4826*np.median(np.abs(A-md2))+1e-3;A=A[k2]
                # scatter of the light outside eclipse, as a spot indicator
                q=z['s']==s;f=z['f'][q];x1=p.ph(z['t'][q],r['T0'],P);x2=p.ph(z['t'][q],r['T0']+r['cs'],P);oo=(np.abs(x1)>1.3*hw)&(np.abs(x2)>1.3*hw);amp=np.ptp(np.percentile(f[oo],[5,95])) if oo.sum()>100 else np.nan
                D.append((tic,ty,int(s),round(float(np.median(z['t'][q])),2),round(depth,6),round(float(A.mean()),5),round(float(A.std(ddof=1)/np.sqrt(len(A))),5),len(A),round(float(amp),5)))
        return tic,T,D
    except Exception as x:return tic,'ERR '+repr(x)[:100],None
if __name__=='__main__':
    fl=sorted({t for t,r in F.items() if r['class'] in('T','A')}|SL|set(S));t0=time.time()
    w=csv.writer(open(O+'flagged.csv','w',newline=''));w.writerow('tic,gaia_dr4_source_id,class,strong,period_d,tmag,delta_bic,peak_to_peak_s,median_err_s,note'.split(','));fl.sort(key=lambda t:(not S.get(t,{}).get('strong',t in SL),-float(F[t]['peak_to_peak_s'])/max(float(F[t]['median_err_s']),1)))
    for t in fl:w.writerow([t,G.get(t,''),F[t]['class'],int(bool(S.get(t,{}).get('strong',t in SL))),E[t]['period_d'],E[t]['tmag'],F[t]['delta_bic'],F[t]['peak_to_peak_s'],F[t]['median_err_s'],F[t]['note']])
    rest=sorted(set(E)-set(fl));tp=csv.writer(open(O+'templates.csv','w',newline=''));tp.writerow('tic,type,T0_btjd_tdb,period_d,hours_from_mid_eclipse,relative_flux'.split(','));DD=[];bad=[]
    with Pool(2) as pool:
        for i,(t,T,D) in enumerate(pool.imap(star,fl+rest)):
            if D is None:bad.append((t,T));continue
            if t in fl:tp.writerows(T)
            DD+=D
            if i==len(fl)-1:print('flagged done',round(time.time()-t0),'s',flush=True)
    tp=None;w=csv.writer(open(O+'depths.csv','w',newline=''));w.writerow('tic,type,sector,mid_time_btjd,template_depth,depth_ratio,depth_ratio_err,n_eclipses,out_of_eclipse_range'.split(','));w.writerows(DD);print('stars',len({d[0] for d in DD}),'rows',len(DD),'not done',bad[:12],len(bad),round(time.time()-t0),'s')
