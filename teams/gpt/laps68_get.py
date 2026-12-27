from laps68_draw import *
import des_get as dg,des_cut as cut,json
dg.D=cut.D=D
coords={r['source_id']:r for r in csv.DictReader(open(D/'coords.csv'))}
def pick():
    return [dict(r,ra_g=coords[r['source_id']]['ra'],dec_g=coords[r['source_id']]['dec'],gmag=coords[r['source_id']]['phot_g_mean_mag']) for r in csv.DictReader(open(D/'sample.csv'))]
dg.pick=pick
if __name__=='__main__':
    dg.mast()
    items=json.loads((D/'mast.json').read_text())
    with dg.ThreadPoolExecutor(2) as pool:
        a=list(pool.map(cut.query,[r for r in pick() if not items[r['source_id']]['items']]))
        todo=[v for q in a for v in q]
        print('cutouts',len(todo),flush=True)
        list(pool.map(cut.fetch,todo))
