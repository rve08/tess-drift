from no_tap import *
# Restrict large tables separately. Include both public DR4 class fields when cross-checking selected IDs.
col="v.source_id,v.num_selected_g_fov,v.median_mag_g_fov,v.max_mag_g_fov,v.skewness_mag_g_fov,v.std_dev_mag_g_fov,v.mad_mag_g_fov,v.abbe_mag_g_fov,v.std_dev_mag_bp,v.std_dev_mag_rp"
where=qry.split('14.5 AND ')[1].split(' AND (c.')[0]
def strip(a,b):
    name=f'v_{a}_{b}'
    q=f'SELECT {col} FROM gaiadr4.vari_summary AS v WHERE v.source_id>={a} AND v.source_id<{b} AND '+where
    try:return [tap(q,name,True)]
    except ValueError as ex:
        print(str(ex)[-500:],flush=True)
        if b-a<=2**52 or 'Maximum execution time' not in str(ex):raise
        return strip(a,(a+b)//2)+strip((a+b)//2,b)
if __name__=='__main__':
    for i in range(12):strip(i*2**59,(i+1)*2**59)

