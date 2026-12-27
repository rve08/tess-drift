import json,numpy as np
W='/home/claude/rv/w2/';A=json.load(open(W+'res_a3.json'));S=json.load(open(W+'res_sn.json'));B=json.load(open(W+'both2.json'));ST=json.load(open(W+'stars.json'));R=json.load(open(W+'orbits.json'))
def ver(o,b=None):
    if 'alone' not in o: return "CAN'T TELL",'too few points'
    a,f=o['alone'],o['fixed'];ratio=a['A']/o['A'];t1=a['gain']>=9 and a['better']<=.05 and .4<=ratio<=2.5;t2=bool(b) and b['cheaper']<=.05 and b['gof']>=.01
    if t1 or t2: return 'AGREES','+'.join(['alone']*t1+['together']*t2)
    if f['expect']>=16 and f['fix']-f['nowave']>=9: return 'CONTRADICTS','modern size %.0f worse than no wave, %.0f expected'%(f['fix']-f['nowave'],f['expect'])
    return "CAN'T TELL",''
if __name__=='__main__':
    V={}
    for s in ST:
        t=s['tic'];a=A.get(t,{});n=S.get(t,{});b=B.get(t);va=ver(a,b) if a else ('-','not covered');vn=ver(n) if n else ('-','not done');V[t]=dict(verdict=s['verdict'],role=s['role'],a3=va,sn=vn);g=lambda o:'exp %4.0f gain %5.1f A %5.0f+-%3.0f (mod %5.0f) luck %.3f'%(o['fixed']['expect'],o['alone']['gain'],o['alone']['A'],o['alone']['sA'],o['A'],o['alone']['better']) if 'alone' in o else 'none'
        print('%-10s %-7s| A3 %s'%(t,s['verdict'],va[0]),va[1],g(a) if a else '',('| both %.3f gof %.3f'%(b['cheaper'],b['gof']) if b else ''),'| SN',vn[0],vn[1],g(n) if n else '')
    json.dump(V,open(W+'verdict.json','w'))
    for k in('a3','sn'):
        for role in('target','check'):
            from collections import Counter;print(k,role,Counter((v[k][0],v['verdict']) for v in V.values() if v['role']==role))
