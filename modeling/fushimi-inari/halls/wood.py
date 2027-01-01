"""Shared carpentry of the shrine halls: timbers, posts, bracket sets, rafters, eaves, bark roofs, railings, fittings.
Everything is drawn in a hall's own frame (front towards -y). A `side` is drawn once as seen from the front: x runs along the wall, y = -o is the distance OUT from the line of posts; side_places() turns it to all four sides.
Sizes follow the rafter spacing S ('shi'); heights are handed in, so each hall keeps its own."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *
from shapely.geometry import Polygon,Point,LineString,box as rect
from shapely import affinity
from shapely.ops import unary_union
S=.19
RED,OLD,GILT,WHITE,GREEN='shu_new','shu_mid','gold','plaster','green'
TN=[(1,1,1),(.95,.95,.95),(1.04,1.03,1.02),(.98,.97,.97),(.92,.92,.93),(1.02,1.02,1.03)]      # every stick of wood a little different
_k=[0]
def tone():
    _k[0]+=1; return TN[(_k[0]*7+_k[0]//5)%len(TN)]
I4=np.eye(4)
def many(m,part,Ms,tint=None):
    """the same piece at many places (4x4 each), drawn in one go"""
    Ms=np.asarray(Ms,float).reshape(-1,4,4)
    if not len(Ms): return
    for b,B in part.arrays().items():
        n,k=len(B['pos']),len(Ms); R,T=Ms[:,:3,:3],Ms[:,:3,3]; P=np.einsum('kij,nj->kni',R,B['pos'])+T[:,None]; N=np.einsum('kji,nj->kni',np.linalg.inv(R),B['nrm']); N=unit(N); neg=np.linalg.det(R)<0
        tri=B['tri'][None]+np.arange(k)[:,None,None]*n; tri[neg]=tri[neg][:,:,::-1]; mt=np.array([m._m(x) for x in part.names]+[0])[B['mat']]
        C=m.b.setdefault(b,{q:[] for q in [*m.COLS,'tri','n']}); off=sum(C['n']); C['n'].append(n*k); ti=np.broadcast_to(B['tint'],(k,n,3)).copy()
        if tint is not None: ti=ti*np.asarray(tint,float).reshape(-1,1,3)
        else: ti=ti*np.array([TN[(i*7+i//5)%len(TN)] for i in range(k)])[:,None]
        for q,v in dict(pos=P.reshape(-1,3),nrm=N.reshape(-1,3),uv=np.tile(B['uv'],(k,1))+np.repeat(np.array([[(i*.37)%1.2,(i*.61)%2.4] for i in range(k)]),n,0)*(b=='solid'),tint=ti.reshape(-1,3),glow=np.tile(B['glow'],(k,1)),size=np.tile(B['size'],(k,1)),mat=np.tile(mt,(k,1))).items(): C[q].append(np.asarray(v,m.COLS[q][1]))
        C['tri'].append(tri.reshape(-1,3)+off)
def part(f,*a,**k): q=Mesh(); f(q,*a,**k); return q
def section(w,h,b=.005,y0=0.):
    """rectangle with cut corners for sweep: w wide, from y0 up to y0+h"""
    a=w/2; return [(-a+b,y0),(a-b,y0),(a,y0+b),(a,y0+h-b),(a-b,y0+h),(-a+b,y0+h),(-a,y0+h-b),(-a,y0+b)]
def bar(m,p,q,w,h,mat=RED,b=.005,up=(0,0,1),caps=True,M=None,mid=False,**k):
    """straight timber from p to q; the line runs along the middle of its underside (mid: through its heart)"""
    k.setdefault('tint',tone()); sweep(m,section(w,h,b,-h/2 if mid else 0.),[p,q],up,mat,M=M,caps=caps,**k)
def bow(m,pts,w,h,mat=RED,b=.005,up=(0,0,1),M=None,mid=False,**k):
    k.setdefault('tint',tone()); sweep(m,section(w,h,b,-h/2 if mid else 0.),pts,up,mat,M=M,**k)
PROUD=.007      # how far gilding and ironwork stand out from the wood: pictures thin the shapes to cells of 4 mm, thinner layers would sink into the timber
def cap(m,p,d,w,h,l,mat=GILT,g=PROUD,M=None,mark='',**k):
    """gilt shoe over the end of a timber: p = lower middle of the end face, d = direction the timber points to, l = length of the shoe; mark: 'ring' chased ring on the end, 'rim' raised border"""
    p=np.asarray(p,float); d=unit(np.asarray(d,float)); u=A(0,0,1); u=unit(u-d*(u@d)); bar(m,p-d*l-u*g,p+d*g-u*g,w+2*g,h+2*g,mat,b=.004,up=u,M=M,tint=(1,1,1),**k)
    if mark: F=frame(p+d*g+u*h/2,np.cross(u,d),u,d); F=F if M is None else M@F
    if mark=='ring': r=min(w,h)*.33; lathe(m,[(r,-.0005),(r*.93,.003),(r*.72,.003),(r*.62,-.0005)],mat,n=12,M=F); lathe(m,[(r*.32,-.0005),(r*.25,.003),(0,.0035)],mat,n=8,M=F)
    if mark=='rim': plate(m,rect(-w/2+.004,-h/2+.004,w/2-.004,h/2-.004).difference(rect(-w/2+.020,-h/2+.020,w/2-.020,h/2-.020)),.0035,mat,.0012,1,F,back=False)
def stand(M=None):
    """polygon x -> up, polygon y -> along x, thickness -> +y: wood grain runs along the piece"""
    Q=frame((0,0,0),(0,0,1),(1,0,0),(0,1,0)); return Q if M is None else M@Q
def upright(o=(0,0,0),M=None):
    """polygon x -> x, polygon y -> up, thickness -> -y (towards the viewer)"""
    Q=frame(o,(1,0,0),(0,0,1),(0,-1,0)); return Q if M is None else M@Q
def arc(cx,cy,r,a0,a1,n=6): t=np.radians(np.linspace(a0,a1,n)); return [(cx+r*np.cos(a),cy+r*np.sin(a)) for a in t]
def tip(m,p,d,w,h,l,M=None,mark='ring',**k):
    """gilt fittings of a small rafter: one plate on the end, one below it; the sides stay red"""
    if cap is not _cap: return cap(m,p,d,w,h,l,M=M)      # a hall that brings its own shoes (outer.py)
    p=np.asarray(p,float); d=unit(np.asarray(d,float)); u=A(0,0,1); u=unit(u-d*(u@d)); t=PROUD; bar(m,p-d*.004-u*t,p+d*t-u*t,w-.004,h+t,GILT,b=.002,up=u,M=M,tint=(1,1,1)); bar(m,p-d*l-u*t,p-u*t,w-.006,t*1.6,GILT,b=.002,up=u,M=M,tint=(1,1,1))
    F=frame(p+d*t+u*h/2,np.cross(u,d),u,d); F=F if M is None else M@F; r=min(w,h)*.33; lathe(m,[(r,-.0005),(r*.93,.0025),(r*.72,.0025),(r*.62,-.0005)],GILT,n=10,M=F); lathe(m,[(r*.32,-.0005),(r*.25,.003),(0,.0035)],GILT,n=7,M=F)
    F=frame(p-d*l*.5-u*t,d,np.cross(-u,d),-u); F=F if M is None else M@F; lathe(m,[(r,-.0005),(r*.93,.0022),(r*.72,.0022),(r*.62,-.0005)],GILT,n=10,M=F)
_cap=cap
# ---- bracket sets ----------------------------------------------------------------------------------------------------------------
def frustum(m,rows,mat,c=.006,z0=0.,**k):
    """square piece from rows (half width, z) from below to above, corners cut by c, rounded line = soft normals"""
    p=np.array(rows,float); na,nb=smooth_line(p,50.); na,nb=-na,-nb
    for s in range(4):
        q=turn('z',90*s)[:3,:3]
        for kind in (0,1):
            V=[];N=[];U=[];T=[]; o=0
            for i in range(len(p)-1):
                for (r,z),n in ((p[i],na[i]),(p[i+1],nb[i])):
                    e=[(-(r-c),-r),(r-c,-r)] if not kind else [(r-c,-r),(r,-(r-c))]; d=A(0,-1,0) if not kind else A(.7071,-.7071,0)
                    for x,y in e: V.append(q@A(x,y,z+z0)); N.append(q@(d*n[0]+A(0,0,n[1]))); U.append((z+z0,x))
                T+=[(o,o+1,o+3),(o,o+3,o+2)]; o+=4
            m.add('solid',V,T,U,mat,nrm=np.array(N),**k)
    for (r,z),s in ((p[0],-1),(p[-1],1)):
        ring=[((r-c),-r),(r,-(r-c)),(r,r-c),(r-c,r),(-(r-c),r),(-r,r-c),(-r,-(r-c)),(-(r-c),-r)][::s]; m.add('solid',[(x,y,z+z0) for x,y in ring],[(0,i,i+1) for i in range(1,7)],ring,mat,nrm=(0,0,s),**k)
def masu(m,w=.265,h=.175,mat=RED,gilt=False,**k):
    """bearing block: foot at z=0, hollowed lower part, straight cheeks"""
    a=w/2; f=.68; r=[(a*f+.004,0),(a*f,.004)]+[(a*(f+(1-f)*(1-np.cos(t))),h*.02+h*.44*np.sin(t)) for t in np.radians([0,25,50,72,90])][1:]+[(a,h-.005),(a-.005,h)]; frustum(m,r,mat,**k)
    if gilt:
        g=PROUD; z0,z1=h*.47,h*.47+.032; frustum(m,[(a,z0-.001),(a+g,z0),(a+g,z1),(a,z1+.001)],GILT,z0=0.)
        for s in (-1,1):
            for t in (-1,1): bar(m,(s*(a-.008),t*(a-.008),z1-.004),(s*(a-.008),t*(a-.008),h-.012),.030,.030,GILT,b=.002,up=(0,1,0),mid=True,caps=False,tint=(1,1,1))
def arm_shape(l0,l1,h,both=False,cut=.47,run=.95):
    """side view of a bracket arm (along, up): end face, then the round underside"""
    e=[(l1-h*run*(1-np.sin(t)),h*cut*(1-np.cos(t))) for t in np.radians(np.linspace(0,90,8))]; p=[*e,(l1,h)]
    return Polygon([(-a,b) for a,b in p[::-1]]+p) if both else Polygon([(l0,0),*p,(l0,h)])
def hijiki(m,l,z,a=.17,h=.18,mat=RED,M=None,ends=(0,0),**k):
    """arm along the wall, half length l, underside at z; ends: 1 = gilt end face"""
    k.setdefault('tint',tone()); g=arm_shape(0,l,h,True); plate(m,affinity.affine_transform(g,(0,1,1,0,0,0)),a,mat,.005,1,stand(M@move(0,-a/2,z) if M is not None else move(0,-a/2,z)),**k)
    for s,e in zip((-1,1),ends):
        if e: bar(m,(s*(l-.03),0,z+h*.44),(s*(l+PROUD),0,z+h*.44),a+.012,h*.56+.005,GILT,b=.003,M=M,tint=(1,1,1))
def tesaki(m,o0,o1,z,a=.17,h=.18,mat=RED,M=None,gilt=True,lip=.30,**k):
    """arm that points out of the wall (towards -y), from -o0 to its end at o1"""
    Q=place((0,0,0),-math.pi/2); Q=Q if M is None else M@Q; k.setdefault('tint',tone()); g=arm_shape(o0,o1,h); plate(m,affinity.affine_transform(g,(0,1,1,0,0,0)),a,mat,.005,1,stand(Q@move(0,-a/2,z)),**k)
    if gilt: bar(m,(0,-(o1-.03),z+h*.45),(0,-(o1+PROUD),z+h*.45),a+.012,h*.55+.005,GILT,b=.003,M=M,tint=(1,1,1))
class Kumi:
    """measures of one bracket system: w arm width, h arm height, p rise from tier to tier, step = length of one step outwards, sp = half distance of the blocks on an arm, z = underside of the first arms"""
    def __init__(s,z,p=.28,h=.18,a=.17,step=.40,sp=.36,mw=.265,daito=.46,dz=.15):
        s.Z=[z+p*i for i in range(6)]; s.p,s.h,s.a,s.step,s.sp,s.mw,s.daito,s.dz=p,h,a,step,sp,mw,daito,dz; s.mh=p-h+.07; s.bottom=z-dz; s.blocks=[[],[]]
        s.M0=part(masu,mw,s.mh); s.M1=part(masu,mw,s.mh,gilt=True); s.D=part(masu,daito,dz+.11)
    def l(s): return s.sp+s.mw/2-.012
def wall_set(m,k,M=I4,tiers=2):
    """what stands over a post within the wall itself: big block, arm, block, arm"""
    m.join(k.D,M@move(0,0,k.bottom)); B=[]
    for t in range(tiers):
        z=k.Z[2*t]; hijiki(m,k.l(),z,k.a,k.h,M=M); B+=[(x,0,z+k.h-.001) for x in ((-k.sp,0,k.sp) if t else (-k.sp,k.sp))]
    many(m,k.M0,[M@move(*b) for b in B])
def strut(m,z0,z1,k,M=I4,w=.15,mat=RED,d=.11):
    """short post between two beams (kentozuka) that widens downwards, with its block"""
    zb=z1-k.p+k.h+.001; g=Polygon([(-w*.62,z0),(w*.62,z0),(w*.5,z0+(zb-z0)*.45),(w*.46,zb-.03),(w*.6,zb),(-w*.6,zb),(-w*.46,zb-.03),(-w*.5,z0+(zb-z0)*.45)]); plate(m,g,d,mat,.005,1,M@upright((0,d/2,0)),tint=tone()); m.join(part(masu,k.mw*.86,z1-zb+.05),M@move(0,0,zb))
# ---- railing ---------------------------------------------------------------------------------------------------------------------
def petal_plate(w,h,n=3):
    """outline of a small gilt plate with a bracket-shaped ('inome') edge at both ends"""
    a,b=w/2,h/2; r=b*.62; return unary_union([rect(-a+b,-b,a-b,b),Point(-a+b,b*.38).buffer(r,8),Point(-a+b,-b*.38).buffer(r,8),Point(a-b,b*.38).buffer(r,8),Point(a-b,-b*.38).buffer(r,8),Polygon([(-a,0),(-a+b,b*.5),(-a+b,-b*.5)]),Polygon([(a,0),(a-b,b*.5),(a-b,-b*.5)])]).simplify(.0008)
def railing(m,L,o,z,xs,M=I4,hh=.43,ext=.30,rise=.13,corner=(1,1)):
    """kumi-koran of one side: along x from -L to L at distance o out; floor at z; xs = places of the main struts; corner: 1 = rails cross there and sweep up"""
    y=-o; zj,zh,zk=z,z+hh*.62,z+hh*.98; a,b=[L+(ext if c else 0) for c in corner]
    bar(m,(-a+.10 if corner[0] else -a,y,zj),(b-.10 if corner[1] else b,y,zj),.095,.085,RED,M=M); bar(m,(-a+.04 if corner[0] else -a,y,zh),(b-.04 if corner[1] else b,y,zh),.085,.052,RED,M=M)
    t=np.linspace(-a,b,61); d=np.maximum(np.abs(t)-(L-.34),0)/(ext+.34); up=rise*d**2.1*np.array([corner[0] if q<0 else corner[1] for q in t]); pts=np.c_[t,np.full(len(t),y),zk+up]; tube(m,pts,.033,RED,16,M=M,tint=tone())
    for s,c,e in ((-1,corner[0],a),(1,corner[1],b)):
        if c:
            q=pts[:2][::-1] if s<0 else pts[-2:]; dr=unit(q[1]-q[0]); tube(m,[q[1]-dr*.10,q[1]+dr*.004],.0365,GILT,16,M=M); lathe(m,[(.0365,0),(.030,.010),(.016,.018),(0,.020)],GILT,n=16,M=M@frame(q[1]+dr*.004,*_basis(dr)))
            cap(m,(s*(e-.04),y,zh),(s,0,0),.085,.052,.11,M=M); cap(m,(s*(e-.10),y,zj),(s,0,0),.095,.085,.10,M=M)
    xs=list(xs); mids=[(p+q)/2 for p,q in zip(xs[:-1],xs[1:])]; G=petal_plate(.20,.062); T=unary_union([rect(-.055,0,.055,.10),affinity.translate(petal_plate(.20,.078),0,.052)])
    stub=part(bar,(0,0,zj+.083),(0,0,zh+.001),.085,.085,RED,up=(0,1,0),mid=True,caps=False,tint=(1,1,1)); many(m,stub,[M@move(x,y,0) for x in xs+mids])
    top=part(bar,(0,0,zh+.05),(0,0,zk-.06),.06,.06,RED,up=(0,1,0),mid=True,caps=False,tint=(1,1,1)); top.join(part(masu,.095,.055),move(0,0,zk-.078)); many(m,top,[M@move(x,y,0) for x in xs])
    f=Mesh(); plate(f,G,.008,GILT,.002,1,upright((0,-.0420,zh+.026)),back=False); plate(f,G,.008,GILT,.002,1,upright((0,.0420,zh+.026))@turn('y',180),back=False); plate(f,T,.009,GILT,.002,1,upright((0,-.0470,zj-.01)),back=False); many(m,f,[M@move(x,y,0) for x in xs],tint=(1,1,1))
def _basis(d):
    d=unit(np.asarray(d,float)); a=unit(np.cross(d,A(0,0,1) if abs(d[2])<.9 else A(1,0,0))); return a,np.cross(d,a),d
# ---- posts -----------------------------------------------------------------------------------------------------------------------
def post(m,x,y,h,r,mat=RED,z0=0.,taper=.88,n=48,base=True,shoe=0.,foot=False,**k):
    """round post; the top 30 cm draw in (chimaki); base = round stone below it"""
    t=np.linspace(0,1,7); lathe(m,[(r,z0)]+[(r,z0+h*.5)]+[(r*(1-(1-taper)*q**2.2),z0+h-.34+.34*q) for q in t]+[(r*taper-.01,z0+h)]+[(0,z0+h)],mat,at=(x,y,0),n=n,tint=tone(),**k)
    if foot: lathe(m,[(r*taper-.01,z0),(r,z0+.05)],mat,at=(x,y,0),n=n)
    if base: lathe(m,[(r*1.62,-.05),(r*1.62,.006),(r*1.60,.014),(r*1.18,.030),(r*1.14,.034),(0,.034)],'granite_smooth',at=(x,y,0),n=n,size=(.6,1.2))
def wrap(m,g,r,t,mat,M=I4,n=48,bev=.003,**k):
    """a plate cut from polygon g (x = metres round the post, y = up) bent round a post of radius r, t thick, edge visible"""
    w=2*np.pi*r/n; q=Mesh(); x0,y0,x1,y1=g.bounds
    f=lambda p,d:np.stack([(r+d)*np.sin(p[:,0]/r),-(r+d)*np.cos(p[:,0]/r),p[:,1]],-1)
    for i in range(int(np.floor(x0/w)),int(np.ceil(x1/w))):
        h=g.intersection(rect(i*w,y0-1,(i+1)*w,y1+1))
        for T in tris(h): a=T[:,0]/r; q.add('solid',f(T,t),[(0,1,2)],T,mat,nrm=np.c_[np.sin(a),-np.cos(a),0*a],**k)
    for h in getattr(g,'geoms',[g]):
        for j,ring in enumerate((h.exterior,*h.interiors)):
            c=np.array(ring.segmentize(w).coords); c=c if ring.is_ccw==(j==0) else c[::-1]; d=np.diff(c,axis=0); nn=np.c_[d[:,1],-d[:,0]]; keep=np.linalg.norm(nn,axis=1)>1e-7
            for a,b,e in zip(c[:-1][keep],c[1:][keep],unit(nn[keep])):
                P=np.r_[f(a[None],-.002),f(b[None],-.002),f(b[None],t),f(a[None],t)]; th=(a[0]+b[0])/2/r; N=A(e[0]*np.cos(th),e[0]*np.sin(th),e[1]); q.add('solid',P,[(0,1,2),(0,2,3)],[(0,0),(.02,0),(.02,t),(0,t)],mat,nrm=N,**k)
    m.join(q,M)
def shoe_shape(r,h=.60,top=.94,lobes=4):
    """black lacquered shoe of a post, unrolled: four domes with round notches between them"""
    L=2*np.pi*r; w=L/lobes; x=np.linspace(-L/2-.01,L/2+.01,241); f=np.abs(((x/w+.5)%1)-.5)*2; u=[Polygon([(-L/2-.01,0),*zip(x,h+.065-.075*np.sin(f*np.pi/2)**1.4),(L/2+.01,0)])]      # f: 0 under a dome, 1 between two
    for i in range(-lobes,lobes+1): c=i*w; zc=top-.105; u+=[affinity.scale(Point(c,zc).buffer(1,16),w*.415,.092,origin=(c,zc)),rect(c-w*.235,h-.02,c+w*.235,zc),Polygon([(c-.05,top-.03),(c,top+.006),(c+.05,top-.03)])]
    return unary_union(u).buffer(-.010).buffer(.022).buffer(-.012).simplify(.0006).intersection(rect(-L/2,0,L/2,top+1))
def shoe(m,x,y,r,z0=.034,h=.60,top=.94,n=48,rivets=True,mat='sumi_old'):
    g=shoe_shape(r,h,top); wrap(m,g,r,.009,mat,place((x,y,z0)),n,tint=(.8,.8,.85)); wrap(m,rect(-np.pi*r,0,np.pi*r,.05),r,.014,mat,place((x,y,z0)),n,tint=(.8,.8,.85))
    if rivets:
        k=part(lathe,[(.011,0),(.009,.004),(.005,.0065),(0,.007)],mat,n=8); Ms=[]; w=2*np.pi*r/4
        for z,o in ((.10,0),(.22,.5),(.34,0),(h-.11,.5)):
            for i in range(16):
                a=(i+o)/16*2*np.pi; Ms.append(place((x,y,z0+z),a)@frame((0,-(r+.009),0),(1,0,0),(0,0,1),(0,-1,0)))
        for i in range(4): a=i*np.pi/2; Ms+=[place((x,y,z0+z),a)@frame((0,-(r+.009),0),(1,0,0),(0,0,1),(0,-1,0)) for z in (h+.06,top-.10)]
        many(m,k,Ms,tint=(1,1,1))
def nail_cover(r=.085,mat=GILT):
    """six-sided gilt cover of a nail (rokuyo), towards -y"""
    q=Mesh(); t=np.radians(np.arange(0,360,60)+30); p=[]
    for i in range(6):
        a,b=t[i],t[i]+np.pi/3; p+=[(r*np.cos(a),r*np.sin(a)),(r*.90*np.cos((a+b)/2),r*.90*np.sin((a+b)/2))]
    g=Polygon(p).difference(unary_union([Point(r*.60*np.cos(a+np.pi/6),r*.60*np.sin(a+np.pi/6)).buffer(r*.10,5) for a in t])); plate(q,g,.010,mat,.003,1,upright(),back=False); lathe(q,[(r*.42,0),(r*.40,.012),(r*.30,.018),(r*.22,.019),(r*.20,.034),(r*.12,.044),(0,.047)],mat,M=upright((0,-.009,0)),n=18); return q
def flower(r=.14,n=12,mat=GILT,t=.035,rings=1):
    """invented round flower with n petals, towards -y: petals are little troughs, a knob in the middle"""
    q=Mesh(); a=np.linspace(0,2*np.pi,n*8+1); rr=np.linspace(0,1,7); P=np.zeros((7,len(a),3)); pet=np.abs(np.cos(a*n/2))
    for j,k in enumerate(rr):
        edge=r*(1-.13*(1-pet**.6)*k**3); P[j,:,0]=edge*k*np.cos(a); P[j,:,1]=-(t*(1-k**2.6)*.55+t*.45*pet**.7*np.sin(np.pi*min(k*.93+.07,1))**.6*(k>0)); P[j,:,2]=edge*k*np.sin(a)
    P=P[::-1]; skin(q,P,mat,uv=np.stack([P[...,0],P[...,2]],-1),flip=False); B=q.b['solid']
    edge=np.c_[P[0,:,0],P[0,:,1],P[0,:,2]]; back=edge.copy(); back[:,1]=.004; skin(q,np.stack([back,edge]),mat); lathe(q,[(r*.20,0),(r*.20,.010),(r*.15,.018),(0,.022)],mat,M=upright((0,-t*.80,0)),n=16); return q
# ---- eaves and roof --------------------------------------------------------------------------------------------------------------
def side_places(X,Y):
    """front, right, back, left as places for what is drawn once per side; with the half length of each side"""
    return [(place((0,-Y,0)),X,Y),(place((X,0,0),math.pi/2),Y,X),(place((0,Y,0),math.pi),X,Y),(place((-X,0,0),-math.pi/2),Y,X)]
class Roof:
    """hip-and-gable roof. Xc,Yc half size over the eaves; f(t) height of the surface t metres in from the eave (middle); lift at the corner, falling off over `run` metres; xv verge, xg gable wall"""
    def __init__(s,Xc,Yc,prof,lift=.67,run=5.3,xv=6.55,xg=5.6,thick=(.29,.47),fade=3.2):
        from scipy.interpolate import PchipInterpolator as P
        s.Xc,s.Yc,s.lift,s.run,s.xv,s.xg,s.thick,s.fade=Xc,Yc,lift,run,xv,xg,thick,fade; p=np.array(prof,float); s.f=P(p[:,0],p[:,1])
    def rise(s,c): return np.maximum(0,1-np.asarray(c,float)/s.run)**3
    def F(s,t,c): t=np.asarray(t,float); return s.f(np.clip(t,0,s.Yc))+s.lift*s.rise(c)*np.maximum(0,1-t/s.fade)**1.6
    def th(s,c): return s.thick[0]+(s.thick[1]-s.thick[0])*s.rise(c)
def rag(n,a,seed,s=1.5):
    """small unevenness along an edge"""
    from scipy.ndimage import gaussian_filter1d as g
    r=np.random.default_rng(seed).normal(0,1,n); r=g(r,s); return a*r/max(r.std(),1e-9)
def dense(a,b,step,ends=.35):
    """points from a to b, closer together towards both ends"""
    n=max(8,int((b-a)/step)); u=np.linspace(-1,1,n); return (a+b)/2+(b-a)/2*(u*(1-ends)+ends*np.sin(u*np.pi/2))
def bark_roof(m,R,step=.10,seed=3,slope='hiwada',cut='hiwada_cut',soffit='sumi_old',inner=.42,gable=True,drop=.10,moss=.6):
    """the bark skin with its thick trimmed edge on all four sides, both verges, and the dark boards below the edge. inner = depth of those boards"""
    Xc,Yc=R.Xc,R.Yc; tv=Xc-R.xv; tg=Xc-R.xg; rng=np.random.default_rng(seed)
    from scipy.ndimage import gaussian_filter as G
    def lumps(sh,a): q=G(rng.normal(0,1,sh),1.1); w=G(rng.normal(0,1,sh),7); return a*(q/q.std()*.45+w/w.std())
    sd=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
    def slopes(H,D,tmax,front,M):
        ts=np.unique(np.r_[0,.006,.02,.05,np.arange(.10,tmax-step*.3,step),tmax,min(tv,tmax)]); nx=max(60,int(2*H/step)); u=dense(-1,1,2/nx)
        P=np.zeros((len(ts),len(u),3)); 
        for j,t in enumerate(ts):
            w=H-t if (t<=tv+1e-9 or not front) else R.xv; x=u*w; c=H-np.abs(x); z=R.F(t,c)
            if front and gable: z=z-drop*sd((np.abs(x)-(R.xv-.75))/.75)*sd((t-tv)/1.2)
            P[j]=np.c_[x,np.full(len(u),-(D-t)),z]
        q=lumps(P.shape[:2],.005); q[:, [0,-1]]=0; q[[0,1,2,-1]]=0; P[...,2]+=q; P[0,:,2]-=.012; P[1,:,2]-=.005
        uv=np.stack([P[...,0],np.broadcast_to(np.r_[0,np.cumsum(np.hypot(np.diff(ts),np.diff(R.f(np.clip(ts,0,R.Yc)))))][:,None],P.shape[:2])],-1); mo=np.interp(ts,[0,1.2,3.5,6],[.75,.45,.2,.1])*moss; _skinM(m,P,slope,uv,M,size=np.stack([np.broadcast_to(mo[:,None],P.shape[:2]),np.ones(P.shape[:2])],-1).reshape(-1,2)); return P,u
    def edge(H,D,M,sd_):
        x=dense(-H,H,step*.6); c=H-np.abs(x); th=R.th(c); zt=R.F(0*c,c)-.012; b0=.17; b=.17*np.ones_like(c); sc=(H-b0)/H; rr=rag(len(x),.004,sd_); rr[[0,-1]]=0; rows=[]; k=[(0,0),(.10,.30),(.34,.62),(.68,.86),(1,1.)]
        for a,v in k[::-1]: rows.append(np.c_[x*(1-(1-sc)*a),-(D-b*a)+(rr*(1-a)*.9+rag(len(x),.0025,sd_+int(a*90)+7)*np.r_[0,np.ones(len(x)-2),0])*(a>0),zt-th*v])
        rows.append(np.c_[x*(H-.035)/H,np.full(len(x),-(D-.035)),zt-.004]); P=np.stack(rows); uv=np.stack([np.broadcast_to(x,P.shape[:2]),P[...,2]-P[0,:,2]],-1); _skinM(m,P,cut,uv,M)      # the last row runs in below the bark: no gap
        a=(H-b0-inner)/H; lo=rows[0]; In=np.c_[x*a,np.full(len(x),-(D-b0-inner)),lo[:,2]+.035]; _skinM(m,np.stack([In,lo]),soffit,None,M,tint=(1.3,1.1,1.0)); return lo
    def _skinM(m,P,mat,uv,M,**k): q=Mesh(); skin(q,P,mat,uv=uv,**k); m.join(q,M)
    Fm,Bm=place((0,0,0)),place((0,0,0),math.pi); Rm,Lm=place((0,0,0),math.pi/2),place((0,0,0),-math.pi/2)
    for M in (Fm,Bm): slopes(Xc,Yc,Yc,True,M); edge(Xc,Yc,M,11)
    for M in (Rm,Lm): slopes(Yc,Xc,tg,False,M); edge(Yc,Xc,M,23)
    if gable:
        t=np.r_[np.linspace(tv-.02,Yc-1.2,34)[:-1],np.linspace(Yc-1.2,Yc-.001,26)]
        for sx in (-1,1):
            for sy in (-1,1):
                z=R.F(t,np.full(len(t),Xc-R.xv))-drop*sd((t-tv)/1.2); y=sy*(Yc-t); ds=np.gradient(z)/np.gradient(t); nl=np.hypot(1,ds); ny,nz=-sy*(-ds/nl)*1.,1/nl      # outward normal of the curve in the y-z plane
                oy,oz=sy*ds/nl,1/nl; rows=[]; rr=rag(len(t),.004,31+sx+2*sy); th=np.interp(t,[tv,tv+1.5,Yc-.6,Yc],[R.th(tv)*.95,.31,.31,.33]); lim=np.minimum(1,np.abs(y)/np.maximum(np.abs(oy*th),1e-6))
                for a,v in ((1,1.),(.68,.86),(.34,.62),(.10,.30),(0,0)): rows.append(np.c_[np.full(len(t),sx*(R.xv-.13*a))+sx*rr*(1-a),y-oy*th*v*lim,z-oz*th*v])
                P=np.stack(rows); L=np.r_[0,np.cumsum(np.hypot(np.diff(y),np.diff(z)))]; uv=np.stack([np.broadcast_to(L,P.shape[:2]),np.broadcast_to(np.array([0,.14,.38,.7,1.])[:,None]*.31,P.shape[:2])],-1); f=sx*sy>0
                q=Mesh(); skin(q,P,cut,uv=uv,flip=f); lo=rows[0]; In=lo.copy(); In[:,0]=sx*(R.xv-.13-.48); skin(q,np.stack([In,lo]),soffit,flip=f,tint=(1.3,1.1,1.)); m.join(q)
    return m
def eave_frame(m,R,X,Y,o,zk,step=S,ji=(.095,.135),hi=(.085,.105),slope=(.28,.145),zg=None,ends=(2.45,3.32),up=(.10,.22),board=WHITE,q=1.):
    """double row of parallel rafters all round with gilt ends. X,Y = half lengths of the post lines; o = distance of the purlin outside them, zk its top; ends = where the two rows end; up = how much the rows lift at the corner"""
    og,(e1,e2)=o,ends; z1=lambda y:zk-slope[0]*(y-og); zk2=z1(e1-.10)+ji[1]+.085; z2=lambda y:zk2-slope[1]*(y-(e1-.10)); ov=R.Xc-X
    rise=lambda c:np.maximum(0,1-np.asarray(c,float)/R.run)**3; bot1=lambda y,c:z1(y)+up[0]*rise(c)*np.clip((y-og)/(e1-og),0,1.2); bot2=lambda y,c:z2(y)+up[1]*rise(c)*np.clip((y-e1+.1)/(e2-e1+.1),0,1.2)+up[0]*rise(c)*np.clip(1-(y-e1+.1)/(e2-e1+.1),0,1)
    for M,H,_ in side_places(X,Y):
        n=int(round((H+e2)/step)); xs=(np.arange(-n,n)+.5)*step
        for x in xs:
            out=abs(x)-H; c=H+ov-abs(x); t=tone()
            if out<e1-.14:
                a=max(og-.16,out+.06); p,q_=(x,-a,bot1(a,c)),(x,-e1,bot1(e1,c)); bar(m,p,q_,*ji,RED,b=.004,M=M,tint=t); tip(m,q_,np.subtract(q_,p),*ji,.085,M=M)
            if out<e2-.14:
                a=max(e1-.32,out+.05); p,q_=(x,-a,bot2(a,c)),(x,-e2,bot2(e2,c)); bar(m,p,q_,*hi,RED,b=.004,M=M,tint=t); tip(m,q_,np.subtract(q_,p),*hi,.075,M=M)
        # boards over the rafters (seen from below), the two laths that carry the next row
        def sheet(y0,y1,f,h,mat,k=7,**kw):
            ys=np.linspace(y0,y1,k); u=dense(-1,1,.02); P=np.zeros((k,len(u),3))
            for j,y in enumerate(ys): xx=u*(H+y); P[j]=np.c_[xx,np.full(len(u),-y),f(y,H+ov-np.abs(xx))+h]
            g=Mesh(); skin(g,P,mat,flip=False,**kw); m.join(g,M)      # rows run outwards (towards -y): this order looks down
        sheet(og-.2,e1-.02,bot1,ji[1]-.004,board,tint=(1.05,1.05,1.05)); sheet(e1-.14,e2+.02,bot2,hi[1]-.004,board,tint=(1.05,1.05,1.05))
        def lath(y,f,z0,w,h,mat,d=0.,**kw):
            L=H+y-d; x=np.r_[dense(-L,L,.16)]; c=H+ov-np.abs(x); bow(m,np.c_[x,np.full(len(x),-y),f(y,c)+z0],w,h if np.ndim(h)==0 else h,mat,M=M,**kw)
        lath(e1-.05,bot1,ji[1],.09,.088,RED); lath(e2-.02,bot2,hi[1],.10,.07,RED)
        x=dense(-(H+e2+.03),H+e2+.03,.14); c=H+ov-np.abs(x); z0=bot2(e2,c)+hi[1]+.06; zt=np.maximum(R.F(0*c,np.maximum(c-.2,0))-.012-R.th(c)+.045,z0+.02); g=Mesh(); skin(g,np.stack([np.c_[x,np.full(len(x),-(e2+.045)),z0],np.c_[x*(1+.05/(H+e2)),np.full(len(x),-(e2+.095)),zt]]),RED,tint=(.95,.95,.95)); m.join(g,M)
        g=Mesh(); skin(g,np.stack([np.c_[x,np.full(len(x),-(e2-.02)),z0],np.c_[x,np.full(len(x),-(e2+.045)),z0]]),RED); m.join(g,M)
    return bot1,bot2,ov
def hip_rafters(m,R,X,Y,fn,og,ends,w=.20,h=(.27,.20)):
    """the two timbers on the diagonal of each corner, gilt at both ends"""
    b1,b2,ov=fn; e1,e2=ends
    for sx in (-1,1):
        for sy in (-1,1):
            d=unit(A(sx,sy,0)); at=lambda e,z:A(sx*(X+e),sy*(Y+e),z); es=np.linspace(-.3,e1+.10,10); P=[at(e,float(b1(max(e,0),ov-e if e>0 else ov))-.11) for e in es]; bow(m,P,w,h[0],RED); t=P[-1]-P[-2]; cap(m,P[-1],t,w,h[0],.20,mark='rim')
            es=np.linspace(e1-.25,e2+.10,7); P=[at(e,float(b2(e,max(ov-e,0)))-.035) for e in es]; bow(m,P,w*.92,h[1],RED); cap(m,P[-1],P[-1]-P[-2],w*.92,h[1],.18,mark='rim')
def gutter(m,L,o,z,M,r=.07,stays=1.37,mat='copper_green',drop=.14,back=.42,zs=None):
    """half-round copper gutter on thin stays; straight, longer than the eave"""
    t=np.radians(np.linspace(180,360,11)); out=[(r*np.cos(a),r*.95*np.sin(a)) for a in t]; inn=[((r-.006)*np.cos(a),(r-.006)*.95*np.sin(a)) for a in t[::-1]]; prof=[(-r-.008,.006),*out,(r+.008,.006),*inn]; Z=lambda x:z-drop*abs(x/L)
    sweep(m,prof,[(x,-o,Z(x)) for x in np.linspace(-L,L,9)],(0,0,1),mat,M=M,tint=(1,1,1))
    for s,zz in ((-1,z-drop),(1,z-drop)): lathe(m,[(0,-.006),(r,-.006),(r,.004),(0,.004)],mat,n=14,arc=(np.pi,2*np.pi),M=M@frame((s*(L-.004),-o,zz),(1e-9,1,0),(0,0,1),(1,0,0)))
    for e in (-1,1): tube(m,[(e*(L-.05),-o,Z(L)-r*.8),(e*(L-.05),-o,Z(L)-.27)],.030,mat,14,M=M); lathe(m,[(0,.002),(.034,0),(.036,.004),(.036,.022),(.034,.026)],mat,n=14,M=M@move(e*(L-.05),-o,Z(L)-.272))      # short outlet at both ends
    n=int(2*L/stays)
    for i in range(n):
        x=-L+(i+.5)*2*L/n; z0=z; z=Z(x); q=[(x+.0,-o+r*np.cos(a)*1.06,z+r*np.sin(a)*1.04) for a in np.radians(np.linspace(-5,-185,9))]; q=[(x,-o+r+.012,z+.05)]+q; tube(m,q,.007,'iron',6,M=M); sweep(m,[(-.012,-.002),(.012,-.002),(.012,.002),(-.012,.002)],[(x,-o+np.cos(a)*(r+.003),z+np.sin(a)*(r*.95+.003)) for a in np.radians(np.linspace(180,360,9))],[(0,np.cos(a),np.sin(a)) for a in np.radians(np.linspace(180,360,9))],mat,M=M,tint=(.8,.8,.8),caps=False)
        if zs is not None: tube(m,[(x,-o+.03,z+.02),(x,-o+back*.5,z+.10),(x,-o+back,zs)],.007,'iron',6,M=M)
        z=z0
def ridge_box(m,x0,x1,z,lift=.2,w=.50,h=(.12,.24,.16),mat='sumi_old',bosses=(),r=.14,y=0.,tint=(1.5,1.25,1.15),power=2.4,face=(.52,.50,.52)):
    """box ridge: lower moulding, panel, rounded upper moulding; bends up towards both ends; gilt flowers on both faces"""
    X=max(abs(x0),abs(x1)); x=dense(x0,x1,.22); zz=z+lift*np.abs(x/X)**power; a=w/2; h1,h2,h3=h
    prof=[(-a-.10,-.10),(a+.10,-.10),(a+.10,h1*.45),(a+.06,h1*.62),(a+.06,h1),(a,h1),(a,h1+h2),(a+.07,h1+h2),(a+.07,h1+h2+h3*.30),(a+.12,h1+h2+h3*.30),(a+.12,h1+h2+h3*.72),(a*.6,h1+h2+h3),(-a*.6,h1+h2+h3),(-a-.12,h1+h2+h3*.72),(-a-.12,h1+h2+h3*.30),(-a-.07,h1+h2+h3*.30),(-a-.07,h1+h2),(-a,h1+h2),(-a,h1),(-a-.06,h1),(-a-.06,h1*.62),(-a-.10,h1*.45)]
    sweep(m,prof,np.c_[x,np.full(len(x),y),zz],(0,0,1),mat,tint=tint,crease=20); f=flower(r)
    zt=lambda u:z+lift*np.abs(u/X)**power; n=max(2,int((x1-x0)/.92)); e=np.linspace(x0+.02,x1-.02,n+1)      # faces of sheet copper in lengths, a standing seam between them
    for s in (-1,1):
        for p,q in zip(e[:-1],e[1:]): t=np.linspace(p+.008,q-.008,4); bow(m,np.c_[t,np.full(4,y+s*(a+.004)),zt(t)+h1+.004],.010,h2-.008,'copper_brown',b=.002,tint=tuple(np.array(face)*(.9+.2*((i_:=int(abs(p)*7)%5)/4))))
        for p in e[1:-1]: bar(m,(p,y+s*(a+.008),float(zt(p))+h1),(p,y+s*(a+.008),float(zt(p))+h1+h2),.018,.022,'copper_brown',b=.003,up=(0,1,0),mid=True,tint=face)
    for b in bosses:      # the flowers stand proud of the mouldings, on a short drum
        zb=zt(b)+h1+h2*.5
        for s in (0,1): M=place((b,y+(-1,1)[s]*(a+.085),zb),s*math.pi); m.join(f,M); lathe(m,[(r*.84,-.085),(r*.84,.004)],GILT,n=28,M=M@upright())
PAINT=dict(shu_new=(.95,.72,.72),shu_mid=(.97,.78,.78),gold=(1.05,.95,.78),green=(1.0,1.3,1.3))      # the halls were repainted with the traditional deep vermilion: redder than the orange of the torii; gilding a little warmer
def finish(m,wear=.35):
    """last coat: colour of the paint; plaster below the eaves stays clean"""
    for B in m.b.values():
        for i,(mt,ti,sz) in enumerate(zip(B['mat'],B['tint'],B['size'])):
            ti=np.array(ti,'f4'); sz=np.array(sz,'f4')
            for k,c in PAINT.items():
                if k in m.names: z=mt[:,0]==m.names.index(k); ti[z]*=np.array(c,'f4')
            if WHITE in m.names: z=mt[:,0]==m.names.index(WHITE); sz[z]=(0,wear)
            if GILT in m.names: z=mt[:,0]==m.names.index(GILT); sz[z]=(0,.25)
            B['tint'][i],B['size'][i]=ti,sz
def heal(m):
    """slivers in tight curls that look away from their own normals get the normal of their face; returns how many (they are all below a few mm2)"""
    k=0; big=0.
    for B in m.b.values():
        a={q:np.concatenate(v) for q,v in B.items() if q!='n'}; p,T,n=a['pos'].astype(float),a['tri'],a['nrm']; f=np.cross(p[T[:,1]]-p[T[:,0]],p[T[:,2]]-p[T[:,0]]); l=np.linalg.norm(f,axis=1); w=np.where(((f*n[T].mean(1)).sum(1)<0)&(l>1e-10))[0]; k+=len(w); big=max(big,l[w].max()/2 if len(w) else 0)
        if len(w):
            i=T[w].ravel(); o=len(p)
            for q in a:
                if q!='tri': a[q]=np.concatenate([a[q],np.repeat(unit(f[w]),3,0).astype('f4') if q=='nrm' else a[q][i]])
            a['tri']=T.copy(); a['tri'][w]=np.arange(len(i)).reshape(-1,3)+o
        for q in a: B[q]=[a[q]]
        B['n']=[len(a['pos'])]
    return k,'largest %.1f mm2'%(big*1e6)
def gable_roof(m,x0,x1,D,prof,thick=.22,lift=.08,run=1.6,verge=(1,1),inner=.30,step=.09,seed=5,slope='hiwada',cut='hiwada_cut',soffit='sumi_old',b0=.12,moss=.7):
    """plain two-sided bark roof along x: D = half depth over the eaves, prof = (metres in from the eave, height). verge 1 = open end with its trimmed edge, 0 = end that meets a wall. Returns f(y distance from the middle, x)"""
    from scipy.interpolate import PchipInterpolator as I; from scipy.ndimage import gaussian_filter as G
    p=np.array(prof,float); f=I(p[:,0],p[:,1]); rng=np.random.default_rng(seed); li=lambda x:lift*(verge[0]*np.maximum(0,1-(x-x0)/run)**2.5+verge[1]*np.maximum(0,1-(x1-x)/run)**2.5); F=lambda t,x:f(np.clip(t,0,D))+li(x)
    xs=dense(x0,x1,step); ts=np.unique(np.r_[0,.006,.02,.05,np.arange(.10,D-.03,step),D])
    for s in (-1,1):
        X,T=np.meshgrid(xs,ts); Z=F(T,X); q=G(rng.normal(0,1,X.shape),1.1); w=G(rng.normal(0,1,X.shape),6); q=.004*(q/q.std()*.45+w/w.std()); q[:,[0,-1]]=0; q[[0,1,2,-1]]=0; Z=Z+q; Z[0]-=.010; Z[1]-=.004; P=np.stack([X,s*(D-T),Z],-1); L=np.r_[0,np.cumsum(np.hypot(np.diff(ts),np.diff(f(ts))))]; skin(m,P,slope,uv=np.stack([X,np.broadcast_to(L[:,None],X.shape)],-1),flip=s>0,size=np.stack([np.interp(T,[0,D],[.8,.25])*moss,np.ones(T.shape)],-1).reshape(-1,2))
        zt=F(0*xs,xs)-.010; rr=rag(len(xs),.003,seed+s); rows=[np.c_[np.where(xs<x0+1e-9,x0+verge[0]*b0*a,np.where(xs>x1-1e-9,x1-verge[1]*b0*a,xs)),s*(D-b0*a+rr*(1-a)*(a>0)*1.1),zt-thick*v] for a,v in ((1,1.),(.68,.86),(.34,.62),(.10,.30),(0,0))]; rows.append(np.c_[xs,np.full(len(xs),s*(D-.035)),zt-.004]); P=np.stack(rows); skin(m,P,cut,uv=np.stack([P[...,0],P[...,2]-P[0,:,2]],-1),flip=s>0); lo=rows[0]; In=lo.copy(); In[:,1]-=s*inner; In[:,2]+=.03; skin(m,np.stack([In,lo]),soffit,flip=s>0,tint=(1.3,1.1,1.))
        for e,(xx,v) in enumerate(((x0,verge[0]),(x1,verge[1]))):
            if not v: continue
            sg=-1 if e==0 else 1; t=np.r_[np.linspace(0,D-.6,20)[:-1],np.linspace(D-.6,D-.001,16)]; z=F(t,np.full(len(t),xx))-.006; d=np.gradient(z)/np.gradient(t); nl=np.hypot(1,d); y=s*(D-t); lim=np.minimum(1,np.abs(y)/np.maximum(np.abs(d/nl*thick),1e-6)); rows=[]
            for a,v_ in ((1,1.),(.68,.86),(.34,.62),(.10,.30),(0,0)): yy=y-s*(-d/nl)*thick*v_*lim*-1.; ins=s*b0*a*np.clip(1-t/.25,0,1); rows.append(np.c_[np.full(len(t),xx-sg*b0*a),y-s*d/nl*thick*v_*lim*(t>.25)*np.clip((t-.25)/.3,0,1)-ins,z-thick*v_/nl*np.clip(1,0,1)])
            P=np.stack(rows); Ls=np.r_[0,np.cumsum(np.hypot(np.diff(y),np.diff(z)))]; fl=(s*sg>0); skin(m,P,cut,uv=np.stack([np.broadcast_to(Ls,P.shape[:2]),np.broadcast_to(np.array([0,.14,.38,.7,1.])[:,None]*thick,P.shape[:2])],-1),flip=fl); lo=rows[0]; In=lo.copy(); In[:,0]-=sg*.34; skin(m,np.stack([In,lo]),soffit,flip=fl,tint=(1.3,1.1,1.))
    return F
