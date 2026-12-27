from des_epoch import *
def run(k):
    ids=[r['source_id'] for r in sorted(pick(),key=lambda r:-num(r,'significance'))]
    todo=[s for s in ids if not loc(s,k).exists() and ('skip' not in sys.argv or s not in ids[:3])]
    for i in range(0,len(todo),3):
        q=todo[i:i+3]
        if all(loc(s,k).exists() for s in q):continue
        fetch(q,k)
if __name__=='__main__':run(kinds[int(sys.argv[1])])
