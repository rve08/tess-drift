
exec(open('/home/claude/rv/sl/sl.py').read())
from multiprocessing import Pool
SKIP=('354158980','39718089')
def one(t):
    try: return whole(t,False)[0]
    except Exception as x: return dict(tic=t,fail=repr(x))
def go(tics,out):
    R=[]
    with Pool(2) as p:
        for r in p.imap_unordered(one,tics):
            R.append(r);old=json.load(open(out)) if os.path.exists(out) else {};old[r['tic']]=r;json.dump(old,open(out+'.t','w'),default=float);os.replace(out+'.t',out)
    return R
def line(o):
    if 'fail' in o or 'clk' not in o: return o['tic']+' '+str(o.get('fail',o.get('cerr')))+(' shift %.0f p %.4f P %.0f'%(o['shift'],o['shift_p'],o['SP']['P']) if 'SP' in o else '')
    T=lambda k,n=2,z='T_':'%.*f(%.*f-%.*f)'%(n,o[z+k][0],n,o[z+k][1],n,o[z+k][2])
    return f"{o['tic']:>10} shift {o['shift']:.0f} p {o['shift_p']:.4f} fix {o['fixed']:.0f} | clock {o['clk']['A']:.0f}s {o['clk']['sig']:.1f}sig better {o['clk']['better']:.3f} span {o['span']:.0f} | tie {o['tie_cost']:.1f} | {o['speeds_of']} inner {o['ALL']['inner']:.0f} | SP P {o['SP']['P']:.0f} all P {T('P',0)} e {T('e')} K {o['ALL']['K']:.1f} tilt {T('tilt',0)} ap {T('ap')} a3 {T('a3')} f {T('light3')} m3 {T('m3')} mp {T('mpair')} || blend needed {o['blend_need']:.0f}: P {T('P',0,'Z_')} e {T('e',2,'Z_')} f {T('light3',2,'Z_')} m3 {T('m3',2,'Z_')} mp {T('mpair',2,'Z_')}"
