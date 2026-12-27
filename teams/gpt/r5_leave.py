from r5_orbit import *
def check(tic):
    a=combined(tic)
    groups=[[1,2,3,6,7,9,10,13],[27,28,29,30,33,36,37,39],[61,62,63,64,65,66,67,69],[87,88,89,90,93,94,95,96,97,98],[98]] if tic==ids[0] else [[18,19],[25],[26],[25,26],[52,53],[58,59],[73],[86]]
    res=[]
    for group in groups:
        rows=[r for r in a if r['sector'] not in group]
        m=Fit(tic,rows)
        allsol=m.search(n=70)
        p0=751 if tic==ids[0] else 583
        hit=min([r for r in allsol if abs(m.span/r[1]/p0-1)<.08],key=lambda r:r[0],default=None)
        if hit is None:continue
        rival=next(r for r in allsol if abs(m.span/r[1]/p0-1)>=.08)
        res.append(dict(tic=tic,removed=' '.join(map(str,group)),P=m.span/hit[1],chi=hit[0],rival=m.span/rival[1],delta=rival[0]-hit[0]))
        save('r5_omit_'+tic+'.csv',res)
        print(res[-1],flush=True)
if __name__=='__main__':
    with ProcessPoolExecutor(2) as pool:list(pool.map(check,ids))
