from pathlib import Path
import os, json
ROOT=Path(__file__).resolve().parent
os.environ.setdefault('MPLCONFIGDIR', str(ROOT/'.mplconfig'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.colors import LogNorm
from contact_fit_core import load_segments, model_components, align_model, periodic_interp, PH0, P, SIGMA, EXPTIME_D
from phoebe_contact_lib import kepler_sma

# ---------- TESS panel data ----------
segs=load_segments()
s59=segs[1]; s19=segs[0]

def bin_med(seg,nb):
    ph=seg['ph']; y=seg['y']; edges=np.linspace(0,1,nb+1); idx=np.clip(np.digitize(ph,edges)-1,0,nb-1)
    x=[]; med=[]; se=[]
    for j in range(nb):
        z=y[idx==j]
        if len(z)==0: continue
        x.append((edges[j]+edges[j+1])/2); med.append(np.median(z)); se.append(np.std(z,ddof=1)/np.sqrt(len(z)) if len(z)>1 else np.nan)
    return np.array(x),np.array(med),np.array(se)

# best near-contact free model (odd-spot TESS chi2=12275.2, beta=0.1118)
marg_name='marginal_q1p050_i76p0_f0p985_t4500_4500'
marg_fn=ROOT/'marginal_refine'/(marg_name+'.csv')
marg_arr=np.loadtxt(marg_fn,delimiter=',',skiprows=1); margS=marg_arr[:,1]
marg_ws=model_components(segs,margS); beta_marg=0.1118
# best contact free model (odd-spot TESS chi2=12297.8, beta=0.0970)
contact_name='contact_q0p500_i81p0_f0p03_t4500_4600'
contact_fn=ROOT/'contact_refine'/(contact_name+'.csv')
contact_arr=np.loadtxt(contact_fn,delimiter=',',skiprows=1); conS=contact_arr[:,1]
contact_ws=model_components(segs,conS); beta_con=0.0970

fig=plt.figure(figsize=(16,11.5))
gs=fig.add_gridspec(2,2,hspace=.30,wspace=.25)
axA=fig.add_subplot(gs[0,0])
axB=fig.add_subplot(gs[0,1])
axC=fig.add_subplot(gs[1,0]); axD=fig.add_subplot(gs[1,1])

# Panel A
xA,yA,eA=bin_med(s59,260)
axA.errorbar(xA,yA,yerr=eA,fmt='o',ms=2.5,color='0.25',elinewidth=.6,label='TESS s59 (2-min, PDCSAP/r15)')
x19,y19,e19=bin_med(s19,80)
axA.errorbar(x19,y19,yerr=e19,fmt='s',ms=3,color='tab:orange',mfc='none',elinewidth=.8,label='TESS s19 (30-min, 3rd-star dip masked)')
# model curves: use each family's free best beta
# s59 phase is p; s19 uses boxcar over 30-min already in w
p59=s59['ph']; p19=s19['ph']
axA.plot(p59,1+beta_marg*marg_ws[1],'.',ms=1,color='tab:blue',alpha=.7)
axA.plot(p19,1+beta_marg*marg_ws[0],'.',ms=1.8,color='tab:blue',alpha=.7)
# binned model for visibility
def model_binned(ph,model,nb):
    edges=np.linspace(0,1,nb+1); idx=np.clip(np.digitize(ph,edges)-1,0,nb-1)
    return (edges[:-1]+edges[1:])/2,np.array([np.mean(model[idx==j]) if np.any(idx==j) else np.nan for j in range(nb)])
xb,mb=model_binned(s59['ph'],1+beta_marg*marg_ws[1],260)
axA.plot(xb,mb,'-',lw=1.6,color='tab:blue',label='best NEAR-CONTACT (marginal) free: χ²=12275, β=0.112')
axA.set_xlim(0,1); axA.set_xlabel('Orbital phase (primary minimum at 0)'); axA.set_ylabel('Flux / sector mean')
axA.set_title('A. TIC 322159738: TESS waves without the third-star dip')
axA.legend(fontsize=7.5,loc='lower center',ncol=1,framealpha=.92)
axA.grid(alpha=.2)

# Panel B: full odd-spot free valley
dirs=['contact_scan4','detached_scan1','contact_qprobe','detached_qprobe','contact_refine','marginal_refine']
allmods={}
for d in dirs:
    sp=ROOT/(d+'_spots.json')
    if not sp.exists(): continue
    for rec in json.loads(sp.read_text()):
        name=rec['name']; js=ROOT/d/(name+'.json')
        if not js.exists(): continue
        meta=json.loads(js.read_text()); fam='contact' if name.startswith('contact') else ('nontouch' if name.startswith('nontouch') else 'marginal')
        allmods[name]=dict(name=name,fam=fam,meta=meta,rec=rec)
vals=[m['rec']['odd13_free']['chi2'] for m in allmods.values()]
minchi=min(vals)
styles={'contact':('o','tab:red'),'marginal':('s','tab:blue'),'nontouch':('^','tab:green')}
for m in allmods.values():
    r=m['rec']['odd13_free']; dchi=r['chi2']-minchi
    if dchi>700: continue
    mk,col=styles[m['fam']]
    x=m['meta']['incl'] + {'contact':-.55,'marginal':0.0,'nontouch':.55}[m['fam']]
    y=r['beta']
    axB.scatter(x,y,s=30,marker=mk,c=[dchi],cmap='viridis_r',norm=LogNorm(vmin=1,vmax=500),edgecolors='none',alpha=.85)
# minima markers per family (free)
for fam,(mk,col) in styles.items():
    arr=sorted([m for m in allmods.values() if m['fam']==fam], key=lambda m:m['rec']['odd13_free']['chi2'])
    m=arr[0]; r=m['rec']['odd13_free']; x=m['meta']['incl']+{'contact':-.55,'marginal':0.0,'nontouch':.55}[fam]
    axB.scatter([x],[r['beta']],marker='*',s=180,c=col,edgecolors='black',linewidths=.5,zorder=5)
    axB.annotate(f'{fam}\nχ²={r["chi2"]:.0f}',(x,r['beta']),xytext=(6,7 if fam!='nontouch' else -28),textcoords='offset points',fontsize=7,color=col)
for b in [.1175,.13,.15]:
    axB.axhline(b,color='0.35',ls=':',lw=.8)
axB.axhspan(.1175,.15,color='0.6',alpha=.10)
axB.text(.99,.995,'fixed shares: 11.75 / 13 / 15%',ha='right',va='top',transform=axB.transAxes,fontsize=7.5,color='0.25')
axB.set_xlabel('Inclination (deg, points jittered by family)'); axB.set_ylabel('Free pair light share β (TESS r15)')
axB.set_title('B. Inclination–light-share valley; color = Δχ² (odd spots, free β)')
axB.set_ylim(.07,.19); axB.grid(alpha=.15)
cbar=fig.colorbar(plt.cm.ScalarMappable(norm=LogNorm(vmin=1,vmax=500),cmap='viridis_r'),ax=axB,pad=.01)
cbar.set_label('Δχ² from global best')

# Panel C: ZTF
raw=np.genfromtxt(ROOT/'cache/ztf_lightcurve_from_deepseek2_irsa.csv',delimiter=',',names=True,dtype=None,encoding=None)
mjd=np.asarray(raw['mjd'],float); btjd=mjd-56999.5; mag=np.asarray(raw['mag'],float); magerr=np.asarray(raw['magerr'],float); catflags=np.asarray(raw['catflags'],int); filt=np.asarray(raw['filtercode']).astype(str)
n=np.round((btjd-1819.161)/154.73); dist=np.abs(btjd-(1819.161+n*154.73))
marg_aligned=align_model(margS)
# ZTF fitted free shares from ztf_score_dir marginal_refine (no outlier clipping beyond same cuts)
zet={'zg':.1412,'zr':.1354}
for f,c,off in [('zg','tab:green',-.012),('zr','tab:purple',.012)]:
    sel=(filt==f)&(catflags==0)&np.isfinite(mag)&np.isfinite(magerr)&(magerr>0)&(magerr<0.15)&(dist>0.75)
    ph=(btjd[sel]/P-0.033925)%1.0; flux=10**(-0.4*(mag[sel]-np.median(mag[sel])))
    axC.plot(ph,flux+off,'.',ms=2,alpha=.20,color=c)
    edges=np.linspace(0,1,26); idx=np.clip(np.digitize(ph,edges)-1,0,24)
    xb=[]; yb=[]; eb=[]
    for j in range(25):
        z=flux[idx==j]
        if len(z)<2: continue
        xb.append((edges[j]+edges[j+1])/2); yb.append(np.median(z)); eb.append(np.std(z,ddof=1)/np.sqrt(len(z)))
    axC.errorbar(xb,np.array(yb)+off,yerr=eb,fmt='o',ms=4,color=c,capsize=2,label=f'ZTF {f} (N={sel.sum()})')
    pg=np.linspace(0,1,500); xg=np.arange(len(marg_aligned))/len(marg_aligned)
    Sm=np.interp(pg,np.r_[xg-1,xg,xg+1],np.r_[marg_aligned,marg_aligned,marg_aligned])
    axC.plot(pg,1+zet[f]*(Sm-1)+off,'-',color=c,lw=1.4)
axC.text(.99,.99,'ZTF free fits: a_g=0.141±0.008, a_r=0.135±0.003\n(vertical offsets for clarity)',ha='right',va='top',transform=axC.transAxes,fontsize=7)
axC.set_xlim(0,1); axC.set_xlabel('Orbital phase (same ephemeris)'); axC.set_ylabel('Flux / median (+ offsets)')
axC.set_title('C. Later ZTF g and r; same near-contact shape, share ≈0.14')
axC.legend(fontsize=7,loc='lower right'); axC.grid(alpha=.15)

# Panel D: absolute mass/light check
contact_abs=json.loads((ROOT/'contact_absolute_test.json').read_text())
mass_check=json.loads((ROOT/'mass_loss_check.json').read_text())
M1=[x['mtotal'] for x in contact_abs]; b1=[x['beta_G_needed'] for x in contact_abs]
axD.plot(M1,b1,'o-',color='tab:red',label='contact q=0.84,i=72°,fill=0.05; T=4500/4600 K')
sel=[x for x in mass_check if x['name'] in ('M1.4_T4500','M1.8_T4500','M4.4_T4500')]
M2=[x['M'] for x in sel]; b2=[x['beta_G_needed'] for x in sel]
axD.plot(M2,b2,'s--',color='tab:blue',label='marginal q=0.84,i=76°,fill=0.985; T=4500 K')
axD.axhspan(.1175,.15,color='0.6',alpha=.18,label='pair share from TESS dip 11.75–15%')
axD.axvline(1.8,color='0.3',ls=':',lw=1)
axD.scatter([1.8],[.12695],marker='D',s=45,color='tab:orange',zorder=5)
axD.annotate('1.8 M☉ + 5200 K → 0.127',(1.8,.12695),xytext=(1.95,.128),fontsize=7,color='tab:orange')
axD.scatter([1.8],[.0568],marker='X',s=60,color='black',zorder=5)
axD.annotate('1.8 M☉, 4500 K\n→ only 0.057',(1.8,.0568),xytext=(2.05,.066),fontsize=7)
axD.set_xlim(.8,5.5); axD.set_ylim(0,.17)
axD.set_xlabel('Assumed total mass (M☉)'); axD.set_ylabel('Pair share of Gaia G light required to match total flux')
axD.set_title('D. Absolute light: 1.8 M☉ works only if the pair is much hotter')
axD.legend(fontsize=6.8,loc='upper left'); axD.grid(alpha=.2)

fig.suptitle('TIC 322159738: the inner pair is near-contact, not a shared-envelope contact binary',fontsize=14)
fig.savefig(ROOT/'do_they_touch.png',dpi=160,bbox_inches='tight')
print('wrote',ROOT/'do_they_touch.png')
