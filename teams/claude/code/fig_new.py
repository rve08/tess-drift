# The four new finds in one picture. Also writes the numbers for the page.
import sys,json,csv,io,requests,warnings,numpy as np;warnings.filterwarnings('ignore');sys.path.insert(0,'claude');import quad as Q
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
OUT={}
def fold(D,w,n,P,off=.25):
    y=(D['f']-D['tr']-(D['B'] if w=='A' else D['A']));p=D['pa' if w=='A' else 'pb'];m=D['m'+w];c=(np.argmin(m)+.5)/len(m);u=(p-c+off)%1;i=np.minimum((u*n).astype(int),n-1);return [[float((k+.5)/n-off),float(100+100*np.median(y[i==k]))] for k in range(n)]
for t,PA,PB,na,nb,w in(('350622185',1.1685709,2.6204980,150,160,3.),('298264838',3.2262010,.2912768,200,80,1.),('177118376',.4112924,.6455524,80,80,1.)):
    D=Q.split(t,PA,PB,nA=400,nB=300,w=w);OUT[t]=dict(PA=PA,PB=PB,A=fold(D,'A',na,PA),B=fold(D,'B',nb,PB))
# new pair: ZTF
P,T0=8.809943,2747.8361;Z=[]
for k in range(4):
    try:
        r=requests.get('https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves',params=dict(POS='CIRCLE 126.1916 84.0132 0.0006',BANDNAME='g,r',FORMAT='csv',BAD_CATFLAGS_MASK=32768),timeout=120)
        if r.ok and 'mag' in r.text[:300]:break
    except Exception:pass
R=list(csv.DictReader(io.StringIO(r.text)));
for b in('zg','zr'):
    q=[x for x in R if x['filtercode']==b];m=np.array([float(x['mag']) for x in q]);md=np.median(m)
    for x,v in zip(q,m):Z.append([float((((float(x['hjd'])-2457000-T0)/P+.25)%1)-.25),float(100*10**(-.4*(v-md))),0 if b=='zg' else 1])
OUT['358018610']=dict(P=P,Z=Z);print(len(Z),'ZTF points');json.dump(OUT,open('data/page_new.json','w'))
plt.rcParams.update({'font.family':'Inter','font.size':12.5,'axes.edgecolor':'#c3c2b7','text.color':'#0b0b0b','axes.labelcolor':'#52514e','xtick.color':'#52514e','ytick.color':'#52514e','axes.spines.top':False,'axes.spines.right':False})
f,A=plt.subplots(4,2,figsize=(11,14.5),facecolor='#fcfcfb');N={'350622185':'TIC 350622185','298264838':'TIC 298264838','177118376':'TIC 177118376'}
for i,t in enumerate(N):
    for j,w in enumerate('AB'):
        a=A[i,j];d=np.array(OUT[t][w]);a.plot(d[:,0],d[:,1],'o-',ms=3.5,lw=1.2,c='#2a78d6' if j==0 else '#eb6834');a.set_title(f"{N[t]}: {'first' if j==0 else 'second'} pair, one orbit = {OUT[t]['P'+w]:.4g} days",loc='left',fontsize=13)
a=A[3,0];z=np.array(Z);a.plot(z[:,0],z[:,1],'o',ms=3.2,c='#eb6834',alpha=.65,mew=0);a.set_title('TIC 358018610: new pair, one orbit = 8.81 days',loc='left',fontsize=13);a.set_ylim(45,115);b=A[3,1];hz=((z[:,0]+.25)%1-.25)*P*24;m=np.abs(hz)<8;b.plot(hz[m],z[m,1],'o',ms=5,c='#eb6834',mew=0,alpha=.8);b.set_ylim(45,115);b.set_title('The same star, hours around the main eclipse',loc='left',fontsize=13)
for a in A.ravel():a.set_facecolor('#fcfcfb');a.grid(color='#e1e0d9',lw=.8);a.set_axisbelow(True)
for i in range(4):A[i,0].set_ylabel('light (percent of normal)')
for j in(0,1):A[2,j].set_xlabel('position in the orbit (0 = main dip)')
A[3,0].set_xlabel('position in the orbit (0 = main dip)');A[3,1].set_xlabel('hours from the middle of the main eclipse')
f.suptitle('Three probable four-star systems and one new eclipsing pair',x=.02,y=.988,ha='left',fontsize=19,fontweight='bold');f.text(.02,.955,'First three rows: NASA TESS, each pair with the other one removed. Bottom row: ZTF telescope, green and red light.',fontsize=11.5,color='#52514e');f.tight_layout(rect=(0,0,1,.945));f.savefig('/mnt/user-data/outputs/tess-drift/teams/claude/new_stars.png',dpi=80)
