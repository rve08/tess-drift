from up import *
C=json.load(open('cand.json'));rows=[(t,g) for t,g,_ in C];cols=[('tic','long'),('gid','long')]
Q=dict(source="SELECT t.tic,g.source_id,g.ra,g.dec,g.phot_g_mean_mag,g.bp_rp,g.parallax,g.parallax_error,g.ruwe,g.radial_velocity FROM tap_upload.t AS t JOIN gaiadr4.gaia_source AS g ON g.source_id=t.gid",
 acc="SELECT t.tic,a.* FROM tap_upload.t AS t JOIN gaiadr4.nss_acceleration_astro AS a ON a.source_id=t.gid",
 two="SELECT t.tic,a.* FROM tap_upload.t AS t JOIN gaiadr4.nss_two_body_orbit AS a ON a.source_id=t.gid",
 multi="SELECT t.tic,a.* FROM tap_upload.t AS t JOIN gaiadr4.nss_multiple_orbits AS a ON a.source_id=t.gid",
 pair="SELECT t.tic,a.* FROM tap_upload.t AS t JOIN gaiadr4.nss_resolved_pair AS a ON a.source_id=t.gid",
 nonlin="SELECT t.tic,a.* FROM tap_upload.t AS t JOIN gaiadr4.nss_non_linear_spectro AS a ON a.source_id=t.gid")
for k,q in Q.items():
    import os
    if os.path.exists(k+'.json'):continue
    R=query(q,rows,cols);print(k,None if R is None else len(R),flush=True)
    if R is not None:json.dump(R,open(k+'.json','w'))
