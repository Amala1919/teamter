"""Reads camera and course of the way out of a photograph: known are the size of the picture, the lens, the widths of the path (edge +-.555, joints +-.385) and the height of the black feet (.575).
Free: height, side position, direction, tilt and roll of the camera, bends and slope of the way. Everything in metres, camera over s=0 of the way."""
import numpy as np; from scipy.optimize import least_squares; from scipy.interpolate import PchipInterpolator
A=np.array; DS=.05
class Way:
    def __init__(s,kap,slo,knots):      # bends (1/m) and slope at the knots
        s.S=np.arange(-1.5,knots[-1]+DS,DS); k=PchipInterpolator(knots,kap,extrapolate=False)(np.clip(s.S,knots[0],knots[-1])); g=PchipInterpolator(knots,slo)(np.clip(s.S,knots[0],knots[-1])); i0=int(round(1.5/DS)); h=np.cumsum(k)*DS; h-=h[i0]; s.h=h; X=np.cumsum(np.sin(-h))*DS; Y=np.cumsum(np.cos(h))*DS; Z=np.cumsum(g)*DS; s.X=X-X[i0]; s.Y=Y-Y[i0]; s.Z=Z-Z[i0]      # positive bend = to the left
    def at(s,q,d,z=0.):      # d positive = left of the way
        q=np.asarray(q,float); f=lambda a:np.interp(q,s.S,a); h=f(s.h); return np.stack([f(s.X)-d*np.cos(h),f(s.Y)-d*np.sin(h),f(s.Z)+z],-1)
class Cam:
    def __init__(s,h,d,yaw,pitch,roll,F,c): s.h,s.d,s.yaw,s.pitch,s.roll,s.F,s.c=h,d,yaw,pitch,roll,F,c; cy,sy,cp,sp=np.cos(yaw),np.sin(yaw),np.cos(pitch),np.sin(pitch); s.p=A([-d,0,h]); f=A([-sy*cp,cy*cp,sp]); r=A([cy,sy,0.]); u=np.cross(r,f); cr,sr=np.cos(roll),np.sin(roll); s.f,s.r,s.u=f,r*cr+u*sr,u*cr-r*sr
    def see(s,P): v=P-s.p; w=v@s.f; return np.stack([s.c[0]+s.F*(v@s.r)/w,s.c[1]-s.F*(v@s.u)/w],-1),w
    def ground(s,x,y,way,z=0.,far=40.):
        """where the ray through a pixel meets the way at height z: s,d"""
        q=np.arange(.3,min(way.S[-1],far),.02); D=np.linspace(-2.2,2.2,441); S_,D_=np.meshgrid(q,D,indexing='ij'); P,w=s.see(way.at(S_.ravel(),D_.ravel(),z)); e=np.where(w>.1,np.hypot(P[:,0]-x,P[:,1]-y),1e9); i=e.argmin(); return S_.ravel()[i],D_.ravel()[i],e[i]
def solve(obs,size,f35,knots,guess,F_free=.0,bend=.25,verbose=1,smooth=3.,flat=None,posts=(),lean=.018,wpost=2.,shift=0.,free=A([30,30,40,30]),turn=None):
    """obs: list of (d, z, [(x,y)..], weight) lines along the way"""
    W,H=size; F0=f35/36*W; c=(W/2,H/2); n=len(knots); q=np.arange(.25,knots[-1],.05)
    def parts(v): h,d,yaw,pi,ro,lf=v[:6]; return Cam(h,d,yaw,pi,ro,F0*np.exp(lf),(c[0],c[1]+100*v[-1])),Way(v[6:6+n],v[6+n:6+2*n],knots)
    def res(v):
        C,Y=parts(v); R=[]
        U=v[-5:-1]
        for d,z,pts,w in obs:
            if z: d,z=d+(U[0] if d>0 else -U[1]),z+(U[2] if z<1 else U[3])
            P,dep=C.see(Y.at(q,d,z)); P=P[dep>.15]; P=P if len(P)>1 else np.array([[-900.,-900.],[-901.,-900.]]); a,b=P[:-1],P[1:]; X=A(pts,float)[:,None]; ab=b-a; t=np.clip(((X-a)*ab).sum(-1)/np.maximum((ab**2).sum(-1),1e-9),0,1); e=np.linalg.norm(X-(a+t[...,None]*ab),axis=-1).min(1); R.append(w*np.minimum(e,200)/3)
        k,g=v[6:6+n],v[6+n:6+2*n]; R+=[[v[-1]*(3. if shift else 1e4)],U*free]; R+=[np.diff(k)*smooth*4,np.diff(g)*40,(g-g.mean())*4,k*.3,[v[5]*40 if F_free==0 else v[5]/F_free,v[4]*30]]; 
        for side,(x1,y1),(x2,y2) in posts:      # upright edges: side +1 left, -1 right, 0 truly vertical; posts lean in
            h=np.interp(1.5,Y.S,Y.h); V=A([np.cos(h)*side*lean,np.sin(h)*side*lean,1.]); dx=C.F*(V@C.r)-(x1-C.c[0])*(V@C.f); dy=-C.F*(V@C.u)-(y1-C.c[1])*(V@C.f); R.append([wpost*(x1+dx/dy*(y2-y1)-x2)/3])
        if turn is not None: R.append([(Y.h[-1]-Y.h[0]-turn)*20])
        if flat is not None: R.append((g-flat)*30)
        return np.concatenate([np.ravel(r) for r in R])
    best=None
    for k0 in (-bend,0,bend):
        v=np.r_[guess,0.,np.full(n,k0*.3),np.zeros(n),np.zeros(5)]; r=least_squares(res,v,loss='soft_l1',max_nfev=400)
        if best is None or r.cost<best.cost: best=r
    C,Y=parts(best.x)
    if verbose:
        print('cost %.2f height %.2f side %.2f yaw %.1f pitch %.1f roll %.1f lens %.1f mm'%(best.cost,C.h,C.d,*np.degrees([C.yaw,C.pitch,C.roll]),C.F/W*36)); print('bends ',np.round(best.x[6:6+n],3),'\nslope ',np.round(best.x[6+n:6+2*n],3),'shift of the horizon %.0f px'%(C.c[1]-H/2))
        U=best.x[-5:-1]; print('posts left %+.3f right %+.3f feet %+.3f beams %+.3f'%tuple(U))
        for d,z,pts,w in obs:
            if z: d,z=d+(U[0] if d>0 else -U[1]),z+(U[2] if z<1 else U[3])
            P,dep=C.see(Y.at(q,d,z)); P=P[dep>.15]; print(d,z,np.round([np.hypot(*(P-A(p)).T).min() for p in pts],1))
    return C,Y
