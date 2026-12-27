import sys,re,json;sys.path.insert(0,'/home/claude/rv/tools2');import hunt,os,collections
L=json.load(open('/home/claude/rv/pub/list.json'));W='233193944 102929927 280321964 312230566 417497545 418292424 441687696 100917608 160085375 376067182 219338651 279314488 425675208 137975907'.split()
hunt.big.clear();hunt.tic.clear()
for r in L: hunt.big[r['sid']]=r['tic'];hunt.tic[r['tic']]=r['tic']
root='/home/claude/rv/rival/z'
for rec in sorted(os.listdir(root)):
    for f in sorted(os.listdir(f'{root}/{rec}')): hunt.eat(rec,f,open(f'{root}/{rec}/{f}','rb').read())
for f in sorted(os.listdir('/home/claude/rv/rival/ax')): hunt.eat('ax'+f.rsplit('.',1)[0],f,open('/home/claude/rv/rival/ax/'+f,'rb').read())
Z=json.load(open('/home/claude/rv/rival/zen.json'));A=json.load(open('/home/claude/rv/rival/ax.json'));by=collections.defaultdict(lambda:collections.defaultdict(list))
for (rec,name),v in hunt.hits.items():
    for t,k,c in v: by[t][rec].append((name[-60:],c[:200]))
json.dump({t:{r:v[:3] for r,v in x.items()} for t,x in by.items()},open('/home/claude/rv/pub/rivals.json','w'))
for t in W: print(t,[(r,(Z.get(r,{}).get('title') or A.get(r[2:],('',''))[1])[:70]) for r in by[t]])
print('stars of the public list found in rival records:',len(by))
