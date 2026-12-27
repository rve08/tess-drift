import numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from chk import *
L=lc('421718004'); P=9.301812; T=6.673906; t,s,r,ph=strip(L,4.4465994,P/2,T,.3); f,ax=plt.subplots(1,3,figsize=(18,10)); y=np.concatenate([a[2] for a in L])
for a,h in ((ax[0],0),(ax[1],.5)):
    n=np.unique(np.round((t-T)/P-h)); k=0
    for e in n:
        z=t-T-(e+h)*P; m=np.abs(z)<1.0
        if m.sum()>150: pe=((T+(e+h)*P-1742.59039)/4.4465994)%1; a.plot(z[m],100*r[m]-3*k,'.',ms=3); a.axhline(-3*k,lw=.4,c='k'); a.text(1.02,-3*k,'S%d %.1f\nphase %.2f'%(np.median(s[m]),T+(e+h)*P,pe),fontsize=8); k+=1
    a.axvline(0,c='r',lw=.4); a.set_title('dips every 9.3018 d, offset %.1f cycle (percent, each lower by 3)'%h)
n=200; a=ax[2]; a.plot((np.arange(n)+.5)/n,[np.median(y[(ph*n).astype(int)==k]) for k in range(n)],'.-'); a.set_title('V642 Cyg raw'); f.tight_layout(); f.savefig('v642.png',dpi=55)
