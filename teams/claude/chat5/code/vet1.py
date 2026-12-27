# Known lists: papers on multiple eclipsing stars (claude1's file), TOI, CTOI, VSX within 3 arcmin with a matching period, Transit Trials
import sys,json,re,csv,subprocess,requests,time;sys.path.insert(0,'code')
import pandas as pd,numpy as np
from concurrent.futures import ThreadPoolExecutor
Q=pd.read_csv('/mnt/user-data/uploads/tess-drift/teams/claude/shared/numbers_in_multiple_star_papers.csv',dtype=str)
toi=pd.read_csv('lists/toi.csv',low_memory=False);ctoi=pd.read_csv('lists/ctoi.csv',low_memory=False)
def vsx(ra,dec,P):
    for k in range(3):
        try:
            u=f"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B/vsx/vsx&-c={ra}{float(dec):+.6f}&-c.rs=180&-out=Name,Type,Period,max,_r&-sort=_r&-out.max=300";q=[l.split('\t') for l in requests.get(u,timeout=60).text.split('\n') if l and not l.startswith('#')][3:];break
        except Exception:time.sleep(3)
    else:return ['VSX not reached'],[]
    near=[f"{v[0].strip()} {v[1].strip()} P{v[2].strip()} {float(v[4]):.0f}\"" for v in q if len(v)>4 and v[4].strip()];hit=[]
    for v in q:
        try:pv=float(v[2])
        except Exception:continue
        for f in(.25,1/3,.5,2/3,1,1.5,2,3,4):
            if abs(P/(pv*f)-1)<.004:hit.append(f"{v[0].strip()} {v[1].strip()} P{pv:.5f} at {float(v[4]):.0f}\"")
    return hit,near[:5]
def look(t,ra,dec,P):
    o={'tic':t};m=Q[Q.apply(lambda r:any(re.search(rf'(?<!\d){t}(?!\d)',str(v)) for v in r.values),axis=1)];o['papers']=[' '.join(str(v) for v in r.values)[:160] for _,r in m.iterrows()][:3];a=toi[toi['TIC ID']==t];o['toi']=[f"{r['TOI']} P{r['Period (days)']} {r['TFOPWG Disposition']}" for _,r in a.iterrows()];b=ctoi[ctoi['TIC ID']==t];o['ctoi']=[f"{r['CTOI']} P{r['Period (days)']}" for _,r in b.iterrows()];o['vsx'],o['near']=vsx(ra,dec,P);return o
if __name__=='__main__':
    J=json.loads(sys.stdin.read())
    with ThreadPoolExecutor(4) as p:R=list(p.map(lambda j:look(*j),J))
    json.dump(R,open(sys.argv[1],'w'),indent=0)
    for r in R:print(r['tic'],'| papers',r['papers'],'| TOI',r['toi'],'| CTOI',r['ctoi'],'| VSX match',r['vsx'],'| near',r['near'])
