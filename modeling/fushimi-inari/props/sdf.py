"""Sculpting with distance fields: shapes as functions of points (n,3) -> distance, smooth unions, one mesh out of it with normals of the field."""
from pc import *
def L(v): return np.sqrt((v*v).sum(-1))
_vn={}
def vn(p,seed,L_):
    """even noise without a direction: random values on a lattice, cubic between; about unit size"""
    from scipy.ndimage import map_coordinates,spline_filter
    if seed not in _vn: g=np.random.default_rng(seed).normal(0,1,(24,24,24)); _vn[seed]=spline_filter(g,mode='grid-wrap').astype('f4')
    q=np.asarray(p)/L_; c,s_=np.cos(.7),np.sin(.7); q=np.stack([q[:,0]*c-q[:,1]*s_,(q[:,0]*s_+q[:,1]*c)*c-q[:,2]*s_,(q[:,0]*s_+q[:,1]*c)*s_+q[:,2]*c]); return map_coordinates(_vn[seed],q,order=3,mode='grid-wrap',prefilter=False)*1.35
def sphere(p,c,r): return L(p-A(*c))-r
def ell(p,c,r,R=None):
    """ellipsoid: middle c, half axes r, R = 3x3 with the axes as columns (bound near the truth)"""
    q=p-A(*c); q=q@R if R is not None else q; r=A(*r); k0=L(q/r); k1=L(q/(r*r)); return np.where(k0<1e-6,-r.min(),k0*(k0-1)/np.maximum(k1,1e-9))
def cap(p,a,b,ra,rb=None,flat=None):
    """limb between a and b with radii ra, rb. flat=(direction, factor): oval section, squeezed along a direction"""
    a,b=A(*a),A(*b); rb=ra if rb is None else rb; q=p-a; d=b-a
    if flat: n,f=unit(A(*flat[0])),flat[1]; s=(q@n); q=q+np.outer(s*(1/f-1),n); d=d+n*(d@n)*(1/f-1)
    t=np.clip(q@d/(d@d),0,1); return L(q-t[:,None]*d)-(ra+(rb-ra)*t)
def path(p,pts,r,k=0.,flat=None):
    """limb along many points, radii per point"""
    d=None
    for i in range(len(pts)-1): e=cap(p,pts[i],pts[i+1],r[i],r[i+1],flat); d=e if d is None else (smin(d,e,k) if k else np.minimum(d,e))
    return d
def curve(pts,n=24):
    """smooth line (Catmull) through points of any dimension"""
    from scipy.interpolate import PchipInterpolator; pts=np.asarray(pts,float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts[:,:3],axis=0),axis=1))]; from scipy.interpolate import CubicSpline; u=np.linspace(0,t[-1],n); q=CubicSpline(t,pts[:,:3])(u); return np.c_[q,PchipInterpolator(t,pts[:,3:])(u)] if pts.shape[1]>3 else q
def smin(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*h*k/6
def smax(a,b,k): return -smin(-a,-b,k)
def cut(a,b,k): return smax(a,-b,k)      # take b away from a
def groove(d,g,depth,w):
    """press a line into the surface: g = distance from the line (or sheet), depth, half width"""
    return d+depth*np.exp(-(g/w)**2)
def rbox(p,lo,hi,r): lo,hi=A(*lo),A(*hi); q=np.abs(p-(lo+hi)/2)-(hi-lo)/2+r; return L(np.maximum(q,0))+np.minimum(q.max(-1),0)-r
def poly(p2,n,apo,r=0.):
    """regular n-sided prism section, apothem apo, one flat side towards -y; r rounds the corners"""
    a=np.arctan2(p2[:,0],-p2[:,1]); s=2*np.pi/n; b=(a+s/2)%s-s/2; R0=np.hypot(p2[:,0],p2[:,1]); x,y=R0*np.cos(b)-(apo-r),R0*np.sin(b); half=(apo-r)*np.tan(s/2); return np.where((x>0)&(np.abs(y)>half),np.hypot(x,np.abs(y)-half),x)-r
class Limb:
    """limb along a smooth line with changing thickness: points (x, y, z, r); squeeze = (direction, factor) for an oval section. Nearest point found exactly, so no facets show"""
    def __init__(s,pts,squeeze=None,ends=True):
        from scipy.interpolate import CubicSpline,PchipInterpolator; from scipy.spatial import cKDTree
        P=np.array(pts,float); s.sq=None
        if squeeze: s.sq=(unit(A(*squeeze[0])),squeeze[1]); n,f=s.sq; P[:,:3]+=np.outer(P[:,:3]@n*(1/f-1),n)
        t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:3],axis=0),axis=1))]; s.len=t[-1]; t/=t[-1]; s.c=CubicSpline(t,P[:,:3]); s.r=PchipInterpolator(t,P[:,3]); s.u=np.linspace(0,1,300); s.k=cKDTree(s.c(s.u))
    def __call__(s,p,full=False):
        if s.sq: n,f=s.sq; p=p+np.outer(p@n*(1/f-1),n)
        _,i=s.k.query(p); t=s.u[i]
        for _ in range(2): e=p-s.c(t); v=s.c(t,1); t=np.clip(t+(e*v).sum(1)/((v*v).sum(1)-(e*s.c(t,2)).sum(1)).clip(s.len**2*.3),0,1)
        e=p-s.c(t); d=(L(e)-s.r(t))*(1. if not s.sq else .5+.5*min(s.sq[1],1)); return (d,t,e,unit(s.c(t,1))) if full else d
def mesh(f,lo,hi,h,target=None,refine=2,mask=None,top=8):
    """surface f=0 inside lo..hi with cell h: a coarse look first, then finer and finer, only near the surface. mask(y, z) False = leave out. Returns points, triangles, normals"""
    from skimage.measure import marching_cubes; import fast_simplification as fs
    lo,hi=A(*lo),A(*hi); n=np.ceil((hi-lo)/(h*top)).astype(int)+1; H=h*top; C=np.stack(np.meshgrid(*[lo[i]+H*np.arange(n[i]) for i in range(3)],indexing='ij'),-1).reshape(-1,3); V=run(f,C).reshape(n).astype('f4')
    while H>h*1.01:
        nr=np.abs(V)<H*1.75; c=np.zeros(np.array(V.shape)-1,bool)
        for a in (0,1):
            for b in (0,1):
                for e in (0,1): c|=nr[a:nr.shape[0]-1+a,b:nr.shape[1]-1+b,e:nr.shape[2]-1+e]
        N=(np.array(V.shape)-1)*2+1; up=lambda q:np.repeat(np.repeat(np.repeat(q,2,0),2,1),2,2); V=up(V)[:N[0],:N[1],:N[2]].copy(); K=np.zeros(N,bool); K[:-1,:-1,:-1]=up(c); H/=2
        for a in range(3): u=[slice(None)]*3; w=[slice(None)]*3; u[a]=slice(1,None); w[a]=slice(None,-1); K[tuple(u)]|=K[tuple(w)].copy()
        V[K]=run(f,np.argwhere(K).astype('i4'),H=H,lo=lo)
    mk=None
    if mask is not None: ay,az=(lo[i]+H*np.arange(V.shape[i]) for i in (1,2)); mk=np.broadcast_to(mask(ay[:,None],az[None]),V.shape).copy()
    v,t,_,_=marching_cubes(V,0.,spacing=(H,)*3,mask=mk); v=v.astype(float)+lo; t=t[:,::-1] if orient(v,t,f)<0 else t
    if target and len(t)>target: v,t=fs.simplify(v.astype('f4'),t.astype('i4'),target_count=int(target),agg=3); v=v.astype(float); t=t.astype(int)
    for _ in range(refine): g=grad(f,v,h*.4); v=v-unit(g)*np.clip(run(f,v)/np.maximum(L(g),.3),-h*.5,h*.5)[:,None]
    g=unit(grad(f,v,h*.5)); e=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); t=t[np.linalg.norm(e,axis=1)>1e-12]; return v,t,g
def orient(v,t,f): i=np.linspace(0,len(t)-1,400).astype(int); q=t[i]; e=np.cross(v[q[:,1]]-v[q[:,0]],v[q[:,2]]-v[q[:,0]]); return ((e*grad(f,v[q].mean(1),1e-3)).sum(1)>0).mean()-.5
def run(f,p,n=150000,H=None,lo=None): return np.concatenate([f(p[i:i+n] if H is None else lo+p[i:i+n]*H).astype('f4') for i in range(0,len(p),n)]) if len(p) else np.zeros(0)
def grad(f,p,e):
    k=A((1,-1,-1),(-1,-1,1),(-1,1,-1),(1,1,1)); return sum(run(f,p+e*q)[:,None]*q for q in k)/(4*e)
def boxuv(m,v,t,n,mat,off=(0,0),**k):
    """picture laid on from six sides, each triangle from the side it faces; neighbours vote so that the borders stay quiet"""
    g=unit(n[t].mean(1)); g=g*A(1,1,1.1); a=np.argmax(np.abs(g),1); s=np.take_along_axis(g,a[:,None],1)[:,0]>0; c=a*2+s
    f=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); w=(f*n[t].mean(1)).sum(1)<0; n=n.copy()
    for i in range(6):
        q=t[c==i]
        if len(q)==0: continue
        u,inv=np.unique(q,return_inverse=True); p=v[u]; x,y,z=p.T; s_=1 if i%2 else -1; uv=[np.c_[s_*y,z],np.c_[-s_*x,z],np.c_[s_*x,y]][i//2]+off; m.add('solid',p,inv.reshape(-1,3),uv,mat,nrm=n[u],**{a_:(b_[u] if isinstance(b_,np.ndarray) and len(b_)==len(v) else b_) for a_,b_ in k.items()})
