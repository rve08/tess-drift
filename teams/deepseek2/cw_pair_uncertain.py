import json,pathlib,sys,numpy as np
TEAM=pathlib.Path(__file__).resolve().parent;OUT=TEAM/'cache'/'contact_weight';sys.path.insert(0,str(TEAM));import cw_fit_pair as fp
th=np.load(OUT/'cw_pair_best_theta.npy');data=fp.load();r0=fp.model_resid(th,data)
J=np.zeros((len(r0),len(th)));hstep=np.array([2e-4,2e-3,2e-4,2e-4,2e-3,2e-5])
for j in range(len(th)):
 e=np.zeros(len(th));e[j]=hstep[j];J[:,j]=(fp.model_resid(th+e,data)-fp.model_resid(th-e,data))/(2*hstep[j])
s2=np.sum(r0*r0)/(len(r0)-len(th)-8);cov=np.linalg.pinv(J.T@J)*s2;err=np.sqrt(np.diag(cov));names=['q','incl_deg','dmag','beta','dP','tconj']
rec={n:{'value':float(v),'err':float(e)} for n,v,e in zip(names,th,err)};rec['corr_beta_incl']=float(cov[3,1]/(err[3]*err[1]));rec['s2']=float(s2)
print(json.dumps(rec,indent=2));(OUT/'cw_pair_uncertain.json').write_text(json.dumps(rec,indent=2))
