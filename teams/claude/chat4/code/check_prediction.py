import csv,numpy as np
from collections import defaultdict
U='/mnt/user-data/uploads/tess-drift/'
D=defaultdict(dict)
for r in csv.DictReader(open(U+'teams/gpt/r5_predictions.csv')):
    if r['tic']=='32000625': D[(int(r['rank']),round(float(r['P']),2),round(float(r['chi2']),1))][int(r['sector'])]=(float(r['mid']),float(r['p']),float(r['s']))
F=list(csv.DictReader(open(U+'teams/gpt/r5_ffi.csv'))); new=[27,28,29,30,33,36,37,39,98]
def meas(ty): return {int(r['sector']):(float(r['oc']),float(r['old'] or 'nan'),float(r['pred'] or 'nan'),float(r['t'])) for r in F if r['tic']=='32000625' and r['product']=='qlp' and r['type']==ty and int(r['sector']) in new and r['flux'] in('KSPSAP_FLUX','DET_FLUX')}
mp,ms=meas('p'),meas('s'); rms=lambda a:np.sqrt(np.mean(np.square(a)))
print('straight clock: p %.1f s %.1f'%(rms([mp[k][0] for k in new]),rms([ms[k][0] for k in new])))
print('locked best orbit, at the measured epochs: p %.1f s %.1f all %.1f'%(rms([mp[k][0]-mp[k][2] for k in new]),rms([ms[k][0]-ms[k][2] for k in new]),rms([mp[k][0]-mp[k][2] for k in new]+[ms[k][0]-ms[k][2] for k in new])))
for k,d in sorted(D.items()):
    if all(n in d for n in new): print('  rank %d P %.2f chi2 %.1f: p %.1f s %.1f all %.1f (at mid sector)'%(*k,rms([mp[n][0]-d[n][1] for n in new]),rms([ms[n][0]-d[n][2] for n in new]),rms([mp[n][0]-d[n][1] for n in new]+[ms[n][0]-d[n][2] for n in new])))
