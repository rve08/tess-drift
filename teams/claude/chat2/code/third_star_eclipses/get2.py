"""TESS files for all planned stars: every sector with a line-up date, and up to three others"""
import sys,json,os,concurrent.futures as cf
sys.path.insert(0,'/home/claude/rv/dep')
from tess2 import names,grab
D='/home/claude/rv/te/';P=json.load(open(D+'plan.json'));grp=sys.argv[1]
def one(u):
    if not u['tic'] or u["Tmag"]>15: return u['id'],0,0
    d=D+f"lc/{u['tic']}/";os.makedirs(d,exist_ok=True);n=0;h=u['hit'][:12];oth=[s for s in u['sec'] if s not in u['hit']];k=max(0,3-len(h));ex=[oth[int(j*(len(oth)-1)/max(1,k-1))] for j in range(min(k,len(oth)))] if oth else []
    for s in sorted(set(h+ex)):
        for p,uu in names(u['tic'],s):
            if grab(uu,d+f's{s:04d}_{p}.fits'): n+=1;break
    return u['tic'],n,len(set(h+ex))
done=json.load(open(D+f'dip_{grp}.json'));L=[u for u in P[grp] if u.get('hit') and u['id'] not in done]
if False: 
    import random;random.seed(7);random.shuffle(L);L=[u for u in L if u['Tmag']<=13.8][:int(sys.argv[2])]
with cf.ThreadPoolExecutor(8) as ex:
    for i,r in enumerate(ex.map(one,L)):
        if i%25==0: print(i,len(L),*r,flush=True)
print('END')
