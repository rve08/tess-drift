import sys,re,os,json;sys.path.insert(0,'/home/claude/rv/tools2');import hunt
A=json.load(open('/home/claude/rv/rival/ax.json'));d='/home/claude/rv/rival/ax/'
for f in sorted(os.listdir(d)): hunt.eat(f.rsplit('.',1)[0],f,open(d+f,'rb').read())
import collections;by=collections.defaultdict(set)
for (rec,name),v in hunt.hits.items():
    for t,k,c in v: by[rec].add(t)
print('papers scanned',len(os.listdir(d)),'unreadable',hunt.bad[:5])
for r in sorted(by): print(r,A.get(r,('',''))[1][:90],'|',sorted(by[r])[:14])
json.dump([[k[0],k[1],v] for k,v in hunt.hits.items()],open('/home/claude/rv/rival/axhits.json','w'))
print('32000625 mentioned in',[r for r in by if '32000625' in by[r]]);print('26542657 mentioned in',[r for r in by if any('26542657' in x for x in by[r])])
