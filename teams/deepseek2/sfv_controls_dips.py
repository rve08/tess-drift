import json, pandas as pd, numpy as np
TIC=['322159738','353151196','270848701','396654438','421256472','170740143',
     '265274458','66893949','298714297','276162169','178010808','185615681',
     '358795247','14839347','42565581','321978218']
d=json.load(open('teams/claude/chat2/data/third_star_dips.json'))
print(len(d), d[0].keys())
for t in TIC:
    q=[x for x in d if str(x['tic'])==t]
    print('\n===',t,'ndips',len(q))
    q2=sorted(q,key=lambda x:-x['z'])
    for x in q2[:12]:
        print('  t=%.3f L=%.2fh d=%.3f z=%.1f rep=%.2f q=%.3f sec=%s grp=%s'%(x['t'],x['L'],x['d'],x['z'],x['rep'],x['q'],x['s'],x['grp']))
