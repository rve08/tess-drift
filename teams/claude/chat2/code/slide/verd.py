from go import *
def fin(o,z='Z_'):
    m3,mp,f,P=[o[z+k] for k in('m3','mpair','light3','P')];return m3,mp,f,P
def verdict(o,gpt):
    if 'clk' not in o or 'Z_m3' not in o: return 'OPEN','no usable clock'
    c=o['clk'];z='Z_' if o['blend_need']<20 else 'T_';m3,mp,f,P=fin(o,z);span=o['span']
    ok4=-.02<=f[0]<=1.02 and .1<m3[0]<20 and .1<mp[0]<20 and .5<m3[0]+mp[0]<20
    narrow=all(x[1]>0 and x[2]/x[1]<3 for x in(m3,mp));why=[]
    t1=o['shift']>=25 and o['shift_p']<=.005;t2=c['sig']>=5 and c['better']<=.01;t2b=c['sig']>=5 and c['better']<=.05;t3=o['tie_cost']<9;t3b=o['tie_cost']<16;tb=o['blend_need']<20
    for n,v in(('shift',t1),('clock',t2),('size',t3),('possible',ok4 and P[0]<span),('blend',tb),('narrow',narrow)):
        if not v: why.append(n)
    if gpt:
        if t1 and t2 and t3 and ok4 and P[0]<span: return 'REAL',','.join(why)
        if t1 and ok4 and ((t2 and t3b) or (t3 and t2b)): return 'LIKELY',','.join(why)
        if c['sig']>=5 and o['tie_cost']>=25: return 'NO',','.join(why)
        return 'OPEN',','.join(why)
    if t2 and t3 and tb and ok4 and narrow and P[0]<span: return 'REAL (clock)',','.join(why)
    if t2b and t3 and tb and ok4 and narrow and P[0]<1.5*span: return 'LIKELY (clock)',','.join(why)
    return 'OPEN',','.join(why)
