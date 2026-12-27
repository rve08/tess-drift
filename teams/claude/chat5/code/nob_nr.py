import sys;sys.path.insert(0,'code')
import nob_n as n,csv
from multiprocessing import get_context
if __name__=='__main__':
    T=[int(x) for x in sys.argv[1].split(',')]
    with get_context('fork').Pool(2) as p:
        for r in p.imap(n.one,T,chunksize=1):print(n.text(r) if 'err' not in r else r,flush=True)
