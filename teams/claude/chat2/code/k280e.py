import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('/home/claude/rv/et/k280d.py').read())
c=np.cos(np.radians(70.7188951))*3.6e6
print('raw Tycho-2 position 1991.54/1991.63 to Gaia DR1 2015.0: %.2f +- %.2f east, %.2f +- %.2f north'%((41.5742466035573-41.57443056)*c/23.46,50.5/23.46,(70.7188916206672-70.71884639)*3.6e6/23.37,47.4/23.37))
S_={'DR1, 14 months':(2014.56,2015.71),'DR2, 22 months':(2014.56,2016.39),'DR3, 34 months':(2014.56,2017.40),'DR4, 66 months':(2014.56,2020.05)};pub={'DR1, 14 months':(-12.72,7.37),'DR2, 22 months':(-12.40,6.68),'DR3, 34 months':(-12.80,5.70),'DR4, 66 months':(-11.90,3.81)}
for n,(a,b) in S_.items():
    y=np.linspace(a,b,60);V=[]
    for h in H[::20]:
        qp=m.parts(h[:5])[5];ea,no=orb(h,qp,y);V.append((qp[3]+np.polyfit(y,ea,1)[0],qp[4]+np.polyfit(y,no,1)[0]))
    V=np.array(V);print(n,'orbit predicts %.2f +- %.2f, %.2f +- %.2f | published %.2f, %.2f'%(V[:,0].mean(),V[:,0].std(),V[:,1].mean(),V[:,1].std(),*pub[n]))
