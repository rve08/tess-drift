from lens_fast import *
def main():
    data=json.loads((L/'fast.json').read_bytes())['data']
    m=collections.defaultdict(list)
    for z in data:
        i=int(z['serial'])
        assert abs(float(a[i]['ra'])-z['ra'])<1e-6 and abs(float(a[i]['dec'])-z['dec'])<1e-6
        if z['dstArcSec']<3 and z['Tmag'] is not None and abs(z['Tmag']-float(a[i]['gmag']))<3:
            m[i].append((z['dstArcSec'],str(z['MatchID'])))
    out=[];seen=set();ex=published()
    for i,r in enumerate(a):
        if not m[i]:
            err(r['source_id'],'MAST TIC','no clean counterpart');continue
        d,tic=min(m[i])
        if tic in seen:err(r['source_id'],'MAST TIC','duplicate');continue
        seen.add(tic)
        if tic in ex.values():r['group']='test'
        out.append(dict(r,tic=tic,sep=d))
    save(L/'complete_match.csv',out)
    old=list(csv.DictReader(open(L/'matched.csv')))
    print('completed',len(out),'first 250 unchanged',all(x['tic']==y['tic'] for x,y in zip(old[:250],out[:250])))
if __name__=='__main__':main()
