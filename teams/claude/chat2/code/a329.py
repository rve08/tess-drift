import sys,pickle,csv;sys.path.insert(0,'/home/claude/rv/et')
src=open('/home/claude/rv/et/t329b.py').read().split("def res2(p)")[0];exec(src);from rvonly import E_
o=pickle.load(open('t329b.pkl','rb'));p=np.array(o['p']);BS=np.array(o['BS']);yrs=np.array(o['YR'])
def tilt(which,y,q=p): o_=8 if which=='A' else 8+n;i=np.degrees(np.arccos(q[o_:o_+n]));c=np.polyfit(yrs-2022,i,1);return np.polyval(c,np.asarray(y)-2022)
# lap clock: Gaia's orbit shape, one size per pair
T2=2*np.pi;G=dict(P=283.987,e=.46783,tp=848.05,w=np.radians(23.2456))
def f(t,P=G['P'],e=G['e'],tp=G['tp'],w=G['w']):
    E=E_((T2*(t-tp)/P)%T2,e);return np.sqrt(1-e*e)*np.sin(E)*np.cos(w)+(np.cos(E)-e)*np.sin(w)
tm=np.array([z['t'].mean() for z in Z]);sh={'A':np.array([.3,-4.2,-1.8,-9.1,-12.8,-7.4,-6.9,-7.2]),'B':np.array([-2.3,-.5,5.3,1.0,6.0,4.5,2.0,.2])};er={'A':np.array([1.1,1.,.5,.5,.4,.3,.4,.4]),'B':np.array([.3,.3,.3,.3,.3,.3,.3,.3])};K={}
for w in 'AB':
    s=np.hypot(er[w],.5);X=np.c_[np.ones(n),(tm-2800)/1000,f(tm)]/s[:,None];Cc=np.linalg.inv(X.T@X);q=Cc@X.T@(sh[w]/s);r=sh[w]-X*s[:,None]@q;X0=X[:,:2];q0=np.linalg.lstsq(X0,sh[w]/s,rcond=None)[0];K[w]=q;print('pair',w,'lap delay size %.1f +- %.1f min, chi2 %.1f for 5 (straight clock %.1f)'%(q[2],Cc[2,2]**.5,((r/s)**2).sum(),((sh[w]/s-X0@q0)**2).sum()))
def clock(w,t): q=K[w];return (q[0]+q[1]*(t-2800)/1000+q[2]*f(t))/1440
# expected light loss at any time; mode: tilt (T), as in 2019 (C)
def loss(t,mode):
    yy=2014.94+t/365.25;tot=np.zeros(len(t));part={}
    for w,P,T,a in(('A',PA,TA,0),('B',PB,TB,1)):
        rs=p[a];k,l1,l2=p[2+3*a:5+3*a];r1=rs/(1+k);x=(t-T-clock(w,t))/P;i=tilt(w,yy) if mode=='T' else np.full(len(t),tilt(w,2019.4));v=np.zeros(len(t));near=abs((x*2+.5)%1-.5)<.08
        for q_ in np.unique(np.round(i[near],2)):
            j=np.where(near&(np.round(i,2)==q_))[0];L.lost.argtypes=[C.c_int,dp]+[C.c_double]*5+[C.c_int,C.c_double,dp,dp];a1,a2=lost(x[j],np.cos(np.radians(q_)),r1,rs-r1,P);v[j]=l1*a1+l2*a2
        part[w]=v;tot+=v
    return tot,part
if __name__=='__main__':
    # ASAS-SN
    R=[r for r in csv.DictReader(l for l in open('asas_329.csv') if l[0]!='#') if r['detected']=='1' and r['mag'] and (int(r['quality'])&0x617)==0];t=np.array([float(r['bjd']) for r in R])-2457000;m=np.array([float(r['mag']) for r in R]);cam=np.array([r['band']+r['camera'] for r in R]);i=np.argsort(t);t,m,cam=t[i],m[i],cam[i];print('ASAS-SN visits',len(t),(2014.94+t.min()/365.25).round(1),(2014.94+t.max()/365.25).round(1))
    LT,pT=loss(t,'T');LC,pC=loss(t,'C');inn=(LC>1e-5)|(LT>1e-5)|(abs(((t-TA)/PA*2+.5)%1-.5)<.06)
    y=np.full(len(t),np.nan);sg=y.copy()
    for c in set(cam):
        j=np.where(cam==c)[0];oo=j[~inn[j]]
        for k in j:
            q=oo[np.abs(t[oo]-t[k])<15];q=q[q!=k]
            if len(q)>5: y[k]=m[k]-np.median(m[q])
        s=1.48*np.nanmedian(abs(y[oo]));y[oo[~(abs(y[oo])<4*s)]]=np.nan;sg[j]=max(s,.004)
    fx=1-10**(-.4*y);sg=sg/1.0857;good=np.isfinite(fx)&(abs(fx)<.15)
    print('noise per visit',np.nanmedian(sg).round(4));dil=.75
    for w in 'BA':
        for a,b in((2012,2016.5),(2016.5,2018.5),(2018.5,2020.5),(2020.5,2022.5),(2022.5,2024.5),(2024.5,2027)):
            yy=2014.94+t/365.25;k=good&(yy>=a)&(yy<b)&(pC['B' if w=='A' else 'A']<1e-4)&(pT['B' if w=='A' else 'A']<1e-4);P,T=(PA,TA) if w=='A' else (PB,TB);x=((t-T-clock(w,t))/P+.5)%1-.5
            for h,lab in((0,'main'),(.5,'second')):
                xx=((t-T-clock(w,t))/P-h+.5)%1-.5;kk=k&(abs(xx)*P*24<.7)
                if kk.sum()>8: ww=1/sg[kk]**2;print('  pair %s %s %.1f-%.1f: %3d visits, lost %.2f +- %.2f%% | tipping %.2f, as in 2019 %.2f'%(w,lab,a,b,kk.sum(),100*np.average(fx[kk],weights=ww),100/np.sqrt(ww.sum()),100*dil*np.average(pT[w][kk],weights=ww),100*dil*np.average(pC[w][kk],weights=ww)))
    e=t<1590;
    for lab,k in(('before TESS (to April 2019)',good&inn&(t<1590)),('after',good&inn&(t>=1590))): 
        for nme,M in(('tipping',LT),('as in 2019',LC),('none',0*LT)): print(lab,nme,'chi2 %.1f'%(((fx[k]-dil*M[k])/sg[k])**2).sum(),'visits',k.sum(),end=' | ')
        M=LT[k]*dil;print('\n   size of the tipping forecast needed: %.2f +- %.2f'%((M*fx[k]/sg[k]**2).sum()/(M*M/sg[k]**2).sum(),1/np.sqrt((M*M/sg[k]**2).sum())))
