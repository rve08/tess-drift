import sys; sys.path.insert(0,'teams/deepseek2')
import four_timing2 as ft2
for tic in ft2.SPEC:
 secs,out=ft2.run_one(tic,niter=1); r=ft2.combine(tic,secs,out); r.to_csv(f'teams/deepseek2/four2_{tic}_times.csv',index=False); print('saved',tic,len(r))
