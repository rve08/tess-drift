import sys; from ext import *; from t3 import S396
S=S396('396486931'); E=Ext(S); n=len(S.d.t); w0=S.d.w.copy()
def f(q): return E.chi([(6587,67.6,q[2]+S.vA(q[0],q[1])),(5182,7,S.vD(148,-14.8)),(4912,0,q[4]-S.out*q[3])])
def run(n_,mask):
    E.w=(np.where(mask,w0,1e-12)[:,None])*S.W; E.y2=(E.w*np.abs(S.d.F)**2).sum(); b=opt(S,lambda q:E.chi([(6587,67.6,q[2]+S.vA(q[0],q[1])),(5182,7,S.vD(148,-14.8))]),[50,12,-16.4],[2,3,2]); g=opt(S,f,[50,12,-16.4,28,-16],[2,3,2,8,3]); q=g[1]; l=E.chi([(6587,67.6,q[2]+S.vA(q[0],q[1])),(5182,7,S.vD(148,-14.8)),(4912,0,q[4]-S.out*q[3])],True)[1]; print('%-12s %2d visits: K_AB %.1f K_C %.1f v_C %.1f light C %.3f drop %.0f'%(n_,mask.sum(),q[1],q[3],q[4],l[2],b[0]-g[0]))
i=np.arange(n); run('all',i>=0); run('even',i%2==0); run('odd',i%2==1); run('first half',i<n//2); run('second half',i>=n//2)
S=Same('32000625'); E=Ext(S); w0=S.d.w.copy(); i=np.arange(len(S.d.t))
for nm,mk in (('all',i>=0),('even',i%2==0),('odd',i%2==1)):
    E.w=(np.where(mk,w0,1e-12)[:,None])*S.W; E.y2=(E.w*np.abs(S.d.F)**2).sum(); g=opt(S,lambda q:E.chi([(5854,0,q[1]-S.out*q[0]),(4912,0,S.vD(q[2],q[3]))]),[19,19,145,16],[3,2,25,4]); print('32000625',nm,'K_C %.1f v_C %.1f kappa %.0f v_D %.1f'%tuple(g[1]))
