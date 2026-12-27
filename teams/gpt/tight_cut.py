from tight_get import *
import des_cut as cut
cut.D=D
items=json.loads((D/'mast.json').read_text())
with dg.ThreadPoolExecutor(2) as pool:
    stars=pick()
    if len(sys.argv)>1:stars=[stars[int(x)] for x in sys.argv[1:]]
    else:stars=[r for r in stars if not items[r['source_id']]['items']]
    a=list(pool.map(cut.query,stars))
    todo=[v for q in a for v in q]
    print('total',len(todo),flush=True)
    list(pool.map(cut.fetch,todo))
