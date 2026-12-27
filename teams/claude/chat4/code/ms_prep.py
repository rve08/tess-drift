# spectra + times + scan directions for one star, from the raw archive files (times: obs_time_rv in EPOCH_PARAMETERS file or our rvs_all.csv)
import zipfile,csv,io,glob,sys,numpy as np; from astropy.time import Time
csv.field_size_limit(10**9); U='/mnt/user-data/uploads/tess-drift/teams/claude/'
ID={'141685465':'5265856885329446400','142148228':'5261927784823409920','164557531':'2131631821362131456','264508409':'2086499201207107072','268404844':'2303364679941284224','427240420':'2217223819424989440','164784457':'2107281521458169856','102929927':'1121970222221461120'}
def rows(src,k):
    b=open(f'raw/{src}.{k}','rb').read()
    if b[:2]==b'PK':
        z=zipfile.ZipFile(io.BytesIO(b)); return [list(csv.DictReader(io.TextIOWrapper(z.open(n)))) for n in z.namelist()]
    return [list(csv.DictReader(io.StringIO(b.decode())))]
def prep(tic):
    src=ID[tic]; T={r['transit_id']:(float(r['t_btjd_tdb']),float(r['rv_kms'] or 'nan'),float(r['rv_err_kms'] or 'nan'),float(r['vbroad'] or 'nan')) for r in csv.DictReader(open(U+'rvs_all.csv')) if r['tic']==tic}
    f=lambda x:float(x) if x not in('','null','NaN') else np.nan
    if not T:
        for r in rows(src,'rv')[0]: T[r['transit_id']]=(Time(float(r['obs_time_rv'])+2455197.5,format='jd',scale='tcb').tdb.jd-2457000,f(r['radial_velocity']),f(r['radial_velocity_error']),f(r['vbroad']))
    A={}
    try:
        for r in rows(src,'astro')[0]:
            a=[float(x) for x in r['scan_pos_angle'].strip('()').split(',') if x.strip() not in('','NaN','null')]; A[r['transit_id']]=np.mean(a) if a else np.nan
    except FileNotFoundError: pass
    W=np.round(np.arange(846,870.0001,.025),3); F=[];E=[];M=[];S=[]
    G={}
    for R in rows(src,'spec'):
        for r in R: G.setdefault(r['transit_id'],[]).append(r)
    miss=0
    for tid,R in G.items():
        if tid not in T: miss+=1; continue
        fl=np.full(len(W),np.nan);er=fl.copy()
        for r in R:
            i=int(round((float(r['wavelength'])-846)/.025)); fl[i],er[i]=f(r['flux']),f(r['flux_error'])
        if np.isfinite(fl).mean()<.7: continue
        F.append(fl);E.append(er);M.append(T[tid]);S.append(A.get(tid,np.nan))
    M=np.array(M);o=np.argsort(M[:,0]); np.savez(f'/home/claude/work/sp/spec_{tic}.npz',W=W,F=np.array(F)[o],E=np.array(E)[o],M=M[o],S=np.array(S)[o]); print(tic,'visits',len(o),'without time',miss,'S/N per pixel',np.nanmedian(np.array(F)/np.array(E)).round(1),'span %.0f d'%np.ptp(M[:,0]),'RV range',np.nanmin(M[:,1]),np.nanmax(M[:,1]))
if __name__=='__main__':
    for t in sys.argv[1:]: prep(t)
