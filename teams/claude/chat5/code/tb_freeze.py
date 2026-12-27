# Freeze what the gravity models predict for Gaia, before the position files of the three stars are downloaded
import sys,json,glob,pickle;sys.path.insert(0,'code')
import numpy as np,tb_post
F={260502102:{'tilted':'out/mc_260502102_both_1.pkl'},141685465:{'same direction':'out/mc_141685465_both_pro_1.pkl','opposite direction':'out/mc_141685465_both_retro_2.pkl'},373915220:{'same direction':'out/mc_373915220_both_pro_1.pkl'}}
O={}
for t,G in F.items():
    O[t]={}
    for g,f in G.items():
        d,P,L,I,B,N=tb_post.load(f,n=400,seed=11);x=tb_post.derive(P,I,d['i0']);O[t][g]={'percentiles_2.5_16_50_84_97.5':{k:[round(float(z),4) for z in np.percentile(v,[2.5,16,50,84,97.5])] for k,v in x.items()},'draws_columns':['P','e','w_deg','Tp','i_deg','m1','m2','m3','a_au','mutual'],'draws':[[round(float(x[k][j]),5) for k in('P','e','w_deg','Tp','i_deg','m1','m2','m3','a_au','mutual')] for j in range(len(P))],'chain':f,'chain_draws':N}
    B,m=pickle.load(open(sorted(glob.glob(f'out/timing_{t}_*.pkl'))[0],'rb'));B=[b for b in B if b[0]<B[0][0]+20];O[t]['tilt predicted from eclipse times alone']={'measured_change_deg':round(float(m),4),'fits_within_20_of_best':[[round(float(b[0]),1),round(float(b[3]),4)] for b in B]}
json.dump({str(k):v for k,v in O.items()},open('/mnt/user-data/outputs/chat5/tilted_orbits_predictions.json','w'),indent=0)
for t in O:
    b=O[t]['tilt predicted from eclipse times alone'];v=[abs(x[1]) for x in b['fits_within_20_of_best']];print(t,'measured',b['measured_change_deg'],'n',len(v),'|predicted| %.3f-%.3f median %.3f; best 5:'%(min(v),max(v),np.median(v)),b['fits_within_20_of_best'][:6])
