# A + B + C fit for pairs whose own star is the bright one (chat4 job 2-new-more-spectra). Rule: RULE_more_spectra.md
import sys; from look1 import *
def stars(S,q,T,n):
    """q = K1, vsA, g(systemic) | K2, vsB | K_C, vC, vsC(fixed 0)"""
    L=[(T[0],q[1],q[2]-q[0]*S.sn+S.Kab*S.out)]
    if n>1: L.append((T[1],q[4],q[2]+q[3]*S.sn+S.Kab*S.out))
    return L
def cstar(S,TC,K,v,vs=0,out=None): return (TC,vs,v-K*(S.out if out is None else out))
def fitA(S,E):
    R=[]
    for T in TT:
        b=min((E.chi([(T,vs,v0-K*S.sn+S.Kab*S.out)]),K,vs,v0) for K in range(20,151,15) for vs in (5,25,60) for v0 in range(-80,81,16)); g=opt(lambda q:E.chi([(T,q[1],q[2]-q[0]*S.sn+S.Kab*S.out)]),b[1:],[8,8,5]); R.append((g[0],T,g[1]))
    return sorted(R,key=lambda r:r[0])
def fitB(S,E,TA,qA,x0,TBs=None):
    R=[]
    for TB in TBs or list(TT):
        b=[]
        for K2 in range(30,261,8):
            for vs in (10,40):
                x,l,_=E.chi(stars(S,[*qA,K2,vs],(TA,TB),2),True)
                if l[1]>0: b.append((x,K2,vs))
        if not b: continue
        b=min(b); g=opt(lambda q:E.chi(stars(S,q,(TA,TB),2)),[*qA,b[1],b[2]],[2,3,2,6,8]); x,l,s=E.chi(stars(S,g[1],(TA,TB),2),True)
        if l[1]>0: R.append((x,TB,g[1],l,s))
    return sorted(R,key=lambda r:r[0])
KG=np.arange(-60,61,4); 
def gridC(S,E,base,b0,g,TCs,out=None,KG=KG,dv=(-10,-5,0,5,10)):
    best=(0,0,0,0,0)
    for TC in TCs:
        for K in KG:
            for d in dv:
                x,l,s=E.chi(base+[cstar(S,TC,K,g+d,0,out)],True)
                if l[-1]>0 and b0-x>best[0]: best=(b0-x,TC,K,g+d,l[-1])
    return best
if __name__=='__main__':
    for tic in sys.argv[1:]:
        S=Gen(tic); E=Fit(S); a=fitA(S,E); S.white(a[0][2][2]-a[0][2][0]*S.sn+S.Kab*S.out); E.set(); a=fitA(S,E); print('===',tic,'visits',len(S.d.t),'A alone:',[(r[1],round(r[0])) for r in a[:3]],np.round(a[0][2],1),flush=True)
        TA=a[0][1]; b=fitB(S,E,TA,a[0][2],a[0][0]); print('  + B:',[(r[1],round(a[0][0]-r[0],1)) for r in b[:4]],'K1 %.1f vsA %.1f g %.1f K2 %.1f vsB %.1f'%tuple(b[0][2]),'light',np.round(b[0][3],3),'+-',np.round(b[0][4],3),flush=True)
        useB=a[0][0]-b[0][0]>40; base=stars(S,b[0][2],(TA,b[0][1]),2) if useB else stars(S,a[0][2],(TA,),1); x0=E.chi(base); g=(b[0][2] if useB else a[0][2])[2]
        c=sorted([gridC(S,E,base,x0,g,(T,)) for T in TT],reverse=True); print('  + C (grid, both signs):',[(r[1],round(r[0],1),r[2],round(r[3],1),round(r[4],3)) for r in c[:4]],'| used B:',useB,flush=True)
