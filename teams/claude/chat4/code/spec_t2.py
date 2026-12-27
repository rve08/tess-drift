from same import *
def opt(S,f,x0,step):
    r=minimize(f,x0,method='Nelder-Mead',options=dict(maxiter=600,xatol=1e-3,fatol=1e-3,initial_simplex=np.vstack([x0]+[np.array(x0)+np.eye(len(x0))[i]*step[i] for i in range(len(x0))]))); return r.fun,r.x
if __name__=='__main__':
    S=Same('32000625'); f=lambda q:S.chi([(1,0,S.vC(q[0])),(q[1],0,S.vD(q[2],q[3]))]); b1=opt(S,f,[18.8,.15,145,0],[2,.05,30,5]); print('C + neighbour: chi2 %.1f  K_C %.2f  r_D %.3f kappa %.0f v0 %.1f'%(b1[0],*b1[1]))
    KC,rD,kap,v0=b1[1]; base=b1[0]
    print('one extra broad star that moves with the pair: speed amplitude (negative = like star A, positive = like star B)')
    for vs in (20,50,80):
        print(' vsini',vs); row=[]
        for K in range(-260,261,20):
            g=min((S.chi([(1,0,S.vC(KC)),(rD,0,S.vD(kap,v0)),(r,vs,S.vB(K))]),r) for r in(.03,.06,.1,.15,.2,.3,.45)); row.append('%d:%.1f(r%.2f)'%(K,base-g[0],g[1]))
        print('  ',' '.join(row))
