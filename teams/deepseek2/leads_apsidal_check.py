import pandas as pd,numpy as np
for tic,P in [('238878215',0.351281501),('76748236',0.420468028)]:
    a=pd.read_csv(f'teams/deepseek2/lead_{tic}_ps_shifts.csv')
    sp=pd.read_csv(f'teams/deepseek2/lead_{tic}_QLP_shifts.csv')
    t=sp.set_index('sector').loc[a.sector,'t_primary'].to_numpy()
    y=a.separation_sec.to_numpy(); x=(t-t.mean())/365.25
    X=np.c_[np.ones_like(x),x]; q,*_=np.linalg.lstsq(X,y,rcond=None); r=y-X@q
    print('\n===',tic,'separation mean %.1f s, rms %.1f, slope %.1f s/yr, resid %.1f'%(y.mean(),y.std(),q[1],r.std()))
    # formal error slope from residual scatter
    print('  slope err (scatter) %.1f s/yr, signal %.1f sigma'%(r.std()/np.sqrt(np.sum(x*x)),abs(q[1])/(r.std()/np.sqrt(np.sum(x*x)))))
    # amplitude vs time (whole orbit amp)
    amp=sp.amp.to_numpy(); tm=sp.t_primary.to_numpy(); xm=(tm-tm.mean())/365.25
    qa,*_=np.linalg.lstsq(np.c_[np.ones_like(xm),xm],amp,rcond=None); ra=amp-np.c_[np.ones_like(xm),xm]@qa
    print('  amp mean %.3f slope %.3f/yr resid %.3f'%(amp.mean(),qa[1],ra.std()))
    # depth rms in ps file: primary amp / rms
    print('  P amp mean %.3f range %.3f-%.3f; S amp mean %.3f range %.3f-%.3f'%(a.P_amp.mean(),a.P_amp.min(),a.P_amp.max(),a.S_amp.mean(),a.S_amp.min(),a.S_amp.max()))
    print('  P_rms med %.4f S_rms med %.4f'%(a.P_rms.median(),a.S_rms.median()))
