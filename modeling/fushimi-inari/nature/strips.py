"""What lies between the paving and the posts of the two tunnels: dark soil, small flat pebbles, the wavy black edging, dead evergreen leaves, crumbs, a seedling.
Pieces of 0.5 m (they overlap a little, so that they can follow the sharp bends): x along the way, y from the paving outwards, y=0 stands 0.785 m from the middle of the way, z=0 = top of the paving.
strip_<open|bare|thin|mid|full>_<a..f> (open = pebbles up to the posts, no edging; the others have it), crumbs_<a..c> (1 m, on the paving, y=0 in the middle of the way).
python3 strips.py make | place | all"""
from veg import *; from scipy.ndimage import gaussian_filter
RES=.004; HL=.25; EX=.272; GX0,GX1,GY0,GY1=-.56,.56,-.40,.36; NX,NY=int(round((GX1-GX0)/RES))+1,int(round((GY1-GY0)/RES))+1; PAVE=-.232      # edge of the paving in y
cell=lambda x,y:(np.clip(((y-GY0)/RES).round().astype(int),0,NY-1),np.clip(((x-GX0)/RES).round().astype(int),0,NX-1))
# ---------------------------------------------------------------- dead leaves
def dry(rs,w,st,cup,arc,twist,wave,cut=None,fine=True,stalk=True):
    """one dead leaf, length 1, rib up the middle: bent across (cup, radians from rib to edge), along (arc), twisted; cut = where it is broken off"""
    ys=np.array([0,.08,.24,.42,.60,.78,.91,1.]) if fine else np.array([0,.12,.38,.66,.88,1.]); hw=np.interp(ys,[0]+[a for a,_ in st]+[1.],[.03]+[b for _,b in st]+[.0])*w/2; hw*=1+rs.normal(0,.05,len(ys)); us=np.array([-1,-.52,0,.52,1]) if fine else np.array([-1.,0,1.]); 
    if cut: k=ys<=cut; ys=np.r_[ys[k],cut]; hw=np.r_[hw[k],np.interp(cut,np.linspace(0,1,len(hw)),hw)]
    n,c=len(ys),len(us); X=us[None]*hw[:,None]; Y=np.repeat(ys[:,None],c,1)+(rs.uniform(-.05,.05,c)[None]*(np.arange(n)==n-1)[:,None] if cut else 0); cu=cup*(1+.35*np.sin(ys*3+rs.uniform(0,6)))[:,None]; R=(w/2)/np.where(np.abs(cu)<.03,.03,cu); ph=X/R; x,z=R*np.sin(ph),R*(1-np.cos(ph)); z=z+wave*np.sin(ys[:,None]*rs.uniform(9,16)+rs.uniform(0,6)+us[None]*1.5)*np.abs(us)[None]*w*.5
    t=twist*(ys[:,None]-.5); x,z=x*np.cos(t)-z*np.sin(t),x*np.sin(t)+z*np.cos(t); Ra=1/(arc if abs(arc)>.03 else .03); a=(Y-.5)/Ra; y=(Ra-z)*np.sin(a)+.5-.5; z2=Ra-(Ra-z)*np.cos(a); V=np.stack([x,y,z2],-1); T=grid_tri(n,c); u=np.clip(us[None]*np.where(hw.max()>0,hw/hw.max(),0)[:,None]*.47+.5,0,1); UV=np.stack([u,np.repeat(ys[:,None],c,1)],-1); col=np.ones((n,c))*rs.uniform(.80,1.15,(n,1))*np.where(np.abs(us)>.9,rs.uniform(.70,1.),1.)[None]; V=V.reshape(-1,3); UV=UV.reshape(-1,2); col=col.ravel()
    if stalk and not cut or stalk and rs.random()<.5: k=len(V); b=V[c//2]; V=np.r_[V,[b+(-.008,-.10,.01),b+(.008,-.10,.01),b+(0,.02,.002)]]; T=np.r_[T,[(k,k+1,k+2)]]; UV=np.r_[UV,[(.49,0),(.51,0),(.5,.1)]]; col=np.r_[col,[1.1]*3]
    f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); ok=np.linalg.norm(f,axis=1)>1e-9; T=T[ok]; f=f[ok]; N=np.zeros_like(V); [np.add.at(N,T[:,j],f) for j in range(3)]; return dict(V=V,T=T,N=unit(N),UV=UV,C=col[:,None]*np.ones(3))
ST=dict(oak=[(.10,.34),(.30,.74),(.52,1.),(.72,.90),(.88,.48),(.96,.16)],shii=[(.10,.42),(.28,.86),(.46,1.),(.66,.80),(.84,.40),(.95,.12)],broad=[(.08,.45),(.25,.85),(.45,1.),(.68,.90),(.86,.52),(.95,.2)])
def leaf_kinds(fine=True):
    rs=RNG(1500); L=[]
    for i in range(24):
        k=('oak','shii','oak','shii','broad','oak')[i%6]; w={'oak':.42,'shii':.37,'broad':.54}[k]*rs.uniform(.85,1.15); L.append(dry(rs,w,ST[k],cup=rs.choice([1,1,-1])*abs(rs.normal(.75,.50)),arc=rs.normal(.25,.75),twist=rs.normal(0,.75),wave=rs.uniform(.05,.30),cut=rs.uniform(.40,.85) if i%4==3 else None,fine=fine))
    return L
# colour of dead leaves, measured against photographs: far less orange than one thinks
DRY=dict(dry_pale=((.60,.43,.235),.82,.20),dry_tan=((.410,.215,.075),.80,.20),dry_grey=((.275,.182,.100),.86,.14),dry_brown=((.285,.110,.026),.78,.18),dry_dark=((.088,.044,.020),.74,.08),dry_red=((.310,.098,.024),.76,.20),dry_ochre=((.45,.255,.050),.80,.28))      # the gloss of the surface adds grey, so the colours are more saturated than what one sees
def colours():
    from veins import blade_pic,Image; A_={}
    for i,(k,(c,r,t)) in enumerate(DRY.items()):
        rs=RNG(80+i); C=blade_pic(rs,c,True); C=C*np.array(c)/C.mean((0,1)); f='leaf_v_%s.png'%k; im=Image.fromarray((SRGB(np.clip(C,0,1))*255+.5).astype('u1')); im.save(TEX+'/'+f); A_[k]=dict(color=c,rough=r,trans=t,through=(1.25,1.1,.85),vary=.5,file=f,px=list(im.size),alpha=False)
    leaves_json(A_)
SHARE=[('dry_pale',.10),('dry_tan',.22),('dry_grey',.13),('dry_brown',.28),('dry_dark',.18),('dry_red',.07),('dry_ochre',.02)]
class Bed:
    """a ground of heights on which things are laid one after another, each resting on what is there"""
    def __init__(s,rs): s.rs=rs; s.m=Mesh(); s.H=np.zeros((NY,NX)); s.F=Foliage(); s.tw=[]
    def soil(s,top=-.034):
        rs=s.rs; yy=np.linspace(GY0,GY1,NY)[:,None]; n=gaussian_filter(rs.normal(0,1,(NY,NX)),9); n/=n.std(); n2=gaussian_filter(rs.normal(0,1,(NY,NX)),3); n2/=n2.std(); n3=gaussian_filter(rs.normal(0,1,(NY,NX)),1.4); n3/=n3.std(); z=top+.006*n+.0030*n2+.0016*n3-.10*np.clip((yy-.27)/.09,0,1)**2; s.H=np.where(yy<PAVE,0.,z)
        x=np.linspace(-.285,.285,47); y=np.linspace(-.25,.36,50); Y,X=np.meshgrid(y,x,indexing='ij'); Z=s.H[cell(X,np.maximum(Y,PAVE+.006))]; Z=np.where(Y<PAVE,Z,Z); t=1.25*(1+.16*n[cell(X,np.maximum(Y,PAVE+.006))]); skin(s.m,np.stack([X,Y,Z],-1),'soil',uv=np.stack([X+rs.uniform(0,9),Y],-1),tint=(t[...,None]*A(1.,.98,.95)).reshape(-1,3),size=(.25,0))
    def pebbles(s,n,ylo,yhi,mean=.0265,level=-.010,clump=None):
        """flat river stones, 1.2 to 4.5 cm long, blue grey; only the upper half is built"""
        rs=s.rs; a=np.clip(mean*np.exp(rs.normal(0,.33,n)),.011,.050); a=np.sort(a)[::-1]; a=a[np.argsort(np.arange(n)+rs.uniform(-n*.5,n*.5,n))]; V,T,N,C,U=[],[],[],[],[]; o=0
        for r in a/2:
            c=np.c_[rs.uniform(-EX,EX,8),rs.uniform(ylo,yhi,8)]
            if clump is not None: c=c[clump(c[:,0],c[:,1])>rs.random(len(c))] 
            if not len(c): continue
            b=r*rs.uniform(.62,.90); h=r*rs.uniform(.46,.74); ang=rs.uniform(0,np.pi); ca,sa=np.cos(ang),np.sin(ang); g=np.array([(0,0),(.7,0),(-.7,0),(0,.7),(0,-.7)])*(r,b); fx,fy=g[:,0]*ca-g[:,1]*sa,g[:,0]*sa+g[:,1]*ca; z=np.array([s.H[cell(x+fx,y+fy)].mean() for x,y in c]); i=int(np.argmin(z)); x,y=c[i]
            if z[i]>level: continue
            hh=s.H[cell(x+fx,y+fy)]; gx=(hh[1]-hh[2])/(1.4*r); gy=(hh[3]-hh[4])/(1.4*b); gx,gy=np.clip([gx,gy],-.45,.45)+rs.normal(0,.10,2); z0=np.quantile(hh,.55)+h*.55; k=9 if r>.0115 else 7 if r>.008 else 6; la=np.radians((-22,18,52)) if r>.0095 else np.radians((-15,35)); th=np.linspace(0,2*np.pi,k,endpoint=False)+rs.uniform(0,1); q=rs.uniform(-.10,.10,4); rim=1+q[0]*np.cos(th)+q[1]*np.cos(2*th+1)+q[2]*np.sin(3*th)
            P=np.concatenate([np.c_[r*np.cos(l)*np.cos(th)*rim,b*np.cos(l)*np.sin(th)*rim,np.full(k,h*np.sin(l))] for l in la]+[[(0,0,h*.99)]]); nn=unit(P/A(r,b,h)**2); P[:,2]+=P[:,0]*gx+P[:,1]*gy; nn=unit(nn-np.c_[nn[:,2]*gx,nn[:,2]*gy,0*nn[:,2]]); R=lambda Q:np.c_[Q[:,0]*ca-Q[:,1]*sa,Q[:,0]*sa+Q[:,1]*ca,Q[:,2]]; P=R(P)+(x,y,z0); nn=R(nn); t=[]; 
            for l in range(len(la)-1):
                for j in range(k): e,f=l*k+j,l*k+(j+1)%k; t+=[(e,f,f+k),(e,f+k,e+k)]
            e=(len(la)-1)*k; t+=[(e+j,e+(j+1)%k,len(P)-1) for j in range(k)]; tone=np.clip(np.exp(rs.normal(-.66,.46)),.20,1.9); w=rs.random(); hue=A(.93,1.,1.09) if w<.70 else A(1.,1.,1.) if w<.90 else A(1.18,1.,.80); V.append(P); N.append(nn); T.append(np.array(t)+o); o+=len(P); C.append(np.ones((len(P),3))*hue*tone); U.append(P[:,:2]+rs.uniform(0,3,2))
            m=18; tt=rs.uniform(0,6.28,m*3); rr=np.sqrt(rs.uniform(0,1,m*3)); px,py=r*rr*np.cos(tt),b*rr*np.sin(tt); jx,jy=x+px*ca-py*sa,y+px*sa+py*ca; c_=cell(jx,jy); s.H[c_]=np.maximum(s.H[c_],z0+h*np.sqrt(1-rr*rr*.98)+px*gx+py*gy)
        if V: s.m.add('solid',np.concatenate(V),np.concatenate(T),np.concatenate(U),'pebble',nrm=np.concatenate(N),tint=np.concatenate(C),size=(.10,0))
    def leaves(s,n,pos,LK,size=(.052,.098),share=SHARE,tilt=.13,press=.78,dark=0.):
        """lay n leaves down one after another; pos(n) gives the places"""
        rs=s.rs; P=pos(n); names=[a for a,_ in share]; p=np.array([b for _,b in share]); M=rs.choice(len(names),n,p=p/p.sum()); acc={}
        for (x,y),mi in zip(P,M):
            t=LK[rs.integers(len(LK))]; l=rs.uniform(*size)*(.8 if rs.random()<.15 else 1); V=t['V']*l; N=t['N']; 
            if rs.random()<.5: V=V*(1,-1,-1); N=N*(1,-1,-1)      # turned over about its width
            a=rs.uniform(0,6.283); ca,sa=np.cos(a),np.sin(a); R=lambda Q:np.c_[Q[:,0]*ca-Q[:,1]*sa,Q[:,0]*sa+Q[:,1]*ca,Q[:,2]]; V,N=R(V),R(N); h=s.H[cell(V[:,0]+x,V[:,1]+y)]; B=np.c_[V[:,:2],np.ones(len(V))]; g=np.linalg.lstsq(B,h,rcond=None)[0]; gx,gy=np.clip(g[:2],-.6,.6)*.85+rs.normal(0,tilt,2); k=unit(A(-gx,-gy,1.)); ex=unit(A(1,0,0)-k*k[0]); ey=np.cross(k,ex); Q=V[:,:1]*ex+V[:,1:2]*ey+V[:,2:]*k; N=N[:,:1]*ex+N[:,1:2]*ey+N[:,2:]*k; h=s.H[cell(Q[:,0]+x,Q[:,1]+y)]; z=np.quantile(h-Q[:,2],press)+.0006; Q=Q+(x,y,z); q=names[mi]; c=t['C']*np.exp(rs.normal(0,.27))*(1+rs.normal(0,.04,3)); acc.setdefault(q,[]).append((Q,t['T'],N,t['UV'],c))
            T=t['T']; S=np.concatenate([Q,Q[T].mean(1),(Q[T[:,0]]+Q[T[:,1]])/2,(Q[T[:,1]]+Q[T[:,2]])/2,(Q[T[:,0]]+Q[T[:,2]])/2]); c_=cell(S[:,0],S[:,1]); s.H[c_]=np.maximum(s.H[c_],np.minimum(S[:,2],s.H[c_]+.012)+.0006)
        for q,L in acc.items(): o=np.r_[0,np.cumsum([len(a[0]) for a in L])[:-1]]; s.m.add('leaf',np.concatenate([a[0] for a in L]),np.concatenate([a[1]+b for a,b in zip(L,o)]),np.concatenate([a[3] for a in L]),q,nrm=np.concatenate([a[2] for a in L]),tint=np.clip(np.concatenate([a[4] for a in L]),.4,1.7))
    def crumbs(s,n,pos,size=(.004,.016)):
        """broken bits of leaf, bark and earth"""
        rs=s.rs; P=pos(n); z=s.H[cell(P[:,0],P[:,1])]+.0012; a=rs.uniform(0,6.28,n); d=np.c_[np.cos(a),np.sin(a),rs.normal(0,.25,n)]; nn=unit(UP+ball(rs,n)*.35); bit=[tpl([(0,0,0),(-.3,.45,.05),(.1,1,.12),(.34,.5,-.02)],[(0,3,1),(1,3,2)]),tpl([(0,0,0),(-.22,.7,.08),(.3,.8,0)],[(0,2,1)])]; M=rs.random(n)
        for q,lo,hi in (('dry_tan',0,.34),('dry_brown',.34,.64),('dry_dark',.64,.88),('dry_pale',.88,1.)): g=(M>=lo)&(M<hi); s.F.add(q,bit,np.c_[P,z][g],d[g],nn[g],rs.uniform(*size,g.sum()),tone(rs,g.sum(),.2,.04))
    def twig(s,n,pos):
        rs=s.rs
        for x,y in pos(n): a=rs.uniform(0,6.28); l=rs.uniform(.03,.12); t=np.linspace(-.5,.5,4); q=np.c_[x+np.cos(a)*l*t+rs.normal(0,.003,4),y+np.sin(a)*l*t+rs.normal(0,.003,4)]; s.tw.append((np.c_[q,s.H[cell(q[:,0],q[:,1])].max()*.6+s.H[cell(q[:,0],q[:,1])]*.4+.001],np.linspace(.0013,.0006,4)*rs.uniform(.8,1.5)))
    def edging(s,neat=True,y0=-.072):
        """cast black edging, 10 mm thick, rounded and dusty on top, 45 mm high: in waves, or torn loose and snaking about, half buried"""
        rs=s.rs; t_=np.linspace(0,np.pi,5); prof=[(.0036,-.034),(.0036,.0115)]+[(.0036*np.cos(a),.0115+.0036*np.sin(a)) for a in t_[1:-1]]+[(-.0036,.0115),(-.0036,-.034)]
        if neat: L=[(np.linspace(-.252,.252,34),lambda x:y0+.0125*np.sin(x*2*np.pi*6),.004+rs.normal(0,.001),0.)]
        else: k=rs.uniform(11,19); ph=rs.uniform(0,6); am=rs.uniform(.014,.027); off=y0+rs.uniform(-.045,.02); sl=rs.normal(0,.14); a0=rs.uniform(-.27,-.10); a1=rs.uniform(.12,.27); L=[(np.linspace(a0,a1,26),lambda t:off+am*np.sin(t*k+ph)+sl*t,rs.uniform(-.002,.008),rs.normal(0,.22))]
        for x,f,up,lean in L:
            y=f(x); z=s.H[cell(x,y)].mean()*.5-.006+up+(.006 if neat else .010)*np.sin(x*(9 if neat else 14)+rs.uniform(0,6)); P=np.c_[x,y,z]; d=unit(np.gradient(P,axis=0)); r=unit(np.cross(d,UP)); dust=np.exp(gaussian_filter(rs.normal(0,1.6,len(x)),2)); Q=np.stack([P+r*(a+b*lean)+UP*b for a,b in prof]); C=np.stack([(2.9 if b>.0125 else 1.8 if b>.005 else 1.1)*dust for a,b in prof]); skin(s.m,Q,'black_rubber',tint=(C[...,None]*A(1.,.97,.93)).reshape(-1,3),size=(0,0))
            for j in (-1,0,1): c_=cell(x+r[:,0]*.004*j+r[:,0]*.015*lean,y+r[:,1]*.004*j+r[:,1]*.015*lean); s.H[c_]=np.maximum(s.H[c_],z+.0155)
    def seedling(s,x,y):
        rs=s.rs; n=rs.integers(3,7); a=np.arange(n)*2.4+rs.uniform(0,6); h=rs.uniform(.015,.05); z=s.H[cell(A(x),A(y))][0]; O=np.c_[np.full(n,x),np.full(n,y),z+h*rs.uniform(.6,1,n)]; s.tw.append((np.array([(x,y,z-.01),(x+.004,y,z+h*.5),(x,y,z+h)]),A(.0009,.0008,.0006))); s.F.add('fern',[blade(.42,[(.22,.6),(.5,1.),(.8,.62)],stalk=.1,droop=.3,fold=.12)],O,np.c_[np.cos(a),np.sin(a),rs.uniform(.1,.7,n)],UP[None]+.2*ball(rs,n),rs.uniform(.018,.042,n),tone(rs,n,.1,.1)*1.25)
    def done(s,name,damp=.21,**k):      # damp = factor on all colours: in photograph 10 leaves and pebbles are half as bright as the paving, and that is damp stone (0.077)
        s.F.build(s.m,s.rs); rods(s.m,s.tw,'dry_dark',3,(1.5,1.4,1.3),bucket='leaf'); [B.__setitem__('tint',[t*damp*(.82 if n=='solid' else 1.) for t in B['tint']]) for n,B in s.m.b.items()]; check(s.m,name); keep(name,s.m,kind='strip',**k)
KIND=dict(open=(7,0.,55),bare=(11,0.,60),thin=(26,.30,70),mid=(120,.65,120),full=(960,1.,360))      # leaves per piece, share of a closed carpet, crumbs
def piece(kind,v):
    rs=RNG(1600+10*list(KIND).index(kind)+v); b=Bed(rs); n,cl,nc=KIND[kind]; LF,LC=leaf_kinds(True),leaf_kinds(False); b.soil(-.034); edge=kind=='bare' or kind=='thin' and v<3 or kind=='mid' and v==0; cx=rs.uniform(-EX,EX,3); cy=rs.normal(.02,.09,3); wx=rs.uniform(0,6,2)
    wob=lambda x:.5+.5*np.sin(x*9.1+wx[0])*np.sin(x*5.3+wx[1]); U=lambda k,lo,hi:np.c_[rs.uniform(-EX,EX,k),rs.uniform(lo,hi,k)]
    if kind in('open','bare','thin'): b.pebbles(640 if edge else 1050,PAVE+.008,-.082 if edge else .11,level=-.006 if edge else -.012); edge and b.pebbles(30,-.06,.10,level=-.020)
    elif kind=='mid': b.pebbles(540,PAVE+.010,.06,level=-.011,clump=lambda x,y:np.clip(1.25*wob(x)+.25-2.2*np.maximum(y,0),.05,1))
    else: b.pebbles(190,PAVE+.010,.10,level=-.014,clump=lambda x,y:np.clip(1.5*wob(x)-.35,.05,1)*(y<.05))
    if edge: b.edging(True); b.crumbs(210,lambda k:U(k,-.060,.16),(.004,.020)); b.leaves(5,lambda k:U(k,-.05,.06),LC,size=(.035,.08),press=.6)      # earth, bits and a few leaves between edging and posts
    def heap(k):      # thick against the posts and in hollows, thin next to the stone
        if cl<.5: return U(k,PAVE+.01,.06)
        q=U(4*k,PAVE-.004,.24)
        if kind=='full': w=np.where(q[:,1]<PAVE+.045,1.5,1.)*(.55+.45*(1-wob(q[:,0])*(q[:,1]<-.05)))
        else: w=np.clip(.30+1.1*(q[:,1]-PAVE)/.30,0,1.15)*(.35+.65*np.exp(-(((q[:,0]-cx[:,None])/.16)**2+((q[:,1]-cy[:,None])/.12)**2)).sum(0).clip(0,1))*(.45+.55*(1-wob(q[:,0])))
        return q[rs.choice(len(q),k,replace=False,p=w/w.sum())]
    b.crumbs(nc*2,lambda k:U(k,PAVE-.02,.22)); k1=int(n*.68); b.leaves(k1,heap,LC,size=(.026,.060),press=.60); 
    if kind=='full' or kind=='mid' and not edge and v!=3: b.edging(False)
    b.crumbs(nc,lambda k:U(k,PAVE-.04,.22)); b.twig(int(2+cl*4),lambda k:U(k,PAVE+.02,.2)); b.leaves(n-k1,heap,LF,size=(.030,.068),press=.72)
    cr=dict(open=1,bare=1,thin=2,mid=5,full=9)[kind]; b.leaves(cr,lambda k:np.c_[rs.uniform(-HL,HL,k),PAVE-np.abs(rs.normal(0,.045,k))+.01],LF,size=(.035,.075),press=.9,tilt=.06)      # on the edge of the stone
    if rs.random()<.45: b.seedling(rs.uniform(-.2,.2),rs.uniform(-.02,.08))
    b.done('strip_%s_%s'%(kind,'abcdef'[v]),leaves=n)
def crumb_sheet(v):
    """what the broom left on the stone: bits, a few whole leaves, more along the joints (+-.385) and edges"""
    rs=RNG(1700+v); b=Bed(rs); b.H[:]=0; global GY0,GY1; n=(26,46,80)[v]; y=lambda k:np.where(rs.random(k)<.45,rs.choice([-.385,.385,-.5,.5],k)+rs.normal(0,.030,k),rs.uniform(-.54,.54,k)); at=lambda k:np.c_[rs.uniform(-.5,.5,k),y(k)]; b.crumbs(n,at,(.003,.014)); b.leaves((2,4,8)[v],at,leaf_kinds(True),size=(.040,.085),press=.92,tilt=.04); b.done('crumbs_'+'abc'[v])
def make():
    colours(); [piece(k,v) for k in KIND for v in range(6)]; [crumb_sheet(v) for v in range(3)]; [floor(k,v) for k in FLOOR for v in range(3)]
FLOOR=dict(small=(230,90),thin=(150,120),mid=(420,220),full=(900,320))      # leaves and crumbs on a square metre
def floor(kind,v):
    """leaves on the forest floor: about 1 m across with a ragged edge, lies on the soil of the land"""
    global GX0,GX1,GY0,GY1,NX,NY; old=(GX0,GX1,GY0,GY1,NX,NY); GX0,GX1,GY0,GY1=-.70,.70,-.70,.70; NX=NY=int(round(1.4/RES))+1; rs=RNG(1750+10*list(FLOOR).index(kind)+v); b=Bed(rs); n,nc=FLOOR[kind]; g=gaussian_filter(rs.normal(0,1,(NY,NX)),12); b.H=.004*g/g.std(); Rd=.36 if kind=='small' else .63; cx=rs.uniform(-.7,.7,(5,2))*Rd
    def at(k): q=rs.uniform(-Rd,Rd,(5*k,2)); r=np.linalg.norm(q,axis=1); w=np.clip((Rd-r)/(.25*Rd),0,1)*(.30+.70*np.exp(-((q[:,None]-cx[None])**2).sum(2)/.045).sum(1).clip(0,1)); return q[rs.choice(len(q),k,replace=False,p=w/w.sum())]
    k1=int(n*.70); b.crumbs(nc,at); b.leaves(k1,at,leaf_kinds(False),size=(.035,.085),press=.60,tilt=.10); b.twig(dict(small=2,thin=3,mid=6,full=8)[kind],at); b.leaves(n-k1,at,leaf_kinds(True),size=(.040,.095),press=.72); b.done('floor_%s_%s'%(kind,'abc'[v]),damp=A(.36,.40,.52),leaves=n); GX0,GX1,GY0,GY1,NX,NY=old
# ---------------------------------------------------------------- where: both tunnels
# what the photographs show: (tunnel, side +1 left going up, from, to, kind); elsewhere a slow noise decides
SEEN=[('right',1,52,72,'full'),('right',-1,52,72,'full'),('right',1,0,8,'mid'),('right',-1,0,8,'full'),('left',1,0,9,'thin'),('left',-1,0,6,'full'),('left',-1,71.24,90,'bare'),('left',1,71.24,90,'bare'),('left',-1,59.74,71.24,'open'),('left',1,59.74,71.24,'open'),('left',1,9.,19.,'open'),('left',-1,14.,19.,'open')]
def state(name,s,geo):
    """the bed as it is today, on both ways from end to end (pieces of match/own_strips.py): litter in drifts where the old draw had much of it, dry river stones with sand, grit and broken leaves where it had little, dark fine gravel at the shady bend of the right way. Seed and order of the draw are older and stay"""
    p=geo.split('_'); k=p[1] if p[0]=='strip' else None
    if k is None: return geo.replace('crumbs_','crumblit_')
    if name=='left' and s<16.: k2='lit'
    elif name=='right' and s>46.: k2='dim' if s>58. or k!='full' else 'lit'
    else: k2='lit' if k in('mid','full') else 'dry'
    return geo.replace('strip_%s'%k,'strip_'+k2)
def place():
    sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/site'); from plan import LEFT0 as LEFT,RIGHT      # drawn along the surveyed line; night_stretch.strips() moves the pieces onto the bend of photograph 33
    rs=RNG(1800); L=[]
    def add(geo,line,s,d,turned):
        p,t=line.at(s,d); f=line.at(s,0.)[1][0]; h=.3; e=(ground([line.at(min(s+h,line.len),0)[0][0]])[0]-ground([line.at(max(s-h,0),0)[0][0]])[0])/(min(s+h,line.len)-max(s-h,0)); x=unit(A(f[0],f[1],e))*(-1 if turned else 1); z=unit(A(-f[0]*e,-f[1]*e,1.)); y=np.cross(z,x); c=ground([line.at(s,0)[0][0]])[0]; geo=state('left' if line is LEFT else 'right',s,geo); L.append(dict(geo='plants/'+geo,m=[round(float(v),5) for v in np.c_[x,y,z,A(p[0][0],p[0][1],c)].ravel()]))
    for name,line in (('right',RIGHT),('left',LEFT)):
        t=np.arange(0,line.len,.02)
        for sd in (1,-1):
            o,_=line.at(t,np.full(len(t),sd*.785)); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))]; S_=np.interp(np.arange(.88,u[-1]-.1,.5),u,t); n=gaussian_filter(rs.normal(0,1,len(S_)+1),6); n/=n.std(); wet=gaussian_filter(rs.normal(0,1,len(S_)+1),9); last=''; K_=('bare','thin','mid','full')
            for i,s in enumerate((.13,.38) if name=='left' or sd>0 else ()): k=next((q for a_,b,u_,v_,q in SEEN if a_==name and b==sd and u_<=max(s,0)<v_),'mid'); add('strip_%s_%s'%(k,'abcdef'[(i*2+(sd>0)+3*(name=='left'))%6]),line,s,sd*.785,sd<0)      # from the kerb of the fork on
            for i,s in enumerate(S_):      # steps of half a metre along the strip itself: close together on the inside of a bend
                k=next((q for a,b,u_,v_,q in SEEN if a==name and b==sd and u_<=s<v_),None)
                if k is None: k=K_[int(np.digitize(n[i],(-.75,.05,.75)))]; k='open' if k=='bare' and wet[i]>0 else k
                elif k!='open' and rs.random()<.14: k=K_[int(np.clip(K_.index(k)+rs.choice([-1,1]),0,3))]
                v=rs.choice([c for c in 'abcdef' if c!=last]); last=v; add('strip_%s_%s'%(k,v),line,s,sd*.785,sd<0)      # y points away from the way on both sides
        for s in np.arange(.6,line.len-.3,1.): add('crumbs_'+'abc'[rs.choice(3,p=(.45,.35,.20))],line,s,0.,rs.random()<.5)
    sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/match'); import night_stretch; night_stretch.strips(L)
    from plan import FLAT,at; import shapely; sq_=shapely.Polygon(FLAT['square']['poly']); r5=RNG(1880); b_=sq_.buffer(-.25).exterior      # the wind has carried leaves to the edges of the square, a few lie about in it
    for i in range(110):
        if i<78: p_=b_.interpolate(r5.uniform(0,b_.length)); x_,y_=p_.x+r5.normal(0,.22),p_.y+r5.normal(0,.22)
        else: x_,y_=r5.uniform(250.,276.),r5.uniform(-88.,-60.)
        q_=np.linalg.inv(at('okusha'))@np.array([x_,y_,60.,1.])
        if not sq_.contains(shapely.Point(x_,y_)) or abs(q_[0])<5.6 and -11.6<q_[1]<4.6: continue
        a_=r5.uniform(0,6.283); L.append(dict(geo='plants/crumblit_'+'abc'[r5.choice(3,p=(.35,.40,.25))],m=[round(float(v),5) for v in (np.cos(a_),-np.sin(a_),0,x_,np.sin(a_),np.cos(a_),0,y_,0,0,1,float(ground([(x_,y_)])[0])-.007)]))
    from plan import HILL,at; r4=RNG(1870)      # leaves blown against the feet of the thick torii, in loose drifts, on both sides of the rings
    for s_ in np.arange(65.,HILL.len-4.,.62):
        for sd in (1,-1):
            if r4.random()>.66: continue
            (x_,y_),=HILL.at(float(s_+r4.uniform(-.3,.3)),sd*float(np.clip(r4.normal(1.42,.30),1.02,2.3)))[0]; a_=r4.uniform(0,6.283); L.append(dict(geo='plants/crumblit_'+'abc'[r4.choice(3,p=(.30,.40,.30))],m=[round(float(v),5) for v in (np.cos(a_),-np.sin(a_),0,x_,np.sin(a_),np.cos(a_),0,y_,0,0,1,float(ground([(x_,y_)])[0])-.006)]))
    HM=at('okusha'); r3=RNG(1860)
    for _ in range(22):      # and a few on the slabs of the inner square, most of them along its edges
        x_=r3.choice([-1,1])*r3.uniform(2.3,5.0) if r3.random()<.7 else r3.uniform(-2.6,2.6); q_=HM@np.array([x_,r3.uniform(-4.6,-3.9) if abs(x_)>3.1 else r3.uniform(-11.,-4.),.034,1]); a_=r3.uniform(0,6.283); L.append(dict(geo='plants/crumblit_'+'abc'[r3.choice(3,p=(.55,.33,.12))],m=[round(float(v),5) for v in (np.cos(a_),-np.sin(a_),0,q_[0],np.sin(a_),np.cos(a_),0,q_[1],0,0,1,q_[2])]))
    sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/stone'); from hill import top
    r2=RNG(1850)      # leaves on the hill way: drifts along its edges and joints, whole metres without any
    for s_ in np.arange(56.,HILL.len-4.,1.):
        for d in (-.40,.40):
            if r2.random()<.55: k=r2.uniform(.75,1.); add('crumbs_'+'abc'[r2.choice(3,p=(.50,.34,.16))],HILL,float(s_+r2.uniform(-.3,.3)),d+float(r2.normal(0,.05)),r2.random()<.5); M_=np.array(L[-1]['m']).reshape(3,4); M_[:,1]*=k; M_[2,3]=float(top([(M_[0,3],M_[1,3])])[0])-.006; L[-1]['m']=M_.round(5).ravel().tolist()
    f=OUT+'/place_strip.json'; json.dump(L,open(f+'.t','w'),separators=(',',':')); os.replace(f+'.t',f); import collections; print('strip',len(L),collections.Counter(e['geo'].split('_')[1] for e in L))
if __name__=='__main__':
    w=sys.argv[1] if len(sys.argv)>1 else 'all'
    if w in('make','all'): make()
    if w in('place','all'): place()
    if w=='floor': [floor(k,v) for k in FLOOR for v in range(3)]
    if w=='one': colours(); k,v=sys.argv[2].split('_'); piece(k,'abcdef'.index(v))
