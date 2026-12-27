import json,csv,sys
sys.path.insert(0,'/home/claude/work/wob')
from resolve import *
have=set()
sys.path.insert(0,'/home/claude/work/wob')
import os;os.chdir('/home/claude/work/wob');from data import load as L_
D=L_();os.chdir('/home/claude/work/gm');have=set(D)
A={r['tic'] for r in acc}|{r['tic'] for r in multi if 'Accel' in r['solution_type'] or 'Jerk' in r['solution_type'] or 'Trend' in r['solution_type']};O={r['tic'] for r in long_}
ok=lambda t:float(S[t]['nsec'])>=7
for n,X in(('pulled',A),('orbit',O)):
    print(n,len(X),'with >=7 sectors',sum(ok(t) for t in X),'of those among our 411',sum(ok(t) and t in have for t in X),'| sectors to download',int(sum(float(S[t]['nsec']) for t in X if ok(t) and t not in have)))
X=[t for t in A|O if ok(t)];print('all',len(X),'files',int(sum(float(S[t]['nsec']) for t in X)),'files outside our 411',int(sum(float(S[t]['nsec']) for t in X if t not in have)))
json.dump(dict(A=sorted(A),O=sorted(O),need=sorted(X)),open('plan.json','w'))
