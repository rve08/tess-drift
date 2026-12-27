from tight_fit import *
def detail(r):
 i=int(r['i']);t,k,y,err,d=np.loadtxt(D/f'time{i}.txt',ndmin=2).T
 sec=np.loadtxt(D/f'sec{i}.txt',ndmin=2)
 good=sec[np.maximum(sec[:,1],sec[:,2])>.1,0]
 z=np.zeros(len(t))
 for j in np.unique(k):
    x=k==j;z[x]=y[x]-np.median(y[x])
 use=(abs(z)<np.maximum(5*mad(z),5*err))&np.isin(k,good)
 t,k,y,err,d=[u[use] for u in (t,k,y,err,d)]
 ix=[j for j,v in enumerate(rows) if v['source_id']==r['source_id'] and v['table']==r['table'] and float(v['period'])==float(r['P'])][0]
 o=orbs[[ix]+[j for j,v in enumerate(rows) if v['source_id']!=r['source_id']]]
 W=1/np.hypot(err,10)
 B=np.c_[k[:,None]==np.unique(k),t-t.mean()]
 Q=np.linalg.qr(B*W[:,None])[0]
 def proj(z):return z-Q@(Q.T@z)
 h=proj(template(t,o).T*W[:,None]);Z=proj(y*W)
 den=np.linalg.norm(h,axis=0);A=h/den
 df=len(t)-Q.shape[1]-1
 def test(z):
    b=z@A
    stat=b/np.sqrt(np.maximum(1.e-12,(np.sum(z*z,axis=-1,keepdims=True)-b*b)/df))
    return b/den,stat
 co,stat=test(Z)
 inj=Z+np.array([-1,1])[:,None]*float(r['K_s'])*h[:,0]
 bb,zz=test(inj)
 recover=np.mean((abs(zz[:,0])>=4)&(np.mean(abs(zz)>=abs(zz[:,:1]),axis=1)<=.01))
 individual=[]
 for j in np.unique(k):
    x=k==j
    if sum(x)<5:continue
    a=template(t[x],o[:1])[0]
    individual.append(np.linalg.lstsq(np.c_[np.ones(sum(x)),a]*W[x,None],y[x]*W[x],rcond=None)[0][1])
 return dict(lt_only_s=co[0],lt_stat=stat[0],lt_p=np.mean(abs(stat)>=abs(stat[0])),lt_recovery=recover,lt_same_sign=sum(np.sign(individual)==np.sign(co[0])),lt_n=len(individual))
if __name__=='__main__':
 a=list(csv.DictReader(open('tightest_triples.csv')))
 scan={r['source_id']:r for r in read('scan')}
 for r in a:
    u=scan.get(r['source_id'],{})
    r.update({k:u.get(k,'') for k in ['phot_g_scanangle_sig24','astro_scanangle_sig35','phot_g_corr_ipd']})
    r['scan_warn']=int(num(u,'phot_g_scanangle_sig24')>5 or abs(num(u,'phot_g_corr_ipd'))>.5) if u else ''
    if r['sigma']:
        r.update(detail(r))
        r['sampling_warn']=int(float(r['window'])>.35 or float(r['phase_err'])>.1 or r['scan_warn']==1)
 lc.save('tight_power.csv',a)
