import pandas as pd, numpy as np
# VPHAS around A: use rap3 (the r mag that is populated; r2ap3 is all NaN for target)
v=pd.read_csv('cache/disc_spectra/survey/A_vphasplus_90.csv')
v['r_i']=v['rap3']-v['iap3']; v['r_ha']=v['rap3']-v['Haap3']
g=v[(v['prim']==1)&v['rap3'].notna()&v['iap3'].notna()&v['Haap3'].notna()]
print('VPHAS good (rap3) n=',len(g))
t= g[g['sep_arcsec']<1]
print('target rows <1 arcsec:\n', t[['SrcID','rap3','iap3','Haap3','r_i','r_ha','sep_arcsec']].to_string())
target_ri = 13.4359-13.1969; target_rha=13.4359-13.3161
print('target r-i=%.3f r-Ha=%.3f'%(target_ri,target_rha))
for tol in [0.05,0.1,0.15,0.2]:
    s=g[(g['r_i']-target_ri).abs()<tol]
    if len(s)>3:
        q=np.percentile(s['r_ha'],[1,5,25,50,75,95,99]); pct=(s['r_ha']<target_rha).mean()*100
        print('tol %.2f n=%d r-Ha pct[1,5,25,50,75,95,99]=%s target percentile=%.1f'%(tol,len(s),np.round(q,3),pct))
s=g[(g['r_i']-target_ri).abs()<0.1]
s=s[(s['rap3']-13.44).abs()<0.7]
print('matched colour+magnitude n',len(s), 'percentile', (s['r_ha']<target_rha).mean()*100, 'quantiles', np.round(np.percentile(s['r_ha'],[5,50,95]),3))

# IPHAS around B
i=pd.read_csv('cache/disc_spectra/survey/B_iphas_120.csv')
i['r_i']=i['r']-i['i']; i['r_ha']=i['r']-i['ha']
g=i[(i['r'].notna())&(i['i'].notna())&(i['ha'].notna())&(i['rErr']<0.2)&(i['iErr']<0.2)&(i['haErr']<0.2)]
print('\nIPHAS good',len(g))
t=g[g['sep_arcsec']<1]
print('target rows:\n',t[['IPHAS','r','i','ha','r_i','r_ha','rErr','haErr']].to_string())
target_ri=13.50-13.03; target_rha=13.50-13.26
print('target r-i=%.3f r-Ha=%.3f'%(target_ri,target_rha))
for tol in [0.05,0.1,0.15,0.2]:
    s=g[(g['r_i']-target_ri).abs()<tol]
    if len(s)>3:
        q=np.percentile(s['r_ha'],[1,5,25,50,75,95,99]); pct=(s['r_ha']<target_rha).mean()*100
        print('tol %.2f n=%d r-Ha pct[1,5,25,50,75,95,99]=%s target percentile=%.1f'%(tol,len(s),np.round(q,3),pct))
s=g[(g['r_i']-target_ri).abs()<0.1]
s=s[(s['r']-13.5).abs()<0.7]
print('matched colour+magnitude n',len(s), 'percentile', (s['r_ha']<target_rha).mean()*100, 'quantiles', np.round(np.percentile(s['r_ha'],[5,50,95]),3))
