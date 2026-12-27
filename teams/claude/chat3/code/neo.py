import urllib.request,urllib.parse,time
def tap(q,f):
    u='https://irsa.ipac.caltech.edu/TAP/sync?'+urllib.parse.urlencode(dict(QUERY=q,FORMAT='csv'))
    d=urllib.request.urlopen(u,timeout=300).read().decode();open(f,'w').write(d);print(f,d.count('\n')-1,'rows');return d
c="CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',55.98801,-71.47895,0.000834))=1"
d=tap(f"SELECT ra,dec,mjd,w1mpro,w1sigmpro,w1rchi2,w2mpro,w2sigmpro,w2rchi2,qual_frame,qi_fact,saa_sep,moon_masked,cc_flags,ph_qual,w1sat,w2sat,nb,na FROM neowiser_p1bs_psd WHERE {c}",'../raw/neowise.csv')
print(d[:600])
d=tap("SELECT ra,dec,mjd,w1mpro_ep,w1sigmpro_ep,w2mpro_ep,w2sigmpro_ep,qi_fact,saa_sep,moon_masked,cc_flags,nb,na FROM allwise_p3as_mep WHERE "+c,'../raw/allwise.csv');print(d[:400])
