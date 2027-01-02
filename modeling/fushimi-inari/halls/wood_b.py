"""Helpers of the halls behind the gate: carved reliefs and scrolls, square posts, blinds, paper zigzags, tassels, fences, gable boards, copper roofs."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from wood import *
from scipy.spatial import cKDTree,Delaunay
import shapely
NAVY=dict(mat='cloth_white',tint=(.045,.085,.33)); NAVY2=dict(mat='cloth_white',tint=(.12,.22,.62)); REED=(.86,.60,.30)
sd=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
SIDE=lambda X,Y:[(place((0,-Y,0)),X),(place((X,0,0),math.pi/2),Y),(place((0,Y,0),math.pi),X),(place((-X,0,0),-math.pi/2),Y)]
PLACES_OUTER=[(s*x,-4.50,0.) for s in (-1,1) for x in (3.975,1.525)]+[(s*x,4.50,math.pi) for s in (-1,1) for x in (3.975,1.525)]+[(7.25,y,math.pi/2) for y in (-1.225,1.225)]+[(-7.25,y,-math.pi/2) for y in (-1.225,1.225)]      # twelve hanging lanterns of the outer hall: x, y, turn
PORCH_LAMP=lambda s:(s*3.58,-9.375,2.60)      # paper lanterns in front of the two posts of the porch (middle of the box)
TURN_OUTER=[-32,-24,7,5,4,-6,9,-5,-4,6,35,28]      # the lanterns hang free and have turned a little on their rods (degrees, counter-clockwise)
PLACES_INNER=[(x,y,2.86) for y in (-.6,) for x in (-6.0,-2.5,0,2.5,6.0)]      # gilt lanterns inside the inner hall
PLACES_MAIN=[(s*(.55+1.1*k),-2.62,3.34) for s in (-1,1) for k in range(5)]; PLACES_GON=[(x,-3.50,2.95) for x in (-2.55,-.80,.80,2.55)]
# ---- scrolls and reliefs ---------------------------------------------------------------------------------------------------------
def curl(p,a,side,L,k0,k1,w0,w1=.5,n=40,ball=1.35):
    """a stem that leaves p in direction a (degrees) and rolls up to the side (+1 left): curvature grows from k0 to k1 (1/m). Returns points and half widths"""
    s=np.linspace(0,1,n); th=np.radians(a)+side*L*(k0*s+(k1-k0)*s**3/3); d=np.c_[np.cos(th),np.sin(th)]*L/(n-1); P=np.r_[[p],np.asarray(p)+np.cumsum((d[:-1]+d[1:])/2,0)]; r=w0*(1-(1-w1)*s); r[-5:]=np.maximum(r[-5:],w0*w1*ball*np.array([.9,1.05,1.1,1.05,.9])); return P,r
def leaf(p,a,L,w,bend=0.,n=16):
    s=np.linspace(0,1,n); th=np.radians(a+bend*s); d=np.c_[np.cos(th),np.sin(th)]*L/(n-1); P=np.r_[[p],np.asarray(p)+np.cumsum((d[:-1]+d[1:])/2,0)]; return P,w*np.sin(np.pi*np.minimum(s*.82+.15,1))**.8+.0004
def vine(x0,x1,y0,amp,n,w,a0=0.,seed=1,leaves=True,y1=None,lead=0.,both=False):
    """a running scroll (karakusa) from x0 to x1: a wave with a curl in every bow and lobed leaves. Returns strokes [(points, half width)]"""
    R=np.random.default_rng(seed); t=np.linspace(0,1,60*n); y1=y0 if y1 is None else y1; X=x0+(x1-x0)*t; Y=y0+(y1-y0)*t+amp*np.sin(np.pi*n*t+a0); S=[(np.c_[X,Y],np.full(len(t),w))]; l=abs(x1-x0)/n
    for i in range(n):
        j=int((i+.06-a0/np.pi)%n/n*len(t)) if False else int(np.clip((i+.10)/n,0,.99)*len(t)); q=min(j+1,len(t)-1); a=np.degrees(np.arctan2(Y[q]-Y[q-1],X[q]-X[q-1])); s=-1 if np.cos(a0)*(-1)**i>0 else 1; s=s*(1 if x1>x0 else -1)
        c,r=curl((X[j],Y[j]),a,s,l*1.55,.6/l,13.5/l,w*.95,.62); S.append((c,r))
        if leaves:
            for f,b,g in ((.30,-58,1.),(.52,-62,.85),(.72,-66,.6)):
                k=int(f*len(c)); d=c[min(k+1,len(c)-1)]-c[k-1]; a=np.degrees(np.arctan2(d[1],d[0])); S.append(leaf(c[k],a+s*b,l*.30*g,w*1.25*g,s*50))
            k=min(int((i+.62)/n*len(t)),len(t)-2); a=np.degrees(np.arctan2(Y[k+1]-Y[k],X[k+1]-X[k])); S.append(leaf((X[k],Y[k]),a-s*52,l*.34,w*1.5,-s*45)); S.append(leaf((X[k],Y[k]),a+s*40,l*.22,w*1.1,s*35))
    return S
def volute(c,R,a0,turns,w0,w1,r1=.16,ball=1.5,n=44):
    """spiral stroke round c from radius R (at angle a0, degrees) inwards; turns > 0 = counter-clockwise; ends in a small ball"""
    t=np.linspace(0,1,n); a=np.radians(a0)+2*np.pi*turns*t; r=R*(1-(1-r1)*t**.85); w=w0+(w1-w0)*t; w[-4:]=w1*ball*np.array([.95,1.1,1.1,.95]); return np.c_[c[0]+r*np.cos(a),c[1]+r*np.sin(a)],w
def karakusa(x0,x1,y0,h,n=None,w=.034,lush=1,first=1):
    """running scroll that fills a strip of height h from x0 to x1: a stem in waves, a volute in every bow, fingered leaves where the stem crosses the middle"""
    d=1 if x1>x0 else -1; L=abs(x1-x0); n=n or max(1,int(round(L/(h*.92)))); l=L/n; t=np.linspace(0,1,40*n); A_=.36*h; S=[(np.c_[x0+d*L*t,y0+first*A_*np.sin(np.pi*n*t)],np.full(len(t),w*h))]
    for i in range(n):
        s=first*(1 if i%2==0 else -1); R=min(.40*l,.27*h); c=(x0+d*(i+.52)*l,y0-s*.02*h); S.append(volute(c,R,180 if d>0 else 0,-s*d*1.45,w*h*.95,w*h*.8,ball=1.6)); a0=-s*90
        for k,q in enumerate((-46,-14,18,48) if lush else (0,)): S.append(leaf((c[0]+d*q*.0035*h,c[1]-s*R*.98),a0+s*0+q*(1 if s<0 else -1)*d*-1*(1 if s<0 else 1)*(1 if d>0 else 1)*-1*(-1 if s>0 else 1)*(-1),h*(.20-.02*abs(k-1.5)),h*.034,0,10))
        x=x0+d*(i+1)*l
        if i<n-1 and lush:
            for s2 in (-1,1):
                for q in (-34,0,34): S.append(leaf((x,y0+s2*h*.10),s2*90+q,h*(.24 if q==0 else .18),h*.036,0,10))
    return S
def shape(S,grow=0.):
    """strokes as one polygon"""
    u=[]
    for P,r in S:
        for i in range(len(P)-1):
            a=Point(P[i]).buffer(r[i]+grow,4); b=Point(P[i+1]).buffer(r[i+1]+grow,4); u.append(a.union(b).convex_hull)
    return unary_union(u).simplify(.0006)
def moved(S,dx=0.,dy=0.,s=1.,mirror=False,rot=0.):
    c,q=np.cos(np.radians(rot)),np.sin(np.radians(rot)); return [((P*[(-1 if mirror else 1)*s,s])@np.array([[c,q],[-q,c]])+[dx,dy],r*s) for P,r in S]
class Bump:
    """height of a carved face: round strokes standing on a ground"""
    def __init__(s,S,h=.9,ground=0.,cap=.016):
        P=[];R=[]
        for p,r in S:
            k=3; u=np.linspace(0,len(p)-1,(len(p)-1)*k+1); P.append(np.stack([np.interp(u,np.arange(len(p)),p[:,i]) for i in (0,1)],-1)); R.append(np.interp(u,np.arange(len(p)),r))
        s.P,s.R=np.concatenate(P),np.concatenate(R); s.T=cKDTree(s.P); s.h=h; s.g=ground; s.c=cap
    def __call__(s,q):
        d,i=s.T.query(q,k=min(24,len(s.P))); r=s.R[i]; return s.g+s.h*(np.minimum(r,s.c+.35*np.maximum(r-s.c,0))*np.sqrt(np.maximum(1-(d/np.maximum(r,1e-6))**2,0))).max(1)
def relief(m,g,hf,mat,M=I4,res=.006,rim=.004,z0=0.,**k):
    """a carved plate: outline g (x right, y up), face height hf(points) towards the viewer (-y), cut edge all round"""
    q=Mesh(); N=[]
    for h in getattr(g,'geoms',[g]):
        h=h.buffer(0)
        for h in getattr(h,'geoms',[h]):
            if h.area<4*res*res: continue
            h=h.simplify(res*.12); rings=[np.array(r.segmentize(res*1.25).coords)[:-1] for r in (h.exterior,*h.interiors)]; B=np.concatenate(rings); x0,y0,x1,y1=h.bounds; X,Y=np.meshgrid(np.arange(x0+res*.5,x1,res),np.arange(y0+res*.5,y1,res)); X=X+(np.arange(len(X))%2)[:,None]*res*.5; I=np.c_[X.ravel(),Y.ravel()]; I=I[shapely.contains_xy(h.buffer(-res*.45),I[:,0],I[:,1])]
            P=np.r_[B,I]
            if len(P)<4: continue
            T=Delaunay(P,qhull_options='QJ').simplices; c=P[T].mean(1); T=T[shapely.contains_xy(h,c[:,0],c[:,1])]; a=P[T]; cr=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,1,1]-a[:,0,1])*(a[:,2,0]-a[:,0,0]); T=T[np.abs(cr)>1e-10]; cr=cr[np.abs(cr)>1e-10]; T[cr<0]=T[cr<0][:,::-1]
            f=lambda p:hf(p)+rim; e=res*.35; z=f(P); gx=(f(P+[e,0])-f(P-[e,0]))/(2*e); gy=(f(P+[0,e])-f(P-[0,e]))/(2*e); n=unit(np.c_[-np.clip(gx,-3,3),-np.clip(gy,-3,3),np.ones(len(P))]); q.add('solid',np.c_[P,z+z0],T,P,mat,nrm=n,**k); o=0
            for r in rings:
                L=len(r); i=np.arange(L); j=(i+1)%L; zz=z[o:o+L]; o+=L; A_,B_=r,r[j]; d=unit(B_-A_); nn=np.c_[d[:,1],-d[:,0]]; s=1 if shapely.LinearRing(r).is_ccw==(r is rings[0]) else -1; nn=nn*s; V=np.stack([np.c_[A_,np.full(L,z0)],np.c_[B_,np.full(L,z0)],np.c_[B_,zz[j]+z0],np.c_[A_,zz+z0]],1); t=(np.arange(L)*4)[:,None]; T=np.r_[t+[0,1,2],t+[0,2,3]]; T=T if s>0 else T[:,::-1]; u=np.r_[0,np.cumsum(np.linalg.norm(B_-A_,axis=1))]
                q.add('solid',V.reshape(-1,3),T,np.stack([np.c_[u[:-1],0*u[1:]],np.c_[u[1:],0*u[1:]],np.c_[u[1:],zz[j]],np.c_[u[:-1],zz]],1).reshape(-1,2),mat,nrm=np.repeat(np.c_[nn,np.zeros(L)],4,0),**k)
    m.join(q,M@upright())
def gilt(m,g,S,M=I4,res=.006,h=.9,rim=.005,mat=GILT,edge=.006,**k):
    """gilt fitting: outline g with a raised rim and the scroll S standing on it"""
    b=Bump(S,h); bd=g.boundary
    def hf(p): d=shapely.distance(shapely.points(p),bd); return np.maximum(b(p),edge*.9*np.sqrt(np.maximum(0,1-((d-edge)/edge)**2)))
    relief(m,g,hf,mat,M,res,rim,**k)
def lobed(w,h,n=3,d=.18,ends='both'):
    """long plate whose ends are cut like a cloud (kazari-kanagu): w long, h high"""
    a,b=w/2,h/2; u=[rect(-a+h*.5,-b,a-h*.5,b)]
    for s in (-1,1):
        if ends!='both' and s!=ends: u.append(rect(min(0,s*a),-b,max(0,s*a),b)); continue
        c=s*(a-h*.5); u+=[Point(c,b*.45).buffer(b*.55,10),Point(c,-b*.45).buffer(b*.55,10),Point(c+s*h*.20,0).buffer(b*.50,10),Polygon([(c+s*h*.30,b*.40),(c+s*h*.30,-b*.40),(s*a,0)])]
    return unary_union(u).buffer(.002).buffer(-.002)
def scroll_plate(w,h,ends='both',n=None,seed=1,res=.006,crest=True,mat=GILT):
    """gilt plate with running scroll and a round flower in the middle, towards -y, middle at 0"""
    q=Mesh(); g=lobed(w,h,ends=ends); n=n or max(1,int(round(w*.5/h))); r=h*.36 if crest else 0; S=[]
    for s in (-1,1): S+=karakusa(s*(r+h*.03),s*(w/2-h*.30),0,h*.84,n,.042)
    gilt(q,g,S,res=res,mat=mat)
    if crest: q.join(flower(r,12,mat,r*.24),move(0,-.006,0))
    return q
# ---- timbers ---------------------------------------------------------------------------------------------------------------------
def sqpost(m,x,y,z0,z1,a,ch=.018,mat=RED,M=I4,**k):
    k.setdefault('tint',tone()); sweep(m,section(a,a,ch,-a/2),[(x,y,z0),(x,y,(z0+z1)/2),(x,y,z1)],(0,1,0),mat,M=M,crease=20,**k)
def boat(l,h,flat=.30,end=.42):
    """side view of a boat-shaped bracket (funa-hijiki), middle at 0, underside at 0"""
    t=np.linspace(0,1,12); e=[(l*flat+(l*(1-flat))*np.sin(q*np.pi/2)**1.0,h*end*(1-np.cos(q*np.pi/2))) for q in t]; p=[*e,(l,h)]; return Polygon([(-a,b) for a,b in p[::-1]]+p)
def beam_box(m,x0,x1,y,z0,z1,d,M=I4,mat=RED,b=.006,**k): bar(m,(x0,y,z0),(x1,y,z0),d,z1-z0,mat,b,M=M,**k)
def panel(m,x0,x1,z0,z1,y,M=I4,mat=WHITE,**k): m.join(part(lambda q:q.add('solid',[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[(0,1,2),(0,2,3)],[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],mat,nrm=(0,-1,0),**k)),M)
def giboshi(m,at,r=.085,mat=GILT,s=1.):
    """onion-shaped gilt head of a stair post, with its collar"""
    R=r; lathe(m,[(R*1.02,0),(R*1.06,.010),(R*1.06,.040),(R*1.0,.050),(R*1.0,.115),(R*1.06,.125),(R*1.06,.145),(R*.80,.160),(R*.62,.180),(R*.60,.195),(R*.78,.215),(R*.98,.250),(R*1.04,.285),(R*.95,.325),(R*.72,.360),(R*.42,.388),(R*.20,.405),(R*.10,.425),(0,.440)],mat,at=at,n=40)
def fence(m,L,M,h=1.1,pitch=.125,a=.058,big=.10,every=9,posts=None,mat=RED,base=None,rails=(.20,.80),gaps=(),last=False):
    """low red fence along x from -L to L at y=0: sticks with black caps, two rails through them, a thick post now and then"""
    n=max(1,int(round(2*L/(every*pitch)))); P=np.linspace(-L,L,n+1) if posts is None else np.asarray(posts,float); z0=.10 if base is None else base
    O_=(1.08,1.38,1.38); st=Mesh(); sqpost(st,0,0,z0,h-.06,a,.006,mat,tint=O_); sqpost(st,0,0,h-.066,h,a+.006,.005,'sumi',tint=(1,1,1)); th=Mesh(); sqpost(th,0,0,0 if base is None else base*.6,h-.03,big,.010,mat,tint=O_); sqpost(th,0,0,h-.036,h+.045,big+.008,.010,'sumi',tint=(1,1,1)); X=[]
    for p,q in zip(P[:-1],P[1:]): k=max(1,int(round((q-p)/pitch))-1); X+=list(p+(q-p)*(np.arange(k)+1)/(k+1))
    ok=lambda x:not any(c<x<d for c,d in gaps); R=np.random.default_rng(int(L*100)); many(m,st,[M@move(x,0,R.normal(0,.0025))@turn('y',R.normal(0,.25)) for x in X if ok(x)]); many(m,th,[M@move(x,0,0) for x in (P if last else P[:-1]) if ok(x)])
    for z in rails:
        for p,q in zip(P[:-1],P[1:]):
            if ok((p+q)/2): bar(m,(p,0,h*z),(q,0,h*z),.030,.062,mat,M=M,tint=O_)
def nails(r=.016,mat=GILT): return part(lathe,[(r,0),(r*.9,r*.5),(r*.5,r*.85),(0,r)],mat,n=12)
# ---- cloth, reed, paper ----------------------------------------------------------------------------------------------------------
def blind(w,h,bands=5,band=.25,strip=.052,tassels=2,q=1.,seed=0,roll=True):
    """bamboo blind with dark blue brocade: hangs from z=0 down to -h, middle at x=0, face at y=0 towards -y"""
    m=Mesh(); n=int(h/.0085*q); z=np.linspace(0,-h,2*n+1); X=np.linspace(-w/2,w/2,5); sag=lambda x:-.0*x; P=np.zeros((len(z),5,3)); P[...,0]=X; P[...,2]=z[:,None]; R=np.random.default_rng(seed); P[...,1]=-.0035*(np.arange(len(z))%2)[:,None]-.010*np.sin(np.linspace(0,np.pi,len(z)))[:,None]
    N=np.zeros_like(P); N[...,1]=-1; T=grid_tri(len(z),5); m.add('solid',P.reshape(-1,3),T[:,::-1],np.stack([np.broadcast_to(z[:,None]*1.0,P.shape[:2]),np.broadcast_to(X,P.shape[:2])],-1).reshape(-1,2),'wood_hinoki',tint=REED); m.add('solid',(P+[0,.008,0]).reshape(-1,3),T,np.stack([np.broadcast_to(z[:,None],P.shape[:2]),np.broadcast_to(X,P.shape[:2])],-1).reshape(-1,2),'wood_hinoki',tint=(.72,.50,.26))
    y=lambda z:-.0095-.010*np.sin(np.pi*np.clip(-z/h,0,1))
    def strip_(x0,x1,z0,z1,d=.0,k=14,**kw):
        zz=np.linspace(z1,z0,k); G=np.stack([np.c_[np.full(k,x),y(zz)-d,zz] for x in (x0,x1)],1); skin(m,G,kw['mat'],uv=np.stack([G[...,0],G[...,2]],-1),tint=kw['tint'],flip=False); G2=G.copy(); G2[...,1]+=.024; skin(m,G2,kw['mat'],uv=np.stack([G[...,0],G[...,2]],-1),tint=kw['tint'],flip=True)
    strip_(-w/2,w/2,0,-band,.004,8,**NAVY)
    for z_ in (-.020,-band+.018): strip_(-w/2,w/2,z_+.007,z_-.007,.0115,2,**NAVY2)
    n_=int(round(w/.135)); u_=w/n_; c_=band*.5; mo=Mesh(); k=min(u_*.40,band*.27); flat=lambda q,g,t:[q.add('solid',np.c_[T_[:,0],0*T_[:,0]-.0012,T_[:,1]],[(0,1,2)],T_,'cloth_white',nrm=(0,-1,0),tint=t) for T_ in tris(g)]      # brocade: round flowers in rings, four-petalled stars between them, thin lines
    for g,t in ((Point(0,0).buffer(k,8).difference(Point(0,0).buffer(k*.86,8)),NAVY2['tint']),(unary_union([affinity.rotate(affinity.scale(Point(0,k*.46).buffer(1,3),k*.15,k*.24),30*j,origin=(0,0)) for j in range(0,12,2)]),(.30,.42,.85)),(Point(0,0).buffer(k*.15,6),(.75,.62,.30))): flat(mo,g,t)
    st_=Mesh(); flat(st_,unary_union([affinity.rotate(affinity.scale(Point(0,k*.34).buffer(1,4),k*.12,k*.26),90*j+45,origin=(0,0)) for j in range(4)]),NAVY2['tint'])
    many(m,mo,[move(-w/2+(i+.5)*u_,y(-c_-k)-.0110,-c_)@turn('x',-1.5) for i in range(n_)],tint=(1,1,1)); many(m,st_,[move(-w/2+i*u_,y(-c_+e*band*.24-.02)-.0110,-c_+e*band*.24) for i in range(1,n_) for e in (-1,1)]+[move(-w/2+i*u_,y(-c_-.03)-.0110,-c_) for i in range(1,n_)],tint=(1,1,1))
    xs=[-w/2+strip/2]+list(np.linspace(-w/2,w/2,bands+2)[1:-1])+[w/2-strip/2]
    for x in xs: strip_(x-strip/2,x+strip/2,-band,-h+.002,.003,12,**NAVY); strip_(x-.004,x+.004,-band,-h+.002,.0102,12,**NAVY2)
    dt=part(plate,Point(0,0).buffer(.0125,6),.0016,NAVY2['mat'],0,1,upright(),back=False,tint=(.75,.85,1.0)); many(m,dt,[move(x,y(z_)-.0112,z_) for x in xs for z_ in np.arange(-band-.07,-h+.03,-.115)],tint=(1,1,1))
    for x in np.arange(-w/2+.09,w/2,.16): strip_(x-.0016,x+.0016,-band,-h+.002,.0015,8,mat='cloth_red',tint=(.55,.4,.4))
    tube(m,[(-w/2,.008,-h),(w/2,.008,-h)],.016,'wood_hinoki',12,tint=(.62,.42,.24)); bar(m,(-w/2,.004,0),(w/2,.004,0),.030,.035,'sumi',up=(0,0,1))
    if tassels:      # short ones with a red head close to the edge, black ones lower on a cord
        t,t2=tassel(.20,.034),tassel(.20,.026,top='sumi_old')
        for i in range(tassels):
            x=-w/2+w*(i+.5)/tassels; m.join(t,move(x,-.005,-h-.03)@turn('z',23*i)); m.join(t2,move(x+w*.12*(-1)**i,.02,-h-.36)@turn('z',31*i)); tube(m,[(x+w*.12*(-1)**i,.012,-h+.01),(x+w*.12*(-1)**i,.02,-h-.36)],.0035,'sumi_old',6,ends=False)
    return m
def tassel(h=.24,r=.036,top='cloth_red',low='sumi_old'):
    """silk tassel hanging from z=0: red knot, black fringe"""
    q=Mesh(); lathe(q,[(0,-.004),(r*.50,-.002),(r*.62,.010),(r*.50,.026),(r*.18,.036),(0,.038)],'cloth_white',n=14); lathe(q,[(0,-.055),(r*.5,-.052),(r*.72,-.035),(r*.62,-.018),(r*.30,-.006),(.004,.004),(0,.006)],top,n=14); n=14
    for i in range(n): a=2*np.pi*i/n; c,s=np.cos(a),np.sin(a); tube(q,[(c*r*.40,s*r*.40,-.045),(c*r*.72,s*r*.72,-.11),(c*r*(.82+.10*(i%3)),s*r*(.82+.10*(i%3)),-h+.012*(i%4))],[.0065,.0085,.0078],low,5,tint=(1.3,1.2,1.2))
    lathe(q,[(r*.5,-h+.01),(r*.72,-.11),(r*.45,-.048)],low,n=12); return q
def shide(h=.30,w=.075,n=5,t=.0012,seed=0):
    """folded white paper (shide) hanging from z=0: two zigzag strips that cross each other and leave diamonds open"""
    q=Mesh(); R=np.random.default_rng(seed); d=h/(n+.25); a_=w*.27; b_=w*.235
    for s in (-1,1):
        for i in range(n):
            g=1+.05*i; x0=s*a_*(-1)**i*g; x1=-x0; z0=-i*d; z1=z0-d*1.22; f=s*(-1)**i; y0=-.004-.006*s-.0035*(i%2); y1=y0-.010-.006*R.random()*(1+i*.3); c=.006*f; u=np.linspace(0,1,4); G=np.stack([np.stack([np.array([x0+(x1-x0)*v+e*b_*g,y0+(y1-y0)*v+e*c+.004*np.sin(v*np.pi)*f,z0+(z1-z0)*v]) for e in (-1,1)]) for v in u[::-1]]); skin(q,G,'paper',tint=(1.12,1.13,1.15)); skin(q,G+[0,t,0],'paper',flip=True,tint=(1.05,1.06,1.08))
    tube(q,[(0,-.004,.03),(0,-.006,-.012)],.0025,'paper',5); return q
def rope(m,pts,r,strands=3,twist=8.,mat='rope',n=10,M=None,ends=True,tint=(1,1,1),seg=14):
    """straw rope: strands twisted round the line; r one value or one per point; twist = length of one turn in radii; seg = pieces per turn"""
    p=np.asarray(pts,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; N=max(8,int(L[-1]/(np.mean(r)*twist/seg))); s=np.linspace(0,L[-1],N); P=np.stack([np.interp(s,L,p[:,i]) for i in range(3)],-1); R=np.interp(s,L,np.broadcast_to(r,len(p))); d=unit(np.gradient(P,axis=0)); u=np.cross(d,A(0,1,.001)); u=unit(u); v=np.cross(d,u); ph=np.r_[0,np.cumsum(2*np.pi*np.diff(s)/(R[1:]*twist))]
    for k in range(strands): a=ph+2*np.pi*k/strands; c=.50 if strands==3 else .48; tube(m,P+(u*np.cos(a)[:,None]+v*np.sin(a)[:,None])*(R*c)[:,None],R*.56,mat,n,ends,M,tint=np.array(tint)*(1,.95,1.05)[k%3])
# ---- gable boards ----------------------------------------------------------------------------------------------------------------
def band(curve,a,b):
    """strip between two distances (a<b) below a line of points that runs from left to right"""
    p=np.asarray(curve,float); d=unit(np.gradient(p,axis=0)); n=np.c_[d[:,1],-d[:,0]]; return p+n*a,p+n*b
def board(curve,a,b,clip=None):
    """band as polygon; the two halves of a gable meet in the middle (x=0)"""
    u=[]
    for s in (-1,1):
        c=np.asarray(curve,float); c=c[c[:,0]*s>=-1e-9]; c=c[np.argsort(c[:,0])]; q,r=band(c,a,b); g=Polygon(np.r_[q,r[::-1]]).buffer(0); u.append(g.intersection(rect(0 if s>0 else -99,-99,99 if s>0 else 0,99)))
    g=unary_union(u).buffer(.001).buffer(-.001); return g if clip is None else g.intersection(clip)
def lattice(m,g,pv=.085,bv=.05,ph=.085,bh=.045,mat='sumi',M=I4,back=WHITE,dv=.05,y=0.):
    """black lattice cut to outline g: uprights in front, cross bars behind, a light board at the back"""
    x0,y0,x1,y1=g.bounds
    for x in np.arange(-math.floor(-x0/pv)*pv,x1,pv):
        for h in getattr(k:=g.intersection(rect(x-bv/2,y0-1,x+bv/2,y1+1)),'geoms',[k]):
            if h.geom_type=='Polygon' and h.area>1e-5: plate(m,h,.03,mat,.003,1,M@upright((0,y,0)),back=False,tint=tone())
    for z in np.arange(y0+ph*.6,y1,ph):
        for h in getattr(k:=g.intersection(rect(x0-1,z-bh/2,x1+1,z+bh/2)),'geoms',[k]):
            if h.geom_type=='Polygon' and h.area>1e-5: plate(m,h,.025,mat,.002,1,M@upright((0,y+.026,0)),back=False,tint=tone())
    if back: q=Mesh(); [q.add('solid',np.c_[t,np.zeros(3)],[(0,1,2)],t,back,nrm=(0,0,1)) for t in tris(g)]; m.join(q,M@upright((0,y+.055,0)))
def heart(x,y,r,a=0): return affinity.rotate(unary_union([Point(x-r*.45,y+r*.25).buffer(r*.52,8),Point(x+r*.45,y+r*.25).buffer(r*.52,8),Polygon([(x-r*.95,y+r*.1),(x+r*.95,y+r*.1),(x,y-r)])]),a,origin=(x,y))
def trefoil(x,y,r,a=0): return unary_union([Point(x+r*.62*np.cos(t),y+r*.62*np.sin(t)).buffer(r*.46,9) for t in np.radians([90+a,210+a,330+a])]+[Point(x,y).buffer(r*.22,6)])
def gegyo(s=1.,mat=OLD,res=.010,neck=0.):
    """hanging gable ornament (gegyo): funnel, waist, two lobes that roll inwards, heart-shaped holes, gilt rims and a six-sided gilt boss; hangs from z=0, s = height in metres, neck = how far the funnel goes on above"""
    from scipy.interpolate import splprep,splev
    sp=lambda p,n=40:np.array(splev(np.linspace(0,1,n),splprep(np.array(p,float).T,s=0,k=3)[0])).T
    fu=sp([(.44,.10),(.38,-.03),(.27,-.13),(.18,-.24),(.155,-.36),(.16,-.48)]); lo=sp([(.13,-.42),(.20,-.36),(.32,-.335),(.44,-.41),(.475,-.55),(.42,-.70),(.29,-.82),(.13,-.90),(0,-.98)]); half=Polygon(np.r_[[(0,.10)],fu,[(.13,-.52),(0,-.60)]]).buffer(0).union(Polygon(np.r_[[(0,-.42)],lo]).buffer(0)); P,r=curl((.262,-.20),-118,1,.60,1.0,16,.030,.62,40,1.5); sl=shape([(P,r)]); half=half.difference(sl); G=unary_union([half,mirror_(half)]).buffer(.004).buffer(-.004)
    if neck: G=G.union(rect(-.44,.09,.44,.10+neck/s))
    hol=unary_union([heart(0,-.53,.062,180),heart(.185,-.735,.050,-28),heart(-.185,-.735,.050,28)]); G=G.difference(hol); G=affinity.scale(G,s,s,origin=(0,0)).simplify(.0008); q=Mesh(); plate(q,G,.055*s+.012,mat,.006,1,upright((0,.01,0)),tint=(1.0,.96,.96)); rb=.026*s; rim_=G.difference(G.buffer(-rb)).intersection(rect(-9,-9,9,.09*s)); plate(q,polys(rim_),.0105,GILT,.002,1,upright((0,-.055*s-.0015,0)),back=False); q.join(nail_cover(.066*s),move(0,-.055*s-.003,-.18*s)); return q
def polys(g): return unary_union([h for h in getattr(g,'geoms',[g]) if h.geom_type=='Polygon' and h.area>1e-6])
def mirror_(g): return affinity.scale(g,-1,1,origin=(0,0))
def mouth(w,h,right=1,left=1):
    """outline of a gilt plate whose ends open like a beak with a round hole (the way such plates end on gable boards); 0 = end cut straight"""
    e=[(1,.50),(.965,.38),(.90,.33),(.84,.22),(.78,.20),(.72,.11),(.66,.13),(.62,.05)]; l=[(.62,-.03),(.67,-.05),(.72,.0),(.78,-.06),(.83,-.20),(.88,-.24),(.93,-.36),(.97,-.50)]; k=min(1.,1.5*h/(w/2)); a=w/2; f=lambda p:(a-(1-p[0])*a*k*1.1,p[1]*h); R=[f(p) for p in e]+[f(p) for p in l] if right else [(a,h/2),(a,-h/2)]; L=[f(p) for p in e]+[f(p) for p in l] if left else [(a,h/2),(a,-h/2)]; g=Polygon(R+[(-x,y) for x,y in L[::-1]]).buffer(.0015).buffer(-.0015)
    for s,on in ((1,right),(-1,left)):
        if on: x,y=f((.60,.01)); g=g.difference(Point(s*x,y).buffer(h*.075,10))
    return g
def mouth_plate(w,h,right=1,left=1,crest=True,seed=1,res=.006,r=None,dense_=1.):
    """gilt plate with beak ends, covered all over with a running scroll; flower in the middle"""
    q=Mesh(); g=mouth(w,h,right,left); r=(r or h*.33) if crest else 0; S=[]
    for s in (-1,1): S+=karakusa(s*(r+h*.02),s*(w/2-h*.06),0,h*.94,first=s if seed%2 else 1)
    gilt(q,g,S,res=res,h=1.0,rim=.007)
    if crest: q.join(flower(r,12,GILT,r*.34),move(0,-.010,0))
    return q
def foliage(w,h,r,seed=0):
    """strokes of one leaf piece to the right of a flower of radius r: leaves at the flower, two open curls, fingers at the corners and a tongue between them"""
    u=w-r; x=lambda k:r+u*k; S=[leaf((x(-.10),h*.05),34,u*.52,h*.085,-26),leaf((x(-.10),-h*.05),-34,u*.52,h*.085,26),leaf((x(-.05),0),0,u*.62,h*.07,0),leaf((x(.02),h*.20),62,h*.30,h*.060,-40),leaf((x(.02),-h*.20),-62,h*.30,h*.060,40)]
    for s in (-1,1):
        c=(x(.66),s*h*.225); S.append(volute(c,h*.205,180+s*30,-s*1.15,h*.060,h*.042,.36,1.5,36)); q=np.linspace(0,1,12); S.append((np.c_[x(.05)+(x(.48)-x(.05))*q,s*h*(.05+.07*q**1.5)],h*(.045+.02*np.sin(np.pi*q))))
        for a in (112,80,48,16): S.append(leaf((c[0]+h*.19*np.cos(np.radians(a)),c[1]+s*h*.19*np.sin(np.radians(a))),s*a,h*(.17 if a>100 else .20),h*.042,-s*14,10))
    S+=[leaf((x(.45),0),0,u*.62,h*.055,0)]; return S
def foliage_plate(w,h,r=None,res=.006,seed=0,grow=.006):
    """gilt fitting of two leaf pieces with a flower between them, w long over all; the outline is the foliage itself"""
    q=Mesh(); r=r or h*.37; S=foliage(w/2-r,h,r,seed); S=S+moved(S,mirror=True); g=shape(S,grow).intersection(rect(-w/2,-h*.56,w/2,h*.56)).union(Point(0,0).buffer(r*.8)); gilt(q,g,S,res=res,h=1.15,rim=.006,edge=.003); q.join(flower(r,12,GILT,r*.34),move(0,-.012,0)); return q
def pendant_board(w,h,skew=0.):
    """wide carved board under the curved gable (usagi no ke-toshi): flat ears left and right, scalloped belly, curls, trefoil and hearts cut out; returns outline (y from 0 down)"""
    x=np.linspace(-1,1,241); e=np.abs(x-skew*(1-x*x)*.5); belly=np.clip(1-(e/.72)**2.3,0,1); y=-(.10+.12*np.clip(1-e,0,1)+.78*belly); sc=.055*np.abs(np.sin(np.pi*np.clip(e/.72,0,1)*4.5+.5))**.6*(e<.80); ear=.05*np.sin(np.clip((e-.72)/.28,0,1)*np.pi*2); g=Polygon(np.r_[np.c_[x*w/2,(y-sc+ear)*h],[[w/2,.03],[-w/2,.03]]]).buffer(.004).buffer(-.004); k=h; cx=skew*w*.25; cut=[trefoil(cx,-.50*k,.13*k),heart(cx-.34*k,-.66*k,.075*k,-20),heart(cx+.34*k,-.66*k,.075*k,20)]
    for s in (-1,1): cut+=[shape([curl((cx+s*.24*k,-.20*k),-70 if s>0 else 250,s,.62*k,1.2/k,9/k,.030*k,1.1,30,1.9)]),shape([curl((cx+s*.62*k,-.17*k),-60 if s>0 else 240,s,.50*k,1.5/k,11/k,.022*k,.9,26,1.9)]),shape([curl((cx+s*1.05*k,-.10*k),-60 if s>0 else 240,s,.34*k,2/k,15/k,.018*k,.9,22,1.8)])]
    return g.difference(unary_union(cut)).buffer(0)
class Along:
    """lays flat pieces (x along, z up, face to -y) along a line of points (x, z): bends position and normals"""
    def __init__(s,curve): c=np.asarray(curve,float); c=c[np.argsort(c[:,0])]; s.x,s.z=c.T; s.d=unit(np.gradient(c,axis=0)); s.L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
    def put(s,m,q,t,off,M=I4,y=0.):
        p=Mesh(); p.join(q); l0=np.interp(t,s.x,s.L)
        for B in p.b.values():
            for P,N in zip(B['pos'],B['nrm']):
                l=l0+P[:,0]; e=np.clip(l,0,s.L[-1]); x=np.interp(e,s.L,s.x)+(l-e); z=np.interp(e,s.L,s.z); dx=np.interp(e,s.L,s.d[:,0]); dz=np.interp(e,s.L,s.d[:,1]); o=off-P[:,2]; n0,n2=N[:,0].copy(),N[:,2].copy(); P[:,0]=x+dz*o; P[:,2]=z-dx*o; P[:,1]+=y; N[:,0]=n0*dx-n2*dz; N[:,2]=n0*dz+n2*dx
        m.join(p,M)
    def find(s,x,off):
        """place along the line whose point at distance off stands at x"""
        t=np.linspace(s.x[0],s.x[-1],400); X=np.array([s.at(a,off)[0] for a in t]); return float(t[np.argmin(np.abs(X-x))])
    def at(s,t,off): l=np.interp(t,s.x,s.L); dx,dz=np.interp(l,s.L,s.d[:,0]),np.interp(l,s.L,s.d[:,1]); return np.interp(t,s.x,s.x)+dz*off,np.interp(t,s.x,s.z)-dx*off,math.degrees(math.atan2(dz,dx))
def apex_plate(curve,a,b,leg,M,y,r=.13,res=.007,seed=3):
    """gilt chevron over the top of a gable: covers the boards between the distances a and b below the curve, legs of the given length with beak ends, flower in the crotch"""
    m=Mesh(); g=board(curve,a,b); G=g.intersection(rect(-leg,-99,leg,99)); top=G.bounds[3]; c=Along(curve); S=[]
    for s in (-1,1):      # beak: a wedge cut into the middle of each leg, a hole behind it
        W=[c.at(s*t,o)[:2] for t,o in ((leg*1.7,(a+b)/2-.055),(leg*1.15,(a+b)/2-.045),(leg*.86,(a+b)/2-.012),(leg*.78,(a+b)/2),(leg*.86,(a+b)/2+.014),(leg*1.15,(a+b)/2+.050),(leg*1.7,(a+b)/2+.065))]; G=G.difference(Polygon(W).buffer(.004)); G=G.difference(Point(c.at(s*leg*.74,(a+b)/2)[:2]).buffer(.028,10))
        Lk=leg*1.22
        for P,r_ in karakusa(r*.9,Lk,0,(b-a)*.92,first=1): S.append((np.array([c.at(s*p[0]/1.22,(a+b)/2-p[1])[:2] for p in P]),r_))
    gilt(m,G,S,res=res,h=1.0,rim=.008); z=c.at(0,0)[1]; 
    m.join(flower(r,12,GILT,r*.34),move(0,-.014,G.bounds[3]-r*1.75)); mm_=M@move(0,y,0); M_=Mesh(); M_.join(m,mm_); return M_
def oni(m,M,w=.50,d=.46,h=1.05,mat='sumi_old',tint=(1.1,1.1,1.15),foot=.95,slope=1.15,tubes=3,crest=True,r=.15):
    """end of the ridge: block with a gilt flower, ribbed feet that run down both slopes and roll up, three tubes with gilt ends on top. Drawn as seen from the gable (towards -y), z=0 = top of the bark at the ridge"""
    c=[Polygon([(-w*.52,-.05),(w*.52,-.05),(w*.56,h*.52),(w*.34,h*.72),(-w*.34,h*.72),(-w*.56,h*.52)])]; R=[]
    for s in (-1,1):
        n=7
        for i in range(n): t=i/(n-1); x=w*.50+foot*.62*t**1.15; z=h*.50-(x-w*.50)*slope*1.02-.10*t; R.append(Point(s*x,z).buffer(.085-.012*t,10)); R.append(Polygon([(s*w*.30,z+.07),(s*x,z+.07),(s*x,z-.06),(s*w*.30,z-.06)]) if i<4 else Point(s*(x-.07),z).buffer(.08,8))
        x=w*.50+foot*.66; z=h*.50-(x-w*.50)*slope-.13; R.append(Point(s*(x+.035),z).buffer(.105,14))
    g=unary_union(c+R).buffer(-.004).buffer(.004); plate(m,g,d,mat,.012,2,M@upright((0,d*.5,0)),tint=tint); face=Polygon([(-w*.40,.02),(w*.40,.02),(w*.44,h*.50),(w*.27,h*.66),(-w*.27,h*.66),(-w*.44,h*.50)]); plate(m,face,.03,mat,.01,2,M@upright((0,-d*.5+.005,0)),back=False,tint=tint)
    for s in (-1,1): x=w*.50+foot*.66+.035; z=h*.50-(x-.035-w*.50)*slope-.13; P,r_=curl((s*(x-.02),z+.082),0 if s>0 else 180,-s,.52,9,34,.014,.6,30); gilt_=shape([(P,r_)]); plate(m,gilt_,.018,mat,.005,1,M@upright((0,-d*.5+.002,0)),back=False,tint=tint)
    if crest: m.join(flower(r),M@move(0,-d*.5-.022,h*.36))
    for i,x in enumerate(np.linspace(-1,1,tubes)*w*.34):
        z=h*.72+.075+(.10 if x==0 else 0); tube(m,[(x,d*.9,z+.03),(x,-d*.62,z)],.065,mat,20,M=M,tint=tint); lathe(m,[(.067,0),(.067,.05),(.060,.058),(.045,.058),(.040,.050),(.018,.056),(0,.060)],GILT,M=M@frame((x,-d*.62+.045,z),(1,0,0),(0,0,1),(0,-1,0)),n=24)
# ---- copper ----------------------------------------------------------------------------------------------------------------------
def copper(m,S,u0,u1,v0,v1,h=.35,w=1.2,mat='copper_green',du=.3,step=.009,seam=.007,seed=0,M=None,clip=None,sw=.011,tone_=(1.42,1.27,1.22),fine=None):
    """roof of copper sheets: S(u,v) -> points, v runs up the slope in metres from the eave, u along it. u0,u1: numbers or functions of v. Each course laps over the one below; staggered folded seams"""
    R=np.random.default_rng(seed); q=Mesh(); n=max(1,int(round((v1-v0)/h))); V=np.linspace(v0,v1,n+1); f0=u0 if callable(u0) else (lambda v:u0); f1=u1 if callable(u1) else (lambda v:u1)
    def at(u,v):
        u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); e=.004; p=S(u,v); a=S(u+e,v)-S(u-e,v); b=S(u,v+e)-S(u,v-e); return p,unit(np.cross(a,b))
    for j in range(n):
        va,vb=V[j],V[j+1]; a0,a1=f0((va+vb)/2),f1((va+vb)/2); c=np.arange(math.floor(a0/w)-1,math.ceil(a1/w)+1)*w+(j%2)*w*.5+(.07*w if j%4>1 else 0); c=np.r_[a0,c[(c>a0+.12)&(c<a1-.12)],a1]
        for x0,x1 in zip(c[:-1],c[1:]):
            k=max(2,int(np.ceil((x1-x0)/(du if fine is None or max(abs(x0),abs(x1))<fine else .16)))+1); s=np.linspace(0,1,k); ua,ub=s,s; ga=lambda v:f0(v)+(x0-a0)*1. if x0==a0 else x0; gb=lambda v:f1(v) if x1==a1 else x1; X=np.stack([ga(v)+(gb(v)-ga(v))*s for v in (va,(va+vb)/2,vb)]); Vv=np.stack([np.full(k,v) for v in (va,(va+vb)/2,vb)]); p,nn=at(X,Vv); l=np.array([step+.001,step*.5+.001,.001])[:,None,None]; tn=np.array(tone_)*((1,1,1) if R.random()<.55 else (.90,.93,.93) if R.random()<.6 else (1.09,1.05,1.04)); P=p+nn*l
            q.add('solid',P.reshape(-1,3),grid_tri(3,k),np.stack([X+seed*.3,Vv],-1).reshape(-1,2),mat,nrm=nn.reshape(-1,3),tint=tn)
            lo=p[0]-nn[0]*.001; down=-unit(S(X[0],np.full(k,va+.01))-S(X[0],np.full(k,va))); q.add('solid',np.r_[lo,P[0]],grid_tri(2,k),np.r_[np.c_[X[0],0*X[0]],np.c_[X[0],0*X[0]+step]],mat,nrm=np.r_[down,down],tint=np.array(tone_)*.45)
            if x1!=a1:      # folded seam
                vv=np.array([va,(va+vb)/2,vb]); pc,nc=at(np.full(3,x1),vv); t=unit(S(np.full(3,x1+.01),vv)-pc); L=[pc-t*sw+nc*.002,pc-t*sw*.7+nc*(l[:,0]+seam),pc+t*sw*.7+nc*(l[:,0]+seam),pc+t*sw+nc*.002]; G=np.stack(L,1); NN=np.stack([unit(-t*.9+nc*.5),unit(nc-t*.35),unit(nc+t*.35),unit(t*.9+nc*.5)],1); q.add('solid',G.reshape(-1,3),grid_tri(3,4),np.stack([np.tile([0,.01,.02,.03],(3,1))+x1,np.tile(vv[:,None],(1,4))],-1).reshape(-1,2),mat,nrm=NN.reshape(-1,3),tint=tn)
    m.join(q,M)
# ---- roofs of copper: edges, curved gable --------------------------------------------------------------------------------------------
DARK=dict(mat='copper_green',tint=(.125,.098,.130))      # copper browned black on the thick edges
def thick_edge(m,P,D,O,th,inset=.15,n=6,inner=.34,mat=None,tint=None,joint=.9,seed=0,step=.005):
    """thick roof edge clad in narrow copper strips: P = points of the upper edge, D = direction through the thickness, O = outwards (one or one per point)"""
    P=np.asarray(P,float); D=np.broadcast_to(np.asarray(D,float),P.shape); O=np.broadcast_to(np.asarray(O,float),P.shape); th=np.broadcast_to(np.asarray(th,float),len(P))[:,None]; mat=mat or DARK['mat']; tint=tint or DARK['tint']; g=lambda v:inset*v**1.8; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    def put(a,b,**k):
        nn=np.cross(np.gradient(a,axis=0),b-a).mean(0)@O.mean(0); skin(m,np.stack([a,b]),mat,uv=np.stack([np.c_[L,0*L],np.c_[L,0*L+np.linalg.norm(b-a,axis=1)]]),flip=nn>0 if False else nn<0,tint=k.get('tint',tint))
    for i in range(n):
        v0,v1=i/n,(i+1)/n; e=step*(n-i); a=P+D*th*v0-O*(g(v0)-e); b=P+D*th*v1-O*(g(v1)-e); t=np.array(tint)*(.9+.2*((i*7+seed)%3)/2); put(a,b,tint=tuple(t)); c=P+D*th*v1-O*(g(v1)-e+step); nn=D.mean(0); q=Mesh(); G=np.stack([b,c]); w=np.cross(np.gradient(b,axis=0),c-b).mean(0)@nn; skin(q,G,mat,flip=w<0,tint=tuple(t*.6)); m.join(q)
        off=((i*.37+seed*.21)%1)*joint
        for s in np.arange(off,L[-1],joint):      # upright folds of the strips
            p=lambda A_:np.array([np.interp(s,L,A_[:,k]) for k in range(3)]); A_,B_=p(a),p(b); T=unit(p(np.gradient(P,axis=0))); o=p(O); G=[A_-T*.006+o*.0008,A_+o*.0055,A_+T*.006+o*.0008]; H_=[B_-T*.006+o*.0008,B_+o*.0055,B_+T*.006+o*.0008]; GG=np.stack([G,H_]); w=np.cross(GG[0,2]-GG[0,0],GG[1,0]-GG[0,0])@o; skin(m,GG,mat,flip=w<0,tint=tuple(t*1.15))
    lo=P+D*th-O*inset
    if inner: c=lo-O*inner; w=np.cross(np.gradient(lo,axis=0),c-lo).mean(0)@D.mean(0); skin(m,np.stack([lo,c]),'sumi_old',flip=w<0,tint=(1.3,1.2,1.1))
    return lo
def line3(x,z,y): return np.c_[x,np.full(len(x),y) if np.ndim(y)==0 else y,z]
def eave_row(m,xs,y0,z0,y1,z1,w,h,M=I4,g=.07,mat=RED,rise=None):
    """one row of rafters running out from (y0,z0) to (y1,z1) (undersides), gilt ends"""
    q=Mesh(); bar(q,(0,y0,z0),(0,y1,z1),w,h,mat,b=.004,tint=(1,1,1)); cap(q,(0,y1,z1),(0,y1-y0,z1-z0),w,h,g); r=rise or (lambda x:0.); Ms=[]
    for x in xs: S_=np.eye(4); S_[0,3]=x; S_[2,1]=r(x)/(y1-y0); S_[2,3]=-r(x)*y0/(y1-y0); Ms.append(M@S_)
    many(m,q,Ms)
def scroll_line(m,S,M,mat='sumi_old',t=.0115,grow=0.,**k): plate(m,shape(S,grow),t,mat,.002,1,M@upright(),back=False,**k)
def beam_scroll(L=.95,h=.34,s=1,w=.016):
    """the black line drawing at the end of a rainbow beam, from the post (x=0) towards the middle (x=L): a wavy stem that swells and thins, three volutes with round ends, each smaller than the one before, and a pointed leaf; y=0 is the middle of the beam"""
    t=np.linspace(0,1,90); e=(1-t)**.75; X=L*t; Y=h*.25*np.sin(np.pi*3.1*t**.92)*(.25+.75*e); W=w*(.35+.95*np.abs(np.sin(np.pi*3.1*t+.4))**.8)*(.35+.65*e); W[-10:]*=np.linspace(1,.15,10); S=[(np.c_[X,Y],W)]
    for c,R,a,tr,k in (((L*.20,-h*.02),h*.27,172,-1.35,1.),((L*.535,h*.04),h*.215,188,1.32,.85),((L*.82,-h*.01),h*.15,172,-1.25,.68)): S.append(volute(c,R,a,tr,w*.75*k,w*1.0*k,.20,1.9))
    for p,a,l,b in (((L*.36,h*.03),55,.36,-45),((L*.34,-h*.02),-70,.26,50),((L*.69,-h*.03),-50,.30,40),((L*.70,h*.02),65,.22,-40),((L*.05,h*.12),100,.26,40)): S.append(leaf(p,a,h*l,w*1.25,b))
    return S if s>0 else moved(S,mirror=True)
def bell(r=.075):
    """gilt round bell with a slit, hanging from z=0 by a black bracket eye"""
    q=Mesh(); lathe(q,[(0,-.225),(r*.55,-.215),(r*.86,-.190),(r,-.155),(r*1.03,-.150),(r*1.03,-.138),(r,-.133),(r*.94,-.100),(r*.72,-.070),(r*.42,-.056),(r*.36,-.050),(r*.36,-.036),(r*.20,-.028),(.012,-.022),(0,-.020)],GILT,n=28); tube(q,[(.018*np.cos(t),0,-.008+.018*np.sin(t)) for t in np.linspace(0,2*np.pi,13)],.004,'iron',6); return q
def bell_rope(L=2.55,w=.072,seed=0):
    """flat plaited cloth rope, red and white halves twisted once or twice, hanging from z=0"""
    q=Mesh(); R=np.random.default_rng(seed); n=46; z=np.linspace(0,-L,n); a=np.linspace(0,1,n)**1.3*(1.2+.8*R.random())*(1 if R.random()<.5 else -1)+R.random()*.5; x=.02*np.sin(np.linspace(0,2.5,n)+seed); w_=w*np.interp(-z,[0,.1,L*.8,L],[.55,.8,1.,1.35])
    for s,mat,t in ((-1,'cloth_red',(1.25,.7,.8)),(1,'cloth_white',(1.1,1.1,1.1))):
        c=np.c_[x+s*w_*.27*np.cos(a),s*w_*.27*np.sin(a),z]; prof=[(.5*np.cos(t_),.5*np.sin(t_)) for t_ in np.linspace(0,2*np.pi,13)[:-1]]; up=np.c_[-np.sin(a),np.cos(a),0*a]; sweep(q,prof,c,up,mat,scale=np.c_[w_*.56,w_*.34],crease=80,tint=t)
    for s in (-1,1):
        for i in range(9): t=i/8; tube(q,[(x[-1]+(t-.5)*w*1.3,s*.006,-L+.01),(x[-1]+(t-.5)*w*1.5,s*.010,-L-.06)],.0035,'cloth_red' if (i<4)==(s<0) else 'cloth_white',5,tint=(1.1,.7,.8) if (i<4)==(s<0) else (1,1,1))
    return q
def straw(L=.48,r=.034,seed=0,n=26):
    """bundle of straw tied at the top, hanging from z=0"""
    q=Mesh(); R=np.random.default_rng(seed); lathe(q,[(r*.42,-.095),(r*.46,-.08),(r*.50,-.06),(r*.40,-.03),(r*.28,0)],'rope',n=10,tint=(1.1,1.0,.85))
    for z in (-.075,-.085): tube(q,[(r*.50*np.cos(t),r*.50*np.sin(t),z) for t in np.linspace(0,2*np.pi,13)],.004,'rope',5,tint=(.9,.85,.7),ends=False)
    lathe(q,[(r*.8,-L*.94),(r*.72,-L*.6),(r*.42,-.09)],'rope',n=12,tint=(1.05,.95,.75))
    for i in range(n): a=2*np.pi*i/n+R.normal(0,.1); k=.85+.3*R.random(); c,s=np.cos(a),np.sin(a); tube(q,[(c*r*.40,s*r*.40,-.08),(c*r*.80*k,s*r*.80*k,-L*.55),(c*r*(1.05+.3*R.random())*k,s*r*1.1*k,-L*(.93+.1*R.random()))],[.0045,.0038,.0022],'rope',5,tint=np.array((1.25,1.12,.85))*(.85+.3*R.random()),ends=False)
    return q
# ---- long bark roofs with a flowing slope (nagare) ------------------------------------------------------------------------------------
from scipy.interpolate import PchipInterpolator as Pc
class Flow:
    """roof along x with a ridge at y=yr and two different slopes; pts = heights (y, z) of its edge at the gable from the front eave to the back eave; XV half length. The middle of the roof lies `drop` higher than the gable edge, the eaves rise by `lift` at both ends"""
    def __init__(s,pts,XV,yr,mid=None,drop=.16,lift=.10,th=.33,run=2.6,roll=1.6):
        p=np.array(pts,float); a=p[p[:,0]<=yr+1e-6]; b=p[p[:,0]>=yr-1e-6]; s.f0,s.f1=Pc(*a.T),Pc(*b.T); s.y0,s.y1,s.yr,s.XV,s.drop,s.lift,s.th,s.run,s.roll=p[0,0],p[-1,0],yr,XV,drop,lift,th,run,roll; q=np.array(mid if mid is not None else pts,float); a=q[q[:,0]<=yr+1e-6]; b=q[q[:,0]>=yr-1e-6]; s.g0,s.g1=Pc(*a.T),Pc(*b.T); s.full=mid is not None
    def edge(s,y): y=np.asarray(y,float); return np.where(y<=s.yr,s.f0(np.clip(y,s.y0,s.yr)),s.f1(np.clip(y,s.yr,s.y1)))
    def middle(s,y): y=np.asarray(y,float); return np.where(y<=s.yr,s.g0(np.clip(y,s.y0,s.yr)),s.g1(np.clip(y,s.yr,s.y1)))
    def z(s,x,y):
        x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float)); e=np.minimum(y-s.y0,s.y1-y); inn=sd(e/1.3)
        if s.full: u=np.clip((s.XV-np.abs(x))/s.roll,0,1); k=1-(1-u)**2.3; return s.edge(y)*(1-k)+s.middle(y)*k
        return s.edge(y)+s.drop*inn*sd((s.XV-np.abs(x))/.85)-s.lift*(1-inn)*(1-np.maximum(0,1-(s.XV-np.abs(x))/s.run)**2)
    def curve(s,n=141,a=None,b=None):
        """gable edge as points (y, z), closer together at the ridge"""
        y=np.r_[np.linspace(s.y0,s.yr,n)[:-1],np.linspace(s.yr,s.y1,n//2)]; c=np.c_[y,s.edge(y)]; return c
def normals_down(c,fade=.5):
    """direction through the thickness along a gable edge; straight down at both eaves"""
    d=unit(np.gradient(c,axis=0)); n=np.c_[d[:,1],-d[:,0]]; e=np.minimum(c[:,0]-c[0,0],c[-1,0]-c[:,0]); k=sd(e/fade)[:,None]; return unit(n*k+np.array([[0,-1.]])*(1-k))
def bark_edge(m,P,D,O,th,b=.13,inner=.40,seed=1,cut='hiwada_cut',line=True):
    """trimmed edge of a bark roof: rounded upper lip, slightly undercut; a thin copper strip and dark boards below it. P upper edge, D through the thickness, O outwards"""
    P=np.asarray(P,float); D=np.broadcast_to(np.asarray(D,float),P.shape); O=np.broadcast_to(np.asarray(O,float),P.shape); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=len(P); w=np.r_[0,np.ones(n-2),0]; rows=[]; R=rag(n,.004,seed)*w; ks=[(0,0),(.04,.06),(.10,.20),(.22,.42),(.42,.66),(.70,.86),(1,1.)]
    for i,(a,v) in enumerate(ks): rows.append(P+D*(th*v)[...,None] if np.ndim(th) else P+D*th*v); rows[-1]=rows[-1]-O*(b*a-(R*(1-a)+rag(n,.0022,seed+i+9)*w))[:,None]
    G=np.stack(rows); uv=np.stack([np.broadcast_to(L,G.shape[:2]),np.broadcast_to(-np.array([v for _,v in ks])[:,None]*float(np.mean(th)),G.shape[:2])],-1); s=np.cross(np.gradient(P,axis=0),D).mean(0)@O.mean(0); skin(m,G,cut,uv=uv,flip=s<0); lo=rows[-1]; dn=D.mean(0)
    def strip(a,c,mat,**k): s=np.cross(np.gradient(a,axis=0),c-a).mean(0)@k.pop('face'); skin(m,np.stack([a,c]),mat,flip=s<0,**k)
    if line: q=lo-O*.045; strip(lo,q,cut,face=dn); q2=q+D*.022; strip(q,q2,'copper_brown',face=O.mean(0),tint=(1.25,1.1,1.)); q3=q2-O*.02; strip(q2,q3,'copper_brown',face=dn); lo=q3
    strip(lo,lo-O*inner,'sumi_old',face=dn,tint=(1.3,1.15,1.05)); return lo
def old_bark(X,S,E,rng,step,k):
    """colour of a bark roof that has stood for decades: nearly black and rust brown in streaks down the slope, a ragged yellow-green crust along the eaves and the low side edges"""
    from scipy.ndimage import gaussian_filter as G
    n=lambda a,b:(lambda q:q/max(q.std(),1e-9))(G(rng.normal(0,1,X.shape),(a/step,b/step))); st=n(.55,.07); big=n(.7,.9); fine=n(.05,.05); d=np.clip(.55+.28*st+.30*big+.10*fine,0,1)[...,None]; c=A(.98,.74,.58)*(1-d)+A(.47,.46,.46)*d; w=np.clip(1.15-E/.85+.34*big+.30*fine+.18*st,0,1); w=(w*w*(3-2*w)*.80)[...,None]; c=c*(1-w)+A(1.22,1.34,.74)*(1+.14*fine[...,None])*w; return (1-k+k*c).clip(.2,2).reshape(-1,3)
def flow_roof(m,F,step=.11,seed=3,mat='hiwada',tint=(1,1,1),moss=.35,old=0.):
    """bark skin of a Flow roof with its four trimmed edges; old 0..1 = how far the weather has got"""
    step=min(step,.055) if old else step
    from scipy.ndimage import gaussian_filter as G
    rng=np.random.default_rng(seed); x=dense(-F.XV,F.XV,step)
    for a,b,fl in ((F.y0,F.yr,False),(F.yr,F.y1,False)):
        t=np.unique(np.r_[a,a+.006,a+.03,np.arange(a+.08,b-.07,step),b-.03,b-.006,b]); X,Y_=np.meshgrid(x,t); Z=F.z(X,Y_); q=G(rng.normal(0,1,X.shape),1.1); w=G(rng.normal(0,1,X.shape),7); q=.005*(q/q.std()*.45+w/w.std()); q[:,[0,-1]]=0; q[[0,-1]]=0; Z=Z+q; e=np.minimum(Y_-F.y0,F.y1-Y_); Z=Z-.012*np.exp(-e/.012); s=np.r_[0,np.cumsum(np.hypot(np.diff(t),np.diff(F.edge(t))))]; s=s if b==F.yr else s[-1]-s; mo=moss*np.interp(e,[0,.25,1.2,3.5,6],[2.2,1.5,.8,.35,.15]); tint=old_bark(X,Y_,np.minimum(e,(F.XV-np.abs(X))*1.1+.25),rng,step,old) if old else tint; skin(m,np.stack([X,Y_,Z],-1),mat,uv=np.stack([X,np.broadcast_to(s[:,None],X.shape)],-1),tint=tint,size=np.stack([mo,1+0*mo],-1).reshape(-1,2))
    for y,o,k in ((F.y0,-1,11),(F.y1,1,12)): xe=dense(-F.XV,F.XV,step*.7); bark_edge(m,np.c_[xe,0*xe+y,F.z(xe,y)-.012],(0,0,-1),(0,o,0),F.th,seed=seed+k)
    c=F.curve(); nd=normals_down(c); lim=np.minimum(F.th,np.where(np.abs(nd[:,0])>1e-6,np.abs(c[:,0]-F.yr)/np.maximum(np.abs(nd[:,0]),1e-6),9.))
    for s in (-1,1): bark_edge(m,np.c_[0*c[:,0]+s*F.XV,c[:,0],c[:,1]-.004],np.c_[0*c[:,0],nd],(s,0,0),lim,inner=.50,seed=seed+20+s)
def window(m,w,z0,z1,N,frame_=True,back=True,fr=GILT,ft=(.95,.8,.6)):
    """green upright slats in a gilt frame; origin N = middle of the wall face"""
    q=Mesh(); n=max(3,int(round(w/.070))); v=Mesh(); bar(v,(0,0,z0),(0,0,z1),.045,.045,GREEN,b=.007,up=(.7071,.7071,0),mid=True,caps=False,tint=(1,1,1)); many(q,v,[move(-w/2+(i+.5)*w/n,.02,0) for i in range(n)])
    if back: panel(q,-w/2,w/2,z0,z1,.065,mat=GREEN,tint=(.45,.5,.45))
    for z in (z0,z1): bar(q,(-w/2-.02,0,z),(w/2+.02,0,z),.07,.036,fr,b=.004,mid=True,tint=ft)
    for x_ in (-w/2,w/2): bar(q,(x_,0,z0),(x_,0,z1),.036,.07,fr,b=.004,up=(0,1,0),mid=True,tint=ft)
    m.join(q,N)
def corner_gilt(a=.17):
    """gilt corner piece of a door: quarter with a cloud-shaped inner edge; corner at 0,0, runs to +x and -z"""
    q=Mesh(); g=unary_union([rect(0,-a*.42,a,0),rect(0,-a,a*.42,0),Point(a*.50,-a*.50).buffer(a*.20,8),Point(a*.95,-a*.25).buffer(a*.17,8),Point(a*.25,-a*.95).buffer(a*.17,8)]).intersection(rect(0,-9,9,0)); gilt(q,g,[volute((a*.26,-a*.26),a*.17,135,1.1,a*.035,a*.03),leaf((a*.5,-a*.2),0,a*.5,a*.05),leaf((a*.2,-a*.5),-90,a*.5,a*.05)],res=.008,rim=.0085,edge=.004); return q
def half_rhomb(w=.17,h=.34):
    """half of a gilt rhomb at the edge of a door leaf, edge at x=0, runs to +x"""
    q=Mesh(); t=np.linspace(0,1,40); x=w*(1-np.abs(2*t-1))**.85+.012*np.abs(np.sin(t*np.pi*4)); g=Polygon(np.r_[[(0,-h/2)],np.c_[x,(t-.5)*h],[(0,h/2)]]).buffer(0); gilt(q,g,[volute((w*.40,0),w*.28,180,1.2,w*.04,w*.035),leaf((w*.12,h*.12),60,h*.28,w*.06),leaf((w*.12,-h*.12),-60,h*.28,w*.06)],res=.008,rim=.0085,edge=.004); return q
def gilt_door(m,w,h,N):
    """pair of red doors, w wide and h high, sill at z=0: gilt corners, rhombs on the seams, hinges"""
    q=Mesh(); c,r=corner_gilt(min(.20,w*.16)),half_rhomb(min(.17,w*.14),min(.36,h*.22))
    for s in (-1,1):
        a,b=sorted((s*.004,s*w/2)); block(q,(a,-.02,0),(b,.03,h),RED,.004)
        for x0,f in ((s*.006,s),(s*(w/2-.004),-s)):
            for z,k in ((h-.006,1),(.006,-1)): q.join(c,move(x0,-.0205,z)@np.diag([f,1,k,1.]))
            for z in (h*.5,): q.join(r,move(x0,-.0205,z)@np.diag([f,1,1,1.]))
        for z in (h*.30,h*.70): q.join(nail_cover(.026),move(s*.05,-.021,z)); q.join(nail_cover(.022),move(s*(w*.25),-.021,z))
    m.join(q,N)
def lattice_box(m,w,h,N,p=.085,d=.10,gold=True):
    """black lattice before a white board in a black frame with gilt corners (offering box); foot at z=0"""
    q=Mesh(); panel(q,-w/2,w/2,.04,h-.04,.035,mat=WHITE); n=int(round((w-.10)/p)); px=(w-.10)/n; k=int(round((h-.10)/p)); pz=(h-.10)/k; v=Mesh(); bar(v,(0,.0,.04),(0,.0,h-.04),.036,.026,'sumi',b=.003,up=(0,1,0),mid=True,caps=False,tint=(1,1,1)); many(q,v,[move(-w/2+.05+i*px,0,0) for i in range(1,n)],tint=(1,1,1))
    for j in range(1,k): bar(q,(-w/2+.04,.018,.05+j*pz),(w/2-.04,.018,.05+j*pz),.020,.036,'sumi',b=.003,mid=True,caps=False,tint=(1,1,1))
    for z in (.025,h-.025): bar(q,(-w/2,0,z),(w/2,0,z),.06,.05,'sumi',b=.005,mid=True)
    for x_ in (-w/2+.025,w/2-.025): bar(q,(x_,-.001,0),(x_,-.001,h),.05,.06,'sumi',b=.005,up=(0,1,0),mid=True)
    if gold:
        g=unary_union([rect(0,-.055,.15,0),rect(0,-.14,.055,0),Point(.15,-.027).buffer(.024),Point(.027,-.14).buffer(.024)]).intersection(rect(0,-1,1,0))
        for s in (-1,1):
            for z,f in ((h,1),(0,-1)): e=Mesh(); plate(e,g,.0095,GILT,.002,1,upright(),back=False); q.join(e,move(s*w/2,-.030,z)@np.diag([-s,1,f,1.]))
    m.join(q,N)

def coat(m,cut=(.46,.37,.35),swap=None):
    """last touches of these halls: darker cut edge of the bark; swap = {surface: other surface}"""
    finish(m)
    for B in m.b.values():
        for i,(mt,ti) in enumerate(zip(B['mat'],B['tint'])):
            if 'hiwada_cut' in m.names: ti=np.array(ti,'f4'); z=mt[:,0]==m.names.index('hiwada_cut'); ti[z]*=np.array(cut,'f4'); B['tint'][i]=ti
    for B in m.b.values():      # paint under the roof stays free of moss; rubbed where hands and feet reach
        for i,(mt,p,sz) in enumerate(zip(B['mat'],B['pos'],B['size'])):
            z=np.isin(mt[:,0],[m.names.index(k) for k in (RED,OLD,GREEN,'sumi') if k in m.names])
            if z.any(): sz=np.array(sz,'f4'); h=p[z,2]; sz[z]=np.c_[np.interp(h,[.05,.35,1.2],[1.1,.45,.05]),np.interp(h,[.2,1.0,1.9,2.4],[1.25,1.5,1.1,.6])]; B['size'][i]=sz
    for a,b in (swap or {}).items():
        if a in m.names: m.names[m.names.index(a)]=b
    return heal(m)
