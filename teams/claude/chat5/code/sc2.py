# step 0b: pulsation list, own eclipse delays per sector (eclipse windows only)
import sys,pickle;sys.path.insert(0,'code')
from sc1 import *
HW={255921197:.115,202490797:.055}
def first(R,P,T0,hw):
    # eclipse phase per sector from the darkest window of the folded light, no template
    o=[]
    for r in R:
        cx,m=fold(((r[1]-T0)/P)%1,r[2],None,200);w=int(hw*200);v=[m[(j+np.arange(-w//2,w//2+1))%200].mean() for j in range(200)];j=int(np.argmin(v));i=(j+np.arange(-w,w+1));d=np.clip(np.median(m)-.003-m[i%200],0,None);o.append(((i*d).sum()/d.sum()+.5)/200)
    o=np.array(o);return P*(((o+.5)%1)-.5)
def run(t,sap=False,verbose=True,fl=10.,nf=22,plant=None):
    P,T0=STAR[t];P2=2*P;R=load(t,sap)
    if plant is not None:R=[(a,b,c+sum(A*np.cos(2*np.pi*f*(b-2600)+p) for f,A,p in plant),d) for a,b,c,d in R]
    ns=len(R);e=np.zeros(ns);hw=HW[t];Tm=np.array([r[1].mean() for r in R]);nb=600;e=first(R,P,T0,hw);c=np.polyfit(Tm-T0,e,1);print('first look at delays (s):',(e*86400).round());cx=(np.arange(nb)+.5)/nb
    tr=[trend(r[1],3) for r in R];F=np.array([]);pul=[np.zeros(len(r[1])) for r in R];tpl=None;Fs=[]
    for it in range(9):
        # template over TWO eclipse periods, so odd and even eclipses may differ
        ph=[((r[1]-T0-e[i])/P2)%1 for i,r in enumerate(R)];Z=[]
        for i,r in enumerate(R):
            m=np.zeros(len(r[1])) if tpl is None else np.interp(ph[i],cx,tpl,period=1)-1;q=lstsq(tr[i],r[2]-m-pul[i],rcond=None)[0];Z.append((r[2]-pul[i])/(tr[i]@q))
        p_=np.concatenate(ph);z_=np.concatenate(Z);tpl=fold(p_,z_,None,nb)[1]
        # centre the template: eclipse 0 at phase 0
        x=((cx+.25)%.5)-.25;d=np.gradient(tpl,cx);k=abs(x)<hw*1.05/2
        # delays
        E=[];A=[]
        for i,r in enumerate(R):
            u=(((r[1]-T0-e[i])/P+.5)%1)-.5;n=np.round((r[1]-T0-e[i])/P-u).astype(int);w=abs(u)<hw;res=[]
            y=(r[2]-pul[i]);M=np.interp(ph[i],cx,tpl,period=1);D=-np.interp(ph[i],cx,d,period=1)/P2
            un=np.unique(n[w]);cols=[];rows=np.where(w)[0];X=np.zeros((len(rows),2+2*len(un)));X[:,0]=M[rows]-1;X[:,1]=D[rows]
            j=np.searchsorted(un,n[rows]);X[np.arange(len(rows)),2+2*j]=1;X[np.arange(len(rows)),3+2*j]=u[rows]/hw;q,*_=lstsq(X,y[rows],rcond=None);rr=y[rows]-X@q;s=1.4826*np.median(abs(rr));g=abs(rr)<4*s;q,*_=lstsq(X[g],y[rows][g],rcond=None);de=q[1]/q[0]
            # scatter between eclipses
            v=[]
            for a_ in range(len(un)):
                g2=g&(j==a_)
                if g2.sum()<60:continue
                XX=X[g2][:,[1,2+2*a_,3+2*a_]];qq=lstsq(XX,y[rows][g2]-q[0]*X[g2][:,0],rcond=None)[0];v.append(qq[0]/q[0])
            v=np.array(v);E.append((e[i]+de,1.4826*np.median(abs(v-np.median(v)))/np.sqrt(len(v)),len(v)));A.append(q[0])
        E=np.array(E);e=E[:,0]
        # take a straight line out by changing T0 and P
        c=np.polyfit(Tm-T0,e,1);e=e-np.polyval(c,Tm-T0);P=P*(1+c[0]);T0=T0+c[1];P2=2*P
        # frequencies: residual light without the pair, all sectors, clock not corrected; strongest season first
        rs=[r[2]/(tr[i]@lstsq(tr[i],r[2]-(np.interp(((r[1]-T0-e[i])/P2)%1,cx,tpl,period=1)-1),rcond=None)[0])-np.interp(((r[1]-T0-e[i])/P2)%1,cx,tpl,period=1) for i,r in enumerate(R)]
        if it in(2,4):
            # incoherent sum of periodograms, prewhitened peak by peak
            fg=np.arange(fl,60,.002);L=[];rr=[x.copy() for x in rs]
            for m in range(nf):
                A2=np.zeros(len(fg));N=0
                for i,r in enumerate(R):f_,F_=peri(r[1],rr[i],62,8);sg=np.median(F_[(f_>50)&(f_<60)]);A2+=(np.interp(fg,f_,F_))**2;N+=1
                j=np.argmax(A2);f0=fg[j];amp=np.sqrt(A2[j]/N);L.append((f0,amp));f_all=np.array([l[0] for l in L])
                rr=[rs[i]-S(r[1],f_all)@lstsq(S(r[1],f_all),rs[i],rcond=None)[0] for i,r in enumerate(R)]
            F=np.array([l[0] for l in L]);Fs=L
        if len(F):pul=[S(r[1],F)@lstsq(np.c_[S(r[1],F),np.ones(len(r[1]))],rs[i],rcond=None)[0][:-1] for i,r in enumerate(R)]
    return dict(tic=t,P=P,T0=T0,R=R,e=e,ee=E[:,1],ne=E[:,2],Tm=Tm,tpl=tpl,cx=cx,F=np.array(Fs),A=np.array(A),tr=tr,rs=rs,sap=sap)
if __name__=='__main__':
    C={}
    import csv,os
    for t in map(int,sys.argv[1:]):
        for sap in(False,True):
            o=run(t,sap);pickle.dump(o,open(f'out/sc2_{t}_{"sap" if sap else "pdc"}.pkl','wb'));print(t,'SAP' if sap else 'PDC','P %.7f T0 %.5f'%(o['P'],o['T0']));tp=o['tpl'];x=((o['cx']+.25)%.5)-.25;print('  odd/even depth',1-np.sort(tp[(abs(o['cx']-.5)<.05)])[:5].mean(),1-np.sort(np.r_[tp[:30],tp[-30:]])[:5].mean())
            print('  delays',[(r[0],int(round(d*86400)),int(round(s*86400))) for r,d,s in zip(o['R'],o['e'],o['ee'])]);print('  depth factor',o['A'].round(3))
            if not sap:print('  freq',[(round(a,3),round(1e3*b,3)) for a,b in o['F']])
