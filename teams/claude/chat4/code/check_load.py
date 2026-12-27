# claude4, job 1: load the data for TIC 32000625. Own code, written without copying joint.py or r6_fit.py.
import csv, numpy as np
U='/mnt/user-data/uploads/tess-drift/'
def timing():
    R=list(csv.DictReader(open(U+'review/timings_32000625.csv')))
    t=np.array([float(r['time_btjd']) for r in R]); y=np.array([float(r['oc_seconds']) for r in R]); e=np.array([float(r['err_seconds']) for r in R])
    s=np.array([r['eclipse_type']=='s' for r in R]); sec=np.array([int(r['sector']) for r in R]); ffi=np.array([r['source']!='120s' for r in R])
    return t,y,e,s,sec,ffi
def rv(tic='32000625'):
    R=[r for r in csv.DictReader(open(U+'teams/claude/rvs_all.csv')) if r['tic']==tic]
    ok=[r for r in R if r['valid'].lower()=='true' and r['rv_kms'] and r['rv_err_kms']]
    a=np.array([[float(r['t_btjd_tdb']),float(r['rv_kms']),float(r['rv_err_kms'])] for r in ok]); a=a[np.argsort(a[:,0])]
    return a[:,0],a[:,1],a[:,2],len(R)
