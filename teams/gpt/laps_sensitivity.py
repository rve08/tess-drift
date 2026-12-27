from laps_refine import *
if __name__=='__main__':
    out=[]
    for i,j in [(-1,0),(1,0),(0,1),(0,-1)]:
        out.append(dict(de=i,dw=j,**refine(np.pi,False,52,(i,j))))
        save('laps_sensitivity.csv',out)
