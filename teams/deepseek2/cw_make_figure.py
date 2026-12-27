"""One summary figure for teams/deepseek2/weigh_contact_triple.md (three panels)."""
import json, pathlib, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
TEAM=pathlib.Path(__file__).resolve().parent; OUT=TEAM/'cache'/'contact_weight';sys.path.insert(0,str(TEAM))
import cw_fit_pair as fp; import cw_joint as cj
plt.rcParams.update({'font.size':10,'axes.grid':True,'grid.alpha':.22})
fig=plt.figure(figsize=(11.5,8.4),layout='constrained')
gs=fig.add_gridspec(2,2,height_ratios=[1.15,1])
ax=fig.add_subplot(gs[0,:])
th=np.load(OUT/'cw_pair_best_theta.npy'); q,inc,dmag,beta,dP,tc=th;P=fp.P0+dP*1e-4
data=fp.load('r15');r,co,S,c=fp.model_resid(th,data,True)
cols={'19':'#0969da','59':'#d1660f'}
for (s,t,y),ci in zip(data,co):
    tau=(t-t.mean())/10.
    yn=(y-ci[1]*tau-ci[2]*tau**2-ci[3]*tau**3)/ci[0]
    phi=np.mod((t-tc)/P,.5)/.5  # symmetric ellipsoidal wave repeats twice/orbit
    nb=85; edges=np.linspace(0,.5,nb+1); inds=np.minimum((np.mod((t-tc)/P,.5)/.5*nb).astype(int),nb-1)
    xs=[];med=[];se=[]
    for i in range(nb):
        z=yn[inds==i]
        if len(z): xs.append((i+.5)/nb*.5);med.append(np.median(z));se.append(1.4826*np.median(np.abs(z-np.median(z)))/np.sqrt(len(z)))
    ax.errorbar(xs,med,yerr=se,fmt='o',ms=3.4,capsize=0,label=f'TESS sector {s} (median bins)',color=cols[str(s)],alpha=.88)
ph=np.linspace(0,.5,401); sm=1+beta*(fp.eval_S(c,np.mod(ph*P/P,1))-1) # S(phi), phi 0..0.5 -> one full ellipsoidal cycle
# eval_S expects orbital phase; S has minima at conjunction (0 and .5), max at .25/.75
ax.plot(ph,sm,color='k',lw=1.7,label='Roche-lobe fit (pair + third light)')
ax.set_xlim(0,.5);ax.set_ylim(.945,1.075);ax.set_xlabel('Orbital phase folded on 0.5 cycle (conjunction at 0 and 0.5)')
ax.set_ylabel('Flux / sector mean');ax.set_title('A  TIC 322159738: TESS waves and near-contact Roche model',loc='left',fontweight='bold')
ax.legend(ncol=3,fontsize=8.5,loc='upper center');ax.text(.5,.035,f'q = {q:.3f}   i = {inc:.1f} deg   pair share = {beta:.3f}   P = {P:.8f} d',transform=ax.transAxes,ha='center',bbox=dict(fc='white',alpha=.82,ec='none'))

# B clocks
ax=fig.add_subplot(gs[1,0])
asr=next(r for r in json.load(open(OUT/'cw_asassn_clock.json')) if r['label']=='ASASSN_gV_K4')
gar=next(r for r in json.load(open(OUT/'cw_gaia_clock.json'))['fits'] if r['label']=='GaiaG_K4')
zfr=next(r for r in json.load(open(OUT/'cw_ztf_clock.json')) if r['label']=='ZTF_K6')
vals=[gar['amp_seconds'],asr['amp_seconds'],zfr['amp_seconds']]
errs=[max(gar['errors']),asr['amp_err_seconds'],zfr['amp_err_seconds']]
labels=['Gaia G\n69 visits','ASAS-SN g+V\n2,355 pts','ZTF zg+zr\n983 pts']
ax.axvspan(157,208,color='0.75',alpha=.38,label='normal pair 1.4 + M$_3$ 1.0-1.5')
ax.barh([2,1,0],vals,xerr=errs,color=['#8250df','#2da44e','#bf8700'],height=.55,capsize=4)
for y,v,e in zip([2,1,0],vals,errs): ax.text(v+e+10,y,f'{v:.0f} ± {e:.0f} s',va='center',fontsize=9)
ax.set_yticks([2,1,0],labels);ax.set_xlim(0,450);ax.set_xlabel('Semi-amplitude of 154.73-d phase modulation (s)')
ax.set_title('B  Pair clock: amplitudes are marginal',loc='left',fontweight='bold');ax.legend(fontsize=7.2,loc='upper right')
ax.text(.98,.385,'Gaia: Δχ²=196 (scaled 11)\nASAS-SN: Δχ²=5.7\nZTF: Δχ²=4.8 (scaled 3.8)',transform=ax.transAxes,ha='right',va='center',fontsize=6.8)

# C mass requirement
ax=fig.add_subplot(gs[1,1])
Ms=np.linspace(.8,1.7,90)
for be,c in [(.13,'#0969da'),(.243,'#cf222e')]:
    ms=np.array([cj.mass_for_path(float(M),be)[0] for M in Ms])
    ax.plot(Ms,ms,color=c,lw=2.1,label=f'pair light β={be:.3f}' + (' (dip)' if be==.13 else ' (TESS model)'))
ax.axhline(1.4,color='k',ls=':',lw=1.3,label='normal touching pair ~1.4 M☉')
ax.axvspan(1.10,1.40,color='#2da44e',alpha=.15,label='tertiary scale from colours/FLAME')
ax.set_xlim(.8,1.7);ax.set_ylim(1,3.1);ax.set_xlabel('Tertiary mass M$_3$ (M☉)');ax.set_ylabel('Pair mass required by Gaia light path (M☉)')
ax.set_title('C  Mass budget: light path versus colours',loc='left',fontweight='bold');ax.legend(fontsize=7.5,loc='upper left')
Mfill=1.25
for be,c in [(.13,'#0969da'),(.243,'#cf222e')]:
    mm=cj.mass_for_path(Mfill,be)[0];ax.annotate(f'{mm:.2f} M☉',xy=(Mfill,mm),xytext=(Mfill+.12,mm-.12),fontsize=8,color=c,arrowprops=dict(arrowstyle='-',lw=.8,color=c))
fig.suptitle('Weighing TIC 322159738: the optical light share and Gaia light path cannot both be normal',fontsize=12.5,fontweight='bold')
fig.savefig(TEAM/'weigh_contact_triple.png',dpi=170)
print('saved',TEAM/'weigh_contact_triple.png')
