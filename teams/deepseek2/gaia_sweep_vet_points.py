import os, pandas as pd, numpy as np
TEAM=os.path.dirname(os.path.abspath(__file__))
C=pd.read_csv(os.path.join(TEAM,'gaia_sweep_candidates.csv'))
S=pd.read_csv(os.path.join(TEAM,'..','claude','code','dark_disc_sweep','sample.csv')).drop_duplicates('source_id').set_index('source_id')
print('candidates',len(C))
out=[]
for _,row in C.iterrows():
    sid=int(row['source_id']); path=os.path.join(TEAM,'cache','darkdisc','gaia_sweep','raw','%d.csv'%sid)
    d=pd.read_csv(path); t=d.g_obs_time.values-1802.5; f=d.g_flux.values/np.nanmedian(d.g_flux.values)
    bp=d.bp_flux.values/np.nanmedian(d.bp_flux.values); rp=d.rp_flux.values/np.nanmedian(d.rp_flux.values)
    P=float(row['P']); T=float(row['T']); L=float(row['L']); D=float(row['D']); hw=max(0.5*L,0.8)
    x=((t-T+0.5*P)%P)-0.5*P; inw=np.abs(x)<hw
    faint=f<1-0.4*D
    nf=int(faint.sum()); nin=int(inw.sum()); nf_in=int((faint&inw).sum())
    frac_in=nf_in/max(nf,1); win_frac=nin/len(f)
    enrich=(nf_in/nin)/(nf/len(f)) if nin and nf else np.nan
    # phases relative both conjunctions from Gaia elements
    rr=S.loc[sid]
    if not isinstance(rr,pd.DataFrame): rr=pd.DataFrame([rr]).iloc[0]
    # compute T conjunction phases independently via sample orbit
    # replicate nu_t using gaia_sweep
    import gaia_sweep as gs
    ccs=[]
    for nu in (90.,270.):
        cc=gs.nu_t(rr.to_dict(),np.radians(nu-float(rr['arg_periastron'])))
        delta=((t-cc+P/2)%P)-P/2
        ccs.append(delta)
    onconj=np.abs(ccs[0])<hw+0.04*P; onconj |= np.abs(ccs[1])<hw+0.04*P
    nf_conj=int((faint&onconj).sum())
    mad=float(row['mad'])
    deep_thr=1.0-max(0.04, 0.4*D, 3.0*mad)
    deep=f<deep_thr
    nd_total=int(deep.sum()); nd_in=int((deep&inw).sum()); nd_conj=int((deep&onconj).sum())
    # also deep points as >0.1 mag (f<0.912)
    print('\n===',sid,'part',row['part'],'cls',row['cls'],'G',round(float(rr['phot_g_mean_mag']),2),'P',round(float(rr['period']),2),
          'n',len(f),'D',round(D,3),'L/P',round(L/P,3),'sn',round(float(row['sn']),1))
    print(' faint(f<%.3f) total=%d in_window=%d/%d (%.1f%% of all points; faint-fraction in=%.2f out=%.2f; enrich=%.1f) near-either-conjunction=%d'%(
        1-0.4*D,nf,nf_in,nin,100*nf_in/max(nf,1),nf_in/max(nin,1),(nf-nf_in)/max(len(f)-nin,1),enrich,nf_conj))
    print(' deep(f<%.3f, 3*MAD floor) total=%d in_window=%d near-either-conj=%d (%.0f%%); MAD=%.4f' % (
        deep_thr, nd_total, nd_in, nd_conj, 100*nd_conj/max(nd_total,1), mad))
    print(' faint points (btjd, fG, phase_vs_bestT/P, fBP, fRP, in_window):')
    for i in np.where(faint)[0]:
        print('  %8.2f %.4f %+.3f %s %s %s'%(t[i],f[i],x[i]/P,('%.3f'%bp[i]) if np.isfinite(bp[i]) else 'nan',('%.3f'%rp[i]) if np.isfinite(rp[i]) else 'nan',bool(inw[i])))
    out.append(dict(source_id=sid,part=int(row['part']),cls=row['cls'],G=float(rr['phot_g_mean_mag']),P_gaia=float(rr['period']),n=int(len(f)),
                    sn=float(row['sn']),P_fit=P,T=T,L=L,D=D,n_faint_total=nf,n_faint_in_window=nf_in,n_window=nin,
                    frac_faint_in_window=nf_in/max(nf,1),enrichment=enrich,n_faint_near_conj=nf_conj,
                    frac_faint_near_conj=nf_conj/max(nf,1),deep_thr=deep_thr,
                    n_deep_total=nd_total,n_deep_in_window=nd_in,n_deep_near_conj=nd_conj,
                    frac_deep_near_conj=nd_conj/max(nd_total,1),
                    hit=int(row['hit']),cov=int(row['cov'])))
pd.DataFrame(out).to_csv(os.path.join(TEAM,'gaia_sweep_candidate_points_summary.csv'),index=False)
print('\nsummary written gaia_sweep_candidate_points_summary.csv')
