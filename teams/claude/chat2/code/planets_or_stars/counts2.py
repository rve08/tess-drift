import sys,json;sys.path.insert(0,'/home/claude/rv/nh')
from atap import atap
W="g.random_index < 40000000 AND g.phot_g_mean_mag BETWEEN 7.5 AND 14";O={}
O['all']=atap(f"SELECT s.b, COUNT(*) AS n FROM (SELECT FLOOR(g.phot_g_mean_mag*2) AS b FROM gaiadr4.gaia_source AS g WHERE {W}) AS s GROUP BY s.b");print(str(O['all'])[:600],flush=True)
O['nopar']=atap(f"SELECT s.b, COUNT(*) AS n FROM (SELECT FLOOR(g.phot_g_mean_mag*2) AS b FROM gaiadr4.gaia_source AS g WHERE {W} AND g.parallax IS NULL) AS s GROUP BY s.b");print(str(O['nopar'])[:600],flush=True)
O['acc']=atap(f"SELECT g.phot_g_mean_mag AS g, a.solution_type, a.significance, a.gof FROM gaiadr4.gaia_source AS g JOIN gaiadr4.nss_acceleration_astro AS a ON a.source_id=g.source_id WHERE {W}");print(len(O['acc']),flush=True)
json.dump(O,open('counts2.json','w'))
