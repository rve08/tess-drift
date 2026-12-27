from laps_fit import *
def robust(tic,mode='main',which='ps',omit=(),noise=False,ind=False):
    clocks=[get(tic,j,mode,which,omit,ind) for j in 'AB']
    if noise:
        for a in clocks:a.setnoise(45,0,45)
    return clocks
def all_tests():
    table=[]
    for tic in ids:
        for label,kwargs,ng in [('fixed',{},1),('box',{},9),('shift',dict(ind=True),5),('alternate',dict(mode='alt'),5),('wide',dict(mode='wide'),5),('noise',dict(noise=True),5),('primary',dict(which='p'),5),('secondary',dict(which='s'),5)]:
            if tic==ids[1] and label in ['primary','secondary','shift']:continue
            c=robust(tic,**kwargs)
            fit=test(c,ng=ng)
            table.extend(dict(test=label,**r) for r in fit)
            print(label,flush=True)
            report(fit)
        if tic==ids[2]:
            for s in np.unique(c[0].sector):
                fit=test(robust(tic,omit=[s]),N=300,ng=5)
                table.extend(dict(test='drop'+str(int(s)),**r) for r in fit)
    save('laps_tests.csv',table)
if __name__=='__main__':all_tests()
