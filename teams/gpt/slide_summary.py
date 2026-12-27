from slide_fetch import *
def summary():
    rows=list(csv.DictReader(open('slide_results.csv')))
    a=[]
    for r in rows:
        t=r['tic'];s=r['source']
        def get(name):
            path0=R/(name+'.json')
            if path0.exists():return json.loads(path0.read_text())
            return {}
        v=get('vet_'+s);g=get('joint_'+s)
        if not v:continue
        row=dict(tic=t,source=s,control=r['control'],status=r['status'],N=r['N'],nf=r['nf'],score=float(r['score']),tail=float(r['p']),drop=float(r['drop']),flagged=r['flagged'],period=float(r['period']),rvk=float(r['K']),RVrms=float(r['rv_rms']),fixed=float(r['fixed']))
        row.update({k:v.get(k) for k in ['extra','linearblend','ellipse','seasonmin','better','phasefrac','no_flags','amp']})
        if g:row.update(dict(jointP=g['q'][0],jointE=g['q'][1],**{k:g[k] for k in ['perr','ci','slide','plx','ratio','thirdlight','totalM','ast_rms','rv_rms']}))
        for band,tag in [('g_8','g'),('g_5','g5'),('V_6','V'),('g_8_joint','jg'),('V_6_joint','jV')]:
            z=get(f'slide_{t}_{band}')
            row.update({tag+'_'+k:z.get(k) for k in ['n','ratio','e_ratio','better','lag','err']})
        a.append(row)
    if a:
        with open('slide_follow.csv','w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in a for k in r)))
            w.writeheader();w.writerows(a)
    for r in a:
        print(r['tic'],*[round(r[k],2) if r.get(k)!=None else '-' for k in ['score','linearblend','better','period','jointP','ratio','thirdlight','totalM','g_ratio','g_e_ratio','g_better','jg_ratio','jg_e_ratio','jg_better']])
if __name__=='__main__':summary()
