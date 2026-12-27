import numpy as np,csv,json
from pathlib import Path
C=Path('../claude/chat2/data')
for i in csv.DictReader(open(C/'next_hidden.csv')):
    if i['verdict'] not in ['REAL','LIKELY']:continue
    t=i['tic']
    p,e,tilt,third,pair,inner,G,T=[float(i[x]) for x in ('lap_d','stretch','tilt_deg','third_suns','pair_suns','pair_lap_d','clock_ratio','tess_ratio')]
    a=((third+pair)*(p/365.25)**2)**(1/3)
    scale=499.005*a*pair/(third+pair)*np.sin(np.radians(tilt))
    c=json.load(open('../grok/cache/novelty_twelve/exofop/tic'+t+'.json'))['basic_info']['tic_contamination_ratio']
    print(t,'TIC contaminant/target',c,'pred.delay unit',round(scale,1),'mass ratio',round(third/pair,3),'G and T',G,T,'half orbit s',round(inner*43200),'max discrepancy pp / half orbit',round(abs(G-T)*2*scale/(inner*43200),3))
# Additional arithmetic check of the claim about colour. Paired bands only, group within each orbit.
r=csv.DictReader(open('../deepseek3/cache/epoch/427087807010098048_EPOCH_PHOTOMETRY.csv'))
u,bp,rp,g=np.array([[float(z[h]) for h in ('g_obs_time','bp_mag','rp_mag','g_mag')] for z in r if all(z[h] for h in ('g_obs_time','bp_mag','rp_mag','g_mag'))]).T
epoch=(u-1802.5-619.9)/240.452
f=epoch%1
colour=bp-rp
for n,w in [('quiet',(f>.5)&(f<.9)),('sharp',np.minimum(f,1-f)<.016),('wide',(f>=.28)&(f<=.40))]:
    if n=='quiet':base=np.median(colour[w])
    print(n,sum(w),np.median(colour[w])-base,[(int(j),round(float(np.median(colour[w&(np.floor(epoch+.05)==j)])-base),4)) for j in np.unique(np.floor(epoch[w]+.05))])
