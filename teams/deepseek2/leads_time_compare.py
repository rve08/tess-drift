import glob,os
import numpy as np,pandas as pd
from astropy.io import fits
for tic in ['238878215','76748236']:
    print('\n====',tic)
    sp={}; ql={}
    for f in glob.glob(f'teams/deepseek2/cache/leads/{tic}/*.fits'):
        h=fits.open(f);d=h[1].data;sec=int(h[0].header['SECTOR'])
        if 'tess-spoc' in f: sp[sec]=(np.asarray(d['TIME'],float),np.asarray(d['CADENCENO'],int),os.path.basename(f))
        else: ql[sec]=(np.asarray(d['TIME'],float),np.asarray(d['CADENCENO'],int),os.path.basename(f))
    for sec in sorted(set(sp)&set(ql)):
        ts,cs,_=sp[sec]; tq,cq,_=ql[sec]
        # match exact cadenceno
        common=np.intersect1d(cs,cq)
        if len(common):
            diffs=[]
            for c in common[:2000]:
                diffs.append(ts[cs==c][0]-tq[cq==c][0])
            diffs=np.array(diffs)
            print('sec',sec,'common cad',len(common),'median dt(s) SPOC-QLP',np.median(diffs)*86400,'std',np.std(diffs)*86400,'range',np.ptp(diffs)*86400)
        else:
            print('sec',sec,'no common cad; n sp',len(ts),'ql',len(tq),'t ranges',ts.min(),ts.max(),tq.min(),tq.max())
