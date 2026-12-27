import numpy as np, pandas as pd, importlib.util, pathlib
orb=pd.read_csv('teams/deepseek2/cache/triple_eclipses_gaia/controls_orbit.csv')
r=orb[(orb.source_id==4515264384911734016)&(orb.solution_type=='Orbital')].iloc[0]
# claude2's dates.draws implementation
spec=importlib.util.spec_from_file_location('cd','teams/claude/chat2/code/third_star_eclipses/dates.py')
cd=importlib.util.module_from_spec(spec); spec.loader.exec_module(cd)
d=r.to_dict()
P,e,w,T,wd,ed,Pd,Td,src=cd.draws(d,n=600,seed=1)
print('src',src,'P',P,'e',e,'w',np.degrees(w),'T',T)
def conj(P,e,w,T):
    f=np.pi/2-w
    E=2*np.arctan2(np.sqrt(1-e)*np.sin(f/2),np.sqrt(1+e)*np.cos(f/2))
    return T+((E-e*np.sin(E)+np.pi)%(2*np.pi)-np.pi)*P/2/np.pi
a90=conj(P,e,w,T); b90=conj(Pd,ed,wd,Td)
print('sigma correct', np.std(b90), 'nominal t', a90)
print('claude2 lineup err from file:')
c=pd.read_csv('teams/claude/chat2/third_star_eclipses.csv'); print(c[c.tic==353151196][['lineup_a_btjd','lineup_a_err_d','lineup_b_btjd','lineup_b_err_d']])
