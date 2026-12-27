"""same test, but with my own turning (what is left after relativity and tides), own stretch and, where Gaia sees both stars, their real weights"""
from fit import *
X=json.load(open(D+'excess.json'))
def P2(k,**kw):
    pr=Prob(k,**kw);x=X[k];pr.om=max(1e-9,abs(x['ex'][1]))*1e-3*np.pi/180;pr.eo=max((x['ex'][2]-x['ex'][0])/2,.1*abs(x['ex'][1]))*1e-3*np.pi/180;pr.e=x['e']
    if x['m']: pr.M1=max(x['m'])
    return pr
if __name__=='__main__':
    out=D+'res2.json';O=json.load(open(out)) if os.path.exists(out) else {}
    for k in sys.argv[1:]:
        if k in O: continue
        try: O[k]=r=go(P2(k),free=False)
        except Exception as e: print(k,'FAIL',repr(e)[:200],flush=True);continue
        json.dump(O,open(out,'w'));f=lambda t:'%.0f (pos %.0f clk %.0f) P3 %.0f M3 %.2f a3 %.1f e %.2f'%tuple(r.get(t+q,np.nan) for q in('','_pos','_clk','_P3','_M3','_a3','_e3'))
        print(k,'left over %.2f'%X[k]['ex'][1],'| STAR',f('star'),'share %.4f'%r['share'],'M3',np.round(r.get('M3r',[]),2).tolist(),'a3',np.round(r.get('a3r',[]),1).tolist(),'P3',np.round(r.get('P3r',[])).tolist(),'| BD %.0f PL %.0f'%(r['bd'],r['pl']),flush=True)
