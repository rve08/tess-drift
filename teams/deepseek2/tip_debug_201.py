import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import tip_screen as ts, tip_data as td
sel=pd.read_csv('teams/deepseek2/tip_selected.csv'); sel['tic']=sel.tic.astype(str)
for tic in ['201634173','239649334']:
 row=sel[sel.tic==tic].iloc[0]; print('\n===',tic)
 z=td.load(tic); T=np.concatenate([q['t'] for q in z]);Y=np.concatenate([q['y'] for q in z]);P,T0=row.pair_period_d,row.main_eclipse_btjd
 ph=((T-T0)/P)%1; nb=300; idx=np.minimum((ph*nb).astype(int),nb-1); prof=np.array([np.median(Y[idx==k]) if (idx==k).sum()>2 else np.nan for k in range(nb)])
 print('two minima',ts.find_two_minima(prof)); print('deepest bins',[(round((k+.5)/nb,3),round(prof[k],3)) for k in np.argsort(prof)[:10]])
 for k in np.argsort(prof)[:5]:
  c=(k+.5)/nb; dur=row.dur1_d;W=min(.24,max(.055,1.1*dur/P)); tpl=ts.make_template(T,Y,P,T0,c,W); print(' c',round(c,3),'W',round(W,3),'tpl?',tpl is not None, 'tpl info',None if tpl is None else (round(tpl[2],4),round(tpl[4],4)))
  if tpl:
   grid,tv,d0,b0,hw0=tpl; 
   for sec in z:
    r=ts.fit_sector(sec['t'],sec['y'],P,T0,c,W,grid,tv,d0,b0,hw0)
    if r: print('   sec',sec['sector'],'depth %.4f width %.4f'%(r['depth'],r['width']),'n',r['n'])
