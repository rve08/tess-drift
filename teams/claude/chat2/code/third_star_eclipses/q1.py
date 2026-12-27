"""all Gaia DR4 eclipsing pairs that also have an outer orbit (any type), G < 14.5; in 48 pieces of the sky"""
import sys,json,os,concurrent.futures as cf;sys.path.insert(0,'/home/claude/rv/nh')
from atap import atap
C="n.source_id,n.solution_type,n.period,n.period_error,n.t_periastron,n.t_periastron_error,n.eccentricity,n.eccentricity_error,n.arg_periastron,n.arg_periastron_error,n.inclination,n.inclination_error,n.semi_amplitude_primary,n.semi_major_axis,n.parallax,n.significance,n.gof"
V="v.frequency,v.reference_time,v.derived_primary_ecl_phase,v.derived_primary_ecl_duration,v.derived_primary_ecl_depth,v.derived_secondary_ecl_phase,v.derived_secondary_ecl_duration,v.derived_secondary_ecl_depth,v.global_ranking"
N=48;W=12*2**58//N*1
os.makedirs('q1',exist_ok=True)
top=12*4**12*2**35
def one(i):
    f=f'q1/{i}.json'
    if os.path.exists(f): return i,'have'
    a,b=top*i//N,top*(i+1)//N
    for k in range(3):
        r=atap(f"SELECT {C},{V},g.ra,g.dec,g.phot_g_mean_mag,g.bp_rp FROM gaiadr4.nss_two_body_orbit AS n JOIN gaiadr4.vari_eclipsing_binary AS v ON v.source_id=n.source_id JOIN gaiadr4.gaia_source AS g ON g.source_id=n.source_id WHERE n.source_id BETWEEN {a} AND {b-1} AND g.phot_g_mean_mag<14.5 AND n.period>15 AND n.period*v.frequency>4.5",wait=900)
        if isinstance(r,list): json.dump(r,open(f,'w'));return i,len(r)
    return i,str(r)[:200]
with cf.ThreadPoolExecutor(4) as ex:
    for x in ex.map(one,range(N)): print('PIECE',*x,flush=True)
print('END')
