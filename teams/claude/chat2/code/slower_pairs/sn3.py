"""ASAS-SN as second telescope for the slower pairs: test 1 of RULE_second_witness, unchanged"""
import sys;sys.path.insert(0,'/home/claude/rv/w2')
import wit;from wit import *
from sp import M,D3,FIND
import shutil
def orb(g_,o):
    """saved speeds + positions orbit with its covariance"""
    n=f'nh{g_}';sl.BY[n]=dict(gaia_dr4=n,P_in=M[g_]['P_in'],ra=M[g_]['ra'],dec=M[g_]['dec']);S=Star(n,clk=False);S.fit('SP',[o['p']]);d=S.sizes(S.p,'SP');return dict(p=S.p.tolist(),cov=S.cov.tolist(),K=float(d['K']),kind='speeds+positions')
def test(g_,o,width=100.,own=True):
    c=M[g_];s=dict(tic=g_,gaia=g_,P=c['P_in'],role='target',verdict='',ra=float(c['ra']),dec=float(c['dec']));shutil.copy(D3+f'sn/{g_}.csv',wit.W2+f'sn/{g_}.csv');r=orb(g_,o);return star(s,{g_:r},'sn',width),r,s
def show(x):
    if 'alone' not in x: return x.get('why')
    a,f=x['alone'],x['fixed'];return 'n %d scatter %.3f pieces %d | expected gain %.0f gain %.1f size %.0f+-%.0f (from Gaia clock %.0f, from speeds %.0f) luck %.4f fit %.3f | modern size - no wave %.1f'%(x['n'],x['scatter'],a['pieces'],f['expect'],a['gain'],a['A'],a['sA'],x['A'],x['size'],a['better'],a['gof'],f['fix']-f['nowave'])
