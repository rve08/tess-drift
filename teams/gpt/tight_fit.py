from tight_lc import *
import warnings
warnings.filterwarnings('ignore',category=UserWarning)
rows=read('sample')
for r in rows:
 if r['table']=='second':
    for k in ['period','eccentricity','t_periastron','arg_periastron','inclination','semi_amplitude_primary','semi_major_axis']:r[k+'_error']=r.get(k+'2_error','')
orbs=np.array([orbit(r) for r in rows])
ids={r['source_id']:i for i,r in enumerate(stars)}
def trial(t,k,y,err,o):
 p,e,tp,w,K=o.T[:,:,None]
 M=2*np.pi*(t-tp)/p
 E=M+e*np.sin(M)
 for _ in range(10):E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
 v=np.arctan2(np.sqrt(1-e*e)*np.sin(E),np.cos(E)-e)
 ang=2*(v+w)
 # leading eccentric timing term plus inclination-dependent double wave
 dyn=(v-M+np.pi)%(2*np.pi)-np.pi+e*np.sin(v)
 dyn=np.where(e<.02,np.sin(M),dyn/np.maximum(.02,e))
 F=np.stack([template(t,o),dyn,np.sin(ang),np.cos(ang)],axis=2)
 W=1/err
 B=np.c_[k[:,None]==np.unique(k),t-t.mean()]
 Q=np.linalg.qr(B*W[:,None])[0]
 def proj(z):return z-Q@(Q.T@z)
 z=proj(y*W)
 G=proj((F*W[None,:,None]).transpose(1,0,2).reshape(len(t),-1)).reshape(len(t),-1,4).transpose(1,0,2)
 coef=(np.linalg.pinv(G,rcond=.0001)@z)
 model=(G@coef[:,:,None])[:,:,0]
 gain=np.sum(model**2,axis=1);rss=np.sum((model-z)**2,axis=1)
 df=len(t)-Q.shape[1]-4
 stat=gain/4/(rss/df)
 sig=norm.isf(np.maximum(1e-200,fdist.sf(stat,4,df)/2))
 pp=np.mean(stat>=stat[0]-1.e-7)
 c=coef[0];a=F[0]@c
 blocks=[]
 for sec in np.unique(k):
    x=k!=sec
    if sum(x)<9:continue
    q=np.linalg.qr(B[x][:,np.any(B[x]!=0,axis=0)]*W[x,None])[0]
    h=a[x]*W[x];h-=q@(q.T@h)
    blocks.append(float(h@(y[x]*W[x])/max(1.e-15,h@h)))
 return dict(sigma=sig[0],swap_p=pp,swap4=np.mean(sig[1:]>=4),ltte_fit=c[0],dyn1=c[1],dyn2=np.hypot(*c[2:]),amp_s=np.ptp(a)/2,leave_min=min(blocks,default=-1),window=max(abs(np.mean(np.exp(1j*m*M[0]))) for m in [1,2]),swap_winner=np.mean((sig[1:]>=4)&(sig[1:]>=np.quantile(sig,.99))))
def test(j):
 r=rows[j];s=r['source_id'];i=ids[s];p=1/num(r,'inner_freq');P,e,tp,w,K=orbs[j];ratio=P/p
 def limit(q):return 2.8**1.5*(1+q)**.1*(1+e)**.6/(1-e)**1.8
 row=dict(i=i,source_id=s,tic=info[s]['tic'],table=r['table'],kind=r['solution_type'],G=r['gmag'],pin=p,P=P,e=e,perr=r['period_error'],ratio=ratio,MA05=limit(.5),MA2=limit(2),K_s=K,dyn_scale=86400*p*p/(2*np.pi*P*3*(1-e*e)**1.5),verdict='no usable TESS')
 try:
    if not (D/f'sec{i}.txt').exists():return row
    t,y,a,k,_=lc.load(i)
    b=np.loadtxt(D/f'sec{i}.txt',ndmin=2)
    if not len(b):return row
    cv=np.maximum(b[:,1],b[:,2]);good=cv>.1
    v=lc.fold(t,y,p);raw=lc.fold(t,a,p);slow=max(lc.fold(t,y,P),lc.fold(t,a,P))
    fast=(max(v,raw)>.12 or sum(good)>=2) and max(v,raw,np.median(cv))>slow+.02
    row.update(sectors=len(b),cv=v,raw=raw,slow=slow,secgood=sum(good),medcv=np.median(cv),double=lc.fold(t,y,p*2),depth=np.median(b[:,3]),depth_span=np.ptp(b[good,3]) if sum(good)>1 else '',verdict='slow' if slow>.15 and not fast else 'ambiguous' if not fast else 'fast')
    if not fast:return row
    data=np.loadtxt(D/f'time{i}.txt',ndmin=2)
    if not len(data):return row
    t,k,y,err,d=data.T
    z=np.zeros(len(t))
    for sec in np.unique(k):
        x=k==sec;z[x]=y[x]-np.median(y[x])
    use=(abs(z)<np.maximum(5*mad(z),5*err))&np.isin(k,b[good,0])
    t,k,y,err,d=[u[use] for u in (t,k,y,err,d)]
    row.update(nt=len(t),ns=len(np.unique(k)))
    if len(t)<12+row['ns'] or row['ns']<2:return row
    ix=[j]+[m for m,x in enumerate(rows) if x['source_id']!=s]
    row.update(trial(t,k,y,np.hypot(err,10),orbs[ix]))
    row.update(phase_err=np.ptp(t)*num(r,'period_error')/P**2)
    row['candidate']=int(row['sigma']>=4 and row['swap_p']<=.01 and row['leave_min']>0 and ratio>limit(.5))
 except Exception as exc:fail(s,'fit71',exc)
 return row
if __name__=='__main__':
 out=[test(j) for j in range(len(rows))]
 out.sort(key=lambda r:(r.get('candidate',0),r.get('sigma',0)),reverse=True)
 lc.save('tightest_triples.csv',out)
 print(len(out),sum('sigma' in r for r in out))
