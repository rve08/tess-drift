# scan position angle for every RVS transit, by transit id (from Gaia DR4 epoch astrometry)
import zipfile,csv,io,numpy as np,sys
csv.field_size_limit(10**9); U='/mnt/user-data/uploads/tess-drift/'
z=zipfile.ZipFile('r_EPOCH_ASTROMETRY.bin')
def angles(src):
    o={}
    for r in csv.DictReader(io.TextIOWrapper(z.open(f'EPOCH_ASTROMETRY_Gaia_DR4_{src}.csv'))):
        a=[float(x) for x in r['scan_pos_angle'].strip('()').split(',') if x.strip() not in('','NaN','nan')]; o[r['transit_id']]=(np.mean(a) if a else np.nan,r['multipeak'],r['g_mag'])
    return o
if __name__=='__main__':
    for tic,src in(('396486931','572053398603065728'),('32000625','4642053159495176576')):
        A=angles(src); V=[r for r in csv.DictReader(open(U+'teams/claude/rvs_all.csv')) if r['tic']==tic]; n=0
        print(tic,'astrometry transits',len(A),'RVS transits',len(V))
        for r in V:
            a=A.get(r['transit_id']); n+=a is not None; print('  t %.3f v %s scan %s'%(float(r['t_btjd_tdb']),r['rv_kms'],a))
        print('  matched',n)
