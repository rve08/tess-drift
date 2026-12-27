from bv_light import *
from k280_fit import vec
def source(k):
    F=R/(k+'.csv')
    txt=F.read_bytes()
    if txt.startswith(b'PK'):
        z=zipfile.ZipFile(io.BytesIO(txt));txt=z.read(z.namelist()[0])
    import csv
    return list(csv.DictReader(txt.decode('utf-8-sig').splitlines()))
def rv(valid=True):
    rows=source('EPOCH_PARAMETERS_RVS_SINGLE')
    rows=[r for r in rows if r['radial_velocity'] and (not valid or r['rv_validity_flag']=='true')]
    a=np.array(sorted([[float(r[k] or np.nan) for k in ('obs_time_rv','radial_velocity','radial_velocity_error','vbroad','grvs_mag')] for r in rows]))
    a[:,0]=bt(a[:,0])
    return a.T
def astro():
    pos=[]
    for r in source('EPOCH_ASTROMETRY'):
        if not r['parallax_factor_al'] or not r['obs_time_bary_corr']:continue
        z=vec(r,'centroid_pos_al')
        sig=vec(r,'centroid_pos_error_al')
        ok=np.array([i.strip()=='true' for i in r['used_by_agis_al'].strip('()').split(',')])&np.isfinite(z+sig)
        if ok.sum()<4:continue
        t=(np.mean(vec(r,'obs_time_tcb')[ok])+float(r['obs_time_bary_corr']))/86400/1e9
        th=np.radians(np.mean(vec(r,'scan_pos_angle')[ok]))
        val=np.median(z[ok])
        err=max(1.48*np.median(abs(z[ok]-val)),np.median(sig[ok]))*1.253/np.sqrt(ok.sum())
        pos.append([t,val,err,th,float(r['parallax_factor_al']),float(r['g_mag'] or np.nan)])
    a=np.array(sorted(pos))
    a[:,0]=bt(a[:,0])
    return a.T
if __name__=='__main__':
    for k in ['EPOCH_PARAMETERS_RVS_SINGLE','EPOCH_ASTROMETRY','nss_two_body_orbit','gaia_source','EPOCH_PHOTOMETRY']:
        if not (R/(k+'.csv')).exists():continue
        rows=source(k)
        print(k,len(rows))
        if not rows:continue
        print({u:r for u,r in rows[0].items() if u in ['solution_type','period','semi_amplitude_primary','semi_amplitude_secondary','ra','dec','parallax','eccentricity','rv_assumed_sb2','ruwe','teff','phot_g_mean_mag','bp_rp','vbroad','logg','ag']})
        if k.startswith('EPOCH_PARA'):
            v=rv();print(np.round(np.nanpercentile(v,[0,50,100],axis=1),3))
        if k=='EPOCH_ASTROMETRY':
            v=astro();print(v.shape,np.round(np.nanpercentile(v,[0,50,100],axis=1),3))
