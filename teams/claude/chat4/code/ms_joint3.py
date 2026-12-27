# A + C first, then B; everything refitted together. usage: joint3.py ORBIT TIC TA TB,TB.. TC,TC..
import sys; from trip import *
def mod(S,q,T,B=True):
    """q = K1 vsA g | K_C vC vsC | K2 vsB"""
    L=[(T[0],q[1],q[2]-q[0]*S.sn+S.Kab*S.out),(T[2],q[5],q[4]-q[3]*S.out)]
    if B: L.append((T[1],q[7],q[2]+q[6]*S.sn+S.Kab*S.out))
    return L
def run(S,E,TAs,TBs,TCs,q0,verbose=True):
    R=[]
    for TA in TAs:
        for TC in TCs:
            f=lambda q:E.chi(mod(S,q,(TA,0,TC),False)); g=opt(f,q0[:6],[2,2,2,5,4,3],900); q=g[1]
            for TB in TBs:
                b=min((E.chi(mod(S,np.r_[q,K2,vs],(TA,TB,TC))),K2,vs) for K2 in range(40,241,8) for vs in (10,30,60) if E.chi(mod(S,np.r_[q,K2,vs],(TA,TB,TC)),True)[1][2]>0)
                h=opt(lambda p:E.chi(mod(S,p,(TA,TB,TC))),np.r_[q,b[1],b[2]],[1,1,1,3,3,2,6,8],1500); h=opt(lambda p:E.chi(mod(S,p,(TA,TB,TC))),h[1],[1,1,1,2,2,2,4,5],1500); x,l,s=E.chi(mod(S,h[1],(TA,TB,TC)),True); R.append((x,TA,TB,TC,h[1],l,s,g[0]))
    R.sort(key=lambda r:r[0])
    return R
if __name__=='__main__':
    orb,tic=sys.argv[1:3]; L=[[int(x) for x in a.split(',')] for a in sys.argv[3:6]]; S=Gen(tic,orbit=orb); E=Fit(S); a=fitA(S,E); S.white(a[0][2][2]-a[0][2][0]*S.sn+S.Kab*S.out); E.set(); a=fitA(S,E); q0=np.r_[a[0][2],float(sys.argv[6]),a[0][2][2],3.]
    R=run(S,E,*L,q0); print('==',orb,tic,'K_AB %.2f; A alone %.1f'%(S.Kab,a[0][0]))
    for r in R[:6]: print(r[1:4],'chi2 %.1f (A+C %.1f) | K1 %.1f vsA %.1f g %.1f | K_C %.1f v_C %.1f vsC %.1f | K2 %.1f vsB %.1f'%(r[0],r[7],*r[4]),'| light A,C,B',np.round(r[5]/r[5].sum(),3),'+-',np.round(r[6]/r[5].sum(),3),flush=True)
