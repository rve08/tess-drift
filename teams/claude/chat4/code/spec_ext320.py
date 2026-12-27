from ext import *
S=Same('32000625'); E=Ext(S)
if __name__=='__main__':
    print('=== TIC 32000625, data',2*len(S.d.f)*len(S.d.t))
    for TC in (5182,5526,5787,5854,6253):
        f=lambda q:E.chi([(TC,q[2],q[1]-S.out*q[0])]); g=opt(S,f,[19,18,5],[3,3,5]); x,l,s=E.chi([(TC,g[1][2],g[1][1]-S.out*g[1][0])],True); print('C(%d) alone: %.1f'%(TC,g[0]),'K_C %.2f v_C %.2f vsini %.1f light %.3f'%(*g[1],l[0])); c0=g
        for TD in (4912,4464,3996):
            f=lambda q:E.chi([(TC,q[2],q[1]-S.out*q[0]),(TD,0,S.vD(q[3],q[4]))]); g=opt(S,f,np.r_[c0[1],145,17],[3,3,5,25,5]); g=opt(S,f,g[1],[1.5,1.5,3,12,3]); q=g[1]; x,l,s=E.chi([(TC,q[2],q[1]-S.out*q[0]),(TD,0,S.vD(q[3],q[4]))],True); print('   + D(%d): %.1f drop %.1f | K_C %.2f v_C %.2f vsini %.1f kappa %.0f v_D %.2f light'%(TD,x,c0[0]-x,*q),np.round(l,3),'+-',np.round(s,3),flush=True)
    TC=5854; TD=4464; q=None
    f=lambda q:E.chi([(TC,q[2],q[1]-S.out*q[0]),(TD,0,S.vD(q[3],q[4]))]); g=opt(S,f,[19,18,5,145,17],[3,3,5,25,5]); q0=g[1]; b=g[0]
    print('--- pair, best over K1,K2 60-180'); 
    for TA in (4654,4464,4491,4108,3996):
        for vs in (45,60):
            o=min((E.chi([(TC,q0[2],q0[1]-S.out*q0[0]),(TD,0,S.vD(q0[3],q0[4])),(TA,vs,q0[1]+S.vA(K1)),(TA,vs,q0[1]+S.vB(K2))]),K1,K2) for K1 in range(60,181,10) for K2 in range(60,181,10)); K1,K2=o[1:]; x,l,s=E.chi([(TC,q0[2],q0[1]-S.out*q0[0]),(TD,0,S.vD(q0[3],q0[4])),(TA,vs,q0[1]+S.vA(K1)),(TA,vs,q0[1]+S.vB(K2))],True); print('  pair(%d, spin %d): drop %.1f K1 %d K2 %d light'%(TA,vs,b-x,K1,K2),np.round(l,3),'+-',np.round(s,3),flush=True)
