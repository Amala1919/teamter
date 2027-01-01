"""The fork of the two tunnels as measured in a photograph (match/p07*.py -> fork.json). It has its own frame: eye of that photograph over the origin, x right, y towards the tunnels, z up from the paving there.
W = that frame in the world (4x4); G(x, y) = finished height in the frame; way('LEFT'|'RIGHT') = the walked lines seen from the frame."""
import os,json,math,numpy as np
H_=os.path.dirname(os.path.abspath(__file__)); J=json.load(open(H_+'/fork.json')); X0,Y0,AN=J['pose']; Z0=J['z0']; C_,S_=math.cos(AN),math.sin(AN); W=np.array([[C_,-S_,0,X0],[S_,C_,0,Y0],[0,0,1,Z0],[0,0,0,1.]]); TILT=J['tilt']
END=dict(LEFT=13.,RIGHT=42.)      # so far up the heights of the photograph hold; then they run over into the survey
OWN=dict(LEFT=16.,RIGHT=30.)      # so far up paving and torii are built by stone/fork.py and torii/fork.py
def to_world(P): P=np.asarray(P,float); return np.stack([X0+C_*P[...,0]-S_*P[...,1],Y0+S_*P[...,0]+C_*P[...,1]],-1)
def to_frame(Q): d=np.asarray(Q,float)[...,:2]-(X0,Y0); return np.stack([C_*d[...,0]+S_*d[...,1],-S_*d[...,0]+C_*d[...,1]],-1)
plane=lambda x,y:TILT[0]*np.asarray(x,float)+TILT[1]*(np.asarray(y,float)-3.)+TILT[2]
soft=lambda t:(lambda u:u*u*(3-2*u))(np.clip(t,0,1))
class Way:
    """S metres along, h heading (0 = into the picture, + = to the left)"""
    def __init__(s,S,X,Y,Z): s.S,s.X,s.Y,s.Z=map(np.asarray,(S,X,Y,Z)); d=np.stack([np.gradient(s.X,s.S),np.gradient(s.Y,s.S)],-1); s.h=np.unwrap(np.arctan2(-d[:,0],d[:,1]))
    def at(s,q,d=0.,z=0.): q=np.asarray(q,float); f=lambda a:np.interp(q,s.S,a); h=f(s.h); return np.stack([f(s.X)-d*np.cos(h),f(s.Y)-d*np.sin(h),f(s.Z)+z],-1)
RUN=5.      # metres over which the heights run over into the survey
REACH=max(END.values())+RUN+15.      # both ways are known so far up; beyond it nothing may be laid over the ground
F_=H_+'/fork_ground.json'; _v={}
def survey():
    """heights of the survey along both ways (world), as ground.py found them before the fork was laid in. Never taken from out/ground.npz: that already contains the fork"""
    if not _v: _v.update(json.load(open(F_)))
    return _v
def set_survey(prof):
    """called by ground.py with the beds of both ways just made from the survey: {name: (s, height)}"""
    s=np.arange(0,REACH+.1,.25).round(2); v=dict(s=s.tolist(),**{n:np.interp(s,*prof[n]).round(4).tolist() for n in ('LEFT','RIGHT')}); _v.clear(); _v.update(v); _w.clear(); t=json.dumps(v)
    if not os.path.exists(F_) or open(F_).read()!=t: open(F_,'w').write(t)
_w={}
def way(n,reach=REACH):      # must reach past END+RUN+2 of both ways, or the last height is laid over all the rest
    if n not in _w:
        import plan; l=getattr(plan,n); s=np.arange(-1.2,reach,.05); p=l.p[0]; t=l.dir[0]; q=np.where(s[:,None]<0,p+t*s[:,None],l.at(np.maximum(s,0))[0]); f=to_frame(q); z=np.interp(s,J[n+'_s'],J[n+'_z']); e=END[n]
        g=np.interp(s,survey()['s'],survey()[n])-Z0; k=np.abs(s-e).argmin(); z=np.where(s<=e,z,g+(z[k]-g[k])*(1-soft((s-e)/RUN))); _w[n]=Way(s,*f.T,z)
    return _w[n]
def near(Y,x,y):
    """nearest place on a way: s, distance to the left, height there"""
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float)); k=slice(None,None,4); S=Y.S[k]; d=(x[...,None]-Y.X[k])**2+(y[...,None]-Y.Y[k])**2; d=np.where(S<0,1e9,d); i=d.argmin(-1); h=Y.h[k][i]; dx,dy=x-Y.X[k][i],y-Y.Y[k][i]; return S[i],-(dx*np.cos(h)+dy*np.sin(h)),Y.Z[k][i]
def G(x,y,side=True):
    """height of the finished ground in the frame: the plane of the front, the two ways, between them a smooth passage"""
    sl,dl,zl=near(way('LEFT'),x,y); sr,dr,zr=near(way('RIGHT'),x,y); b=soft(.5+(np.abs(dl)-np.abs(dr))/2.2); z=zl*(1-b)+zr*b; f=soft(np.where(b<.5,sl,sr)/.5); z=plane(x,y)*(1-f)+z*f
    if side: o=np.maximum(np.where(b<.5,dl,-dr)-1.35,0); z=z+.10*o*f+.012*o
    return z
def into_grid(Z,K,X,Y):
    """called by ground.py: lays the measured heights into the common ground"""
    q=to_frame(np.stack([X,Y],-1)); m=(q[...,1]>-6)&(q[...,1]<62)&(np.abs(q[...,0])<34); x,y=q[m].T; L,R=way('LEFT'),way('RIGHT'); sl,dl,_=near(L,x,y); sr,dr,_=near(R,x,y)
    tl,tr=soft((sl-END['LEFT'])/2.),soft((sr-END['RIGHT'])/2.)      # further up as narrow as the beds of ground.py
    wl=(1-soft((np.abs(dl)-1.5+.45*tl)/(1.6-.7*tl)))*(1-soft((sl-END['LEFT']-RUN)/2.))*(sl>.05); wr=(1-soft((np.abs(dr)-1.5+.45*tr)/(1.6-.7*tr)))*(1-soft((sr-END['RIGHT']-RUN)/2.))*(sr>.05); wf=(1-soft((np.abs(x)-2.5)/1.6))*soft((y+4.5)/4.)*(y<4.6); w=np.maximum(np.maximum(wl,wr),wf); Z[m]=Z[m]*(1-w)+(G(x,y,False)+Z0)*w
    from shapely import contains_xy,Polygon
    pv=contains_xy(Polygon(to_world(np.array(J['paved']))),X,Y); K[pv]=1; k=~pv[m]; q=Z[m]; q[k]-=.035*(wf*(np.maximum(wl,wr)<.5))[k]; Z[m]=q      # the soil lies a little lower than the slabs
