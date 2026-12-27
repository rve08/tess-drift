import pandas as pd,numpy as np
g=pd.read_csv('teams/claude/shared/gaia_pairs_with_third_body.csv')
g['Tproxy']=g.lap_d**2/g.pair_period_d*(1-g.e**2)**1.5
g=g.sort_values('Tproxy')
print(g.shape); print(g[['gaia_dr4','ra','dec','G','pair_period_d','lap_d','e','lap_over_pair','Tproxy']].head(40).to_string(index=False))
print('n Tproxy<',g.Tproxy.iloc[60], 'row60'); print(g.iloc[55:65][['gaia_dr4','G','pair_period_d','lap_d','e','Tproxy']].to_string())
g.to_csv('teams/deepseek2/tip_ranked.csv',index=False)
