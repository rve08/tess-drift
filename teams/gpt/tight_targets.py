from tight_report import best
from tight_get import *
import des_cut as cut
cut.D=D
stars=pick()
idx=[int(r['i']) for r in best[:5]]
print('targets',*idx,flush=True)
todo=[]
for i in idx:
 q=cut.query(stars[i])
 if q:todo.extend([q[0],q[-1]])
with dg.ThreadPoolExecutor(2) as pool:list(pool.map(cut.fetch,todo))
(D/'top.json').write_text(json.dumps(idx))
