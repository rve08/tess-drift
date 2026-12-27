import sys,io,contextlib,csv;sys.path.insert(0,'code')
from tb_final import *
W=csv.writer(open('/mnt/user-data/outputs/chat5/tilted_orbits.csv','w',newline=''));W.writerow(['tic','solution','quantity','p2.5','p16','median','p84','p97.5'])
for t,lab,f in((260502102,'','out/all_260502102_a.pkl'),(141685465,'same direction','out/all_141685465_pro.pkl'),(141685465,'opposite direction','out/all_141685465_retro.pkl'),(373915220,'','out/all_373915220_a.pkl')):
    with contextlib.redirect_stdout(io.StringIO()):d,P,I,x=table(f)
    for k,v in x.items():
        if k=='i_deg' and d['mir']<0:v=180-v
        W.writerow([t,lab,dict(P='outer period (d)',e='outer stretch',w_deg='angle w of the third star (deg)',Tp='closest approach (BTJD)',i_deg='tilt of the outer orbit to the sky (deg)',m1='star 1 (Suns, prior)',m2='star 2 (Suns, prior)',m3='third star (Suns)',a_au='outer orbit, half long axis (AU)',f3='third star share of the mass',pair_orbit_au='orbit of the pair (AU)',K_pair_kms='speed of the pair (km/s)',mutual='angle between the orbits (deg)',dOm='difference of the nodes (deg)',e_in='stretch of the pair',ltt_s='light delay, half swing (s)')[k]]+['%.4f'%z for z in np.percentile(v,[2.5,16,50,84,97.5])])
