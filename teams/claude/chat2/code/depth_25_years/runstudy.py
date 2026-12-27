import sys;sys.path.insert(0,'/home/claude/rv/dep')
import dep2;from dep2 import *
from concurrent.futures import ProcessPoolExecutor
def show(o,f=sys.stdout):
    g=SB[o['key']];print(o['key'],'P %.4f G %.1f lap3 %s ref %s dep %.3f %.3f half %.1f %.1f h'%(o['P'],g.get('G',g.get('V')),g.get('lap3') and round(g['lap3']),o['ref'],*o['dep'],*o['half_h']),file=f)
    for r in o['rows']:
        h=lambda e:'%.3f(%.0f) w%.3f(%.0f)'%(e['s'],1000*e['es'],np.exp(e['lw']),1000*e['elw']) if e else '-'
        print('   %.1f s%d%s c%.2f %4ds | %s | %s'%(r['yr'],r['sector'],r['src'],r['crowd'],r['te'],h(r.get('e1')),h(r.get('e2'))),file=f)
if __name__=='__main__':
    K=json.load(open(D+sys.argv[1]));O={}
    with ProcessPoolExecutor(int(sys.argv[3]) if len(sys.argv)>3 else 2) as ex, open(D+sys.argv[2]+'.txt','w') as f:
        for k,z in [(k,ex.submit(dep2.study,k,False)) for k in K]:
            try: O[k]=z.result();show(O[k],f)
            except Exception as e: print(k,'FAIL',repr(e)[:150],file=f)
            f.flush()
    json.dump(O,open(D+sys.argv[2]+'.json','w'))
