import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import tip_data as td
sel=pd.read_csv('teams/deepseek2/tip_selected.csv'); sel['tic']=sel.tic.astype(str)
for tic in ['201634173','265274458','239649334','356787834','185615681','451982756','288623219','176615103']:
 row=sel[sel.tic==tic].iloc[0]; z=td.load(tic); T=np.concatenate([q['t'] for q in z]);Y=np.concatenate([q['y'] for q in z]);P=row.pair_period_d;T0=row.main_eclipse_btjd; ph=((T-T0)/P)%1; nb=200;idx=np.minimum((ph*nb).astype(int),nb-1);prof=np.array([np.median(Y[idx==k]) if (idx==k).sum()>2 else np.nan for k in range(nb)])
 print('\n===',tic,'P',P,'depth1mag',row.depth1_mag,'depth2mag',row.depth2_mag,'dur',row.dur1_d,row.dur2_d)
 print(' '.join('%.2f:%.3f'%(k/nb,prof[k]) for k in range(0,nb,10)))
