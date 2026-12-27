from no_tap import *
def run(a,b):
    name=f'pool_{a}_{b}'
    bounds=''.join(f' AND {alias}.source_id>={a} AND {alias}.source_id<{b}' for alias in ('v','g'))
    try:
        return [tap(qry+bounds,name,False)]
    except ValueError as ex:
        print(name,str(ex)[-350:],flush=True)
        if b-a<2**51 or '429' in str(ex) or '503' in str(ex):raise
        return run(a,(a+b)//2)+run((a+b)//2,b)
if __name__=='__main__':
    files=[]
    for a in range(0,12*2**59,2**57):
        files.extend(run(a,a+2**57))
    dest=C/'parts.csv'
    with dest.open('wb') as f:
        for i,k in enumerate(files):
            d=k.read_bytes()
            f.write(d if not i else d.split(b'\n',1)[1])
    select(dest)
