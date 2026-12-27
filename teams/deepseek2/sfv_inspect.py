import json, pprint
TIC = ['322159738','353151196','270848701','396654438','421256472','170740143',
       '265274458','66893949','298714297','276162169','178010808','185615681',
       '358795247','14839347','42565581','321978218']
for fn in ['third_star_windows.json','third_star_dips.json','third_star_clocks.json']:
    p='teams/claude/chat2/data/'+fn
    try:
        d=json.load(open(p))
    except Exception as e:
        print(fn,e); continue
    print('===',fn,type(d),len(d))
    if isinstance(d,dict):
        ks=list(d.keys())
        print('keys',ks[:5])
        for k in ks[:1]:
            print(repr(k)[:80], str(d[k])[:700])
        for t in TIC:
            for k in ks:
                if t in str(k):
                    print('  HIT',t,'key',k,str(d[k])[:1000])
    else:
        for v in d[:2]: print(str(v)[:700])
        for t in TIC:
            for v in d:
                if t in str(v):
                    print('  HIT',t,str(v)[:1000])
