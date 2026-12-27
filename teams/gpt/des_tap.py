from length_tap import *
D=Path('cache/desert');D.mkdir(exist_ok=True)
def fail(s,k,e):
    with open('failed.csv','a',newline='') as h:csv.writer(h).writerow([s,'','',k,str(e)[:175]])
    print('fail',s,k,str(e)[:220],flush=True)
def run():
    no_tap.C=D
    for table in ['two_body_orbit','two_body_orbit_supp','multiple_orbits']:
        q=f"""SELECT n.*,v.frequency AS inner_freq,v.reference_time AS eb_ref,v.derived_primary_ecl_depth AS d1,v.derived_secondary_ecl_depth AS d2,v.derived_primary_ecl_duration AS dur1,v.derived_secondary_ecl_duration AS dur2,v.derived_primary_ecl_phase AS ph1,v.derived_secondary_ecl_phase AS ph2,v.global_ranking AS rank_eb,g.ra AS ra_g,g.dec AS dec_g,g.phot_g_mean_mag AS gmag,g.bp_rp AS colour,g.ag AS dust,g.ebpminrp AS reddening,g.teff AS temp_g,g.logg AS gravity_g,g.parallax AS px_g,g.tentative_parallax_bias AS bias_g,g.ruwe AS ruwe_g,g.ecl_lat AS lat_g
        FROM gaiadr4.nss_{table} AS n JOIN gaiadr4.vari_eclipsing_binary AS v ON v.source_id=n.source_id JOIN gaiadr4.gaia_source AS g ON g.source_id=n.source_id
        WHERE v.frequency BETWEEN 1.6666666666666 AND 5 AND n.period BETWEEN 40 AND 1000"""
        (D/(table+'.sql')).write_text(q)
        try:tap(q,table)
        except Exception as e:fail('sample',table,e)
if __name__=='__main__':run()
