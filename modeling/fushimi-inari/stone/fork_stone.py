"""Where the two tunnels begin: front paving, kerbs, drain with its bend, the first metres of both ways, laid out from a photograph stone by stone; and the two columns of the stone torii. Called by paths.py and props/torii_stone.py."""
import sys,os; H_=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[H_,H_+'/site',H_+'/match',H_+'/stone',H_+'/props',H_+'/halls']
from kit import *; import p07; from p07_posts import tangent; from p07_rows import Torii,yb; import importlib.util as _u; _s=_u.spec_from_file_location('sitefork',H_+'/site/fork.py'); SF=_u.module_from_spec(_s); _s.loader.exec_module(SF)
from shapely.geometry import Polygon,Point,box,LineString; from plan import HILL; from shapely.ops import unary_union; import shapely
V=np.array(json.load(open(H_+'/match/fork.json'))['v']); ROWS=json.load(open(H_+'/match/fork_rows.json')); CAM=p07.parts(V)[0]; zz=SF.plane; G=SF.G; W=SF.W; LW,RW=SF.way('LEFT'),SF.way('RIGHT')
on=lambda x,y,z=None:CAM.on(x,y,z if z is not None else (lambda a,b:float(zz(a,b))))      # the point of the ground that stands at a pixel of the photograph
have=lambda a,b:a if os.path.exists(TEX+'/%s_a.jpg'%a) else b
def heal(m): import wood; wood.heal(m)
import slabs as SL, pc; from shapely.ops import split
def collar_tint(pr,tt,r,Rr,t,R):
    """dark dirty seam round the column, top worn pale, edge below dark with damp"""
    a=pr[:,0][:,None]; z=pr[:,1][:,None]; u=np.clip((a-r)/(Rr-r),0,1.05); w=sum(c*np.sin(k*tt+p) for c,k,p in zip((.5,.35,.3,.2),(2,5,9,17),R.uniform(0,6.28,4)))[None]; seam=np.exp(-np.clip((u-.05)/(.15+.05*w),0,9)**2); worn=np.exp(-((u-.52-.06*w)/.26)**2); low=np.clip(1.15-z/(.070+.012*w),0,1)*(u>.8); k=.86*(1-.80*seam)*(1+.26*worn)*(1-.60*low); c=np.stack([k*(1+.05*seam),k*(1-.03*seam),k*(1-.16*seam-.10*low)],-1); return c.reshape(-1,3).astype('f4')
def soil():
    """trodden earth beside the front paving and round the columns: uneven, pebbles sunk into it"""
    from scipy.ndimage import gaussian_filter as gf
    m=Mesh(); R=np.random.default_rng(5); st=.02; neck_=unary_union([neck()[1],Polygon([SF.to_frame(HILL.at(s_,d_)[0][0]) for s_,d_ in [(HILL.len-3.5,.84),(HILL.len-6.4,.84),(HILL.len-6.4,-.84),(HILL.len-3.5,-.84)]])]).buffer(.03); X,Y=np.meshgrid(np.arange(-3.1,3.11,st),np.arange(-1.1,3.56,st)); nz=lambda a:(lambda n:n/n.std())(gf(R.normal(0,1,X.shape),a)); pv=unary_union([Polygon(SF.J['paved']),neck_]).buffer(.04).buffer(-.04); q=shapely.points(X,Y); d=shapely.distance(q,pv); ins=shapely.contains_xy(pv.buffer(-.05),X,Y); E=-.026-.010*np.clip(d/.5,0,1)+.0042*nz(.7)+.0050*nz(2.)+.0055*nz(6)+.006*nz(14); Z=G(X,Y,False)+np.where(ins,-.13,E)
    w=nz(7); W=np.stack([np.clip(.42+.30*w,0,1),np.full(X.shape,.72),np.clip(.02+.05*nz(9),0,1)],-1); skin(m,np.stack([X,Y,Z],-1),'mix:litter+soil+moss',uv=np.stack([X,Y],-1),tint=W.reshape(-1,3))
    h=lambda x,y:float(Z[int(round((y+1.1)/st)),int(round((x+3.1)/st))]); cl=[(ROWS['stone_'+k][0],ROWS['stone_'+k][1],ROWS['stone_'+k][4]) for k in 'ab']
    def spot(near,far=.9):
        """a free place on the earth, denser along the edges"""
        while True:
            z_=R.random(); x,y=(R.uniform(.95,1.95)*(1 if z_<.24 else -1),R.uniform(1.15,2.72)) if z_<.48 else (R.uniform(-2.3,2.2),R.uniform(2.95,3.55)) if z_<.90 else (R.uniform(-2.7,2.7),R.uniform(-.7,3.5)); k=shapely.distance(Point(x,y),pv)
            if .004<k<far and not any(math.hypot(x-a,y-b)<c-.004 for a,b,c in cl) and R.random()<.22+.78*np.exp(-k/near): return x,y
    def stone(x,y,r,sink,g,n=7,m_=11):      # no two alike: dented, tilted, angular ones among round ones
        th=np.linspace(-.5*np.pi,.5*np.pi,n); ph=np.linspace(0,2*np.pi,m_); D=1+.20*gf(R.normal(0,1,(n,m_-1)),(.9,1.1),mode=('nearest','wrap'))*2.2; D=np.c_[D,D[:,:1]]; D[0]=D[0].mean(); D[-1]=D[-1].mean(); P=np.stack([np.cos(th)[:,None]*np.cos(ph)*D,np.cos(th)[:,None]*np.sin(ph)*D*R.uniform(.6,.95),np.sin(th)[:,None]*D*R.uniform(.5,.8)],-1)*r; M=turn('z',R.uniform(0,360))@turn('x',R.normal(0,16))@turn('y',R.normal(0,16)); P=P@M[:3,:3].T+A(x,y,h(x,y)+r*sink); skin(m,P,'pebble',tint=tuple(A(g,g*R.uniform(.95,1.01),g*R.uniform(.90,1.10))))
    for _ in range(560): r=float(np.clip(np.exp(R.normal(math.log(.0092),.42)),.004,.018)); stone(*spot(.30),r,R.uniform(-.55,.05),R.uniform(.07,.26))
    for _ in range(2600): r=float(np.exp(R.normal(math.log(.0021),.35))); stone(*spot(.35),r,R.uniform(-.1,.5),R.uniform(.05,.34),4,6)      # grit
    V=[];T=[];U=[];C=[];o=0      # crumbled leaves, stalks, some whole leaves, pressed into it
    for q in range(3400):
        x,y=spot(.22 if y_hi(q) else .40); l=float(np.exp(R.normal(math.log(.015 if q%3 else .038),.40))); w=l*R.uniform(.28,.62); a=R.uniform(0,6.28); e=R.uniform(-.25,.45); v=np.linspace(0,1,4); hw=np.interp(v,[0,.3,.7,1],[.15,1,.85,.05 if q%5==0 else R.uniform(.1,.8)])*w/2; X=np.stack([-hw,0*hw,hw],1); Y=np.repeat(((v-.5)*l)[:,None],3,1); Zl=e*np.abs(X)+R.uniform(-.15,.5)*((v[:,None]-.5)**2)*l+.0006*R.normal(0,1,X.shape); Zl=Zl-Zl.min()+R.uniform(-.0015,.0025)+h(x,y); V.append(np.stack([X*math.cos(a)-Y*math.sin(a)+x,X*math.sin(a)+Y*math.cos(a)+y,Zl],-1).reshape(-1,3)); T.append(grid_tri(4,3)+o); o+=12; U.append(np.stack([np.tile([0,.5,1.],(4,1)),np.repeat(v[:,None],3,1)],-1).reshape(-1,2)); C.append(np.tile(A(.94,R.uniform(.90,1.),R.uniform(.88,1.12))*R.uniform(.30,1.15),(12,1)))
    V=np.array(V); U=np.array(U); C=np.array(C); G_=grid_tri(4,3); sp=R.choice(5,len(V),p=(.12,.20,.24,.26,.18))
    for i_,nm in enumerate(('dry_brown','dry_dark','dry_tan','dry_grey','dry_pale')): b=sp==i_; n_=int(b.sum()); m.add('leaf',V[b].reshape(-1,3),(G_[None]+12*np.arange(n_)[:,None,None]).reshape(-1,3),U[b].reshape(-1,2),nm,nrm=(0,0,1),tint=C[b].reshape(-1,3))
    return m
y_hi=lambda q:q%3
def columns():
    """both columns with their collars, every one with its own girth, lean and lettering; in the frame of the fork"""
    al=Mesh()
    for key,sd,txt in (('a',1,((-.060,'大正|八年|六月吉日|'+NAME),(.048,'{壬戌二月　建之}'))),('b',-1,((.0,'{十二代目}|'+NAME),))):
        x,y,r,le,Rr,t=ROWS['stone_'+key]; m=Mesh(); N=96; st=2*np.pi*r/N; zg=float(zz(x,y)); a0=dict(a=.0,b=0.)[key]; mat=have('q7_column_'+key,'granite_old')
        face=math.atan2(-y,-x)      # towards the camera
        def F(p): r_=r*(1-.028*p[...,1])+.0011*pc.wave(np.stack([p[...,0]*1.,p[...,1]*.6,0*p[...,0]],-1),3+ord(key),.34); a=face+p[...,0]/r; c=np.stack([x+sd*le*p[...,1],np.full(p.shape[:-1],y),zg+p[...,1]],-1); return c+np.stack([(r_+p[...,2])*np.cos(a),(r_+p[...,2])*np.sin(a),0*a],-1)
        zq=np.linspace(.1,3.1,400); hz=lambda y:float(np.interp(-y,-CAM.see(F(np.c_[0*zq,zq,0*zq]))[0][:,1],zq)); cols=[]
        for (x0,word,size,y0,y1) in COLT[key]:      # place round the column, text, size, from and to which row of the photograph
            n_=len(word.replace('{','').replace('}','')); H_=hz(y0)-hz(y1); g,hh=pc.text(word,size,top=hz(y0),pitch=H_/n_/size,font=pc.SYUKU,rough=2.8); g=g.buffer(size*.042); cols.append(shapely.affinity.translate(g,x0,0))
        g=unary_union(cols); k=30; lo,hi=.25,3.05
        pc.carve(m,g,(-k*st,lo,k*st,hi),mat,F=F,strips=st,depth=.0125,slope=1.05,levels=5,size=(.5,1.),fill=have('q7_collar','granite_old'),fill_tint=(.62,.60,.52)); xs=np.arange(k,N-k+1)*st; pc.surf(m,F,xs,np.linspace(lo,hi,22),mat,size=(.5,1.)); xa=np.arange(-k,N-k+1)*st; pc.surf(m,F,xa,np.linspace(-.15,lo,8),mat,size=(.7,1.)); pc.surf(m,F,xa,np.linspace(hi,3.3,4),mat)
        R=np.random.default_rng(ord(key)); tt=np.linspace(0,2*np.pi,97); pr=pc_curve([(Rr*1.01,-.2),(Rr*1.012,.012),(Rr*1.0,.045),(Rr*.965,.078),(Rr*.89,t*.93),(Rr*.78,t),(r*1.10,t*1.005),(r*1.045,t*.93),(r*.97,t*.84)]); ph=R.uniform(0,6,4); kk=1+.010*np.sin(2*tt+ph[0])+.006*np.sin(5*tt+ph[1]); kk[-1]=kk[0]
        P=np.stack([np.stack([x+a*(kk if a>r*1.1 else 1)*np.cos(tt),y+a*(kk if a>r*1.1 else 1)*np.sin(tt),zg+z+.003*np.sin(3*tt+ph[2])*(z>.03)],-1) for a,z in pr]); P[:,-1]=P[:,0]; skin(m,P,have('q7_collar','granite_old'),uv=np.stack([np.broadcast_to(tt*Rr*.85,(len(pr),97)),np.repeat(np.r_[0,np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))][:,None],97,1)],-1),size=(.8,1.),tint=collar_tint(pr,tt,r,Rr,t,R)); al.join(m)
    return al
NAME='夕月山五郎左衛門'      # invented
COLT=dict(a=[(-.008,NAME,.104,122,494),(-.010,'六月吉日',.074,8,112),(.060,'壬戌年建',.066,-14,124)],b=[(.030,NAME,.112,128,492),(.030,'十二代目',.066,24,124),(.104,'施主一同',.064,10,118)])
def pc_curve(p,n=18):
    from scipy.interpolate import PchipInterpolator as Pc
    p=np.asarray(p,float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; u=np.linspace(0,t[-1],n); return np.c_[Pc(t,p[:,0])(u),Pc(t,p[:,1])(u)]
px_=lambda pts:np.array([on(*p)[:2] for p in pts])
# lines of the floor in the photograph, left to right
KF=[(60,737),(207,729),(430,711.7),(725,690),(855,704),(1010,723.5),(1057,731),(1240,752)]      # front edge of the kerb before the drain
GB,GF=[(60,700),(115,698),(217,693),(430,678),(600,668.5),(726,662)],[(60,719),(115,717),(430,696),(725,678.5)]      # grating: far and near edge, left part
GB2,GF2=[(726,662),(855,675),(1050,695),(1163,710),(1240,719)],[(725,678.5),(855,691),(1050,713),(1163,727),(1240,737)]
KB=[(60,689),(117,686),(245,675),(293,674),(497,660),(541,658),(725,650),(747,651),(785,655),(990,674),(1040,680),(1163,693),(1240,702)]      # far edge of the kerb behind it
def line_at(P,x): P=np.asarray(P,float); return np.interp(x,P[:,0],P[:,1])
def poly(pts): return Polygon(px_(pts)).buffer(0)
def stones(polys,mat,name,joint=.008,deep=.10,rnd=.007,seed=0,tint=(.93,1.07),bump=.0014,step=.0016,tone=None,mortar=.0026,mtint=(1,1,1)):
    """slabs of any outline: edges rounded, faces undulating, each a little different in height and colour"""
    from scipy.spatial import Delaunay
    m=Mesh(); R=np.random.default_rng(seed)
    for i,g in enumerate(polys):
        g=g.buffer(-joint/2-rnd,join_style='mitre')
        for g in getattr(g,'geoms',[g]):
            if g.area<1e-4: continue
            g=g.buffer(rnd*.7).simplify(.0008); dz=R.normal(0,step); tl=R.normal(0,.0016,2); c=np.array(g.centroid.coords[0]); ph=R.uniform(0,9,2) if mat!='q7_front' else np.array([2.2,-1.5]); f=lambda p:zz(p[:,0],p[:,1])+dz+(p-c)@tl+bump*(pc.wave(np.c_[p,0*p[:,0]],seed+i,.33)*.8+.5*pc.wave(np.c_[p,0*p[:,0]],seed+i+40,.09)); ring=np.array(g.exterior.segmentize(.035).coords)[:-1]; ring=ring if g.exterior.is_ccw else ring[::-1]; x0,y0,x1,y1=g.bounds; X,Y=np.meshgrid(np.arange(x0,x1,.045),np.arange(y0,y1,.045)); I=np.c_[X.ravel(),Y.ravel()]; I=I[shapely.contains_xy(g.buffer(-.018),I[:,0],I[:,1])]; P=np.r_[ring,I]; T=Delaunay(P,qhull_options='QJ').simplices; ct=P[T].mean(1); T=T[shapely.contains_xy(g,ct[:,0],ct[:,1])]; a=P[T]; cr=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,1,1]-a[:,0,1])*(a[:,2,0]-a[:,0,0]); T=T[np.abs(cr)>1e-8]; cr=cr[np.abs(cr)>1e-8]; T[cr<0]=T[cr<0][:,::-1]; tn=tuple(R.uniform(*tint)*(1+R.normal(0,.008,3))*(np.array(tone[i]) if tone else 1)); e=1e-3; z=f(P); N=unit(np.c_[-(f(P+(e,0))-z)/e,-(f(P+(0,e))-z)/e,np.ones(len(P))]); n=len(ring); d=unit(np.roll(ring,-1,0)-np.roll(ring,1,0)); no=np.c_[d[:,1],-d[:,0]]; N[:n]=unit(N[:n]+np.c_[no*.45,0*no[:,0]]); m.add('solid',np.c_[P,z],T,P+ph,mat,nrm=N,tint=tn,size=(.3,1))
            chip=1+.5*pc.wave(np.c_[ring,0*ring[:,0]],seed+i+80,.05); L=[(0,0,.45)]+[(rnd*np.sin(q)*chip,-rnd*(1-np.cos(q))*chip,np.sin(q)) for q in (.7,1.45)]+[(rnd*chip*1.02,-deep,1.)]; rows_=[np.c_[ring+no*np.reshape(o,(-1,1) if np.ndim(o) else ()),z[:n]+h] for o,h,_ in L]; nr=[unit(np.c_[no*q,np.full(n,math.sqrt(max(1-q*q,0)))]) for *_,q in L]; rr=np.stack([np.r_[q,q[:1]] for q in rows_]); nn=np.stack([np.r_[q,q[:1]] for q in nr]); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[ring,ring[:1]],axis=0),axis=1))]; T=grid_tri(len(L),n+1); m.add('solid',rr.reshape(-1,3),T[:,::-1],np.stack([np.broadcast_to(u,(len(L),n+1)),np.broadcast_to(np.array([0,.005,.010,.010+deep])[:,None],(len(L),n+1))],-1).reshape(-1,2)+ph,mat,nrm=nn.reshape(-1,3),tint=tuple(np.array(tn)*.96),size=(.9,1))
    if mortar:      # the joints are filled, flush and sandy
        J=unary_union([g.buffer(.006) for g in polys]).difference(unary_union([g.buffer(-joint/2-rnd*.9,join_style='mitre') for g in polys]))
        J=J.intersection(unary_union([g.buffer(joint) for g in polys]).buffer(-joint-.005))      # only between stones, not round the outer edge
        for g in getattr(J,'geoms',[J]):
            if g.geom_type=='Polygon' and g.area>1e-6:
                for T in tris(g.segmentize(.08)): m.add('solid',np.c_[T,zz(T[:,0],T[:,1])-mortar],[(0,1,2)],T,'q7_mortar',nrm=(0,0,1),tint=mtint)
    heal(m); return m
def keep(name,m): heal(m); q=Mesh(); q.join(m,W); heal(q); check(q,name); save('stone/'+name,q)      # stone pieces are stored in world coordinates
GQ=lambda q:G(q[:,0],q[:,1],False)
class Lay:
    """a way of the frame in the manner of fi.Line: at(s,d) -> points, directions"""
    def __init__(s,Y): s.Y=Y
    def at(s,S,D=0.): S=np.atleast_1d(np.asarray(S,float)); D=np.broadcast_to(np.asarray(D,float),S.shape); P=s.Y.at(S,0.); h=np.interp(S,s.Y.S,s.Y.h); return np.stack([P[:,0]-D*np.cos(h),P[:,1]-D*np.sin(h)],-1),np.stack([-np.sin(h),np.cos(h)],-1)
LL,RL=Lay(LW),Lay(RW)
def neck(done=None):
    """the paving between the front rows and the way that comes up the hill, laid like the rest of it (photographs 43, 16, 07): border stones along straight edges, two rows in the flare, a joint across at the waist, three lanes with cross joints out of step. Returns stones, outline"""
    from shapely.ops import polygonize; e1,e0=[tuple(SF.to_frame(HILL.at(HILL.len-3.6,d)[0][0])) for d in (.82,-.82)]; oL=[(-1.41,2.71),(-1.04,1.48),(-.845,.78),e1]; oR=[(1.37,2.73),(1.09,1.50),(.885,.70),e0]
    def inner(P,w):      # a line beside the edge, w further in
        P=np.array(P); d=np.diff(P,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); n=np.c_[-d[:,1],d[:,0]]; n*=np.sign((n*(-P[:-1]+A(0,1.)))[:,0:1]*1.); m=np.r_[n[:1],(n[1:]+n[:-1])/2,n[-1:]]; return [tuple(q) for q in P+m*w]
    iL,iR=inner(oL,.150),inner(oR,.150); xL=lambda y:float(np.interp(y,[q[1] for q in iL][::-1],[q[0] for q in iL][::-1])); xR=lambda y:float(np.interp(y,[q[1] for q in iR][::-1],[q[0] for q in iR][::-1])); r3=[(-1.25,1.52),(-.93,1.57),(-.42,1.62),(.13,1.71),(.57,1.78),(1.02,1.74),(1.3,1.73)]; yr=lambda x:float(np.interp(x,[q[0] for q in r3],[q[1] for q in r3]))
    a=lambda x:1.17+.045*x; b=lambda x:.74-.045*x; jx=lambda x:float(np.interp(x,[e1[0],e0[0]],[e1[1],e0[1]])); W_=1.6; L=[LineString(oL+oR[::-1]+oL[:1]),LineString(iL),LineString(iR),LineString(r3),LineString([(-W_,a(-W_)),(W_,a(W_))]),LineString([(-W_,b(-W_)),(W_,b(W_))])]
    up=lambda x0,f,x1,g:L.append(LineString([(x0,f(x0)-.02),(x1,g(x1)+.02)])); up(-.20,a,-.26,yr); up(.30,a,.36,yr); up(-.42,b,-.48,a); up(.10,b,.10,a); up(.52,b,.58,a)
    lx=[(-.245,-.235),(.215,.200)]; [up(x1,jx,x0,b) for x0,x1 in lx]; cross=lambda x0,x1,y,t=.01:L.append(LineString([(x0-.02,y-t),(x1+.02,y+t)])); cross(xL(.45),lx[0][0],.44); cross(lx[0][0],lx[1][0],.16,-.01); cross(lx[1][0],xR(.5),.40); cross(lx[0][0],lx[1][0],.60)
    cross(-1.05,xL(.3),.27); cross(xR(.1),1.05,.13); cross(-1.15,xL(1.0),.95); cross(xR(1.15),1.2,1.02); out=Polygon(oL+oR[::-1]); S_=[p for p in polygonize(unary_union(L)) if out.buffer(.001).contains(p.representative_point()) and p.representative_point().y<yr(p.representative_point().x)]
    if done is not None: S_=[q for p in S_ for q in getattr(p.difference(done),'geoms',[p.difference(done)]) if q.area>.004]
    return S_,unary_union(S_)
def dirty(m,seed=7,k=.45):
    """trodden in and never washed: darker than fresh granite, brown stains that do not care for the joints, paler where everybody walks"""
    R=np.random.default_rng(seed); W_=[(R.uniform(0,6.28),np.exp(R.uniform(np.log(.08),np.log(1.2))),R.uniform(0,6.28)) for _ in range(70)]
    for B in m.b.values():
        for j,p in enumerate(B['pos']): x,y=np.asarray(p,float)[:,0],np.asarray(p,float)[:,1]; n=sum(l**.5*np.sin((x*np.cos(a)+y*np.sin(a))*6.28/l+f) for a,l,f in W_)/3.1; st=np.clip((n+.25)/2.0,0,1)[:,None]; mid=.10*np.exp(-(x/.45)**2)[:,None]; B['tint'][j]=(np.asarray(B['tint'][j])*k*A(1.07,1.,.85)*(1+mid)*(1-st*A(.26,.31,.40))*(1+.05*np.clip(-n,-1,1.5))[:,None]).astype('f4')
    return m
def paving():
    near_=[(-700,1500),(2000,1500)]; L0=lambda x:(line_at(KF,x)); J1=[(250,725.9),(248,740),(208,853),(150,1020)]; Le=[(207,729),(153,853),(70,1040)]; J9=[(1010,723.5),(1040,787),(1072,853),(1165,1040)]; Re=[(1057,731),(1127,853),(1235,1040)]
    r1=[(237,789),(404,773.5),(538,757.5),(664,752),(783,738.5),(855,731.5),(1016,733)]; r2=[(206,860),(425,843),(550,832),(668,820.5),(698,817.5),(842,805.5),(1041,789)]; r3=[(155,1005),(425,985),(700,955),(900,930),(1120,945)]
    y1,y2,y3=(lambda x:line_at(r1,x)),(lambda x:line_at(r2,x)),(lambda x:line_at(r3,x)); cut=lambda P,f0,f1:[p for p in P]
    def quad(a,b,ft,fb,n=7):      # between two slanting lines a, b and two long rows
        x=lambda P,y:np.interp(y,[q[1] for q in P],[q[0] for q in P])
        def corner(P,f):
            y=np.mean([q[1] for q in P])
            for _ in range(30): y=f(x(P,y))
            return float(x(P,y)),float(y)
        tl,tr,bl,br=corner(a,ft),corner(b,ft),corner(a,fb),corner(b,fb); top=[(u,ft(u)) for u in np.linspace(tl[0],tr[0],n)]; bot=[(u,fb(u)) for u in np.linspace(br[0],bl[0],n)]; return poly(top+bot)
    ln=lambda *p:list(p); J4=ln((520,690),(538,757)); J6=ln((742,690),(783,738.5),(800,760)); J3=ln((407,765),(393,850)); J5=ln((660,745),(700,818)); J8=ln((842,805),(857,827),(905,910),(925,945)); J8b=ln((550,832),(556,870),(566,985))
    P=[poly(Le[:1]+[(u,L0(u)) for u in (222,236,250)]+J1[1:]+Le[::-1][:2])]; P+=[quad(J1,J4,L0,y1),quad(J4,J6,L0,y1),quad(J6,J9,L0,y1),quad(J1,J3,y1,y2),quad(J3,J5,y1,y2),quad(J5,J9,y1,y2),quad(J1,J8b,y2,y3),quad(J8b,J8,y2,y3),quad(J8,J9,y2,y3)]
    P+=[poly([(1010,723.5),(1035,727.5),(1057,731)]+Re[1:]+J9[::-1][:3])]; 
    done=unary_union(P); P+=neck(done)[0]
    keep('fork',dirty(stones(P,have('q7_front','granite_pave'),'front',seed=3,joint=.010,tint=(.78,1.16),rnd=.005,mortar=.0055,mtint=(.62,.52,.44))))
    # kerbs: the strip before and behind the grating
    def strip(far,nearl,xs,mat,name,seed): keep(name,dirty(stones([poly([(u,line_at(far,u)) for u in np.linspace(a,b,5)]+[(u,line_at(nearl,u)) for u in np.linspace(b,a,5)]) for a,b in zip(xs[:-1],xs[1:])],mat,name,joint=.006,seed=seed,rnd=.005,mortar=.004,mtint=(.75,.72,.70)),9,.54))
    gf=GF+GF2[1:]; gb=GB+GB2[1:]; strip(gf,KF,[60,262,470,725,905,1052,1240],have('q7_kerb','granite_pave'),'fork_kerb_front',11); strip(KB,gb,[60,245,420,620,725,860,1020,1130,1240],have('q7_kerb','granite_pave'),'fork_kerb_back',17)
    # the two ways into the tunnels: one wide stone across, long ones on both sides
    for n,Y,lay,S,first in (('left',LW,LL,SF.OWN['LEFT'],LC),('right',RW,RL,SF.OWN['RIGHT'],RC)):
        m=Mesh(); mat=have('q7_way','granite_pave'); R=np.random.default_rng(len(n)); kb=lambda d:start(Y,d)
        for (d0,d1),cut_ in (((-.385,.385),first['c']),((.385,.555),first['l']),((-.555,-.385),first['r'])):
            s=[None]+list(cut_); 
            while s[-1]<S-.05: e=s[-1]+(R.uniform(.28,.52) if d1-d0>.5 else R.uniform(.60,.95)); s.append(S if S-e<.3 else e)
            Q=[]
            for a,b in zip(s[:-1],s[1:]): sa0,sa1=(a,a) if a is not None else (kb(d0),kb(d1)); Q.append([lay.at(sa0,d1)[0][0],lay.at(sa1 if a is not None else sa0,d0)[0][0],lay.at(b,d0)[0][0],lay.at(b,d1)[0][0]]) if a is not None else Q.append([lay.at(kb(d1),d1)[0][0],lay.at(kb(d0),d0)[0][0],lay.at(b,d0)[0][0],lay.at(b,d1)[0][0]])
            Q=np.array(Q)
            if n=='right' and d1-d0>.5: SL.slabs(m,Q[:1],GQ(Q[:1].reshape(-1,2)).reshape(-1,4),have('q7_chisel',mat),joint=.008,round_=.008,bump=.0016,step=0,tilt=0,seed=3,tint=(1,1.01),moss=(.05,.8),hue=0,inner=5,corner=.010); Q=Q[1:]
            SL.slabs(m,Q,GQ(Q.reshape(-1,2)).reshape(-1,4),mat,joint=.008,round_=.008,bump=.0016,step=.0022,tilt=.0016,seed=int(d0*100)+60,tint=(.90,1.10),moss=(.05,.8),hue=.012,inner=5,corner=.010)
        sg=np.arange(-.50,S,.12)      # earth in the two long joints
        for d in (-.385,.385): w_=[(lambda p:np.c_[p,GQ(p)-.0072])(lay.at(sg,np.full(len(sg),d+e))[0]) for e in (-.0062,.0062)]; skin(m,np.stack(w_),'q7_mortar',flip=True,tint=(.66,.55,.47))
        heal(m); keep('fork_way_'+n,m)
def start(Y,d):
    """where the edge d of a way meets the kerb"""
    s=np.linspace(-.6,.9,301); p,w=CAM.see(Y.at(s,d)); e=p[:,1]-line_at(KB,p[:,0]); i=np.flatnonzero((e[:-1]>0)&(e[1:]<=0)); return float(s[i[0]]) if len(i) else 0.
def s_at(Y,d,y): s=np.linspace(-.4,14,2800); p,_=CAM.see(Y.at(s,d)); return float(np.interp(-y,-p[:,1],s))
LC=dict(c=[s_at(LW,0,y) for y in (628.5,602,583,566,549,533,519,507)],l=[s_at(LW,.47,y) for y in (614,548,505)],r=[s_at(LW,-.47,y) for y in (631,600,540)])
RC=dict(c=[s_at(RW,0,y) for y in (623,575.5,556,538.5,515.5,501)],l=[s_at(RW,.47,y) for y in (563.5,533.5,500)],r=[s_at(RW,-.47,y) for y in (611,577,541.5)])
def drain():
    m=Mesh(); mat=have('q7_iron','iron')
    def piece(a0,a1,b0,b1,seed,tint):      # a0,a1 far edge, b0,b1 near edge on the ground
        L=(np.linalg.norm(a1-a0)+np.linalg.norm(b1-b0))/2; w=(np.linalg.norm(a0-b0)+np.linalg.norm(a1-b1))/2; n=max(4,int(round(L/.0235))); q=Mesh(); P=box(0,0,1,1); holes=[]; bx,by=.0055/L,.010/w; g=(1-2*by)/3
        for j in range(3):
            for i in range(n): x=(i+.5)/n; y=by+(j+.5)*g; sx,hx,hy=.0045/L,.0050/L,g*.41; holes.append(Polygon([(x-hx-sx,y-hy),(x+hx-sx,y-hy),(x+hx+sx,y+hy),(x-hx+sx,y+hy)]))
        P=box(bx,by*.4,1-bx,1-by*.4).difference(unary_union(holes)); pc.plate(q,shapely.affinity.scale(P,L,w,origin=(0,0)),.016,mat,bev=.0014,seg=1,tint=tint,size=(.2,1.2))
        def F(p): u,v=(p[...,0]/L)[...,None],(p[...,1]/w)[...,None]; X=(b0*(1-u)+b1*u)*(1-v)+(a0*(1-u)+a1*u)*v; return np.concatenate([X,(zz(X[...,0],X[...,1])-.0195+p[...,2])[...,None]],-1)
        m.join(pc.bend(q,F))
    R=np.random.default_rng(4)
    for far,nr,ends,tn in ((GB,GF,[60,140,290,420,560,726],[(1.05,1.15,1.3),(.95,1.05,1.2),(.62,.56,.55),(.55,.48,.47),(.45,.45,.50)]),(GB2,GF2,[726,923,1049,1172,1240],[(.66,.44,.38),(.58,.45,.42),(1.05,1.15,1.3),(1.05,1.15,1.3)])):
        for a,b,t in zip(ends[:-1],ends[1:],tn): f=lambda P,x:on(x,line_at(P,x))[:2]; piece(f(far,a),f(far,b),f(nr,a),f(nr,b),int(a),t)
    # the dark channel below
    for far,nr,xs in ((GB,GF,np.linspace(60,726,12)),(GB2,GF2,np.linspace(726,1240,10))): a=np.array([on(x,line_at(far,x)) for x in xs]); b=np.array([on(x,line_at(nr,x)) for x in xs]); a[:,2]-=.17; b[:,2]-=.17; skin(m,np.stack([b,a]),'sumi_foot',tint=(.35,.33,.32))
    heal(m); keep('fork_drain',m)
def main(): paving(); drain(); keep('fork_soil',soil())
if __name__=='__main__': main()
