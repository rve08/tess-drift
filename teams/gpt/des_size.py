from des_eval import *
def roche(q):
    u=q**(1/3)
    return .49*u*u/(.6*u*u+np.log1p(u))
def size():
    data=list(csv.DictReader(open('the_desert.csv')))
    out=[]
    for r in short:
        s=r['source_id'];b=next(x for x in data if x['source_id']==s)
        obs=getphot(s)
        ratio=num(b,'radius_sep',np.nan)
        if obs is None or not np.isfinite(ratio):continue
        peak=np.percentile(obs[1],5)
        ratio*=10**(.2*(num(r,'gmag')-peak))
        loss=fluxd(num(r,'d1'))+fluxd(num(r,'d2'))
        q=np.geomspace(.12,1,100)
        rr=np.hypot(roche(q),roche(1/q))
        # Equal surface brightness, same temperature as the adopted combined temperature.
        # Calculate the pair-light fraction that would match the sum of lobe areas.
        total=np.array([1.2,1.6,2.,2.4])
        required=(rr[:,None]*(total[None,:]/2)**(1/3)/ratio)**2
        ok=(required>=loss)&(required<=1)
        rec=dict(tic=b['tic'],sid=s,peak_G=peak,radius_peak=ratio,min_pair_light=loss,needed_min=required.min(),needed_max=required.max(),compatible=int(ok.any()),pair_light_q1_M2=required[-1,2],contact=b['contact'],strong=b['strong'])
        out.append(rec)
        if b['strong']=='1':print(b['tic'],b['contact'],np.round([ratio,loss,required.min(),required.max(),required[-1,2]],3),ok.any())
    write('desert_size.csv',out)
    print('count',len(out),collections.Counter((a['contact'],a['compatible']) for a in out))
if __name__=='__main__':size()
