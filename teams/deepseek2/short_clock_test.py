import sys,glob,os
import numpy as np,pandas as pd
from astropy.io import fits
sys.path.insert(0,'teams/claude/chat4/qlp_clock')
from qlp_time import true_time
for tic,ra,dec,sec in [('249892331',38.45017796545986,53.53555950044997,85),('143603179',284.96366221314486,-47.196586311532776,104)]:
 f=glob.glob(f'teams/deepseek2/cache/short/{tic}/*qlp*s{sec:04d}*.fits')[0]
 h=fits.open(f); d=h[1].data
 t=np.asarray(d['TIME'],float); c=np.asarray(d['CADENCENO'],float)
 tc=true_time(sec,c,ra,dec); diff=(tc-t)*86400
 print('\n',tic,'sector',sec,'n',len(t),'diff sec range',diff.min(),diff.max(),'median',np.median(diff),'first/last',diff[:5],diff[-5:])
 print('corrected time range',tc.min(),tc.max())
