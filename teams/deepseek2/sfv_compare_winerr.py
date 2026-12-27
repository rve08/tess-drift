import json, numpy as np, pandas as pd, importlib.util
spec=importlib.util.spec_from_file_location('cd','teams/claude/chat2/code/third_star_eclipses/dates.py')
cd=importlib.util.module_from_spec(spec); spec.loader.exec_module(cd)
w=json.load(open('teams/claude/chat2/data/third_star_windows.json'))
for g in w:
    for sid,v in w[g].items():
        if str(v['tic']) in ('353151196','322159738','185615681'):
            print(g,v['tic'],'nwin',len(v['win']),'eT', [round(x['eT'],2) for x in v['win']], 'T', [round(x['T'],1) for x in v['win']])
orb=pd.read_csv('teams/deepseek2/cache/triple_eclipses_gaia/controls_orbit.csv')
for sid in [4515264384911734016,270031882460719360,5639580479597482112]:
    r=orb[orb.source_id==sid].sort_values('period').iloc[-1].to_dict()
    try:
        W,src=cd.windows(r,t0=1300,t1=4750)
    except Exception as e:
        print(sid,'err',e); continue
    print('\ncd windows',sid,'src',src,'n',len(W))
    print([(round(x[0],1),round(x[1],2),x[2],x[3]) for x in W[:15]])
