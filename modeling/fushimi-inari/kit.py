"""Geometry kit: every piece carries uv in metres and its own normals. Local axes are free; move pieces with M (4x4) or Mesh.join."""
from fi import *
def smooth_line(p,crease=42.):
    """normals (left of the direction) at both ends of every part of a line, rounded over at bends below crease degrees"""
    p=np.asarray(p,float); d=unit(np.diff(p,axis=0)); n=np.c_[-d[:,1],d[:,0]]; a,b=n.copy(),n.copy()
    for i in range(len(n)-1):
        if (d[i]*d[i+1]).sum()>np.cos(np.radians(crease)): v=unit(n[i]+n[i+1]); b[i]=a[i+1]=v
    return a,b
def plank_line(g,small=.012):
    """like smooth_line for a closed section of sawn timber: long sides keep their own normal, only the short chamfers turn from one side to the next"""
    d=np.diff(np.asarray(g,float),axis=0); l=np.linalg.norm(d,axis=1); d=unit(d); n=np.c_[-d[:,1],d[:,0]]; a,b=n.copy(),n.copy(); k=len(n)
    for i in np.flatnonzero(l<small): a[i],b[i]=n[i-1],n[(i+1)%k]
    return a,b
def grid_tri(r,c,wrap=False):
    """triangles of a grid with r rows and c columns of points (counter-clockwise when columns run right and rows run up)"""
    j,i=np.meshgrid(np.arange(r-1),np.arange(c-1),indexing='ij'); q=(j*c+i).ravel(); return np.r_[np.c_[q,q+1,q+1+c],np.c_[q,q+1+c,q+c]]
def skin(m,P,mat,uv=None,bucket='solid',smooth=True,flip=False,crease=None,**k):
    """surface through a grid of points P (rows, columns, 3); normals from the grid"""
    P=np.asarray(P,float); r,c=P.shape[:2]; du=np.gradient(P,axis=1); dv=np.gradient(P,axis=0); N=unit(np.cross(du,dv)); T=grid_tri(r,c)
    if uv is None: U=np.hstack([np.zeros((r,1)),np.cumsum(np.linalg.norm(np.diff(P,axis=1),axis=2),1)]); V=np.r_[np.zeros((1,c)),np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=2),0)]; uv=np.stack([U,V],-1)
    if flip: N=-N; T=T[:,::-1]
    m.add(bucket,P.reshape(-1,3),T,np.asarray(uv,float).reshape(-1,2),mat,nrm=N.reshape(-1,3) if smooth else None,**k)
def lathe(m,prof,mat,at=(0,0,0),n=32,M=None,arc=None,crease=42.,**k):
    """turned piece about z: prof=[(radius, z), ...] from the bottom up, outside to the right"""
    p=np.asarray(prof,float); a,b=smooth_line(p,crease); t=np.linspace(*(arc or (0,2*np.pi)),n+1); C,S=np.cos(t),np.sin(t); I=np.arange(n); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; o=n+1; q=Mesh(); R=max(p[:,0].max(),.01)
    for i in range(len(p)-1):
        P=np.r_[np.c_[p[i,0]*C,p[i,0]*S,np.full(o,p[i,1])],np.c_[p[i+1,0]*C,p[i+1,0]*S,np.full(o,p[i+1,1])]]; N=np.r_[np.c_[-a[i,0]*C,-a[i,0]*S,np.full(o,-a[i,1])],np.c_[-b[i,0]*C,-b[i,0]*S,np.full(o,-b[i,1])]]
        T=([np.c_[I,I+1,I+1+o]] if p[i,0]>1e-6 else [])+([np.c_[I,I+1+o,I+o]] if p[i+1,0]>1e-6 else [])
        if T: q.add('solid',P,np.concatenate(T),np.c_[np.tile(t*R,2),np.r_[np.full(o,L[i]),np.full(o,L[i+1])]],mat,nrm=N,**k)
    m.join(q,(np.eye(4) if M is None else M)@place(at))
def tube(m,pts,r,mat,n=24,ends=True,M=None,bucket='solid',**k):
    """round bar along a line of points; r one value or one per point"""
    p=np.asarray(pts,float); d=unit(np.gradient(p,axis=0)) if len(p)>2 else np.repeat(unit(p[1:]-p[:1]),2,0); r=np.broadcast_to(r,len(p)); q=Mesh()
    a=np.zeros_like(d); a[0]=unit(np.cross(d[0],A(1,0,0) if abs(d[0,0])<.8 else A(0,1,0)))
    for i in range(1,len(d)): a[i]=unit(a[i-1]-d[i]*(a[i-1]@d[i]))      # the seam does not twist
    b=np.cross(d,a); t=np.linspace(0,2*np.pi,n+1); N=a[:,None]*np.cos(t)[None,:,None]+b[:,None]*np.sin(t)[None,:,None]; P=p[:,None]+N*r[:,None,None]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; o=n+1; G=N-d[:,None]*np.gradient(r,np.maximum(L,1e-9) if len(L)>1 and L[-1]>0 else 1.)[:,None,None]
    q.add(bucket,P.reshape(-1,3),grid_tri(len(p),o),np.stack([np.broadcast_to(t*r.max(),(len(p),o)),np.broadcast_to(L[:,None],(len(p),o))],-1).reshape(-1,2),mat,nrm=unit(G).reshape(-1,3),**k)
    if ends:
        for e,s in ((0,-1),(-1,1)):
            if r[e]>1e-6: c=P[e][:-1]; u=np.stack([(c-p[e])@a[e],(c-p[e])@b[e]],-1); q.add(bucket,c[::s],[(0,x,x+1) for x in range(1,n-1)],u[::s],mat,nrm=d[e]*s,**k)
    m.join(q,M)
def tris(g):
    """counter-clockwise triangles of a shapely polygon"""
    import shapely; R=[]
    for h in getattr(g,'geoms',[g]):
        if h.geom_type!='Polygon' or h.area<1e-10: continue
        for t in shapely.constrained_delaunay_triangles(h).geoms: q=np.array(t.exterior.coords)[:3]; R.append(q if (q[1,0]-q[0,0])*(q[2,1]-q[0,1])-(q[1,1]-q[0,1])*(q[2,0]-q[0,0])>0 else q[::-1])
    return R
def plate(m,g,t,mat,bev=.004,seg=2,M=None,back=True,uv0=(0,0),**k):
    """a board cut from a polygon g in the x-y plane, thickness t upwards (z 0..t), all edges rounded by bev. Use M to stand it up"""
    from shapely.geometry.polygon import orient
    q=Mesh(); b=min(bev,t*.45)
    for h in getattr(g,'geoms',[g]):
        h=orient(h.simplify(1e-5)); ang=np.linspace(0,np.pi/2,seg+1); rows=[(b*(1-np.sin(a)),b*(1-np.cos(a))) for a in ang] if b>0 else [(0,0)]      # (inset, height) from the lower face round to the side
        inn=h.buffer(-b,join_style='mitre') if b>0 else h
        for z,fl in ((0,1),(t,0)):
            if fl and not back: continue
            for r in tris(inn): r=r[::-1] if fl else r; q.add('solid',np.c_[r,np.full(3,z)],[(0,1,2)],r+uv0,mat,nrm=(0,0,-1 if fl else 1),**k)
        for ring in (h.exterior,*h.interiors):
            c=np.array(ring.coords)[:-1]; n=len(c); e=unit(np.roll(c,-1,0)-c); nr=np.c_[e[:,1],-e[:,0]]; u=np.r_[0,np.cumsum(np.linalg.norm(np.roll(c,-1,0)-c,axis=1))]
            bis=unit(nr+np.roll(nr,1,0)); ml=1/np.maximum((bis*nr).sum(1),.35); soft=(nr*np.roll(nr,1,0)).sum(1)>np.cos(np.radians(32)); prof=[(i,z,-np.cos(a),np.sin(a)) for (i,z),a in zip(rows,ang if b>0 else [np.pi/2])]; prof=prof+[(i,t-z,-w,s) for i,z,w,s in prof[::-1]]
            for i in range(n):
                j=(i+1)%n; na=bis[i] if soft[i] else nr[i]; nb=bis[j] if soft[j] else nr[i]; P=[];N=[];UV=[]; v=0
                for w,(ins,z,nz,ns) in enumerate(prof):
                    if w: v+=math.hypot(ins-prof[w-1][0],z-prof[w-1][1])
                    for p,m_,no,x in ((c[i],bis[i]*ml[i],na,u[i]),(c[j],bis[j]*ml[j],nb,u[i+1])): P.append((*(p-m_*ins),z)); N.append((*(no*ns),nz)); UV.append((x+uv0[0],v+uv0[1]))
                q.add('solid',P,grid_tri(len(prof),2),UV,mat,nrm=unit(np.array(N)),**k)
    m.join(q,M)
def block(m,lo,hi,mat,bev=.006,seg=2,M=None,skip='',along=False,**k):
    """box with rounded edges; uv runs along the longest side (wood grain = v)"""
    from shapely.geometry import box
    lo,hi=np.asarray(lo,float),np.asarray(hi,float); s=hi-lo; ax=int(np.argmax(s)); o=[a for a in (0,1,2) if a!=ax]; th=o[int(np.argmin(s[o]))]; w=[a for a in o if a!=th][0]      # board: length ax, width w, thickness th
    R=np.zeros((4,4)); R[3,3]=1; R[w,0]=1; R[ax,1]=1; R[th,2]=1; R[:3,3]=lo
    if np.linalg.det(R[:3,:3])<0: R[w,0]=-1; R[w,3]=hi[w]
    n0=len(m.b['solid']['pos']) if 'solid' in m.b else 0; plate(m,box(0,0,s[w],s[ax]),s[th],mat,bev,seg,R if M is None else M@R,**k)
    if along:      # the narrow sides carry the grain lengthwise as well
        B=m.b['solid']; Ri=np.linalg.inv(R if M is None else M@R)
        for j in range(n0,len(B['pos'])): P=B['pos'][j]@Ri[:3,:3].T+Ri[:3,3]; N=B['nrm'][j]@Ri[:3,:3].T; e=np.abs(N[:,0])>np.abs(N[:,2])+.02; B['uv'][j]=np.where(e[:,None],np.c_[P[:,2]*.5+np.where(P[:,0]>s[w]/2,s[w]-.03,0),P[:,1]],B['uv'][j]).astype('f4')
def turn(ax,deg):
    c,s=np.cos(np.radians(deg)),np.sin(np.radians(deg)); R=np.eye(4); i,j={'x':(1,2),'y':(2,0),'z':(0,1)}[ax]; R[i,i]=R[j,j]=c; R[i,j]=-s; R[j,i]=s; return R
def move(x=0,y=0,z=0,s=1.): M=np.eye(4)*1.; M[:3,:3]*=s; M[:3,3]=(x,y,z); return M
def frame(o,x,y,z): M=np.eye(4); M[:3,0],M[:3,1],M[:3,2],M[:3,3]=x,y,z,o; return M
def sweep(m,prof,pts,up,mat,scale=None,closed=False,caps=True,crease=42.,M=None,**k):
    """profile [(right, up), ...] (counter-clockwise seen against the direction of travel) carried along points; up = one vector or one per point; scale one pair or one per point"""
    p=np.asarray(pts,float); f=np.asarray(prof,float); d=unit(np.gradient(p,axis=0)); u=np.broadcast_to(np.asarray(up,float),p.shape); r=unit(np.cross(d,u)); u=np.cross(r,d); sc=np.ones((len(p),2)) if scale is None else np.broadcast_to(np.asarray(scale,float).reshape(-1,2) if np.ndim(scale) else float(scale),(len(p),2)); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    g=np.r_[f,f[:1]]; a,b=smooth_line(g,crease); a,b=-a,-b; c=np.r_[0,np.cumsum(np.linalg.norm(np.diff(g,axis=0),axis=1))]; q=Mesh()
    if (unit(g[1]-g[0])*unit(g[-1]-g[-2])).sum()>np.cos(np.radians(crease)): w=unit(a[0]+b[-1]); a[0]=b[-1]=w
    for i in range(len(g)-1):
        if np.allclose(g[i],g[i+1]): continue
        P=np.stack([p+r*g[j,0]*sc[:,:1]+u*g[j,1]*sc[:,1:] for j in (i,i+1)],1); N=np.stack([r*w[0]+u*w[1] for w in (a[i],b[i])],1); n=len(p); I=np.arange(n-1); T=np.r_[np.c_[2*I,2*I+1,2*I+3],np.c_[2*I,2*I+3,2*I+2]]; fl=np.cross(P.reshape(-1,3)[T[0,1]]-P.reshape(-1,3)[T[0,0]],P.reshape(-1,3)[T[0,2]]-P.reshape(-1,3)[T[0,0]])@N[0,0]<0
        q.add('solid',P.reshape(-1,3),T[:,::-1] if fl else T,np.stack([np.broadcast_to([c[i],c[i+1]],(n,2)),np.repeat(L[:,None],2,1)],-1).reshape(-1,2),mat,nrm=N.reshape(-1,3),**k)
    if caps:
        from shapely.geometry import Polygon
        for e,s in ((0,-1),(-1,1)):
            for t in tris(Polygon(f)): P=p[e]+r[e]*t[:,:1]*sc[e,0]+u[e]*t[:,1:]*sc[e,1]; w=np.cross(P[1]-P[0],P[2]-P[0])@d[e]*s>0; q.add('solid',P if w else P[::-1],[(0,1,2)],t if w else t[::-1],mat,nrm=d[e]*s,**k)
    m.join(q,M)
def check(m,name=''):
    """faces that look away from their own normals, empty faces, numbers that are none"""
    bad=0; tot=0
    for b,B in m.arrays().items():
        p,T,n=B['pos'].astype(float),B['tri'],B['nrm']; f=np.cross(p[T[:,1]]-p[T[:,0]],p[T[:,2]]-p[T[:,0]]); l=np.linalg.norm(f,axis=1); w=(f*n[T].mean(1)).sum(1)<0; bad+=int((w&(l>1e-10)).sum()); tot+=len(T)
        if not all(np.isfinite(B[k]).all() for k in ('pos','nrm','uv')): print('NOT A NUMBER in',name,b)
    print(name,'triangles',tot,'turned the wrong way',bad,flush=True); return bad
