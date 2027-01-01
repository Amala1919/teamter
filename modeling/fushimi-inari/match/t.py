import sys; from p10 import *
t=float(sys.argv[1]); C,Y=solve(OBS,SIZE,F35,A([0,1.,2,3,4,5,6,7.5,10]),[1.25,.3,-.25,-.01,0],posts=POSTS,shift=1,turn=None if t==0 else np.radians(t),verbose=0,smooth=1.5)
P=C.see(Y.at(np.arange(.5,10,.5),0.))[0]; print(t,'height %.2f side %.2f yaw %.1f lens %.1f'%(C.h,C.d,np.degrees(C.yaw),C.F/1280*36)); print(np.round(np.c_[np.arange(.5,10,.5),np.degrees(np.interp(np.arange(.5,10,.5),Y.S,Y.h)),P],0).tolist()); print([(round(C.ground(x,y,Y)[0],2),round(C.ground(x,y,Y)[1],2)) for x,y in ((790,511.5),(740,515),(790,570),(425,780),(777,780))])
for d,z,pts,w in OBS: p,dep=C.see(Y.at(np.arange(.25,10,.05),d,z)); p=p[dep>.15]; print(d,z,np.round([np.hypot(*(p-A(q)).T).min() for q in pts],0))
