"""Shared helpers of the approach: the front frame, walls of dressed and of rough stones, bent meshes, many copies. Front frame: x = to the right for somebody who arrives (= -v), y = forwards (= u), z = height above sea level - BASE"""
import sys,os; HERE_=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[p for p in (HERE_,os.path.dirname(HERE_),os.path.dirname(HERE_)+'/stone',os.path.dirname(HERE_)+'/site') if p not in sys.path]
from slabs import *; from plan import *
from shapely.geometry import Polygon,Point,LineString,box as rect
from shapely import affinity
from shapely.ops import unary_union
BASE=37.30; RNG=np.random.default_rng; I4=np.eye(4)
FRONT=place((*hall(0,0),BASE),YAW)
def gz(u,v): return float(ground([hall(u,v)])[0])
def wallframe(o,d): d=unit(A(*d,0.)); return frame(o,d,(0,0,1),np.cross(d,A(0,0,1)))      # local x along the wall (to the right as seen from outside), y up, z outwards
def upright(o=(0,0,0),M=None): Q=frame(o,(1,0,0),(0,0,1),(0,-1,0)); return Q if M is None else M@Q      # polygon x -> x, polygon y -> up, thickness towards -y
def mend(m,name=''):
    """tiny faces at knocked-off corners whose rounded normals point past them get the normal of the face itself (winding stays as built)"""
    k=0; ar=0.
    for B in m.b.values():
        if not B['n']: continue
        p=np.concatenate(B['pos']).astype(float); n=np.concatenate(B['nrm']); T=np.concatenate(B['tri']); f=np.cross(p[T[:,1]]-p[T[:,0]],p[T[:,2]]-p[T[:,0]]); l=np.linalg.norm(f,axis=1); bad=(f*n[T].mean(1)).sum(1)<0; small=l<=1e-10; w=bad&~small
        if not w.any(): B['tri']=[T[~small]] if small.any() else B['tri']; continue
        I=T[w].ravel(); o=len(p); ar=ar+l[w].sum()/2*1e4; T[w]=np.arange(len(I)).reshape(-1,3)+o; k+=int(w.sum())
        for q in m.COLS: B[q].append(np.concatenate(B[q])[I] if q!='nrm' else np.repeat(f[w]/l[w][:,None],3,0).astype('f4'))
        B['n'].append(len(I)); B['tri']=[T[~small]]
    if k: print(name,'mended',k,'faces, %.0f cm2'%ar)
    return m
def done(name,m,**k): mend(m,name); bad=check(m,name); save('approach/'+name,m,**k); return bad
def warp(m,f,eps=1e-3):
    """bend a whole mesh: positions through f, normals through its local stretch"""
    for B in m.b.values():
        for i,(p,n) in enumerate(zip(B['pos'],B['nrm'])):
            p=p.astype(float); n=n.astype(float); q=f(p); J=np.stack([(f(p+eps*np.eye(3)[k])-q)/eps for k in range(3)],-1); N=np.einsum('nij,ni->nj',np.linalg.inv(J),n); B['pos'][i]=q.astype('f4'); B['nrm'][i]=unit(N).astype('f4')
    return m
def many(m,part,Ms,tint=None):
    """the same piece at many places (4x4 each), in one go"""
    Ms=np.asarray(Ms,float).reshape(-1,4,4)
    if not len(Ms): return
    for b,B in part.arrays().items():
        n,k=len(B['pos']),len(Ms); R,T=Ms[:,:3,:3],Ms[:,:3,3]; P=np.einsum('kij,nj->kni',R,B['pos'])+T[:,None]; N=unit(np.einsum('kji,nj->kni',np.linalg.inv(R),B['nrm'])); neg=np.linalg.det(R)<0; tri=B['tri'][None]+np.arange(k)[:,None,None]*n; tri[neg]=tri[neg][:,:,::-1]; ti=np.broadcast_to(B['tint'],(k,n,3))*(1. if tint is None else np.asarray(tint,float).reshape(-1,1,3))
        C=m.b.setdefault(b,{q:[] for q in [*m.COLS,'tri','n']}); off=sum(C['n']); C['n'].append(n*k); mt=np.array([m._m(x) for x in part.names]+[0])[B['mat']]
        for q,v in dict(pos=P,nrm=N,uv=np.broadcast_to(B['uv'],(k,n,2)),tint=ti,glow=np.broadcast_to(B['glow'],(k,n,1)),size=np.broadcast_to(B['size'],(k,n,2)),mat=np.broadcast_to(mt,(k,n,1))).items(): C[q].append(v.reshape(-1,v.shape[-1]).astype(m.COLS[q][1]))
        C['tri'].append(tri.reshape(-1,3)+off)
def flatquad(m,P,mat,uv=None,**k):
    """four corners counter-clockwise from the visible side, uv in metres"""
    P=np.asarray(P,float); m.quad('solid',P,mat,uv=uv,**k)
def backing(m,M,x0,x1,z0,z1,depth,seed=0,green=.45,top=None,step=.12):
    """what one sees in the joints: dark earth, and moss in clouds. top(x) = upper limit"""
    nx,nz=max(1,int((x1-x0)/step)),max(1,int((z1-z0)/step)); R=RNG(seed); from scipy.ndimage import gaussian_filter as G; n=G(R.normal(0,1,(nz+8,nx+8)),1.6)[4:-4,4:-4]; n/=max(n.std(),1e-9); X=np.linspace(x0,x1,nx+1); Z=np.linspace(z0,z1,nz+1); q=Mesh()
    P=np.stack([np.broadcast_to(X,(nz+1,nx+1)),np.broadcast_to(Z[:,None],(nz+1,nx+1)),np.full((nz+1,nx+1),-depth)],-1).copy()
    if top is not None: P[...,1]=np.minimum(P[...,1],top(P[...,0]))
    T=grid_tri(nz+1,nx+1); g=np.tile((n+np.linspace(.5,-.3,nz)[:,None]>np.quantile(n,1-green)).ravel(),2); f=np.cross(P.reshape(-1,3)[T[:,1]]-P.reshape(-1,3)[T[:,0]],P.reshape(-1,3)[T[:,2]]-P.reshape(-1,3)[T[:,0]]); ok=f[:,2]>1e-9
    for w,mat,t in ((g&ok,'moss',(.8,.85,.8)),(~g&ok,'soil',(.55,.52,.5))):
        if w.any(): q.add('solid',P.reshape(-1,3),T[w],P.reshape(-1,3)[:,:2],mat,nrm=(0,0,1),tint=t)
    m.join(q,M)
SPOTS=[]      # places in the joints where moss cushions may grow: 4x4, z out of the wall, x along the joint
def spots(M,pts,R,share):
    for x,y in pts:
        if R.random()<share: SPOTS.append((M@frame((x,y,-.012),(1,0,0),(0,1,0),(0,0,1))).round(4).tolist())
def ashlar(m,M,L,H,seed=0,mat='granite_old',course=(.24,.34),length=(.45,1.05),x0=0.,top=None,joint=.011,round_=.013,bump=.004,tint=(.80,1.10),green=.5,both=.0,moss=(.4,2.6)):
    """wall of dressed stones in courses on the plane M (x along, y up, z outwards): L long, H high; top(x) = sloping upper limit; `both` = share of stones that reach through two courses"""
    R=RNG(seed); Q=[]; hs=[0.]
    while hs[-1]<H-.02: h=R.uniform(*course); hs.append(H if H-hs[-1]-h<course[0]*.6 else hs[-1]+h)
    taken=[]
    for i,(a,b) in enumerate(zip(hs[:-1],hs[1:])):
        x=x0; xs=[x0]
        while x<L-.02: x+=R.uniform(*length); xs.append(L if L-x<length[0]*.55 else x); x=xs[-1]
        for c,e in zip(xs[:-1],xs[1:]):
            if top is None: Q.append([(c,a),(e,a),(e,b),(c,b)])
            else:
                tc,te=float(top(c)),float(top(e)); k=[(c,min(a,tc)),(e,min(a,te)),(e,min(b,te)),(c,min(b,tc))]
                if k[3][1]-k[0][1]>.05 and k[2][1]-k[1][1]>.05: Q.append(k)
                elif max(k[3][1]-k[0][1],k[2][1]-k[1][1])>.05:      # the slope cuts the stone: a shorter one
                    f=np.linspace(c,e,40); ok=[t for t in f if float(top(t))-a>.055]
                    if len(ok)>4: c2,e2=ok[0],ok[-1]; Q.append([(c2,a),(e2,a),(e2,min(b,float(top(e2)))),(c2,min(b,float(top(c2))))])
    Q=np.array(Q,float); q=Mesh(); slabs(q,Q,np.zeros((len(Q),4)),mat,joint=joint,round_=round_,deep=.09,bump=bump,step=.005,tilt=.006,seed=seed,tint=tint,moss=moss,corner=.018,hue=.018); m.join(q,M); backing(m,M,x0,L,0,H,.020,seed,green,top); spots(M,[(R.uniform(*sorted(q_[:2,0])),q_[0,1]) for q_ in Q]+[tuple(q_[0]) for q_ in Q],R,.16*green); return Q
def coping(m,M,L,seed=0,w=.38,t=.15,x0=0.,length=(.9,1.5),out=.05,mat='granite_old',tint=(.95,1.22)):
    """cover stones on a wall: M as for the wall, its y = height of the underside; they stand out by `out` and reach w back"""
    R=RNG(seed+77); xs=[x0]
    while xs[-1]<L-.02: x=xs[-1]+R.uniform(*length); xs.append(L if L-x<length[0]*.6 else x)
    Q=np.array([[(a,-out),(b,-out),(b,w-out),(a,w-out)] for a,b in zip(xs[:-1],xs[1:])]); q=Mesh(); slabs(q,Q,np.full((len(Q),4),t),mat,joint=.008,round_=.014,deep=t-.004,bump=.0022,step=.002,tilt=.002,seed=seed,tint=tint,moss=(.8,2.6)); m.join(q,M@frame((0,0,0),(1,0,0),(0,0,-1),(0,1,0)))
def rubble(m,M,L,H,size=.42,seed=0,mat='granite_old',puff=.055,joint=.016,tint=(.72,1.15),top=None,x0=0.,green=.5,flat=1.5,nb=26,y0=0.,rings=(0.,.35,.62,.82,.94,1.,1.)):
    """wall of rough stones of all shapes (cells of scattered points, corners rounded, faces swollen)"""
    import shapely; R=RNG(seed); W=(L-x0); nx,ny=max(1,int(W/(size*flat))),max(1,int((H-y0)/size)); gx,gy=np.meshgrid(np.arange(-1,nx+1),np.arange(-1,ny+1)); p=np.stack([(gx+.5*(gy%2)+.25+R.uniform(-.32,.32,gx.shape))*W/nx+x0,(gy+.5+R.uniform(-.30,.30,gx.shape))*(H-y0)/ny+y0],-1).reshape(-1,2); S=A(1/flat,1.)
    cells=shapely.voronoi_polygons(shapely.MultiPoint(p*S),extend_to=rect(x0/flat-1,y0-1,L/flat+1,H+1)).geoms; B=rect(x0,y0,L,H) if top is None else Polygon([(x0,y0),(L,y0)]+[(t,max(float(top(t)),y0+.001)) for t in np.linspace(L,x0,60)]); P=[]; k=[]
    for c in cells:
        g=affinity.scale(c,flat,1,origin=(0,0)).intersection(B).buffer(-joint/2-.03).buffer(.03-.002,4); g=max(getattr(g,'geoms',[g]),key=lambda h:h.area)
        if g.area<.004: continue
        g=shapely.geometry.polygon.orient(g); l=g.exterior.length; s0=R.uniform(0,l); P.append([g.exterior.interpolate((s0+l*i/nb)%l).coords[0] for i in range(nb)]); k.append(math.sqrt(g.area))
    P=np.array(P); k=np.array(k); n=len(P); ctr=P.mean(1,keepdims=True); rg=np.array(rings); nr=len(rg); w1=_wave(R,n); w2=_wave(R,n,6,(5.,18.)); X=ctr[:,None]+(P-ctr)[:,None]*rg[None,:,None,None]; x=X.reshape(n,-1,2)
    swell=np.repeat((1-np.clip(rg,0,1)**2.6)[None,:,None],nb,2).reshape(1,-1); pf=puff*np.clip(k/size,.5,1.5)[:,None]*R.uniform(.5,1.3,(n,1)); z=swell*pf+(w1(x[...,0],x[...,1])*.35+w2(x[...,0],x[...,1])*.11)*pf*(swell>0)+R.normal(0,.008,(n,1))+.012; z=z.reshape(n,nr,nb); z[:,-1]=-.09; z[:,-2]=np.minimum(z[:,-2],z[:,-3]-.012); G=np.concatenate([X,z[...,None]],-1); G=np.concatenate([G,G[:,:,:1]],2)
    G[:,0]=G[:,0].mean(1,keepdims=True); du=np.concatenate([G[:,:,1:2]-G[:,:,-2:-1],G[:,:,2:]-G[:,:,:-2],G[:,:,1:2]-G[:,:,-2:-1]],2); dv=np.gradient(G,axis=1); N=unit(np.cross(dv,du)); N[:,0]=(0,0,1); T=grid_tri(nr,nb+1)[:,::-1]; T=T[nb*0:]; T=np.concatenate([T+i*nr*(nb+1) for i in range(n)]); V=G.reshape(-1,3); N=N.reshape(-1,3); f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); ok=np.linalg.norm(f,axis=1)>1e-10; T,f=T[ok],f[ok]; bad=(f*N[T].mean(1)).sum(1)<0; T[bad]=T[bad][:,::-1]
    uv=(G[...,:2]+R.uniform(0,9,(n,1,1,2))+np.where(np.arange(nr)[None,:,None,None]==nr-1,.09,0)).reshape(-1,2); tt=R.uniform(*tint,(n,1,1))*(1+R.normal(0,.025,(n,1,3)))*np.ones((n,nr*(nb+1),3)); mo=np.broadcast_to(np.repeat(np.interp(rg,[0,1],[.6,2.8])[None,:,None],nb+1,2),(n,nr,nb+1)).reshape(-1); q=Mesh(); q.add('solid',V,T,uv,mat,nrm=N,tint=tt.reshape(-1,3),size=np.c_[mo,np.ones(len(mo))]); m.join(q,M); backing(m,M,x0,L,y0,H,.035,seed,green,top); spots(M,P[:,::9].reshape(-1,2),R,.12*green)
from slabs import _wave
def drape(m,f,x,y,mat,tint=(1,1,1),uvs=1.,**k):
    """soft ground: heights f(X, Y) over a grid of the frame, looking up"""
    X,Y=np.meshgrid(x,y); Z=f(X,Y); P=np.stack([X,Y,Z],-1); N=unit(np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0))); t=tint(X,Y).reshape(-1,3) if callable(tint) else tint; m.add('solid',P.reshape(-1,3),grid_tri(len(y),len(x)),np.stack([X,Y],-1).reshape(-1,2)*uvs,mat,nrm=N.reshape(-1,3),tint=t,**k)
