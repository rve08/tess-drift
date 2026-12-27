import sys;sys.argv=['x','B'];sys.path.insert(0,'/root/work/code')
from dk_run3 import *
if __name__=='__main__':
    res=pickle.load(open('/root/work/nob/dk_run3g_B.pkl','rb'));X={r[0][2]:r[2] for r in res['ext']};ext=res['extval'];mm=['b+e2','d2','b+c2'];out=[]
    with Pool(2) as P:
        for r in P.imap_unordered(go,[('fake','B',t,i,ext,{p:X[p] for p in mm}) for i in range(20) for t in mm]):
            out.append(r);pickle.dump(out,open('/root/work/nob/dk_run7.pkl','wb'));C_=pd.DataFrame(0,index=mm,columns=mm)
            for j,o in out:C_.loc[j[2],min(o,key=lambda p:o[p][0]+o[p][1]*np.log(2103))]+=1
            print(len(out),C_.values.tolist(),flush=True)
