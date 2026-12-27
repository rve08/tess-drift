# centroid.py for a star outside our 411: give the pair's clock by hand. usage: TIC P_pair T0_pair halfwidth_h P_extra T0_extra dur_d nfiles
import sys;sys.path.insert(0,'claude');import shared as sh,centroid as c
a=sys.argv;tic,P,T0,hw,P2,t2,d2,n=a[1],*map(float,a[2:8]),int(a[8]);sh.clock=lambda t:(dict(P=P,hw=hw),{'p':(T0,P,{},{})});c.run(tic,P2,t2,d2,n)
