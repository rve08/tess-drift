import sys;sys.path.insert(0,'/home/claude/rv/w2')
from four import *
S_=data();s=SB[TIC];rv=gspeed(s);D_=np.concatenate([np.array(a) for a in S_],1);TB=D_[0]
bad=((TB>5846)&(TB<5880))|((TB>5880)&(TB<5906))|((TB>5926)&(TB<5958))
bad&=(D_[3]==1)
p0=[(np.log(P),e,w,m) for P in(1050,1107,1160,1300) for e,w,m in((.76,.457,.637),(.5,.457,.637),(.5,2.5,.6),(.3,4.5,.6))]
def scale(x,D,rv,se,sr,kc=8,kv=8):
    r=np.array(x['r']);nt=D.shape[1];rc=r[:nt]*np.hypot(D[2],se);rr=r[nt:]*np.hypot(rv[2],sr)
    def fit(res,e,dof):
        lo,hi=0.,5000.
        if np.sum((res/e)**2)<=dof: return 0.
        for _ in range(60):
            m=(lo+hi)/2
            if np.sum(res**2/(e**2+m**2))>dof: lo=m
            else: hi=m
        return m
    return fit(rc,D[2],nt-kc),max(.05,fit(rr,rv[2],len(rr)-kv))
def compare(D,rv,nm,P4=(5000,9000,15000,25000)):
    se,sr=60.,1.4
    for it in range(8):
        F={k:fitall(D,rv,s['P'],k,p0,se=se,sr=sr) for k in('b','B')};q=[list(p0[i]) for i in(0,1,2)]
        F['c']=min([fitall(D,rv,s['P'],'c',[*q,F['b']['p'][:4]],p4=[np.log(P)],se=se,sr=sr) for P in P4],key=lambda x:x['chi']);b=min(F.values(),key=lambda x:x['chi']);se2,sr2=scale(b,D,rv,se,sr)
        if abs(se2-se)<2 and abs(sr2-sr)<.02: break
        se,sr=.5*(se+se2),.5*(sr+sr2)
    F['a']=fitall(D,rv,s['P'],'a',[*p0,F['b']['p']],se=se,sr=sr);n=D.shape[1]+rv.shape[1];print(nm,'extra clock scatter %.0f s, speed scatter %.2f, n clock %d speed %d'%(se,sr,D.shape[1],rv.shape[1]))
    for k in('a','b','B','c'):
        x=F[k];i=x['nb']+1;m='';c=x['c']
        if k in'bB': m='bend %.0f+-%.0f'%(c[i],np.sqrt(x['cov'][i,i]))
        if k=='c':
            P=np.exp(x['p'][4]);A4=np.hypot(*c[i:i+2]);a=A4*299792.458/1.495979e8;m='lap4 %.0f d size %.0f s = %.2f au, mass function %.4f, K4 %.2f'%(P,A4,a,a**3/(P/365.25)**2,299792.458*tau/P*A4/86400)
        print('  ',k,'chi2 %.1f (clock %.1f speeds %.1f) k %d BIC %.1f lap3 %.1f+-%.1f e %.3f A3 %.0f K3 %.1f'%(x['chi'],x['chi_clock'],x['chi_speed'],x['k'],x['chi']+x['k']*np.log(n),np.exp(x['p'][0]),0,x['p'][1],c[x['nb']],c[-1]),m,flush=True)
        x['cov']=None
    return dict(se=se,sr=sr,fits=F)
if __name__=='__main__':
    R_={}
    R_['all']=compare(D_,rv,'all');R_['no99']=compare(D_[:,~bad],rv,'without sectors 99, 100, 102')
    mod=D_[3]==D_[3];mod[8+8:]=False;R_['modern']=compare(D_[:,:16],rv,'Gaia and TESS only')
    json.dump(R_,open(W2+'four.json','w'),default=float)
    r=np.array(R_['all']['fits']['b']['r'])[:42];print(np.round(r*np.hypot(D_[2],R_['all']['se'])/60,1).tolist())
