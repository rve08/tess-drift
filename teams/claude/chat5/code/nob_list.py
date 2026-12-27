import csv,requests,json
U='/mnt/user-data/uploads/tess-drift/teams/claude/'
V=list(csv.DictReader(open(U+'chat4/vanishing_eclipses.csv')))
X={r['tic'] for r in csv.DictReader(open(U+'shared/quad_laps.csv'))}|{r['tic'] for r in csv.DictReader(open(U+'chat4/more_laps.csv'))}
pub={'BU CMi':'271204362'}
v=[r for r in V if r['tic'] not in X or r['tic']=='459959916']
ids=[int(r['tic']) for r in v]+[93373156]
q={'service':'Mast.Catalogs.Filtered.Tic','format':'json','params':{'columns':'ID,ra,dec,Tmag,GAIA','filters':[{'paramName':'ID','values':ids}]}}
r=requests.post('https://mast.stsci.edu/api/v0/invoke',data={'request':json.dumps(q)},timeout=200).json()['data']
R={int(d['ID']):d for d in r}
print(len(ids),len(R))
with open('nob/stars.csv','w') as f:
    f.write('tic,ra,dec,tmag,gaia2,PA,PB\n')
    for x,i in zip(v+[dict(pair_A_d=8.55618,pair_B_d=5.28042)],ids):
        d=R[i];f.write(f"{i},{d['ra']},{d['dec']},{d['Tmag']},{d['GAIA']},{x['pair_A_d']},{x['pair_B_d']}\n")
