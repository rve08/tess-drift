import json,collections,sys,numpy as np;sys.path.insert(0,'claude');import shared as sh
E=json.load(open('data/dips.json'));G=[e for e in E if e[5]>7 and e[7]>.4]
def nsh(e):return len({g[0] for g in E if g[1]==e[1] and g[0]!=e[0] and abs(g[4]-e[4])<.3})
G=[e for e in G if nsh(e)<3];ck={}
def info(t):
    if t not in ck:
        r,c=sh.clock(t);ck[t]=(r,c)
    return ck[t]
S={-1:collections.defaultdict(list),1:collections.defaultdict(list)}
for e in G:
    r,c=info(e[0]);P=c['p'][1];ph=((e[4]-c['p'][0])/P)%1;ps=((c['s'][0]-c['p'][0])/P)%1 if 's' in c else None;hw=r['hw']/24/P;h=max(e[3]/2/P,0)
    near=min(ph,1-ph)<hw+min(h,.25)*.6 or (ps is not None and abs((ph-ps+.5)%1-.5)<hw+min(h,.25)*.6)
    S[e[2]][e[0]].append((e[4],e[1],e[3],e[5],e[6],round(ph,3),bool(near),P))
for sg,nm in((-1,'DIPS'),(1,'BUMPS')):
    n=0;print('=====',nm)
    for t,L in sorted(S[sg].items(),key=lambda kv:-max(x[3] for x in kv[1])):
        P=L[0][7]
        # events that repeat at the same orbital phase belong to the pair (only meaningful if the window is short compared with P)
        keep=[x for x in L if not(x[2]<.5*P and sum(abs((x[5]-y[5]+.5)%1-.5)<.03 for y in L)>=3) and not(x[6] and x[2]<.5*P)]
        if not keep:continue
        n+=1;print(f"{t:>11} P={P:7.3f} events {len(L):3d} left {len(keep):2d}:",' | '.join(f"S{x[1]} t={x[0]:.2f} w={x[2]*24:.0f}h score {x[3]:.0f} depth {-x[4]*100:.2f}% ph {x[5]:.2f}" for x in sorted(keep,key=lambda x:-x[3])[:6]))
    print('stars with something left:',n)
