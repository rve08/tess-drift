from po import *
for t in('140736015','142618244','336434532','441804888'):
    s,b,x=run(t);G=[]
    for P in np.geomspace(2,100,26)*YR:
        z=s.fit('tvp',[P],ntop=4,lock=True);d=s.phys(z.x);G.append((P/YR,2*z.cost,d))
    m=min(2*b.cost,min(g[1] for g in G));ok=[g for g in G if g[1]<m+4];print(t,'allowed yr:',[round(g[0],1) for g in ok]);print('   e %.2f-%.2f'%(min(g[2]['e'] for g in ok),max(g[2]['e'] for g in ok)),'m3 %.2f-%.2f'%(min(g[2]['m3'] for g in ok),max(g[2]['m3'] for g in ok)),'size %.2f-%.2f'%(min(g[2]['size'] for g in ok),max(g[2]['size'] for g in ok)),'| dchi2:',[(round(g[0],1),round(g[1]-m)) for g in G if g not in ok][:14],flush=True)
