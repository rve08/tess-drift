import glob,pickle,sys,os
import pix,numpy as np
sys.path.insert(0,'/home/claude/work/wob');sys.path.insert(0,'/home/claude/work/gd')
os.chdir('/home/claude/work/wob');import gtest;O={t:gtest.timing(t) for t in sys.argv[1:]};os.chdir('/home/claude/work/px')
for t in sys.argv[1:]:
    o=O[t];ph,hw,dep=o['find'][0];P=o['P'];dur=min(2*hw*P*24*.9,8);T0=o['T0']+ph*P
    K=sorted(glob.glob(f'/home/claude/work/wob/lc/{t}/*_lc.fits'));pix.H[t]={'files':' '.join('%d:%s:%s'%(int(k.split('-s')[1][:4]),os.path.basename(k)[4:17],k.split('-')[-2]) for k in K)}
    print('##',t,'P %.5f dur %.1f h depth %.4f'%(P,dur,dep),flush=True);pix.run(t,P,T0,dur,None,4)
