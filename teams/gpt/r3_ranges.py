from r3_profile import *
def intervals(tic):
    m,orig=setup(tic)
    modes=read('modes_'+tic+'.csv')
    best=float(modes[0]['chi2'])
    rows=[];ranges=[]
    def record(sol):
        rows.append(dict(tic=tic,P=m.span/sol[1],delta=sol[0]-best,e=sol[2],mu=sol[3]))
    cand=[]
    for r in modes:
        if float(r['delta'])>10: continue
        a=np.array([float(r['chi2']),m.span/float(r['P_d']),float(r['e']),float(r['M_cycles'])])
        if any(abs(a[1]-b[1])<.001 for b in cand):continue
        cand.append(a)
    for root in cand:
        if any(i[0]<m.span/root[1]<i[1] for i in ranges):continue
        record(root)
        bounds=[]
        for direction in [1,-1]:
            prev=None
            cur=root.copy()
            step=.002
            for _ in range(250):
                x=np.clip(cur[1]+direction*step,m.span/HI,m.span/LO)
                if x==cur[1]:break
                guess=cur[1:].copy()
                if prev is not None:
                    slope=(cur[2:]-prev[2:]);slope[1]-=round(slope[1])
                    guess[1:]+=slope*((x-cur[1])/(cur[1]-prev[1]))
                new=m.optimize(guess,fix=x)
                if new[0]>best+10 or new[2]<1e-5:
                    options=[new,m.optimize(cur[1:],fix=x)]
                    if cur[2]<.15 or new[2]<.001:
                        options.extend(m.optimize([x,.07,phase],fix=x) for phase in np.arange(0,1,.25))
                    new=min(options,key=lambda a:a[0])
                record(new)
                if new[0]>best+10:
                    if step<1.e-5:break
                    step*=.5
                else:
                    prev,cur=cur,new
                    step=min(step*1.35,.025,.04*cur[1])
            bounds.append(m.span/cur[1])
        ranges.append(bounds)
    save('profile_'+tic+'.csv',rows)
    print(tic,np.round(ranges,3),flush=True)
    return [dict(tic=tic,P_low=a,P_high=b) for a,b in ranges]
if __name__=='__main__':
    with ProcessPoolExecutor(5) as pool:
        save('blind_ranges.csv',[r for seq in pool.map(intervals,TICS) for r in seq])
