
from go import *
import tarfile
def batch(f):
    tarfile.open(f).extractall(G,filter='data');D=json.load(open(W+'/all.json'))
    have=[r['tic'] for r in L if os.path.exists(G+f"cache/slide/{r['gaia_dr4']}.npz") and r['tic'] not in SKIP and r['tic'] not in D]
    have.sort(key=lambda t:float(BY[t]['P_in']));print(len(D),len(have),flush=True);go(have,W+'/all.json');print('batch done',flush=True)
