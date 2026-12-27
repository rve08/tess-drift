# notebook cells of job 53-c2-a in order, as run (one shared memory)

import subprocess
r=subprocess.run("grep -v END getE.log | tail -2; grep -v END getN.log | tail -2; ls lc | wc -l; du -sh lc; python3 dip.py E > dipE.log 2>&1; tail -2 dipE.log",shell=True,capture_output=True,text=True,cwd='/home/claude/rv/te');print(r.stdout[-1500:],r.stderr[-800:])
import json
O=json.load(open('/home/claude/rv/te/dip_E.json'));P={u['id']:u for u in json.load(open('/home/claude/rv/te/plan.json'))['E']}
R=[]
for i,o in O.items():
    for w in o.get('win',[]): R.append((o['tic'],w,P[i]))
print(len(O),'stars',sum('fail' in o for o in O.values()),'failed',len(R),'windows')
R.sort(key=lambda x:-x[1]['z'])
for t,w,u in R[:45]: print(t,'G %.1f lap %.1f pair %.3f i %.1f+-%.1f'%(u['G'],u['Plap'],u['Ppair'],u['i'],u['si']),'S%d T %.2f+-%.2f found %.2f'%(w['sec'],w['T'],w['eT'],w['t']),'z %.1f depth %.3f len %.2f p %s cov %.2f'%(w['z'],w['depth'],w['len'],w['p'] and round(w['p'],3),w['cov']))


# ---- next cell ----

import subprocess
r=subprocess.run("PYTHONPATH=. python3 pair.py E",shell=True,capture_output=True,text=True,cwd='/home/claude/rv/te');print(r.stdout[-22000:],r.stderr[-800:])


# ---- next cell ----

import os,sys,json,numpy as np,matplotlib
try:
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
except (KeyError, OSError):
    print("figure helpers not loaded"); apply_figure_style=check_figure=lambda *a,**k:None
import matplotlib.pyplot as plt
sys.path.insert(0,'/home/claude/rv/te')
from dip import *
apply_figure_style()
CA=os.environ['CS_WORKDIR']+'/.cache/';os.makedirs(CA,exist_ok=True)
def sheet(L,name,pad=9):
    """L = list of (u, window). Raw light with the pair's mean curve, and what is left below it"""
    n=len(L);fig,ax=plt.subplots(n,1,figsize=(11,1.75*n),layout='constrained');ax=np.atleast_1d(ax)
    for a,(u,w) in zip(ax,L):
        f=sorted(glob.glob(D+f"lc/{u['tic']}/s{w['sec']:04d}_*.fits"));x=raw(f[0],u['ra'],u['dec']);wins=[(q[0]-2*q[1]-1,q[0]+2*q[1]+1) for q in u['win']];c=clean([x],u['Ppair'],wins)[0];s,t,y=x[0],x[1],x[2]
        a.plot(t,y,'.',ms=1.8,color='#222222');lo=np.percentile(y,.3)
        if c[2] is not None: a.plot(t,1+c[2]+lo-1.02*max(.02,0),'.',ms=1.8,color='#1f5fa8')
        for q in u['win']:
            if t[0]-8<q[0]<t[-1]+8: a.axvspan(q[0]-2*q[1],q[0]+2*q[1],color='#f3d9cc',lw=0,zorder=0);a.axvline(q[0],color='#b8481a',lw=.8,zorder=0)
        a.set_xlim(t[0]-.3,t[-1]+.3);v=1+c[2]+lo-1.02*.02 if c[2] is not None else y;a.set_ylim(min(np.percentile(v,.02),lo)-.01,np.percentile(y,99.9)+.01)
        a.set_title(f"TIC {u['tic']} S{w['sec']} {os.path.basename(f[0])[6:-5]} G {u['G']:.1f} lap {u['Plap']:.1f} pair {u['Ppair']:.3f} d | found {w['t']:.2f}, depth {w['depth']:.3f}, z {w['z']:.0f}",fontsize=8)
    fig.savefig(CA+name,dpi=110);plt.close(fig)
P={u['id']:u for u in json.load(open(D+'plan.json'))['E']};O=json.load(open(D+'dip_E.json'))
def good(o): p=o.get('pair');return bool(p) and ((p['gain']>1.6*max(p['wrong'],.02) and p['depth']>.004) or p['depth']>.012 and p['gain']>.4 or p['depth']>.05)
C=[]
for i,o in O.items():
    W=[w for w in o.get('win',[]) if w['z']>=6 and w['p'] is not None and w['p']<=.01]
    if W and good(o): C.append((P[i],max(W,key=lambda w:w['z']),len(W)))
C.sort(key=lambda x:-x[1]['z']);print(len(C),[x[0]['tic'] for x in C]);json.dump([(u['id'],w) for u,w,_ in C],open(D+'review_E.json','w'))
for j in range(0,len(C),7): sheet([(u,w) for u,w,_ in C[j:j+7]],f'E{j//7}.png')


# ---- next cell ----

import subprocess
r=subprocess.run("for g in E N F; do PYTHONPATH=. python3 dip.py $g > dip$g.log 2>&1; tail -1 dip$g.log; PYTHONPATH=. python3 pair.py $g > pair$g.log 2>&1; tail -1 pair$g.log; done",shell=True,capture_output=True,text=True,cwd='/home/claude/rv/te');print(r.stdout[-1500:],r.stderr[-800:])


# ---- next cell ----

import os,sys,json,numpy as np,matplotlib
try:
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
except (KeyError, OSError):
    print("figure helpers not loaded"); apply_figure_style=check_figure=lambda *a,**k:None
import matplotlib.pyplot as plt
for m in('dip','known'): sys.modules.pop(m,None)
sys.path.insert(0,'/home/claude/rv/te')
from dip import *
from known import KN
apply_figure_style()
CA=os.environ['CS_WORKDIR']+'/.cache/'
def sheet(L,name):
    n=len(L);fig,ax=plt.subplots(n,2,figsize=(14,1.45*n),layout='constrained',width_ratios=[1,1])
    for a,(u,w) in zip(ax,L):
        f=sorted(glob.glob(D+f"lc/{u['tic']}/s*.fits"));S=[x for x in(raw(q,u['ra'],u['dec']) for q in f) if x];wins=[(q[0]-2*q[1]-1,q[0]+2*q[1]+1) for q in u['win']];C=clean(S,u['Ppair'],[x for x in wins if any((s[1][0]<x[1])&(s[1][-1]>x[0]) for s in S)]);j=[i for i,s in enumerate(S) if s[0]==w['sec']][0];t,y=S[j][1],S[j][2];r=C[j][2]
        a[0].plot(t,y,'.',ms=1.5,color='#222222');a[0].set_ylim(max(np.percentile(y,.05),.3)-.01,np.percentile(y,99.5)+.01)
        if r is not None: a[1].plot(t,r,'.',ms=1.5,color='#1f5fa8');lo=min(-1.6*w['depth'],-5*np.std(np.clip(r,-.02,.02)));a[1].set_ylim(max(lo,-.6),max(.4*w['depth'],3*np.std(np.clip(r,-.02,.02))))
        for b in a:
            for q in u['win']:
                if t[0]-8<q[0]<t[-1]+8: b.axvspan(q[0]-2*q[1],q[0]+2*q[1],color='#f3d9cc',lw=0,zorder=0);b.axvline(q[0],color='#b8481a',lw=.8,zorder=0)
            b.set_xlim(t[0]-.3,t[-1]+.3);b.tick_params(labelsize=7)
        a[1].axvline(w['t'],color='#1f9e5a',lw=.8,ls=':')
        a[0].set_title(f"TIC {u['tic']} {KN.get(u['tic'],'')} S{w['sec']} G{u['G']:.1f} lap {u['Plap']:.1f} pair {u['Ppair']:.3f} i {u['i']:.1f}",fontsize=8);a[1].set_title(f"without the pair | {w['t']:.2f} off {w['t']-w['T']:+.2f}/{w['eT']:.1f} depth {w['depth']:.3f} len {w['len']*24:.0f} h z {w['z']:.0f} p {w['p']}",fontsize=8)
    fig.savefig(CA+name,dpi=105);plt.close(fig)
def cands(g):
    P={u['id']:u for u in json.load(open(D+'plan.json'))[g]};O=json.load(open(D+f'dip_{g}.json'));Q=json.load(open(D+f'pair_{g}.json')) if os.path.exists(D+f'pair_{g}.json') else {};S=[];Ls=[]
    for i,o in O.items():
        if i not in P: continue
        W=[w for w in o.get('win',[]) if w['z']>=6 and w['p'] is not None and w['p']<=.01];p=Q.get(i);seen=bool(p) and ((p['gain']>1.6*max(p['wrong'],.02) and p['depth']>.004) or (p['depth']>.012 and p['gain']>.4) or p['depth']>.05)
        if W: (S if seen else Ls).append((P[i],sorted(W,key=lambda w:-w['z']),p))
    S.sort(key=lambda x:-x[1][0]['z']);Ls.sort(key=lambda x:-x[1][0]['z']);return S,Ls,O,P,Q
S,Ls,O,P,Q=cands('E');print(len(O),'searched; pair seen & candidate',len(S),'; pair not seen & candidate',len(Ls))
for u,W,p in S: print(u['tic'],KN.get(u['tic'],''),'lap %.1f pair %.3f'%(u['Plap'],u['Ppair']),len(W),'of',len(O[u['id']]['win']),' '.join('S%d %+.1f/%.1f d%.3f L%.0fh z%.0f;'%(w['sec'],w['t']-w['T'],w['eT'],w['depth'],w['len']*24,w['z']) for w in W[:4]))
for j in range(0,len(S),9): sheet([(u,W[0]) for u,W,_ in S[j:j+9]] if len(S[j:j+9])>1 else [(S[j][0],S[j][1][0])]*2,f'F{j//9}.png')


# ---- next cell ----

import subprocess
r=subprocess.run("PYTHONPATH=. python3 dip.py F | tail -1; PYTHONPATH=. python3 pair.py F | tail -1",shell=True,capture_output=True,text=True,cwd='/home/claude/rv/te');print(r.stdout[-300:],r.stderr[-300:])
S,Ls,O,P,Q=cands('N');print('NO TILT',len(O),'searched; pair seen & candidate',len(S),'; pair not seen & candidate',len(Ls))
for u,W,p in S: print(u['tic'],KN.get(u['tic'],''),'G%.1f lap %.1f pair %.3f'%(u['G'],u['Plap'],u['Ppair']),len(W),'of',len(O[u['id']]['win']),' '.join('S%d %+.1f/%.1f d%.3f L%.0fh z%.0f;'%(w['sec'],w['t']-w['T'],w['eT'],w['depth'],w['len']*24,w['z']) for w in W[:4]))
json.dump([(u,W) for u,W,_ in S],open(D+'review_N.json','w'))
for j in range(0,len(S),9): sheet([(u,W[0]) for u,W,_ in S[j:j+9]] if len(S[j:j+9])>1 else [(S[j][0],S[j][1][0])]*2,f'N{j//9}.png')


# ---- next cell ----

S,Ls,O,P,Q=cands('F');print('FAR',len(O),'searched; pair seen & candidate',len(S),'; pair not seen & candidate',len(Ls))
for u,W,p in S+Ls: print(u['tic'],KN.get(u['tic'],''),'G%.1f lap %.1f pair %.3f i %.0f'%(u['G'],u['Plap'],u['Ppair'],u['i']),len(W),'of',len(O[u['id']]['win']),' '.join('S%d %+.1f/%.1f d%.3f L%.0fh z%.0f;'%(w['sec'],w['t']-w['T'],w['eT'],w['depth'],w['len']*24,w['z']) for w in W[:3]))
A=S+Ls
for j in range(0,len(A),10): sheet([(u,W[0]) for u,W,_ in A[j:j+10]] if len(A[j:j+10])>1 else [(A[j][0],A[j][1][0])]*2,f'X{j//10}.png')


# ---- next cell ----

def compact(L,name,nc=3):
    n=len(L);nr=int(np.ceil(n/nc));fig,ax=plt.subplots(nr,nc,figsize=(16,1.35*nr),layout='constrained');ax=ax.ravel()
    for b in ax[n:]: b.axis('off')
    for b,(u,W) in zip(ax,L):
        w=W[0];f=sorted(glob.glob(D+f"lc/{u['tic']}/s{w['sec']:04d}_*.fits"));x=raw(f[0],u['ra'],u['dec']);t,y=x[1],x[2];b.plot(t,y,'.',ms=1.3,color='#222222');b.set_ylim(max(np.percentile(y,.05),.3)-.01,np.percentile(y,99.5)+.01)
        for q in u['win']:
            if t[0]-8<q[0]<t[-1]+8: b.axvspan(q[0]-2*q[1],q[0]+2*q[1],color='#f3d9cc',lw=0,zorder=0)
        b.set_xlim(t[0]-.3,t[-1]+.3);b.tick_params(labelsize=6);b.set_title(f"{u['tic']} {KN.get(u['tic'],'')} S{w['sec']} G{u['G']:.1f} lap {u['Plap']:.1f} pair {u['Ppair']:.3f} {len(W)}/{len(O_[u['id']]['win'])} d{w['depth']:.2f}",fontsize=7)
    fig.savefig(CA+name,dpi=100);plt.close(fig)
for g in 'EN':
    S_,L_,O_,P_,Q_=cands(g);print(g,len(L_))
    for j in range(0,len(L_),30): compact([(u,W) for u,W,_ in L_[j:j+30]],f'L{g}{j//30}.png')


# ---- next cell ----

PL=json.load(open(D+'plan.json'));U={u['tic']:u for k in 'FNE' for u in PL[k]}
def allsec(t,name,P0=None,resid=False,ylo=None):
    u=dict(U[t]);P0=P0 or u['Ppair'];f=sorted(glob.glob(D+f"lc/{t}/s*.fits"));S=[x for x in(raw(q,u['ra'],u['dec']) for q in f) if x];wins=[(q[0]-2*q[1]-1,q[0]+2*q[1]+1) for q in u['win']]
    if resid: C=clean(S,P0,[])
    n=len(S);fig,ax=plt.subplots(int(np.ceil(n/2)),2,figsize=(15,1.7*np.ceil(n/2)),layout='constrained',squeeze=False);ax=ax.ravel()
    for b in ax[n:]: b.axis('off')
    for i,(b,x) in enumerate(zip(ax,S)):
        t_,y=x[1],x[2]
        if resid and C[i][2] is not None: y=1+C[i][2]
        b.plot(t_,y,'.',ms=1.6,color='#1f5fa8' if resid else '#222222');b.set_ylim(ylo if ylo else max(np.percentile(y,.05),.3)-.01,np.percentile(y,99.5)+.01)
        for q in u['win']:
            if t_[0]-8<q[0]<t_[-1]+8: b.axvspan(q[0]-2*q[1],q[0]+2*q[1],color='#f3d9cc' if q[2]==0 else '#d5e3f2',lw=0,zorder=0)
        b.set_xlim(t_[0]-.3,t_[-1]+.3);b.tick_params(labelsize=7);b.set_title(f"{t} S{x[0]} {'res' if resid else ''} lap {u['Plap']:.2f}+-? pair {P0:.4f}",fontsize=8)
    fig.savefig(CA+name,dpi=95);plt.close(fig)
allsec('353151196','a353.png');allsec('382047529','a382.png');allsec('388198040','a388.png');allsec('59514402','a595.png');allsec('144848462','a144.png');allsec('270848701','a270.png');allsec('258357631','a258.png')


# ---- next cell ----

allsec('421256472','b421.png',resid=True);allsec('170740143','b170.png',resid=True);allsec('298605890','b298.png',resid=True);allsec('322159738','b322.png',resid=True);allsec('81406716','b814.png',resid=True)
for t in('421256472','170740143','298605890','322159738','81406716','382047529','353151196','388198040','270848701'): print(t,'e %.3f'%U[t]['e'],'line-ups',[(round(w[0],1),round(w[1],1),w[2]) for w in U[t]['win'] if any(abs(w[0]-(s[0]+s[1])/2)<20 for s in [json.load(open(D+'sectors.json')).get(str(q),(0,0)) for q in U[t]['sec']])])


# ---- next cell ----

import subprocess
r=subprocess.run("PYTHONPATH=. python3 find.py",shell=True,capture_output=True,text=True,cwd='/home/claude/rv/te');print(r.stdout[-600:],r.stderr[-800:])
import json,numpy as np
from collections import Counter
O=json.load(open('/home/claude/rv/te/finds.json'))
T=np.array([o['t'] for o in O]);tc=np.array([o['tic'] for o in O])
for o in O: o['crowd']=len(set(tc[(abs(T-o['t'])<.25)])-{o['tic']})
G=[o for o in O if o['rep']<.35 and o['z']>=8 and o['crowd']<=2 and o['mode']=='pair off']
print(len(O),len(G),Counter(o['grp'] for o in G),{k:len({o['tic'] for o in G if o['grp']==k}) for k in 'EFN'})


# ---- next cell ----

import sys;sys.path.insert(0,D);from known import KN
O=json.load(open(D+'finds.json'));T=np.array([o['t'] for o in O]);tc=np.array([o['tic'] for o in O])
for o in O: o['crowd']=len(set(tc[(abs(T-o['t'])<.25)])-{o['tic']})
pr={k:json.load(open(D+f'pair_{k}.json')) for k in 'EFN'}
print(type(pr['E']),list(pr['E'].items())[:2] if isinstance(pr['E'],dict) else pr['E'][:2])
from collections import defaultdict
def lst(g,minz=8):
    B=defaultdict(list)
    for o in O:
        if o['grp']==g and o['rep']<.35 and o['z']>=minz and o['crowd']<=2: B[o['tic']].append(o)
    return B
for g in 'F':
    for t,L in lst(g,6).items():
        u=U[t];print(g,t,KN.get(t,''),'G%.1f lap %.2f pair %.3f i %s'%(u['G'],u['Plap'],u['Ppair'],u.get('i')),' | '.join('S%d %.2f d%.3f L%.0f %s'%(o['s'],o['t'],o['d'],o['L'],o['mode'][:4]) for o in sorted(L,key=lambda o:o['t'])[:8]))


# ---- next cell ----

def seen(p): return p and ((p['gain']>1.6*max(p['wrong'],.02) and p['depth']>.004) or (p['depth']>.012 and p['gain']>.4) or p['depth']>.05)
ids={u['tic']:u for k in 'FNE' for u in PL[k]}
def rep(L,P,eP):
    o=[]
    for i,a in enumerate(L):
        for b in L[i+1:]:
            n=round((b['t']-a['t'])/P)
            if n<1: continue
            r=(b['t']-a['t'])-n*P
            if abs(r)<3*n*eP+.3 and 3*n*eP<.12*P: o.append((round(a['t'],2),round(b['t'],2),n,round((b['t']-a['t'])/n,3)))
    return o
for g in 'EN':
    B=lst(g,7);k=0
    print('=====',g,len(B))
    for t,L in B.items():
        u=ids[t];p=pr[g].get(u['id']);s=seen(p);L=sorted(L,key=lambda o:o['t'])
        if not s: continue
        k+=1
        eP=float(u.get('ePlap') or u.get('eP') or np.nan)
        print(t,KN.get(t,''),'G%.1f lap %.2f pair %.3f i %s n%d'%(u['G'],u['Plap'],u['Ppair'],None if u.get('i') is None else round(u['i'],1),len(L)),' '.join('S%d:%.2f/%.3f/%.0f'%(o['s'],o['t'],o['d'],o['L']) for o in L[:7]))
    print(k)
print(U['421256472'].keys())


# ---- next cell ----

def tile(rows,name,w=9,hw=None,cols=3):
    """rows: (tic, sector, t0, half width days, resid)"""
    n=len(rows);fig,ax=plt.subplots(int(np.ceil(n/cols)),cols,figsize=(16,2.0*np.ceil(n/cols)),layout='constrained',squeeze=False);ax=ax.ravel()
    for b in ax[n:]: b.axis('off')
    memo={}
    for b,(t,s,t0,h,res) in zip(ax,rows):
        u=ids[t]
        f=[x for x in glob.glob(D+f"lc/{t}/s*.fits")]
        if t not in memo:
            S=[x for x in(raw(q,u['ra'],u['dec']) for q in sorted(f)) if x];memo[t]=(S,clean(S,u['Ppair'],[]))
        S,C=memo[t]
        for x,c in zip(S,C):
            if x[0]!=s: continue
            y=1+c[2] if(res and c[2] is not None) else x[2];k=abs(x[1]-t0)<h;b.plot(x[1][k],y[k],'.',ms=2.5,color='#1f5fa8' if res else '#222222')
        for q in u['win']:
            if abs(q[0]-t0)<h+2*q[1]: b.axvspan(max(q[0]-2*q[1],t0-h),min(q[0]+2*q[1],t0+h),color='#f3d9cc' if q[2]==0 else '#d5e3f2',lw=0,zorder=0)
        b.set_xlim(t0-h,t0+h);b.tick_params(labelsize=7);b.set_title(f"{t} S{s} lap {u['Plap']:.1f} pair {u['Ppair']:.3f} G{u['G']:.1f}",fontsize=8)
    fig.savefig(CA+name,dpi=90);plt.close(fig)
tile([('291661701',38,2347,14,0),('291661701',65,3082,14,0),('291661701',102,4138,14,0),('395014470',11,1611,6,0),('395014470',11,1611,6,1),('353358946',43,2478,6,0),('236344738',51,2703,14,0),('331133895',66,3110,14,0),('331133895',93,3840,14,0),('435262180',42,2459,13,0),('435262180',43,2486,13,0),('95928255',8,1530,13,0),('95928255',35,2267,13,0),('33825824',9,1556,13,0),('33825824',36,2293,13,0),('462195695',9,1556,13,0),('462195695',10,1582,13,0),('444529170',85,3634,5,1)],'t1.png')


# ---- next cell ----

tile([('353151196',54,2790.6,1.6,0),('353151196',54,2790.6,1.6,1),('353151196',81,3526,1.6,0),('421256472',65,3094.6,1.2,0),('421256472',65,3094.6,1.2,1),('421256472',101,4103.6,1.2,1),
 ('382047529',37,2316.2,1.6,0),('382047529',99,4070.1,1.2,0),('382047529',100,4084.3,1.6,0),('270848701',35,2260.8,1.6,0),('270848701',36,2303.5,1.6,0),('270848701',62,2990.8,1.6,0),
 ('270848701',63,3033.7,1.6,0),('270848701',9,1551.9,1.6,0),('270848701',63,3015,1.6,0),('258357631',20,1857.3,1.6,0),('322159738',19,1819.1,1.6,0),('322159738',19,1819.1,1.6,1),('170740143',15,1712.1,1.2,0),('144848462',80,3481.5,2,0),('144848462',80,3495.9,2,0),('144848462',80,3500.7,2,0),('144848462',80,3493,13,0),('170740143',15,1718,8,0)],'z1.png')


# ---- next cell ----

for t in('388198040','144848462','59514402','382047529','270848701','353151196','421256472'):
    L=sorted([o for o in O if o['tic']==t],key=lambda o:o['t']);print(t,'type',U[t]['typ'],'sig',U[t]['sig'],'e',round(U[t]['e'],3),'|',' '.join('S%d:%.2f/%.3f/%.0f/%.1f%s'%(o['s'],o['t'],o['d'],o['L'],o['rep'],o['mode'][0]) for o in L[:60]))
rows=[('388198040',s,t0,.8,0) for s,t0 in[(1,1326.9),(1,1344.5),(12,1628.1),(12,1645.7),(27,2046.7),(27,2053.3),(39,2365.7),(39,2372.2),(39,2383.4),(39,2389.9),(65,3074.4),(65,3081),(65,3092.1),(66,3098.6),(66,3109.8),(67,3127.6),(67,3134.2),(67,3145.2),(67,3151.8),(93,3836.3),(93,3854.1),(94,3860.8),(94,3871.8),(95,3889.5)]]
tile(rows,'z388.png',cols=4)


# ---- next cell ----

import csv
def gph(t):
    R=list(csv.DictReader(open(D+f'gp/{t}.csv')));o=[]
    for r in R:
        try: o.append((float(r['g_obs_time'])-1802.5,float(r['g_mag']),float(r['bp_mag'] or 'nan'),float(r['rp_mag'] or 'nan')))
        except ValueError: pass
    return np.array(o)
LAP={'353151196':(133.25,2.7753,2790.6),'421256472':(77.615,2.3245,3094.62),'382047529':(80.368,8.57,2316.2),'388198040':(17.721,1.7927,3074.41),'59514402':(22.113,10.93,2427.19),'270848701':(42.945,.4542,3033.72),'258357631':(72.14,.263,1857.4),'144848462':(4.775,1.365,3481.47),'322159738':(154.73,.258,1819.14),'170740143':(675.67,2.1514,1711.89),'298605890':(257.08,2.8193,3485.46)}
fig,ax=plt.subplots(11,3,figsize=(16,22),layout='constrained')
for a,(t,(P,p,T0)) in zip(ax,LAP.items()):
    g=gph(t);med=np.median(g[:,1]);ph=((g[:,0]-T0)/P+.5)%1-.5;a[0].plot(ph,g[:,1],'k.',ms=4);a[0].invert_yaxis();a[0].set_title(f'{t} lap {P} n={len(g)}',fontsize=8)
    k=abs(ph)<3/P;a[1].plot(ph[k]*P,g[k,1],'k.',ms=5);a[1].set_xlim(-3,3);a[1].invert_yaxis();a[1].set_title('near dip, days',fontsize=8)
    a[2].plot((g[:,0]/p)%1,g[:,1],'k.',ms=4);a[2].invert_yaxis();a[2].set_title(f'on pair {p}',fontsize=8)
fig.savefig(CA+'gp1.png',dpi=65);plt.close(fig)


# ---- next cell ----

# pair fold with an extra pair of dips: which outer lap agrees with TESS dips and Gaia visits? TIC 144848462
u=ids['144848462'];S=[x for x in(raw(q,u['ra'],u['dec']) for q in sorted(glob.glob(D+'lc/144848462/s*.fits'))) if x];C=clean(S,u['Ppair'],[(3480.6,3482.3),(3495.2,3496.6),(3500.1,3501.3)]);s,t,r,te,c,p,mul,m=C[0]
print('pair',p,mul,'noise',1.4826*np.median(abs(r)))
fig,ax=plt.subplots(3,1,figsize=(15,9),layout='constrained');ax[0].plot(t,S[0][2],'k.',ms=2);ax[1].plot(t,r,'.',ms=2,color='#1f5fa8');ax[1].set_ylim(-.16,.05)
for w in u['win']:
    for b in ax[:2]:
        if t[0]<w[0]<t[-1]: b.axvspan(w[0]-w[1],w[0]+w[1],color='#f3d9cc' if w[2]==0 else '#d5e3f2',lw=0,zorder=0)
g=gph('144848462');ph=((g[:,0]-3483.24)/p)%1;ax[2].plot(ph,g[:,1],'k.');ax[2].invert_yaxis()
fig.savefig(CA+'c144.png',dpi=75);plt.close(fig)
print([ (round(w[0],2),round(w[1],2),w[2]) for w in u['win'] if 3470<w[0]<3515])
i=np.argsort(g[:,0]);
print('\n'.join('%.3f %.3f bp-rp %.3f pairph %.3f'%(a,b,x-y,((a-3483.24)/p)%1) for a,b,x,y in g[i]))


# ---- next cell ----

from astropy.wcs import WCS
from scipy.optimize import least_squares
from astropy.io import fits
def cutload(t,s):
    h=fits.open(D+f'cut/{t}_{s:04d}.fits');d=h[1].data;tt=np.array(d['TIME'],float);F=np.array(d['FLUX'],float);q=np.array(d['QUALITY']);w=WCS(h[2].header);h.close();k=np.isfinite(tt)&((q&(1|2|4|8|16|32|128|2048))==0)&np.isfinite(F).all((1,2))&(F.sum((1,2))!=0);return tt[k],F[k],w
def g2d(p,X,Y): a,x,y,s,b,bx,by=p;return a*np.exp(-((X-x)**2+(Y-y)**2)/2/s**2)+b+bx*(X-6)+by*(Y-6)
def fitimg(I,x0,y0,err):
    Y,X=np.mgrid[:I.shape[0],:I.shape[1]];m=(abs(X-x0)<4)&(abs(Y-y0)<4);best=None
    for dx in(-1,0,1):
        for dy in(-1,0,1):
            f=least_squares(lambda p:((g2d(p,X,Y)-I)[m])/err,[np.nanmax(I[m]),x0+dx,y0+dy,.8,0,0,0],bounds=([-np.inf,x0-4,y0-4,.5,-np.inf,-np.inf,-np.inf],[np.inf,x0+4,y0+4,1.6,np.inf,np.inf,np.inf]))
            if best is None or f.cost<best.cost: best=f
    return best.x
def diffpix(t,s,ins,outs,label):
    """ins, outs: lists of (a,b) times"""
    u=ids[t];tt,F,w=cutload(t,s);bg=np.percentile(F.reshape(len(F),-1),12,axis=1);G=F-bg[:,None,None]
    I=np.any([(tt>a)&(tt<b) for a,b in ins],0);Oo=np.any([(tt>a)&(tt<b) for a,b in outs],0);
    if I.sum()<3 or Oo.sum()<3: print(t,s,label,'no frames',I.sum(),Oo.sum());return
    A=np.median(G[Oo],0);B=np.median(G[I],0);Df=A-B;x0,y0=w.all_world2pix([[u['ra'],u['dec']]],0)[0]
    boot=[]
    rng=np.random.default_rng(1);i1=np.where(I)[0];i2=np.where(Oo)[0]
    for _ in range(25):
        a=rng.choice(i1,len(i1));b=rng.choice(i2,len(i2));d=np.median(G[b],0)-np.median(G[a],0);p=fitimg(d,x0,y0,1);boot.append(p[1:3])
    p=fitimg(Df,x0,y0,1);pA=fitimg(A,x0,y0,1);e=1.4826*np.median(abs(np.array(boot)-np.median(boot,0)),0)
    ap=lambda M:M[int(round(y0))-1:int(round(y0))+2,int(round(x0))-1:int(round(x0))+2].sum()
    print(f"{t} S{s} {label}: star at {x0:.2f},{y0:.2f}; lost light at {p[1]:.2f}+-{e[0]:.2f},{p[2]:.2f}+-{e[1]:.2f} -> {np.hypot(p[1]-x0,p[2]-y0):.2f} px = {21*np.hypot(p[1]-x0,p[2]-y0):.0f}\"; light centre {pA[1]:.2f},{pA[2]:.2f}; depth in 3x3 {ap(Df)/ap(A):.3f}; frames {I.sum()}/{Oo.sum()}")
    return A,Df,(x0,y0),p,w
R={}
R['353 a']=diffpix('353151196',54,[(2790.12,2790.24)],[(2789.96,2790.05),(2790.32,2790.6)],'dip 1')
R['353 b']=diffpix('353151196',54,[(2790.98,2791.07)],[(2790.6,2790.85),(2791.4,2791.6)],'dip 2')
R['353 p']=diffpix('353151196',54,[(2789.82,2789.88)],[(2789.4,2789.65),(2790.32,2790.6)],'pair')
R['421 a']=diffpix('421256472',65,[(3094.52,3094.75)],[(3093.9,3094.2),(3095.05,3095.2)],'extra')
R['421 b']=diffpix('421256472',101,[(4103.53,4103.73)],[(4103.0,4103.25),(4104.0,4104.3)],'extra')
R['421 p']=diffpix('421256472',65,[(3095.32,3095.44)],[(3095.0,3095.18),(3095.6,3095.75)],'pair')
R['270 a']=diffpix('270848701',36,[(2303.2,2303.35),(2303.55,2303.7)],[(2302.7,2302.85),(2304.45,2304.65),(2302.2,2302.4)],'extra')
R['270 b']=diffpix('270848701',63,[(3033.5,3033.65),(3033.82,3034.0)],[(3032.5,3032.7),(3034.75,3034.95),(3032.95,3033.15)],'extra')
R['270 p']=diffpix('270848701',36,[(2302.05,2302.12)],[(2301.8,2301.95),(2302.2,2302.45)],'pair')
R['322 a']=diffpix('322159738',19,[(1819.0,1819.4)],[(1817.6,1818.4),(1820,1820.8)],'extra')
R['322 p']=diffpix('322159738',19,[(1817.0+0.2,1817.24)],[(1817.0,1817.05)],'(pair rough)')
R['170 a']=diffpix('170740143',15,[(1711.82,1711.96)],[(1712.2,1712.6),(1712.9,1713.5)],'extra')
R['170 p']=diffpix('170740143',15,[(1713.8,1713.86)],[(1713.2,1713.6),(1714.1,1714.6)],'pair')
R['258 a']=diffpix('258357631',20,[(1857.0,1857.2)],[(1858.0,1858.8)],'broad')
R['258 b']=diffpix('258357631',20,[(1857.25,1857.45)],[(1858.0,1858.8)],'deep')
R['144 a']=diffpix('144848462',80,[(3495.75,3496.0)],[(3496.4,3496.65),(3494.45,3494.65),(3495.1,3495.25)],'extra 2')
R['144 b']=diffpix('144848462',80,[(3500.55,3500.8)],[(3501.25,3501.45),(3499.95,3500.0),(3499.15,3499.4)],'extra 3')
R['144 p']=diffpix('144848462',80,[(3496.86,3496.94)],[(3496.4,3496.65),(3497.1,3497.35)],'pair')
R['382 a']=diffpix('382047529',37,[(2316.08,2316.35)],[(2315.65,2315.8),(2316.7,2317.2)],'extra')
R['382 p']=diffpix('382047529',37,[(2311.05,2311.2)],[(2310.4,2310.8),(2311.5,2311.9)],'8.57-d dip')
R['595 a']=diffpix('59514402',55,[(2800.88,2800.99)],[(2800.3,2800.7),(2801.2,2801.6)],'10.9-d dip')
R['595 p']=diffpix('59514402',55,[(2803.0,2803.25)],[(2802.2,2802.6),(2803.7,2804.1)],'22-d dip')
R['388 a']=diffpix('388198040',27,[(2046.65,2046.77)],[(2046.42,2046.52),(2046.9,2047.2)],'17.7-d dip')
R['388 p']=diffpix('388198040',27,[(2046.1,2046.2)],[(2045.5,2045.9),(2046.9,2047.2)],'1.79-d eclipse')


# ---- next cell ----

import numpy as np,json,csv,io,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
A='/home/claude/rv/le/as/';D='/home/claude/rv/te/';CA='/root/claude-science-work/claude-042486f3/.cache/'
def rd(t):
    L=[l for l in open(A+f'T{t}.csv') if not l.startswith('#')];R=list(csv.DictReader(L));return R
R=rd('322159738');print(R[0].keys(),len(R))
def lc(t):
    o=[]
    for r in rd(t):
        try: o.append((float(r.get('jd') or r.get('hjd'))-2457000,float(r['flux']),float(r['flux_err']),r.get('phot_filter') or r.get('filter'),r.get('quality'),r.get('camera')))
        except Exception as e: pass
    return o
x=lc('322159738');print(len(x),x[:2])


# ---- next cell ----

import numpy as np,json,csv,glob,os,sys,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
A='/home/claude/rv/le/as/';D='/home/claude/rv/te/';CA='/root/claude-science-work/claude-042486f3/.cache/'
sys.path.insert(0,D);from dip import templ
PLg=json.load(open(D+'plan.json'));I={u['tic']:u for k in 'FNE' for u in PLg[k]}
G=json.load(open(D+'groups.json'));GR={r['source_id']:r for k in 'EFN' for r in G[k]}
def lc(t):
    R=list(csv.DictReader([l for l in open(A+f'T{t}.csv') if not l.startswith('#')]));o=[]
    aps={r['aperture'] for r in R}
    for r in R:
        try:
            if r['quality'] not in('G','0','good','','True'): continue
            f,e=float(r['flux']),float(r['flux_err']);
            if e<=0 or f/e<5: continue
            o.append((float(r['bjd'])%1e5,f,e,r['band'],r['camera'],r['aperture'],r['curve']))
        except ValueError: pass
    return o,aps
R0=list(csv.DictReader([l for l in open(A+'T322159738.csv') if not l.startswith('#')]));from collections import Counter
print(Counter(r['quality'] for r in R0),Counter(r['band'] for r in R0),Counter(r['aperture'] for r in R0),Counter(r['curve'] for r in R0),R0[0])


# ---- next cell ----

import numpy as np,json,csv,glob,os,sys,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
A='/home/claude/rv/le/as/';D='/home/claude/rv/te/';CA='/root/claude-science-work/claude-042486f3/.cache/'
sys.path.insert(0,D);from dip import templ
PLg=json.load(open(D+'plan.json'));I={u['tic']:u for k in 'FNE' for u in PLg[k]};GG=json.load(open(D+'groups.json'));GR={r['source_id']:r for k in 'EFN' for r in GG[k]}
def lc(t):
    o=[]
    for r in csv.DictReader([l for l in open(A+f'T{t}.csv') if not l.startswith('#')]):
        try:
            if r['quality']!='0': continue
            f,e=float(r['flux']),float(r['flux_err'])
            if e>0 and f/e>8: o.append((float(r['bjd'])-2457000,f,e,r['band']+r['camera']))
        except ValueError: pass
    t_=np.array([x[0] for x in o]);f=np.array([x[1] for x in o]);e=np.array([x[2] for x in o]);c=np.array([x[3] for x in o])
    for k in np.unique(c):
        j=c==k
        if j.sum()<30: f[j]=np.nan;continue
        s=np.argsort(t_[j]);x=np.where(j)[0][s];m=np.array([np.median(f[x[max(0,i-20):i+21]]) for i in range(len(x))]);e[x]/=m;f[x]/=m
    k=np.isfinite(f)&(e<.08);return t_[k],f[k],e[k]
def har(t,f,e,P,n=4):
    ph=2*np.pi*t/P;M=np.column_stack([np.ones(len(t))]+[g(k*ph) for k in range(1,n+1) for g in(np.sin,np.cos)]);w=1/e;c=np.linalg.lstsq(M*w[:,None],f*w,rcond=None)[0];return M@c,np.sum(((f-M@c)*w)**2)
def pairoff(t,f,e,P0,n=6,span=None):
    L=np.ptp(t);g=P0+np.arange(-400,401)*P0**2/L/n*.2;c=[]
    for P in g:
        _,x=har(t,f,e,P,n);c.append(x)
    P=g[int(np.argmin(c))]
    for it in range(4):
        m,x=har(t,f,e,P,n);k=abs(f-m)<4*np.hypot(e,.02);ph=2*np.pi*t/P;M=np.column_stack([np.ones(len(t))]+[h(q*ph) for q in range(1,n+1) for h in(np.sin,np.cos)]);cc=np.linalg.lstsq(M[k]/e[k,None],f[k]/e[k],rcond=None)[0];m=M@cc
    return P,f/m-1,m,min(c),max(c)
def boxsearch(t,r,e,T0,Lh,P0,sP,name,off=None):
    """mean residual inside +-Lh/2 around T0+nP, for laps near Gaia's; control: same with random T0"""
    sc=np.maximum(e,1.4826*np.median(abs(r)));w=1/sc**2
    def z(T,P): d=((t-T)/P+.5)%1-.5;k=abs(d)*P<Lh/2/24;return (np.sum(r[k]*w[k])/np.sqrt(np.sum(w[k])) if k.sum()>=3 else 0,np.sum(r[k]*w[k])/max(np.sum(w[k]),1e-9),k.sum())
    N=np.ptp(t)/P0;g=np.arange(P0-3*sP,P0+3*sP+1e-9,Lh/24/N/6);v=[z(T0,P) for P in g];i=int(np.argmin([x[0] for x in v]));rng=np.random.default_rng(2);ct=[min(z(T0+rng.uniform(.03,.97)*P0,P)[0] for P in g[::2]) for _ in range(150)]
    print(name,'laps tried',len(g),'best P %.4f z %.1f mean %.3f n %d'%(g[i],*v[i]),'control strongest %.1f median %.1f, fraction as strong %.3f'%(min(ct),np.median(ct),np.mean(np.array(ct)<=v[i][0])));return g[i]
u=I['322159738'];r=GR[u['id']];print({k:r[k] for k in r if 'period' in k or 'peri' in k or 'ecc' in k})
t,f,e=lc('322159738');P,rs,m,a,b=pairoff(t,f,e,u['Ppair']);print('n',len(t),'pair',P,'chi2',a,b,'scatter',1.4826*np.median(abs(rs)))
P1=boxsearch(t,rs,e,1819.14,20,154.73,float(r['period_error']),'322159738 same kind')
fig,ax=plt.subplots(2,1,figsize=(13,6),layout='constrained')
d=((t-1819.14)/P1+.5)%1-.5;ax[0].errorbar(d*P1,rs,e,fmt='k.',ms=3,lw=.4);ax[0].set_ylim(-.3,.2);ax[1].errorbar(d*P1,rs,e,fmt='k.',ms=4,lw=.6);ax[1].set_xlim(-6,6);ax[1].set_ylim(-.3,.2);fig.savefig(CA+'as322.png',dpi=70);plt.close(fig)


# ---- next cell ----

GG=json.load(open(D+'groups.json'));GR={r['source_id']:r for k in 'EFN' for r in GG[k]}
NEW=['353151196','421256472','270848701','322159738','170740143']
for t in NEW:
    r=GR[U[t]['id']];print('\n##',t,U[t]['id'],{k:(v[:9] if isinstance(v,str) else v) for k,v in r.items() if v not in('',None) and k not in('correlations','source_id') })
# relaxed quality for the two stars without good frames
def frames(t,s,a,b):
    h=fits.open(D+f'cut/{t}_{s:04d}.fits');d=h[1].data;tt=np.array(d['TIME'],float);q=np.array(d['QUALITY']);h.close();k=(tt>a)&(tt<b);from collections import Counter;return Counter(q[k]),k.sum()
print(frames('353151196',54,2790,2791.2),frames('258357631',20,1856.3,1857.9))


# ---- next cell ----

def cutload(t,s,mask=1|2|4|8|16|32|128):
    h=fits.open(D+f'cut/{t}_{s:04d}.fits');d=h[1].data;tt=np.array(d['TIME'],float);F=np.array(d['FLUX'],float);q=np.array(d['QUALITY']);w=WCS(h[2].header);h.close();k=np.isfinite(tt)&((q&mask)==0)&np.isfinite(F).all((1,2))&(F.sum((1,2))!=0);return tt[k],F[k],w
R['353 a']=diffpix('353151196',54,[(2790.12,2790.24)],[(2789.98,2790.05),(2790.32,2790.6)],'dip 1')
R['353 b']=diffpix('353151196',54,[(2790.98,2791.07)],[(2790.6,2790.85),(2791.4,2791.6)],'dip 2')
R['258 a']=diffpix('258357631',20,[(1857.0,1857.2)],[(1858.0,1858.8)],'broad')
R['258 b']=diffpix('258357631',20,[(1857.25,1857.45)],[(1858.0,1858.8)],'deep')
tt,F,w=cutload('258357631',20);k=(tt>1856)&(tt<1859);print('background corner pixel mean',[ '%.2f:%.0f'%(a,np.percentile(f,12)) for a,f in zip(tt[k][::6],F[k][::6])])


# ---- next cell ----

import sys;sys.path.insert(0,'/home/claude/rv/te')
from lap import *
import pickle
QS={}
QS['353151196']=run('353151196',2.8,cut=[(2789.9,2791.15),(3525.38,3526.6)])
QS['170740143']=run('170740143',4.4,cut=[(1711.6,1712.15)])
QS['270848701']=run('270848701',3,cut=[(1551.2,1552.5),(2260.1,2261.4),(2268,2272),(2302.9,2304.1),(2989,2991.5),(3014,3015.8),(3027,3029.2),(3033.1,3034.3)])
for t in QS: ltt(QS[t],floor=0)
pickle.dump({t:{k:QS[t][k] for k in('t','d','e','b','s','p')} for t in QS},open(D+'clocks.pkl','wb'))
OUT={}
OUT['353151196']=joint('353151196',QS['353151196'],[(2790.6,0),(3526.0,1)],n=200000,wander=.4)
OUT['170740143']=joint('170740143',QS['170740143'],[(1711.9,1)],n=60000,wander=.8)
OUT['270848701']=joint('270848701',QS['270848701'],[(2260.7,1),(2303.45,1),(2990.7,1),(3033.7,1),(1551.85,0),(3014.8,0)],n=300000,wander=.15)
OUT['421256472']=joint('421256472',None,[(3094.63,1),(4103.63,1)],n=300000,wander=.3)
OUT['322159738']=joint('322159738',None,[(1819.14,1),(1819.14+17*154.7204,1)],n=300000,wander=.4)
for t,(P,e,w,T,O) in OUT.items():
    print('==',t);[print('  %.2f +- %.2f kind %d  %s'%(a,b,k,day(a))) for a,b,k in O if a>4390]
pickle.dump(OUT,open(D+'joint.pkl','wb'))


# ---- next cell ----

# the pair of 421256472: shape, second eclipse, odd/even
u=ids['421256472'];S=[x for x in(raw(q,u['ra'],u['dec']) for q in sorted(glob.glob(D+'lc/421256472/s*.fits'))) if x];C=clean(S,2.3245683,[]);P=2.3245683
T=np.concatenate([x[1] for x in S]);Y=np.concatenate([x[2]/(1+slow(x[1],x[2]-1,np.ones(len(x[1]),bool),2.)) for x in S]);k=~(((T>3094.2)&(T<3095.05))|((T>4103.35)&(T<4103.95)));T,Y=T[k],Y[k]
fig,ax=plt.subplots(2,2,figsize=(14,7),layout='constrained')
for a,(p,n) in zip(ax.ravel(),((P,400),(2*P,400))):
    ph=((T-3095.385)/p+.25)%1-.25;b=np.linspace(-.25,.75,n+1);m=np.array([np.median(Y[(ph>=x)&(ph<y)]) for x,y in zip(b,b[1:])]);c=np.array([1.25*np.std(Y[(ph>=x)&(ph<y)])/np.sqrt(((ph>=x)&(ph<y)).sum()) for x,y in zip(b,b[1:])]);a.plot((b[1:]+b[:-1])/2,m,'k.');a.set_title(f'period {p}');print(p,'min',m.min(),'typ err',np.median(c))
g=gph('421256472');a=ax[1,0];a.plot((((g[:,0]-3095.385)/P+.25)%1)-.25,g[:,1],'k.');a.invert_yaxis();a.set_title('Gaia G');a=ax[1,1];a.plot((((g[:,0]-3095.385)/P+.25)%1)-.25,g[:,2]-g[:,3],'k.');a.set_title('BP-RP')
fig.savefig(CA+'p421.png',dpi=70);plt.close(fig)


# ---- next cell ----

# do the contact pair's own waves stop while it is hidden? TIC 322159738, S19
u=ids['322159738'];x=raw(D+'lc/322159738/s0019_QLP.fits',u['ra'],u['dec']);t,y=x[1],x[2];P=0.25804628
def amp(a,b,mode=1):
    k=(t>a)&(t<b);w=2*np.pi*t[k]/P;dt=(t[k]-t[k].mean());M=np.column_stack([np.ones(k.sum()),dt,dt**2,np.sin(w),np.cos(w)]);c,r,_,_=np.linalg.lstsq(M,y[k],rcond=None);s=np.std(y[k]-M@c)*np.sqrt(k.sum()/max(k.sum()-5,1));e=np.sqrt(np.diag(np.linalg.inv(M.T@M)))*s;return np.hypot(c[3],c[4]),np.mean(e[3:]),k.sum(),c[0]
for a,b,n in((1816.6,1818.4,'before'),(1818.0,1818.45,'before, same length'),(1818.95,1819.4,'bottom of the dip'),(1819.02,1819.34,'inner bottom'),(1819.75,1820.2,'after, same length'),(1819.8,1822,'after')):
    A,e,n_,c=amp(a,b);print(f'{n}: wave {A:.4f} +- {e:.4f} (n={n_}), level {c:.4f}')
A=[amp(a,a+.45)[0] for a in np.arange(1816.5,1818.0,.1)]+[amp(a,a+.45)[0] for a in np.arange(1820,1827,.2)];print('same length elsewhere: min %.4f median %.4f'%(min(A),np.median(A)))


# ---- next cell ----

def pg(t,y,f):
    y=y-y.mean();A=np.exp(-2j*np.pi*np.outer(f,t))@y/len(t)*2;return abs(A)
for s in(19,59):
    x=raw(D+f'lc/322159738/s{s:04d}_QLP.fits',u['ra'],u['dec']);t,y=x[1],x[2];k=(t<1818.4)|(t>1819.8);t,y=t[k],y[k];y=y/(1+slow(t,y-1,np.ones(len(t),bool),1.5));f=np.arange(.5,24,.002);a=pg(t,y,f);i=np.argsort(a)[::-1];o=[]
    for j in i:
        if all(abs(f[j]-q[0])>.1 for q in o): o.append((round(f[j],3),round(1/f[j],4),round(a[j],4)))
        if len(o)==6: break
    print(s,'n',len(t),'dt',np.median(np.diff(t)),o)
r=GR[u['id']];print({k:v for k,v in r.items() if 'derived' in k or 'freq' in k or 'ref' in k})


# ---- next cell ----

x=raw(D+'lc/322159738/s0019_QLP.fits',u['ra'],u['dec']);t,y=x[1],x[2];P=0.12902314
for a,b,n in((1816.6,1818.4,'before'),(1818.0,1818.45,'before, same length'),(1818.75,1819.0,'going down'),(1818.95,1819.4,'bottom of the dip'),(1819.02,1819.34,'inner bottom'),(1819.4,1819.65,'coming up'),(1819.75,1820.2,'after, same length'),(1819.8,1822,'after')):
    A,e,n_,c=amp(a,b);print(f'{n}: wave {A:.4f} +- {e:.4f} (n={n_}), level {c:.4f}')
A=[amp(a,a+.32)[0] for a in np.arange(1816.5,1818.1,.08)]+[amp(a,a+.32)[0] for a in np.arange(1819.8,1827.5,.1)];print('same length elsewhere: min %.4f median %.4f n %d'%(min(A),np.median(A),len(A)))
k=(t>1818.4)&(t<1819.8);print([(round(a-1819.14,3),round(b,4)) for a,b in zip(t[k],y[k])])


# ---- next cell ----

import glob as _g
A_=[]
for f in _g.glob(D+'q1/*.json'): A_+=json.load(open(f))
print(len(A_),list(A_[0].keys())[:60])
def fl(x):
    try: return float(x)
    except Exception: return np.nan
P1=np.array([1/fl(r['frequency']) for r in A_]);P2=np.array([fl(r['period']) for r in A_]);G_=np.array([fl(r['phot_g_mean_mag']) for r in A_]);sg=np.array([fl(r['significance']) for r in A_]);ty=np.array([r['solution_type'] for r in A_]);gr=np.array([fl(r.get('global_ranking')) for r in A_])
for lo,hi in((.2,.6),(.2,.4),(.6,2),(2,10)):
    for a,b in((15,40),(40,150),(150,300),(300,1000)):
        k=(P1>lo)&(P1<hi)&(P2>a)&(P2<b)&(G_<14.5);print(f'pair {lo}-{hi} d, outer {a}-{b} d:',k.sum(),'of type Orbital',(k&(ty=='Orbital')).sum(),'signif>12',(k&(ty=='Orbital')&(sg>12)).sum(),'speeds',(k&np.char.startswith(ty.astype(str),'SB')).sum())


# ---- next cell ----

rng=np.random.default_rng(4);n=200000
# 322159738: weight of the contact pair that Gaia's light path asks for
mc=rng.uniform(1.0,1.5,n);ap=rng.normal(.3582,.022,n)/rng.normal(.8753,.0118,n);P=154.72/365.25;f=.154
mp=np.full(n,1.5)
for _ in range(200):
    M=mp+mc;a=(M*P*P)**(1/3);cur=a*((1-f)*mp-f*mc)/M;mp=np.clip(mp*(ap/np.maximum(cur,.02))**.6,.05,9)
print('322159738 pair weight',np.percentile(mp,[2.5,16,50,84,97.5]).round(2))
for d_ in(1.,1.1,1.25): print('  if the light path were',d_,'times too large',np.round(np.median(mp),2)) if d_==1. else None
# largest total weight of a contact pair of 0.258 d on the main sequence: R=0.379*a each (equal), R=M^0.9
m=np.linspace(.2,1.5,1000);a_=(2*m*(.25804767/365.25)**2)**(1/3)*215.03;print('equal stars that just fill their share: M each',m[np.argmin(abs(.379*a_-m**.9))])
# 270848701
K=rng.normal(57.5615,2.1,n);r=GR[U['270848701']['id']];print('K err',r.get('semi_amplitude_primary_error'),{k:v for k,v in r.items() if 'semi' in k})
e=.0577;f_=1.0361e-7*K**3*42.967*(1-e*e)**1.5;s=np.clip(rng.normal(.68,.09,n),.3,1.2);Mp=f_*(1+s)**2;Mg=Mp*s;print('270848701 f',np.median(f_),'pair',np.percentile(Mp,[16,50,84]).round(2),'visible third star',np.percentile(Mg,[16,50,84]).round(2))
a=((Mp+Mg)*(42.967/365.25)**2)**(1/3);v=a*2*np.pi*1.496e8/42.967/86400;print('outer distance AU',np.median(a),'speed km/s',np.median(v),'one day of crossing = Suns',np.median(v)*86400*1.0/696000)
for t in('270848701','322159738','421256472'):
    x=[q for q in json.load(open(D+'src5.json')) if q['source_id']==U[t]['id']][0];nss=[q for q in json.load(open(D+'nss5.json')) if q['source_id']==U[t]['id']];plx=float(x['parallax']);AG=1.9*float(x['ebpminrp'] or 0);MG=U[t]['G']+5*np.log10(plx/100)-AG;T_=float(x['teff']);L=10**(-.4*(MG-.08-4.74));print(t,'M_G0 %.2f'%MG,'Teff',T_,'L about %.1f'%L,'R about %.2f (one star)'%(np.sqrt(L)*(5772/T_)**2))
# 421256472: weight of third star from Gaia's path
min_=rng.normal(1.75,.2,n);ap=rng.normal(.12607,.00918,n)/.9643;P=77.62/365.25;m3=np.full(n,.6)
for _ in range(100): M=min_+m3;m3=m3*(ap/((M*P*P)**(1/3)*m3/M))**.8
print('421256472 third star (if dark)',np.percentile(m3,[16,50,84]).round(2))


# ---- next cell ----

import os
le=[p for p in('/mnt/user-data/outputs/chat2/long_eclipses.csv','/mnt/user-data/outputs/chat2/data/long_eclipses.csv') if os.path.exists(p)];print(le)
LEs=set()
for p in le:
    for r in csv.DictReader(open(p)): LEs|={str(v) for k,v in r.items() if 'tic' in k.lower()}
dp={k:json.load(open(D+f'dip_{k}.json')) for k in 'ENF'};rows=[]
seenknown=[];ev_ok={}
for g in 'ENF':
    for sid,o in dp[g].items():
        if o.get('fail'): continue
        u=ids[o['tic']];w=[x for x in o['win'] if x['p'] is not None];h=[x for x in w if x['z']>=6 and x['p']<=.01];p=pr[g].get(sid)
        if o['tic'] in KN and h: seenknown.append((g,o['tic'],KN[o['tic']],len(h),len(w),round(max(x['depth'] for x in h),3)))
        if seen(p) or not h: continue
        # strict: a clean dip from find.py (raw light) close to a line-up date and at least 1.5%
        F=[q for q in O if q['tic']==o['tic'] and q['d']>=.015 and q['crowd']<=2];m=[]
        for x in w:
            c=[q for q in F if abs(q['t']-x['T'])<2*x['eT']+1.2]
            if c: m.append((x,max(c,key=lambda q:q['d'])))
        if m: rows.append(dict(tic=o['tic'],gaia_dr4=sid,group={'E':'EDGE','N':'NO TILT','F':'FAR'}[g],G=round(u['G'],2),gaia_lap_d=round(u['Plap'],4),gaia_type=u['typ'],pair_lap_in_gaia_d=round(u['Ppair'],4),dates_with_light=len(w),dates_with_dip=len(m),deepest_dip=round(max(q['d'] for _,q in m),3),dip_times_btjd=' '.join('%.2f'%t for t in sorted({round(q['t'],2) for _,q in m})),in_long_eclipses=o['tic'] in LEs,known_triple=KN.get(o['tic'],'')))
print(len(seenknown),seenknown)
from collections import Counter as Cn
print(len(rows),Cn((r['group'],r['dates_with_dip']>=2) for r in rows),sum(r['in_long_eclipses'] for r in rows))
for r in rows: print(r['tic'],r['group'],r['gaia_lap_d'],f"{r['dates_with_dip']}/{r['dates_with_light']}",r['deepest_dip'],r['dip_times_btjd'][:60])


# ---- next cell ----

import pickle
dm=pickle.load(open(D+'dm3.pkl','rb'));m7=pickle.load(open(D+'m170c.pkl','rb'))
E54=[k for k in dm['keep'] if k[0]==54 and k[4]==2][0];E81=[k for k in dm['keep'] if k[0]==81 and k[4]==2][0];E15=[k for k in m7['keep'] if k[4]==2][0]
def resi(t,s,a,b):
    u=ids[t];S=[x for x in(raw(q,u['ra'],u['dec']) for q in sorted(glob.glob(D+f'lc/{t}/s*.fits'))) if x];C=clean(S,LAP[t][1],[(a-.8,b+.8)] if True else []);c=[c for c in C if c[0]==s][0];k=(c[1]>a)&(c[1]<b);return c[1][k],1+c[2][k]
d421=[(65,3094.63),(101,4103.63)];d270=[(35,2260.75),(36,2303.5),(62,2990.75),(63,3033.75)]
R421=[(s,c)+resi('421256472',s,c-1.1,c+1.1) for s,c in d421];R270=[(s,c)+resi('270848701',s,c-1.4,c+1.4) for s,c in d270]
# summary numbers that will be plotted
for s,c,t,y in R421+R270: print(s,c,'lowest 1 h mean %.4f'%min(np.convolve(y,np.ones(6)/6,'valid')),'n',len(t))
# better centres: weighted middle of the light lost below 0.5 %
for s,c,t,y in R421+R270:
    k=(1-y>.005)&(abs(t-c)<.75);print(s,'middle %.3f'%np.average(t[k],weights=1-y[k]))
x=raw(D+'lc/322159738/s0019_QLP.fits',ids['322159738']['ra'],ids['322159738']['dec']);t3,y3=x[1],x[2];k=abs(t3-1819.14)<1.6;t3,y3=t3[k],y3[k];print('322 lowest',np.median(y3[abs(t3-1819.18)<.12]))


# ---- next cell ----

import os
try:  # load Claude Science's figure helpers
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
apply_figure_style(sizes=(11,10,9))
B,O_,GY='#1f5fa8','#c2571a','#6B6B6B';mk=['o','s','^','D'];cl=['#1f5fa8','#c2571a','#2f7d4f','#7a4fa0']
fig,ax=plt.subplots(3,2,figsize=(11.2,10.6),layout='constrained');a=ax.ravel()
def panel(b,K,c,tt,lab):
    s,t,y,m,_=K;h=(t-c)*24;b.plot(h,y,'o',ms=2.6,color=B,mew=0,label='TESS');o=np.argsort(h);g=np.where(np.diff(h[o])>1.5)[0];mm=m[o].copy();hh=h[o].copy();hh=np.insert(hh,g+1,np.nan);mm=np.insert(mm,g+1,np.nan);b.plot(hh,mm,'-',lw=1.2,color=O_,label='three-star model');b.set_title(tt);b.set_xlabel(lab)
panel(a[0],E54,2790.61,'DM Sge, July 2022: third star in front of both stars','Hours from 30 July 2022, 02:38 UT')
a[0].set_ylim(.47,1.07);a[0].annotate('third star\nin front of B',(-10.3,.905),(-15.5,.70),arrowprops=dict(arrowstyle='-',lw=.7,color=GY),ha='center',fontsize=9);a[0].annotate('third star\nin front of A',(10.0,.85),(4,.64),arrowprops=dict(arrowstyle='-',lw=.7,color=GY),ha='center',fontsize=9);a[0].text(-24,.60,"pair's own\neclipse",fontsize=9,ha='center');a[0].legend(loc='lower right',bbox_to_anchor=(1.0,.0),handlelength=1.4)
panel(a[1],E81,3525.9,'DM Sge, August 2024: third star behind','Hours from 3 August 2024, 09:36 UT')
a[1].set_ylim(.45,1.07);a[1].annotate('third star hides\nbehind B, then A',(-9.4,.955),(-1.2,.72),arrowprops=dict(arrowstyle='-',lw=.7,color=GY),ha='center',fontsize=9);a[1].annotate('',(11,.955),(1.6,.80),arrowprops=dict(arrowstyle='-',lw=.7,color=GY))
h=(t3-1819.14)*24;b=a[2];b.plot(h,y3,'o-',ms=3,lw=.5,color=B,mew=0);b.set_title('TIC 322159738: contact pair fully hidden for 7 hours');b.set_xlabel('Hours from 1 December 2019, 15:22 UT');b.set_ylim(.81,1.06);b.annotate("pair's waves\n(every 3.1 h)",(27,.968),(27,.905),arrowprops=dict(arrowstyle='-',lw=.7,color=GY),ha='center',fontsize=9);b.annotate('no waves: only the\nthird star is seen',(1,.846),(-24,.86),arrowprops=dict(arrowstyle='-',lw=.7,color=GY),ha='center',va='center',fontsize=9)
panel(a[3],E15,1711.9,'TIC 170740143: a red dwarf in front of star A','Hours from 16 August 2019, 09:36 UT')
a[3].set_ylim(.6,1.05);a[3].annotate('third star',(0,.815),(4.5,.74),arrowprops=dict(arrowstyle='-',lw=.7,color=GY),ha='left',fontsize=9);a[3].annotate("pair's own\neclipse",(-5.4,.70),(-10.8,.72),arrowprops=dict(arrowstyle='-',lw=.7,color=GY),ha='center',fontsize=9)
def stack(b,R,cs,step,tt,dates,lap):
    for i,((s,c,t,y),cc) in enumerate(zip(R,cs)):
        b.plot((t-cc)*24,y-i*step,mk[i],ms=2.6,color=cl[i],mew=0);b.text(1.01,1-i*step,dates[i],transform=b.get_yaxis_transform(),fontsize=9,va='center',color=cl[i])
    b.set_title(tt);b.set_xlabel(lap)
stack(a[4],R421,[3094.629,4103.641],.03,'TIC 421256472: same dip 13 laps later (pair taken out)',['May 2023','Feb 2026'],'Hours from the middle of the dip')
stack(a[5],R270,[2303.452-42.955,2303.452,2303.452+16*42.955,2303.452+17*42.955],.055,'TIC 270848701: four dips on one clock (pair taken out)',['Feb 2021','Mar 2021','Feb 2023','Apr 2023'],'Hours from the date of a steady 42.955-day clock')
for b in (a[0],a[2],a[4]): b.set_ylabel('Brightness')
for l,b in zip('abcdef',a): panel_letter(b,l,dx=-.09)
# Shows: Third-star eclipses of five triple stars: brightness against hours, six panels. DM Sge is crossed twice in 2022 (9 and 15 percent); TIC 322159738 loses 15 percent and its waves stop; two more repeat on their outer laps.
# Methods:
# 1. TESS brightness per star, averaged to 10 minutes (30 minutes in 2019), divided by its usual level; wrong clocks of single sectors repaired.
# 2. Panels a, b, d: line is a model of three discs with darker edges on two Kepler orbits, fitted to the pair's own eclipses, the extra dips and Gaia's speeds.
# 3. Panel c: raw brightness; the 0.258-day pair's waves were measured before, at the bottom of and after the dip.
# 4. Panels e, f: the pair's own light curve (median over many laps) divided out; later dips are shifted down so that they don't overlap.
# 5. Panel f: hours count from the dates of one steady clock of 42.955 days, not from each dip's own middle.
fig.savefig('third_star_eclipses.png')
check_figure(fig,'third_star_eclipses.png',final_width_in=11.4,min_pt=8)
plt.close(fig)


# ---- next cell ----

import dmsge as dmm, importlib
from tri import *
dmm.SGN=1;p_,q_=dmm.pars(dm['x'])
def who(tt):
    t=np.array([tt]);p=p_;MP=p['mA']+p['mB'];MT=MP+p['mC'];a1=(G4*MP*(p['P1']/2/np.pi)**2)**(1/3);a2=(G4*MT*(p['P2']/2/np.pi)**2)**(1/3);X,Y,Z=pos(t,p['P2'],p['e2'],p['w2'],p['Tp2'],a2*p['mC']/MT,p['i2'],p['dO']);xb,yb,zb=pos(t,p['P1'],0.,0.,p['T1']-p['P1']/4,a1,p['i1']);f=p['mB']/MP;q=-MP/p['mC']
    return {'A':np.hypot(X-f*xb-X*q,Y-f*yb-Y*q)[0]/RS,'B':np.hypot(X+(1-f)*xb-X*q,Y+(1-f)*yb-Y*q)[0]/RS,'C in front':(Z*q>Z)[0]}
for tt in(2790.18,2791.03,3525.50,3526.35): print(tt,who(tt))
fig,ax=plt.subplots(3,2,figsize=(11.2,10.6),layout='constrained');a=ax.ravel()
panel(a[0],E54,2790.61,'DM Sge, July 2022: third star in front of both stars','Hours from 30 July 2022, 02:38 UT')
a[0].set_ylim(.47,1.07);ln=dict(arrowstyle='-',lw=.7,color=GY)
a[0].annotate('third star\nin front of B',(-10.3,.90),(-7,.77),arrowprops=ln,ha='center',fontsize=9);a[0].annotate('third star\nin front of A',(9.6,.845),(4.5,.68),arrowprops=ln,ha='center',fontsize=9);a[0].text(-25.5,.74,"pair's own\neclipse",fontsize=9,ha='center');a[0].legend(loc='lower left',handlelength=1.4)
panel(a[1],E81,3525.9,'DM Sge, August 2024: third star behind','Hours from 3 August 2024, 09:36 UT')
a[1].set_ylim(.45,1.07);W1,W2=[('A' if who(x)['A']<who(x)['B'] else 'B') for x in(3525.50,3526.35)]
a[1].annotate(f'third star hides\nbehind {W1}, then {W2}',(-9.4,.950),(0,.72),arrowprops=ln,ha='center',fontsize=9);a[1].annotate('',(10.6,.950),(1.8,.80),arrowprops=ln)
b=a[2];b.plot(h,y3,'o-',ms=3,lw=.5,color=B,mew=0);b.set_title('TIC 322159738: contact pair fully hidden for 7 hours');b.set_xlabel('Hours from 1 December 2019, 15:22 UT');b.set_ylim(.81,1.06);b.annotate("pair's waves\n(every 3.1 h)",(27,.958),(27,.905),arrowprops=ln,ha='center',fontsize=9);b.annotate('no waves: only the\nthird star is seen',(-1.5,.846),(-24,.86),arrowprops=ln,ha='center',va='center',fontsize=9)
panel(a[3],E15,1711.9,'TIC 170740143: a red dwarf in front of star A','Hours from 16 August 2019, 09:36 UT')
a[3].set_ylim(.6,1.05);a[3].annotate('third star',(.8,.81),(4.5,.74),arrowprops=ln,ha='left',fontsize=9);a[3].text(-5.4,.665,"pair's own eclipse",fontsize=9,ha='center')
stack(a[4],R421,[3094.629,4103.641],.03,'TIC 421256472: same dip 13 laps later (pair taken out)',['May 2023','Mar 2026'],'Hours from the middle of the dip')
stack(a[5],R270,[2303.452-42.955,2303.452,2303.452+16*42.955,2303.452+17*42.955],.055,'TIC 270848701: four dips on one clock (pair taken out)',['Feb 2021','Mar 2021','Feb 2023','Mar 2023'],'Hours from the date of a steady 42.955-day clock')
for b in (a[0],a[2],a[4]): b.set_ylabel('Brightness')
for l,b in zip('abcdef',a): panel_letter(b,l,dx=-.09)
# Shows: Third-star eclipses of five triple stars: brightness against hours, six panels. DM Sge is crossed twice in 2022 (9 and 15 percent); TIC 322159738 loses 15 percent and its waves stop; two more repeat on their outer laps.
# Changed: two month names corrected, labels moved off the data.
# Methods:
# 1. TESS brightness per star, averaged to 10 minutes (30 minutes in 2019), divided by its usual level; wrong clocks of single sectors repaired.
# 2. Panels a, b, d: line is a model of three discs with darker edges on two Kepler orbits, fitted to the pair's own eclipses, the extra dips and Gaia's speeds.
# 3. Panel c: raw brightness; the 0.258-day pair's waves were measured before, at the bottom of and after the dip.
# 4. Panels e, f: the pair's own light curve (median over many laps) divided out; later dips are shifted down so that they don't overlap.
# 5. Panel f: hours count from the dates of one steady clock of 42.955 days, not from each dip's own middle.
fig.savefig('third_star_eclipses.png')
check_figure(fig,'third_star_eclipses.png',final_width_in=11.4,min_pt=8)
plt.close(fig)


# ---- next cell ----

from lap import day
print('DM Sge front',[ (day(2790.727+n*133.68),round(.04*n,2)) for n in(13,14)],'behind',[(day(3525.79+n*133.68),round(.04*n,2)) for n in(7,8,9)])
print('421',[(day(4103.64+n*77.616)) for n in(4,5,6,7,8)]);print('322',[day(1819.18+n*154.7204) for n in(17,18,19)]);print('170',day(4414.22),'line-up',day(4414.77))
A='/home/claude/rv/le/as/'
def aslc(t):
    o=[]
    for r in csv.DictReader([l for l in open(A+f'T{t}.csv') if not l.startswith('#')]):
        try:
            if r['quality']!='0': continue
            f,e=float(r['flux']),float(r['flux_err'])
            if e>0 and f/e>8: o.append((float(r['bjd'])-2457000,f,e,r['band']+r['camera']))
        except ValueError: pass
    t_=np.array([x[0] for x in o]);f=np.array([x[1] for x in o]);e=np.array([x[2] for x in o]);c=np.array([x[3] for x in o])
    for k in np.unique(c):
        j=c==k
        if j.sum()<30: f[j]=np.nan;continue
        s=np.argsort(t_[j]);x=np.where(j)[0][s];m=np.array([np.median(f[x[max(0,i-20):i+21]]) for i in range(len(x))]);e[x]/=m;f[x]/=m
    k=np.isfinite(f)&(e<.08);return t_[k],f[k],e[k]
t_,f_,e_=aslc('322159738');P=.25804628;M=np.column_stack([np.ones(len(t_))]+[g(2*np.pi*k*t_/P) for k in range(1,7) for g in(np.sin,np.cos)]);k=np.ones(len(t_),bool)
for _ in range(4): c=np.linalg.lstsq(M[k]/e_[k,None],f_[k]/e_[k],rcond=None)[0];r_=f_/(M@c)-1;k=abs(r_)<4*np.hypot(e_,.02)
w_=1/np.maximum(e_,1.4826*np.median(abs(r_)))**2
def z(T,P,L=20.): d=abs(((t_-T)/P+.5)%1-.5)*P;k=d<L/48;return (np.sum(r_[k]*w_[k])/np.sqrt(np.sum(w_[k])),np.sum(r_[k]*w_[k])/np.sum(w_[k]),k.sum()) if k.sum()>=3 else (0,0,0)
g_=np.arange(154.73-.88,154.73+.88,.0045);v=[z(1819.18,p) for p in g_];i=int(np.argmin([x[0] for x in v]));print('n',len(t_),'best lap',g_[i],v[i],'span',t_.min(),t_.max());near=[(round(p,3),round(x[0],1)) for p,x in zip(g_,v) if x[0]<v[i][0]+1];print('laps within 1 of the best',near[0],near[-1])
rng=np.random.default_rng(6);ct=np.array([min(z(1819.18+rng.uniform(.02,.98)*154.73,p)[0] for p in g_[::3]) for _ in range(1000)]);print('1000 other phases: strongest %.1f, as strong %d'%(ct.min(),(ct<=v[i][0]).sum()))
k=abs(((t_-1819.18)/g_[i]+.5)%1-.5)*g_[i]<10/24;print('which passes',sorted({int(round(a)) for a in (t_[k]-1819.18)/g_[i]}),r_[k].round(2))
ph=np.array([z(1819.18+x,g_[i])[0] for x in np.arange(2,152.7,.15)]);print('second kind of dip: strongest elsewhere z %.1f at +%.1f d'%(ph.min(),2+.15*np.argmin(ph)))


# ---- next cell ----

def snr_ratio(r):
    t=r['tic'];F=[q for q in O if q['tic']==t and q['d']>=.5*r['deepest_dip'] and q['crowd']<=2];u=ids[t];w=u['win'];n=sum(any(abs(q['t']-x[0])<2*x[1]+1.2 for x in w) for q in F);return n,len(F)
out=[];seen_t=set()
bad={'382047529','388198040','59514402','46048715','462613275','24257496','366397675'}
for r in rows:
    a,b=snr_ratio(r);r['deep_dips_on_dates']=a;r['deep_dips_all']=b
    r['class']='slow eclipser' if r['dates_with_dip']>=2 and a>=.7*b and r['tic'] not in bad else 'seen once or unclear'
    if r['tic'] in('382047529','388198040','59514402'): r['class']='slow eclipser (other dips come from a neighbour)'
    if r['tic'] in seen_t: continue
    seen_t.add(r['tic']);out.append(r)
print(len(out),Cn(r['class'] for r in out));print([ (r['tic'],r['deep_dips_on_dates'],r['deep_dips_all'],r['dates_with_dip']) for r in out if r['class'].startswith('seen')])
os.makedirs('/mnt/user-data/outputs/chat2/data',exist_ok=True)
kf=['tic','gaia_dr4','class','G','gaia_lap_d','gaia_type','pair_lap_in_gaia_d','group','dates_with_light','dates_with_dip','deepest_dip','dip_times_btjd','deep_dips_on_dates','deep_dips_all']
with open('/mnt/user-data/outputs/chat2/data/third_star_slow_eclipsers.csv','w',newline='') as f:
    w=csv.DictWriter(f,kf,extrasaction='ignore');w.writeheader();w.writerows(sorted(out,key=lambda r:(r['class'],-r['dates_with_dip'])))


# ---- next cell ----

OUTD='/mnt/user-data/outputs/chat2/'
R_=[('322159738','REAL',154.72,.02,.25804628,'0.154','1819.18 + ASAS-SN passes -4 2 5 8 12 16','12 Feb 2027 22:00; 17 Jul 2027 16:00; 19 Dec 2027 09:00',12,'waves of the pair stop at the bottom; dip returns in ASAS-SN (0 of 1000)'),
('353151196','REAL',133.68,.04,2.7753215,'0.092/0.148 in front, 0.04-0.05 behind','2790.18 2791.03 3525.50 3526.35','25 Feb 2027 01:00 (behind); 3 May 2027 02:00 (front); 8 Jul 2027 18:00 (behind); 13 Sep 2027 18:00 (front); 19 Nov 2027 10:00 (behind)',13,'DM Sge; both kinds of dips; clock swings; three-star model'),
('270848701','REAL',42.96,.01,.45416,'0.026-0.043','1551.85 2260.56 2303.45 2990.74 3014.8 3033.67','3 Jan 2027 09:00; 26 Jan 2027 08:00; 15 Feb 2027 08:00; 10 Mar 2027 07:00; 30 Mar 2027 08:00; +42.96 d',4,'six dips on one clock; clock swings against Gaia speeds'),
('421256472','REAL',77.62,.03,2.3245683,'0.028','3094.629 4103.641','8 Jan 2027 14:00; 27 Mar 2027 05:00; 12 Jun 2027 20:00; 29 Aug 2027 11:00; 15 Nov 2027 02:00',10,'same dip 13 laps apart'),
('170740143','LIKELY',675.6,1.2,2.1513777,'0.185','1711.89','8-9 Jan 2027',108,'seen once; clock swings (0 of 500); radius from dip = weight from orbit')]
with open(OUTD+'third_star_eclipses.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['tic','gaia_dr4','ra','dec','G','verdict','outer_lap_d','err','pair_lap_d','dip_depth','dip_times_btjd','next_dates_ut','date_error_h','why'])
    for r in R_: u=ids[r[0]];w.writerow([r[0],u['id'],round(u['ra'],5),round(u['dec'],5),round(u['G'],2)]+list(r[1:]))
ck=pickle.load(open(D+'clocks.pkl','rb'));json.dump({t:{k:(np.asarray(v).tolist() if k!='p' else float(v)) for k,v in d.items()} for t,d in ck.items()},open(OUTD+'data/third_star_clocks.json','w'))
sv=lambda q:{n:[float(a),float(e)] for n,a,e in zip(q['NM'],q['x'],np.sqrt(np.diag(q['C'])))}
json.dump(dict(DM_Sge=sv(dm),TIC_170740143=sv(m7),DM_Sge_lap_profile=[[float(a),float(b)] for a,b,_ in pickle.load(open(D+'dm4.pkl','rb'))]),open(OUTD+'data/third_star_models.json','w'),indent=1)
json.dump(dict(EDGE=dp['E'],NO_TILT=dp['N'],FAR=dp['F']),open(OUTD+'data/third_star_windows.json','w'));json.dump(O,open(OUTD+'data/third_star_dips.json','w'))
print(sum('fail' in o for o in dp['E'].values()),sum('fail' in o for o in dp['F'].values()),sum('fail' in o for o in dp['N'].values()),{k:len(v) for k,v in dp.items()})
print('EDGE with light',sum(1 for u in PL['E'] if u.get('hit')),'FAR',sum(1 for u in PL['F'] if u.get('hit')))
g=gph('170740143');print('R in lap 42.96: ', (3033.671-2260.56)/18)


# ---- next cell ----

def ownlc(t,s,te=600/86400):
    u=ids[t];tt,F,w=cutload(t,s,mask=1|2|4|8|16|32|128|512);x0,y0=w.all_world2pix([[u['ra'],u['dec']]],0)[0];Y,X=np.mgrid[:13,:13];ap=(abs(X-round(x0))<=1)&(abs(Y-round(y0))<=1);med=np.median(F,0);sky=(med<np.percentile(med,25))&~((abs(X-x0)<3)&(abs(Y-y0)<3));B_=np.median(F[:,sky],1);y=F[:,ap].sum(1)-B_*ap.sum();ref=np.median(F[:,ap].sum(1)-np.median(B_)*0)
    dt=np.median(np.diff(tt));b=max(1,int(round(te/dt)));n=len(tt)//b*b;tt,y,B_=[np.median(q[:n].reshape(-1,b),1) for q in(tt,y,B_)];return tt,y/np.median(y),B_
ls_=open(D+'miss.txt').read().split();n=len(ls_);fig,ax=plt.subplots(int(np.ceil(n/3)),3,figsize=(18,1.75*np.ceil(n/3)),layout='constrained');ax=ax.ravel()
for b in ax[n:]: b.axis('off')
MISS={}
for b,q in zip(ax,ls_):
    t,s=q.split(':');u=ids[t]
    try: tt,y,bb=ownlc(t,int(s))
    except Exception as e: b.set_title(q+' '+repr(e)[:60],fontsize=7);continue
    MISS[q]=(tt,y);b.plot(tt,y,'k.',ms=1.8);b.set_ylim(max(np.percentile(y,.3),.2)-.02,np.percentile(y,99)+.03);b.tick_params(labelsize=6)
    for x in u['win']:
        if tt[0]-5<x[0]<tt[-1]+5: b.axvspan(x[0]-2*x[1],x[0]+2*x[1],color='#f3d9cc' if x[2]==0 else '#d5e3f2',lw=0,zorder=0)
    b.set_xlim(tt[0]-.3,tt[-1]+.3);b.set_title(f"{t} S{s} lap {u['Plap']:.1f} pair {u['Ppair']:.3f} G{u['G']:.1f} i {u['i']:.0f}",fontsize=7)
fig.savefig(CA+'miss.png',dpi=85);plt.close(fig);print(len(MISS))


# ---- next cell ----

fig,ax=plt.subplots(3,3,figsize=(17,9),layout='constrained')
for a,(t,s,c,h) in zip(ax.ravel(),(('396654438',39,2372.5,3),('396654438',65,3090,3),('396654438',12,1640,8),('288042547',14,1692.9,1.5),('288042547',14,1707,1.5),('127981117',7,1497.8,1.),('396654438',39,2372.5,3),('396654438',65,3090,3),('288042547',14,1700,12))):
    tt,y,bb=ownlc(t,s);k=abs(tt-c)<h
    if a in ax[2]: a.plot(tt[k],bb[k],'r.',ms=3);a.set_title(f'{t} S{s} background',fontsize=8)
    else: a.plot(tt[k],y[k],'k.-',ms=3,lw=.4);a.set_title(f'{t} S{s}',fontsize=8)
fig.savefig(CA+'miss2.png',dpi=75);plt.close(fig)
u=ids['396654438'];print([w for w in u['win'] if 2300<w[0]<2420 or 3050<w[0]<3130],u['sec'],u['Plap'],u['sig'],u['i'],u['si'],u['id'],U['396654438']['e'])


# ---- next cell ----

u=dict(ids['396654438']);SS=[]
for s in u['sec']:
    tt,y,bb=ownlc('396654438',s);g_=np.isfinite(y)&(y>.8)&(y<1.1);SS.append((s,tt[g_],y[g_],600/86400,1.))
C6=clean(SS,u['Ppair'],[]);print([(c[0],round(c[5],5),c[6]) for c in C6 if len(c)>5])
fig,ax=plt.subplots(6,2,figsize=(16,14),layout='constrained');ax=ax.ravel()
for a,c,x in zip(ax,C6,SS):
    a.plot(c[1],1+c[2],'.',ms=2,color='#1f5fa8');a.set_ylim(.97,1.012);a.set_title(f'S{c[0]}',fontsize=8)
    for w in u['win']:
        if c[1][0]-5<w[0]<c[1][-1]+5: a.axvspan(w[0]-2*w[1],w[0]+2*w[1],color='#f3d9cc' if w[2]==0 else '#d5e3f2',lw=0,zorder=0)
    a.set_xlim(c[1][0]-.3,c[1][-1]+.3)
for a,(s,c0) in zip(ax[8:],((39,2372.45),(65,3089.6),(39,2372.45),(65,3089.6))):
    c=[c for c in C6 if c[0]==s][0];x=[x for x in SS if x[0]==s][0];k=abs(c[1]-c0)<1.3;res=a in ax[10:];a.plot(c[1][k],(1+c[2][k]) if res else x[2][k],'k.-',ms=3,lw=.4);a.set_title(f'S{s} '+('pair out' if res else 'raw'),fontsize=8)
fig.savefig(CA+'s6.png',dpi=65);plt.close(fig)
g6=gph('396654438');print(len(g6),'median G',np.median(g6[:,1]));print(GR[u['id']])


# ---- next cell ----

fig,ax=plt.subplots(2,3,figsize=(17,7),layout='constrained')
for j,(s,c0) in enumerate(((39,2372.45),(65,3089.6),(100,4093.5))):
    c=[c for c in C6 if c[0]==s][0];x=[x for x in SS if x[0]==s][0];k=abs(c[1]-c0)<1.6;ax[0,j].plot(c[1][k],1+c[2][k],'k.-',ms=3,lw=.4);ax[0,j].set_title(f'S{s} pair out');ax[0,j].set_ylim(.955,1.03);tt,y,bb=ownlc('396654438',s);k=abs(tt-c0)<1.6;ax[1,j].plot(tt[k],bb[k],'r.');ax[1,j].set_title('background')
fig.savefig(CA+'s6b.png',dpi=65);plt.close(fig)
for s in(100,101):
    h_=fits.open(D+f'cut/396654438_{s:04d}.fits');d_=h_[1].data;q=np.array(d_['QUALITY']);tt=np.array(d_['TIME'],float);k=(abs(tt-4093.5)<1.5);print(s,Cn(q[k]) if k.any() else '', h_[0].header.get('FFI_TYPE'));h_.close()


# ---- next cell ----

import importlib,clock;importlib.reload(clock)
t_='396654438'
def mid(s,c0):
    c=[c for c in C6 if c[0]==s][0];k=abs(c[1]-c0)<.55;t,z=c[1][k],-c[2][k];o=[]
    for a,b in((-.55,0),(0,.55)):
        j=(t-c0>=a)&(t-c0<b);w_=np.where(z[j]>.006,z[j],0);o.append((round(np.average(t[j],weights=w_),3),round(np.max(np.convolve(z[j],np.ones(6)/6,'valid')),4)))
    return o
M6={s:mid(s,c0) for s,c0 in((39,2372.45),(65,3089.6),(100,4093.48))};print(M6);md=[np.mean([a for a,_ in M6[s]]) for s in(39,65,100)];print('middles',md,'laps',(md[1]-md[0])/5,(md[2]-md[1])/7,(md[2]-md[0])/12)
Q6=clock.run(t_,9.,cut=[(2372.05,2372.9),(3089.15,3090.),(4093.,4094.3)],S=[x for x in SS]);clock.ltt(Q6);clock.ltt(Q6,floor=float(np.median(Q6['e'])));print(len(Q6['t']),np.c_[Q6['s'],Q6['t'].round(1),Q6['d'].round(0),Q6['e'].round(0)].tolist())
diffpix(t_,39,[(2372.2,2372.33),(2372.62,2372.73)],[(2371.45,2371.95),(2373.0,2373.5)],'extra');diffpix(t_,65,[(3089.3,3089.45),(3089.72,3089.85)],[(3088.6,3089.1),(3090.15,3090.25),(3090.5,3090.7)],'extra')


# ---- next cell ----

q_='453791174:38 249753562:17 383976967:80 383976967:81 138328522:23 239290988:14 380988612:43'.split();fig,ax=plt.subplots(4,2,figsize=(15,9),layout='constrained');ax=ax.ravel()
for b,q in zip(ax,q_):
    t,s=q.split(':');u=ids[t];tt,y,bb=ownlc(t,int(s));b.plot(tt,y,'k.',ms=1.8);b.set_ylim(max(np.percentile(y,.3),.2)-.02,np.percentile(y,99)+.03)
    for x in u['win']:
        if tt[0]-5<x[0]<tt[-1]+5: b.axvspan(x[0]-2*x[1],x[0]+2*x[1],color='#f3d9cc' if x[2]==0 else '#d5e3f2',lw=0,zorder=0)
    b.set_xlim(tt[0]-.3,tt[-1]+.3);b.set_title(f"{t} S{s} lap {u['Plap']:.1f} pair {u['Ppair']:.3f} i {u['i']:.0f}",fontsize=8)
fig.savefig(CA+'missF.png',dpi=65);plt.close(fig)
Q7=pickle.load(open(D+'clocks.pkl','rb'))['170740143'];r7=GR[ids['170740143']['id']]
Q7['r']=r7;Q7['u']=ids['170740143'];c7,s7,x0_7,x7,a7=clock.ltt(Q7)


# ---- next cell ----

R396=[]
for s,c0 in((39,143.4173*0+2372.457),(65,2372.457+5*143.4173),(100,2372.457+12*143.4173)):
    c=[c for c in C6 if c[0]==s][0];k=abs(c[1]-c0)<1.15;R396.append((s,c0,c[1][k],1+c[2][k]))
Pc=float(r7['period']);tt=np.linspace(Q7['t'].min()-20,Q7['t'].max()+20,900)
e7,w7,T7=float(r7['eccentricity']),np.radians(float(r7['arg_periastron'])),float(r7['t_periastron'])
line=c7[0]+c7[1]*(Q7['t']-Q7['t'].mean());cv=a7*c7[2]*clock.kep(tt,Pc,e7,w7,T7+936.875);ph=lambda t:((t-1712.24)/Pc)%1
apply_figure_style(sizes=(11,10,9))
fig,ax=plt.subplots(4,2,figsize=(11.2,13.6),layout='constrained');a=ax.ravel()
panel(a[0],E54,2790.61,'DM Sge, July 2022: third star in front of both stars','Hours from 30 July 2022, 02:38 UT')
a[0].set_ylim(.47,1.07);a[0].annotate('third star\nin front of B',(-10.3,.90),(-7,.77),arrowprops=ln,ha='center',fontsize=9);a[0].annotate('third star\nin front of A',(9.6,.845),(4.5,.68),arrowprops=ln,ha='center',fontsize=9);a[0].text(-25.5,.74,"pair's own\neclipse",fontsize=9,ha='center');a[0].legend(loc='lower left',handlelength=1.4)
panel(a[1],E81,3525.9,'DM Sge, August 2024: third star behind','Hours from 3 August 2024, 09:36 UT')
a[1].set_ylim(.45,1.07);a[1].annotate('third star hides\nbehind A, then B',(-9.4,.950),(0,.72),arrowprops=ln,ha='center',fontsize=9);a[1].annotate('',(10.6,.950),(1.8,.80),arrowprops=ln)
b=a[2];b.plot(h,y3,'o-',ms=3,lw=.5,color=B,mew=0);b.set_title('TIC 322159738: contact pair fully hidden for 7 hours');b.set_xlabel('Hours from 1 December 2019, 15:22 UT');b.set_ylim(.81,1.06);b.annotate("pair's waves\n(every 3.1 h)",(27,.958),(27,.905),arrowprops=ln,ha='center',fontsize=9);b.annotate('no waves: only the\nthird star is seen',(-1.5,.846),(-24,.86),arrowprops=ln,ha='center',va='center',fontsize=9)
def stack(b,R,cs,step,tt,dates,lap):
    for i,((s,c,t,y),cc) in enumerate(zip(R,cs)):
        b.plot((t-cc)*24,y-i*step,mk[i],ms=2.6,color=cl[i],mew=0);b.text(1.01,1-i*step,dates[i],transform=b.get_yaxis_transform(),fontsize=9,va='center',color=cl[i])
    b.set_title(tt);b.set_xlabel(lap)
stack(a[3],R396,[x[1] for x in R396],.035,'TIC 396654438: double dip, three times (pair taken out)',['Jun 2021','May 2023','Feb 2026'],'Hours from the dates of a steady 143.417-day clock')
panel(a[4],E15,1711.9,'TIC 170740143: a red dwarf in front of star A','Hours from 16 August 2019, 09:36 UT')
a[4].set_ylim(.6,1.05);a[4].annotate('third star',(.8,.81),(4.5,.74),arrowprops=ln,ha='left',fontsize=9);a[4].text(-5.4,.665,"pair's own eclipse",fontsize=9,ha='center')
b=a[5];o=np.argsort(ph(tt));k=np.argsort(ph(np.linspace(1712.24,1712.24+Pc*.9999,500)));xx=np.linspace(1712.24,1712.24+Pc*.9999,500);b.plot(ph(xx),a7*c7[2]*clock.kep(xx,Pc,e7,w7,T7+936.875),'-',color=O_,lw=1.2,label="Gaia's orbit, size fitted");b.errorbar(ph(Q7['t']),Q7['d']-line,Q7['e'],fmt='o',ms=3.2,lw=.7,color=B,label='eclipse times, TESS');b.legend(loc='best',handlelength=1.4);b.set_title('TIC 170740143: the pair is early and late on that orbit');b.set_xlabel('Outer orbit, from one line-up to the next');b.set_ylabel('Eclipses late (seconds)')
stack(a[6],R421,[3094.629,4103.641],.03,'TIC 421256472: same dip 13 laps later (pair taken out)',['May 2023','Mar 2026'],'Hours from the middle of the dip')
stack(a[7],R270,[2303.452-42.955,2303.452,2303.452+16*42.955,2303.452+17*42.955],.055,'TIC 270848701: four dips on one clock (pair taken out)',['Feb 2021','Mar 2021','Feb 2023','Mar 2023'],'Hours from the dates of a steady 42.955-day clock')
for b in (a[0],a[2],a[4],a[6]): b.set_ylabel('Brightness')
for l,b in zip('abcdefgh',a): panel_letter(b,l,dx=-.09)
# Shows: Third-star eclipses of six triple stars, eight panels of brightness against hours, one of eclipse times. DM Sge dips 9 and 15 percent; TIC 322159738 loses 15 percent and its waves stop; three stars repeat on their outer laps.
# Changed: sixth star (panel d) and the eclipse times of TIC 170740143 (panel f) added.
# Methods:
# 1. TESS brightness per star, averaged to 10 minutes (30 minutes in 2019), divided by its usual level; wrong clocks of single sectors repaired.
# 2. Panels a, b, e: line is a model of three discs with darker edges on two Kepler orbits, fitted to the pair's own eclipses, the extra dips and Gaia's speeds.
# 3. Panel c: raw brightness; the 0.258-day pair's waves were measured before, at the bottom of and after the dip.
# 4. Panels d, g, h: the pair's own light curve (median over many laps) divided out; later dips are shifted down. Panel d is own light from the TESS pixels.
# 5. Panel f: shift of the pair's eclipses in pieces of 4.4 days, straight line removed; the curve has Gaia's lap, stretch and direction, only its size is fitted.
# 6. Panels d and h: hours count from the dates of one steady clock, not from each dip's own middle.
fig.savefig('third_star_eclipses.png')
check_figure(fig,'third_star_eclipses.png',final_width_in=11.4,min_pt=8)
plt.close(fig)


# ---- next cell ----

plt.close('all')
h3=(t3-1819.14)*24
fig,ax=plt.subplots(4,2,figsize=(11.2,13.6),layout='constrained');a=ax.ravel()
panel(a[0],E54,2790.61,'DM Sge, July 2022: third star in front of both stars','Hours from 30 July 2022, 02:38 UT')
a[0].set_ylim(.47,1.07);a[0].annotate('third star\nin front of B',(-10.3,.90),(-7,.77),arrowprops=ln,ha='center',fontsize=9);a[0].annotate('third star\nin front of A',(9.6,.845),(4.5,.68),arrowprops=ln,ha='center',fontsize=9);a[0].text(-25.5,.74,"pair's own\neclipse",fontsize=9,ha='center');a[0].legend(loc='lower left',handlelength=1.4)
panel(a[1],E81,3525.9,'DM Sge, August 2024: third star behind','Hours from 3 August 2024, 09:36 UT')
a[1].set_ylim(.45,1.07);a[1].annotate('third star hides\nbehind A, then B',(-9.4,.950),(0,.72),arrowprops=ln,ha='center',fontsize=9);a[1].annotate('',(10.6,.950),(1.8,.80),arrowprops=ln)
b=a[2];b.plot(h3,y3,'o-',ms=3,lw=.5,color=B,mew=0);b.set_title('TIC 322159738: contact pair fully hidden for 7 hours');b.set_xlabel('Hours from 1 December 2019, 15:22 UT');b.set_ylim(.81,1.06);b.annotate("pair's waves\n(every 3.1 h)",(27,.958),(27,.905),arrowprops=ln,ha='center',fontsize=9);b.annotate('no waves: only the\nthird star is seen',(-1.5,.846),(-24,.86),arrowprops=ln,ha='center',va='center',fontsize=9)
stack(a[3],R396,[x[1] for x in R396],.035,'TIC 396654438: double dip, three times (pair taken out)',['Jun 2021','May 2023','Feb 2026'],'Hours from the dates of a steady 143.417-day clock')
panel(a[4],E15,1711.9,'TIC 170740143: a red dwarf in front of star A','Hours from 16 August 2019, 09:36 UT')
a[4].set_ylim(.6,1.05);a[4].annotate('third star',(.8,.81),(4.5,.74),arrowprops=ln,ha='left',fontsize=9);a[4].text(-5.4,.665,"pair's own eclipse",fontsize=9,ha='center')
b=a[5];xx=np.linspace(1712.24,1712.24+Pc*.9999,500);b.plot(ph(xx),a7*c7[2]*clock.kep(xx,Pc,e7,w7,T7+936.875),'-',color=O_,lw=1.2,label="Gaia's orbit, size fitted");b.errorbar(ph(Q7['t']),Q7['d']-line,Q7['e'],fmt='o',ms=3.2,lw=.7,color=B,label='eclipse times, TESS');b.legend(loc='lower center',handlelength=1.4);b.set_title('TIC 170740143: the pair is early and late on that orbit');b.set_xlabel('Outer orbit, from one line-up to the next');b.set_ylabel('Eclipses late (seconds)')
stack(a[6],R421,[3094.629,4103.641],.03,'TIC 421256472: same dip 13 laps later (pair taken out)',['May 2023','Mar 2026'],'Hours from the middle of the dip')
stack(a[7],R270,[2303.452-42.955,2303.452,2303.452+16*42.955,2303.452+17*42.955],.055,'TIC 270848701: four dips on one clock (pair taken out)',['Feb 2021','Mar 2021','Feb 2023','Mar 2023'],'Hours from the dates of a steady 42.955-day clock')
for b in (a[0],a[2],a[4],a[6]): b.set_ylabel('Brightness')
for l,b in zip('abcdefgh',a): panel_letter(b,l,dx=-.09)
# Shows: Third-star eclipses of six triple stars, seven panels of brightness against hours and one of eclipse times. DM Sge dips 9 and 15 percent; TIC 322159738 loses 15 percent and its waves stop; three stars repeat.
# Changed: sixth star (panel d) and the eclipse times of TIC 170740143 (panel f) added.
# Methods:
# 1. TESS brightness per star, averaged to 10 minutes (30 minutes in 2019), divided by its usual level; wrong clocks of single sectors repaired.
# 2. Panels a, b, e: line is a model of three discs with darker edges on two Kepler orbits, fitted to the pair's own eclipses, the extra dips and Gaia's speeds.
# 3. Panel c: raw brightness; the 0.258-day pair's waves were measured before, at the bottom of and after the dip.
# 4. Panels d, g, h: the pair's own light curve (median over many laps) divided out; later dips are shifted down. Panel d is own light from the TESS pixels.
# 5. Panel f: shift of the pair's eclipses in pieces of 4.4 days, straight line removed; the curve has Gaia's lap, stretch and direction, only its size is fitted.
# 6. Panels d and h: hours count from the dates of one steady clock, not from each dip's own middle.
fig.savefig('third_star_eclipses.png')
check_figure(fig,'third_star_eclipses.png',final_width_in=11.4,min_pt=8)
plt.close(fig)


# ---- next cell ----

b=a[5];b.get_legend().remove();b.set_ylim(-330,370);b.legend(loc='upper center',handlelength=1.4)
# Shows: Third-star eclipses of six triple stars, seven panels of brightness against hours and one of eclipse times. DM Sge dips 9 and 15 percent; TIC 322159738 loses 15 percent and its waves stop; three stars repeat.
# Changed: the key of panel f moved off the points; everything else as drawn in the cell before.
# Methods:
# 1. TESS brightness per star, averaged to 10 minutes (30 minutes in 2019), divided by its usual level; wrong clocks of single sectors repaired.
# 2. Panels a, b, e: line is a model of three discs with darker edges on two Kepler orbits, fitted to the pair's own eclipses, the extra dips and Gaia's speeds.
# 3. Panel c: raw brightness; the 0.258-day pair's waves were measured before, at the bottom of and after the dip.
# 4. Panels d, g, h: the pair's own light curve (median over many laps) divided out; later dips are shifted down. Panel d is own light from the TESS pixels.
# 5. Panel f: shift of the pair's eclipses in pieces of 4.4 days, straight line removed; the curve has Gaia's lap, stretch and direction, only its size is fitted.
# 6. Panels d and h: hours count from the dates of one steady clock, not from each dip's own middle.
fig.savefig('third_star_eclipses.png')
check_figure(fig,'third_star_eclipses.png',final_width_in=11.4,min_pt=8)
plt.close(fig)
print([ (day(4093.465+n*143.4173)) for n in(2,3,4,5)],143.4173*3*0.0001)
