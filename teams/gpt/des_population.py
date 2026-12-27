from des_eval import *
# Only orbital solutions of a single type have the same Gaia publication thresholds.
def population():
    a=allrows();print('raw',len(a),len(set(r['source_id'] for r in a)),sum(num(r,'period')<150 for r in a))
    ids=set(r['source_id'] for r in short)
    older=unique([r for r in a if num(r,'period')>=150 and r['source_id'] not in ids])
    print('comparison',len(older),sum(color(r)['broad'] for r in older),sum(color(r)['contact'] for r in older))
    full=short+older;meta=[]
    for r in full:
        q=color(r)
        meta.append(dict(source_id=r['source_id'],kind=r['solution_type'],table=r['table'],P=r['period'],pin=1/num(r,'inner_freq'),G=r['gmag'],significance=r['significance'],**q))
    write('desert_population.csv',meta)
    a=unique([r for r in a if r['solution_type']=='Orbital' and r['table']=='two_body_orbit'])
    p,ax,px,C,B,G,sg=np.array([[num(r,'period'),num(r,'semi_major_axis')/num(r,'semi_major_axis_error'),num(r,'parallax')/num(r,'parallax_error'),color(r)['contact'],color(r)['broad'],num(r,'gmag'),num(r,'significance')] for r in a]).T
    print('check',sum((ax<5)|(px<700/p**(2/3))),len(a),sum(p<150),np.max(abs(ax-sg)))
    edges=np.array([40,75,100,150,225,365.25,600,1000])
    cuts=[('contact',C==1),('broad',B==1),('other',B==0),('all',p>0)]
    rows_out=[]
    for label,q in cuts:
        print(label)
        for low,high in [(150,1000),(150,365.25),(365.25,1000)]:
            use=q&(p>=low)&(p<high)
            n=sum(use);print('donors',n,'short',sum(q&(p<150)))
            for threshold in [5,7,10]:
                limit=np.maximum((threshold/ax)**1.5*p,(700/px)**1.5)
                obs=q&(p<150)&(ax>=threshold)&(px>700/p**(2/3))
                counts=[];expect=[]
                for l,h in zip(edges[:-1],edges[1:]):
                    k=q&(p>=l)&(p<h)&(ax>=threshold)&(px>700/p**(2/3))
                    exp=np.clip(np.log(h/np.maximum(l,limit[use])),0,None).sum()/np.log(high/low)
                    counts.append(int(sum(k)));expect.append(round(exp,2))
                    rows_out.append(dict(sample=label,donor_min=low,donor_max=high,threshold=threshold,pmin=l,pmax=h,observed=sum(k),projection=exp))
                z=np.clip(np.log(150/np.maximum(40,limit[use])),0,None)/np.log(high/low)
                expected=np.sum(z)
                if threshold==5 or label=='contact':
                    print(threshold,counts,expect[:3],round(expected,2),round(np.sqrt(sum(z*z)),2),round(sum(obs)/expected,3) if expected else None)
                if label=='contact' and threshold==5:
                    common=q&(limit<=40)
                    print('full reach',sum(common&(p<150)),sum(common&use),round(sum(common&use)*np.log(150/40)/np.log(high/low),2))
    write('desert_transfer.csv',rows_out)
if __name__=='__main__':population()
