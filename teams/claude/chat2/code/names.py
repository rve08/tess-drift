import sys,re,os,json;sys.path.insert(0,'/home/claude/rv/tools2');import hunt,collections
R=re.compile(rb'TYC ?9155|0?3435710|J034357|03:43:57|03 43 57\.|(?<!\d)0?55\.98[78]\d*|TYC ?3550-1|12013550|J192737|19:27:37\.4|19 27 37\.4|(?<!\d)291\.906[012]\d*|19273745')
hit=collections.defaultdict(list);cnt=[0]
def scan(rec,name,d):
    cnt[0]+=1
    for m in R.finditer(d):
        s=d[max(0,m.start()-70):m.end()+110].replace(b'\n',b' ').decode('utf8','replace')
        if m.group(0).startswith((b'55.98',b'055.98')) and '-71.4' not in s: continue
        if b'291.906' in m.group(0) and '50.42' not in s: continue
        hit[rec].append((name[-70:],s))
hunt.scan=scan
for d in('/home/claude/rv/rival/ax/',):
    for f in sorted(os.listdir(d)): hunt.eat(f.rsplit('.',1)[0],f,open(d+f,'rb').read())
root='/home/claude/rv/rival/z'
for rec in sorted(os.listdir(root)):
    for f in sorted(os.listdir(f'{root}/{rec}')): hunt.eat(rec,f,open(f'{root}/{rec}/{f}','rb').read())
print('members',cnt[0])
for r,v in hit.items(): print(r,len(v),v[:3])
