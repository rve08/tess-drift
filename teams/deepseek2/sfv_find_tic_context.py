import os, re
ROOT='teams/claude/chat2'
TICS=['358795247','14839347','42565581','321978218','270848701']
hits={t:[] for t in TICS}
for dp,dn,fn in os.walk(ROOT):
    for f in fn:
        p=os.path.join(dp,f)
        if os.path.getsize(p)>80_000_000: continue
        if not f.lower().endswith(('.csv','.json','.md','.txt','.py','.log','.out','.jsonl')): continue
        try: s=open(p,encoding='utf-8',errors='ignore').read()
        except Exception: continue
        for t in TICS:
            for m in re.finditer(t,s):
                if len(hits[t])<5:
                    a=max(0,m.start()-120); b=min(len(s),m.end()+160)
                    hits[t].append((p, s[a:b].replace('\n',' ')[:300]))
for t in TICS:
    print('\n######',t)
    for p,ctx in hits[t]: print('  ',p,'::',ctx)
