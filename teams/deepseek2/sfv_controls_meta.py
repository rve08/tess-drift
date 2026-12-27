import json
TIC = ['322159738','353151196','270848701','396654438','421256472','170740143',
       '265274458','66893949','298714297','276162169','178010808','185615681',
       '358795247','14839347','42565581','321978218']
d=json.load(open('teams/claude/chat2/data/third_star_windows.json'))
for grp, gd in d.items():
    for gid, v in gd.items():
        if str(v.get('tic','')) in TIC:
            ks=[k for k in v.keys() if k not in ('win',)]
            print(grp, v.get('tic'), gid, {k:v.get(k) for k in ks if k in ('tic','id','nsec','nclean','P','pairP','outer','outer_lap_d','pair_lap_d','tilt')}, 'win0', (v.get('win') or [{}])[0])
