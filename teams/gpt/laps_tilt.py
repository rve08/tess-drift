from laps_trials import *
def trytilt(pair,flip):
    u=Triple(get(ids[1],pair))
    a=u.a
    initial=.039 if pair=='A' else .065
    later=.039 if pair=='A' else .045
    rmin=u.P
    best=None
    for inc in (88.,90.,92.):
        for node in np.arange(-.45,.46,.05):
            x=u.guess(f=.5,node=node,flip=flip,h=.0,i=inc,steps=52)
            def chord(x):
                q=u.config(x,flip)
                arr=integrate(q,int(2*2600/u.P)+10,52)
                t,l,b,v=arr.T
                w=np.sqrt((b/v)**2)
                r2=np.mean((b**2+(v*initial)**2)[abs(t-1610)<19])
                ref=np.sqrt(np.mean((b**2+(1.45*v*initial)**2)[abs(t-1610)<19]))
                m=np.sqrt(np.maximum(0,r2-b**2))/v
                widths=[np.mean(m[abs(t-d)<19]) for d in [1610,2347]]
                margins=[np.min(b[abs(t-d)<22])/ref for d in [3080,4140,4165]]
                return widths,margins
            widths,margins=chord(x)
            if min(margins)<.85 or abs(widths[1]-later)>.026:continue
            val,x=u.fit(x,flip,(0,1,2,3),steps=52,maxeval=15)
            widths,margins=chord(x)
            cost=val+((widths[1]-later)/.006)**2+sum((max(0,1-z)/.1)**2 for z in margins)
            if not best or cost<best['cost']:
                best=dict(pair=pair,flip=flip,cost=cost,chi=val,inc=inc,node_deg=np.degrees(node),w1=widths[0],w2=widths[1],b65=margins[0],b102=margins[1],b103=margins[2],**{'x'+str(i):v for i,v in enumerate(x)})
    return best
if __name__=='__main__':
    out=[]
    for pair in 'AB':
        for flip in range(2):
            z=trytilt(pair,flip)
            print(z,flush=True)
            if z:out.append(z)
    if out:save('laps_tilt.csv',out)
