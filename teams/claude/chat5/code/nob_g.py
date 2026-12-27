import sys,csv;sys.path.insert(0,'code')
from gq import q
R={int(r['tic']):r for r in csv.DictReader(open('nob/stars.csv'))}
for t in map(int,sys.argv[1:]):
    r=R[t];a=q(f"select top 4 source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax,parallax_error,ruwe from gaiadr4.gaia_source where 1=contains(point(ra,dec),circle({r['ra']},{r['dec']},0.003)) order by phot_g_mean_mag")
    for _ in range(5):
        if hasattr(a,'to_string'):break
        import time;time.sleep(4);a=q(f"select top 4 source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax,parallax_error,ruwe from gaiadr4.gaia_source where 1=contains(point(ra,dec),circle({r['ra']},{r['dec']},0.003)) order by phot_g_mean_mag")
    print(t);print(a.to_string() if hasattr(a,'to_string') else a[-400:],flush=True)
