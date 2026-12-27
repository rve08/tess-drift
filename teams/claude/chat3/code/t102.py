import sys;sys.path.insert(0,'/home/claude/work/wob')
import numpy as np,pickle,json
import mytime
for col in('PDCSAP_FLUX','SAP_FLUX'):
    o=mytime.run('102929927',col,1,5.5293298,1688.250936)
    print(col,[(round(a,4),round(b,4),round(d,4)) for a,b,d in o['find']])
    for n in 'ps':
        print(n);print(np.round(o[n],2))
    if col[0]=='P':pickle.dump(o,open('/home/claude/work/gd/t102.pkl','wb'))
c=json.load(open('/mnt/user-data/uploads/tess-drift/x')) if 0 else None
