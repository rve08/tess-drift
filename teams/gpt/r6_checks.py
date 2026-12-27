"""Audit weights, fit residuals, stability, and the conversion from double-lined orbit to masses."""
from r6_fit import *
from scipy.optimize import approx_fprime
from scipy.optimize._numdiff import approx_derivative
def assess():
    jit=jitfit()
    sols,a=write(jit)
    save('r6_solutions.csv',sols)
    jo,to,ro=a
    sig=noise(jit);q=jo['q']
    print('absolute derivative error',np.max(abs(approx_derivative(lambda z:design(z)[0],q)-design(q)[1])))
    print('quadrature',max(abs(design(q,full)[0]-design(q)[0])))
    print('nuisance',jo['co'])
    print('independent unconstrained timing amplitudes',derived(to['q']))
    print('jitter',jit)
    print('contributions',[(np.sum((jo['res'][kind==j]/sig[kind==j])**2),np.sqrt(np.mean(jo['res'][kind==j]**2))) for j in range(3)])
    z=jo['res']/sig
    print('max normalized residual',np.max(abs(z)),'paired',np.corrcoef(z[kind==0],z[kind==1])[0,1])
    rows=[]
    for i in range(len(y)):
        rows.append(dict(channel=['primary','secondary','rv'][kind[i]],time_btjd=t[i],sector=int(sec[i]) or '',source=tess.rows[i]['source'] if i<nt else 'Gaia DR4',
           y=y[i],error_with_floor=err[i],sigma=sig[i],prediction=jo['pred'][i],residual=jo['res'][i],normalized=z[i],separate_prediction=(to if i<nt else ro)['pred'][i]))
    save('r6_data.csv',rows)
    tests=[]
    def test(name,mask=None,j=jit,inner=False,extra=None):
        p=Problem(jitter=j,mask=mask,inner=inner,sample=full,extra=extra)
        o=p.fit()
        tests.append(dict(test=name,**derived(o['q']),chi2=o['chi'],dof=o['dof']))
    test('reference')
    test('formal',j=[0,0,0])
    test('R5 noise',j=[15,18,2])
    test('extra inner sine and cosine',inner=True)
    test('quadratic drift',extra=X[:,1]**2)
    test('offset QLP',extra=np.r_[[float(r['source']=='qlp') for r in tess.rows],np.zeros(len(tr))])
    test('RV drift',extra=X[:,3]*(t-900)/1000)
    test('primary and RV',kind!=1)
    test('secondary and RV',kind!=0)
    test('exclude low RV',(kind!=2)|(y>0))
    test('RV before 1000 only',(kind!=2)|(t<1000))
    test('RV after 1000 only',(kind!=2)|(t>=1000))
    for lo,hi in [(1,13),(27,39),(61,69),(87,98)]:
        test('omit S%d-%d'%(lo,hi),(sec<lo)|(sec>hi))
    for i in sorted(set(sec[:nt])):test('sector '+str(int(i)),sec!=i)
    for j in tr[np.r_[True,np.diff(tr)>1]]:test('visit '+str(round(j,3)),(kind<2)|(abs(t-j)>1))
    save('r6_stress.csv',tests)
    for row in tests[:16]:print(row['test'],np.round([row[k] for k in ['P','e','A','K_C','M_C_proj','chi2']],3))
    for grp in ['sector','visit']:
        print(grp,[(k,*np.round(np.percentile([r[k] for r in tests if r['test'].startswith(grp)],[0,100]),3)) for k in ['P','e','A','K_C','M_C_proj']])
    for name,j in [('formal',[0.,0.,0.]),('R5',[15.,18.,2.]),('fitted',jit)]:
        o,b,d=triple(j,sample=full)
        delta=o['chi']-b['chi']-d['chi']
        print('noise',name,o['chi'],delta,chi2.sf(delta,4))
    # Mass at fixed inclination and light-contamination scenarios. Propagate entire joint draws.
    draws=read('r6_draws.csv')
    d=derived(q)
    mass=np.array([float(r['joint_M_C_proj']) for r in draws])
    ratio=np.array([float(r['joint_ratio']) for r in draws])
    massrows=[]
    for inc in [90,80,75,70,65,60,45]:
        s=np.sin(np.deg2rad(inc))
        massrows.append(dict(inc=inc,MC=d['M_C_proj']/s**3,MAB=d['M_AB_proj']/s**3,
            **dict(zip(['lo95','lo68','hi68','hi95'],np.percentile(mass/s**3,[2.5,16,84,97.5])))))
    save('r6_masses.csv',massrows)
    print('1.5 fixed',1.5/d['ratio'],np.percentile(1.5/ratio,[2.5,16,84,97.5]),np.rad2deg(np.arcsin((d['M_AB_proj']/1.5)**(1/3))))
    print('K bias',[(b,d['f']*(1+d['ratio']*b)**2) for b in [.8,.9,1,1.1,1.2]])
    for tag in ['joint','timing','velocity']:
        print(tag,sum(float(r[tag+'_e'])>.94 for r in draws))
if __name__=='__main__':assess()
