import json,numpy as np
from timing import *
z=np.load('templates.npz'); tp={k:(lambda x,k=k:np.interp(x,z['x'],z[k],left=0,right=0)) for k in 'ps'}
M=json.load(open('times_mine.json')); st={(k[0],int(k[1:])):v[1] for k,v in M.items()}
for kind,flux in (('qlp','SAP'),('qlp','DET'),('qlp','KSP'),('tess-spoc','PDC'),('tess-spoc','SAP')):
    for ty in 'ps': st[(ty,86)]=65. if ty=='p' else 0.
    try: A,_=run(secs=(52,53,58,59,73,86),kind=kind,flux=flux,start=st,tpl=tp,verbose=False)
    except Exception as e: print(kind,flux,'failed',repr(e)[:100]); continue
    for ty in 'ps':
        dif={s:A[(ty,s)][1]-M[f'{ty}{s}'][1] for s in (52,53,58,59,73) if (ty,s) in A}
        print(kind,flux,ty,'overlap minus 2-min:',{s:round(x,1) for s,x in dif.items()},'median %.1f'%np.median(list(dif.values())) if dif else '', '| S86: %.1f +- %.1f (n=%d, t=%.3f)'%(A[(ty,86)][1],A[(ty,86)][2],A[(ty,86)][3],A[(ty,86)][0]) if (ty,86) in A else 'no S86')
