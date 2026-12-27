import sys,os,json,re;pre=sys.argv[1:] or ['all'];sys.argv=['x','0','all.json'];exec(open('/home/claude/rv/le/hits.py').read().split("if __name__=='__main__'")[0])
V=json.load(open(W+'le/tess.json'));K={}
T=json.load(open(W+'g2t/tic.json'))
for p in pre:
    for o in judge(load(p))[1]:
        g=o['g'];v=V.setdefault(g,dict(tic='',alias={},S={}))
        if not v['tic'] and T.get(g): v['tic']=str(T[g][0][0])
        K[g]=g
        if v['tic']: K[v['tic']]=g
        if v['alias'].get('tyc'): K[v['alias']['tyc'].replace('TYC ','')]=g
json.dump(V,open(W+'le/tess.json','w'))
rx=re.compile(rb'(?<![\d.-])('+b'|'.join(re.escape(k.encode()) for k in sorted(K,key=len,reverse=True))+rb')(?![\d])');Hh={}
for r,_,Fs in os.walk(W+'rival'):
    for f in Fs:
        p=os.path.join(r,f)
        if os.path.getsize(p)>4e8: continue
        s=open(p,'rb').read()
        for m in rx.finditer(s):
            g=K[m[1].decode()];L=Hh.setdefault(g,{});q=p.replace(W+'rival/','')
            if q not in L: L[q]=s[max(0,m.start()-70):m.end()+170].decode('utf8','replace').replace('\n',' / ')
for g in sorted(Hh): 
    print(g,V[g]['tic'],len(Hh[g]))
    for q,c in list(Hh[g].items())[:7]: print('    ',q[-70:],'|',c)
print(len(set(K.values())),'stars searched')
