from k280_data import *
from concurrent.futures import ThreadPoolExecutor
q="SELECT * FROM gaiadr1.tgas_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',41.57422,70.71890,0.002))"
if __name__=='__main__':
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(query,['EPOCH_ASTROMETRY','EPOCH_PARAMETERS_RVS_SINGLE',q,'EPOCH_PHOTOMETRY','EPOCH_SPECTRUM_RVS']+['SELECT * FROM gaiadr4.'+name+' WHERE source_id='+sid for name in ['ap_rvs','ap_xp']]))
