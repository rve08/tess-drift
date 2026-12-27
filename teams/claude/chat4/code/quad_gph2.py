from gph import g; import numpy as np
P2,T2=np.load('p2_350622185.npy'); P1,T1,Pc=np.load('b_par.npy'); mc=np.load('b_contact.npy'); m=np.load('b_pair.npy')
print('=== B of 350622185, good points only'); o=g('4765834701078450688')
for b in ('g',):
    t,f,e=o[b]; h2=(((t-T2)/P2+.5)%1-.5)*P2*24; k=e<.003; print('good',k.sum(),'median %.4f scatter %.4f'%(np.median(f[k]),1.48*np.median(np.abs(f[k]-np.median(f[k]))))); print('  in dip (|h|<1):',[(round(a,2),round(x,4)) for a,x in zip(h2[k],f[k]) if abs(a)<1.0]); q=k&(np.abs(h2)>1.2); print('  others sorted lowest',np.round(np.sort(f[q])[:12],4))
print('=== 298264838'); o=g('1429924904966731392')
from two import curve
for b in ('g','bp','rp'):
    t,f,e=o[b]; ph1=((t-T1)/P1)%1; phc=((t-T1)/Pc)%1; x=(ph1+.5)%1-.5; A=curve(ph1,m)/np.median(m)-1; B=curve(phc,mc)-1; ok=np.abs(f-1)<.2; 
    D=np.c_[np.ones(ok.sum()),A[ok],B[ok]]; c,*_=np.linalg.lstsq(D,f[ok],rcond=None); r=f[ok]-D@c; s=1.48*np.median(np.abs(r)); q=np.abs(r)<5*s; c,*_=np.linalg.lstsq(D[q],f[ok][q],rcond=None); r=f[ok][q]-D[q]@c; C=np.linalg.inv(D[q].T@D[q])*r.var(ddof=3); print(b,q.sum(),'visits: pair curve x %.2f +- %.2f, contact curve x %.2f +- %.2f, scatter %.4f'%(c[1],C[1,1]**.5,c[2],C[2,2]**.5,r.std()))
    if b=='g': print('   visits in main eclipse:',[(round(float(a*P1*24),1),round(float(z),3)) for a,z in zip(x,f) if abs(a)<.03])
    # control: other phases of the contact clock
    R=np.random.default_rng(0); z=[]
    for _ in range(500):
        B2=curve((phc[ok][q]+R.random())%1,mc)-1; D2=np.c_[D[q][:,:2],B2]; cc,rs,*_=np.linalg.lstsq(D2,f[ok][q],rcond=None); z.append(np.sum((f[ok][q]-D2@cc)**2))
    print('   random contact phases that fit as well: %.3f'%np.mean(np.array(z)<=np.sum(r**2)*1.0001))
