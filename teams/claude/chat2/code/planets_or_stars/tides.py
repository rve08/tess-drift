"""could the stars' own tides give the turning? sizes from the length of the eclipses"""
from prep import *
X=json.load(open(D+'excess.json'))
def fw(k,kd):
    w,G=EC[k][f'shape{kd}'];x=np.linspace(0,3,20000);d=1-(1-np.exp(1-np.cosh(np.clip(x/w,-30,30))))**G;return 2*x[np.argmin(abs(d-.02*d[0]))]
O={}
for k,x in X.items():
    P=x['P'];e,w=x['e'],np.arctan2(x['es'],x['e']) if 0 else 0;es=x['es'];T=[fw(k,0),fw(k,1)]
    # half length of the eclipse in units of the orbit: r1+r2 = pi*T/P*(1 +- e sin w)/sqrt(1-e^2), central eclipse; main eclipse +
    s=np.mean([np.pi*T[0]/P*(1+es)/np.sqrt(1-e*e),np.pi*T[1]/P*(1-es)/np.sqrt(1-e*e)]);f=(1+1.5*e*e+.125*e**4)/(1-e*e)**5;rot=2/(1-e*e)**2
    eq=360e3*2*(s/2)**5*(15*f+rot);one=360e3*(.8*s)**5*(15*f+rot)   # equal stars; one big star with 80% of the sum
    O[k]=dict(rsum=float(s),k_eq=float(x['ex'][1]/eq),k_one=float(x['ex'][1]/one),cl_eq=float(.006*eq),cl_one=float(.006*one));print(k,'R1+R2 = %.3f a = %.1f Suns'%(s,s*np.cbrt(x['M']*(P/365.25)**2)*215),'| tides with k2 0.006: equal stars %.2f, one big star %.2f | left over %.2f (%.2f..%.2f)'%(.006*eq,.006*one,x['ex'][1],x['ex'][0],x['ex'][2]),'sig',round(x['sig'],1))
json.dump(O,open(D+'tides.json','w'))
