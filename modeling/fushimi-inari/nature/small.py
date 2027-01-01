"""Ground plants and fallen leaves, all of real geometry. python3 small.py [fern sasa ivy grass weed moss seedling fallen patch]
fern_a..d, fern_a..d_mid, sasa_a..c, ivy_a..c, grass_a..c, weed_a..c, moss_a..e, seedling_a..c, fallen_<leaf>, litter_<mix>_<a|b>, drift_<mix>_<a|b>"""
from veg import *
# ---------------------------------------------------------------- fern
def pinna(n,seed,teeth=True):
    """one side leaflet of a fern frond, itself cut into lobes: length 1, along +y"""
    rs=RNG(seed); V=[(0,0),(0,1.)]; T=[]; w=.150
    for i in range(n):
        y0=i/n; l=w*(1-.80*(i/n)**1.5)*(1.1 if i<2 else 1)*rs.uniform(.88,1.08); dy=.95/n
        for s in (-1,1):
            k=len(V); 
            if teeth: q=lambda a_,b_:(s*(l*a_+.004),y0+dy*(b_+.34*a_)); V+=[q(0,.06),q(0,.64),q(.50,.74),q(.88,.62),q(1.,.38),q(.86,.16),q(.45,.06)]; T+=[(k,k+1,k+2),(k,k+2,k+6),(k+6,k+2,k+3),(k+6,k+3,k+5),(k+5,k+3,k+4)]      # blunt leaflets with gaps between them
            else: V+=[(0,y0),(0,y0+dy),(s*l,y0+dy*.9)]; T+=[(k,k+1,k+2)]
    k=len(V); V+=[(-.010,0),(.010,0),(-.03,.90),(.03,.90)]; T+=[(k,k+1,1),(k+2,k+3,1)]; V=np.array(V,float); z=.10*V[:,1]-.34*V[:,1]**2-1.3*V[:,0]**2+.010*np.sin(V[:,1]*n*6.28+V[:,0]*9); return tpl(np.c_[V,z],T,UV=V*.5+(.5,0))
PIN=[pinna(13,i) for i in range(3)]; PIN2=[pinna(6,8,False)]
def frond(rs,F,tw,o,az,L,rise,arch,pairs,near=True,wide=.34,mat='fern',ti=(1,1,1),roll=0.):
    """one frond: bowed stalk, side leaflets in pairs, longest a third of the way up"""
    k=14; u=np.linspace(0,1,k); e=A(np.cos(az),np.sin(az),0); sd=np.cross(UP,e); a=rise-arch*u**1.25; st=L/(k-1); P=np.cumsum(np.r_[[np.zeros(3)],(e*np.cos(a[:-1])[:,None]+UP*np.sin(a[:-1])[:,None]+sd*(roll*u[:-1]**1.5)[:,None])*st],0)+o; d=unit(np.gradient(P,axis=0)); tw.append((P,np.interp(u,[0,.3,1],[.0030,.0018,.0005])*max(.6,L/.6)))
    t=np.linspace(.20,.985,pairs); i=t*(k-1); i0=np.clip(i.astype(int),0,k-2); f=(i-i0)[:,None]; p=P[i0]*(1-f)+P[i0+1]*f; dd=unit(d[i0]*(1-f)+d[i0+1]*f); x=unit(np.cross(dd,UP+.001*e)); n=np.cross(x,dd); ln=L*wide*np.clip(np.sin(np.pi*np.clip((t-.20)/.80*.86+.14,0,1))**.75*(1-.25*t)+.03,0,1)*rs.uniform(.90,1.08,pairs)
    for s in (-1,1): an=np.radians(74-22*t)+rs.normal(0,.06,pairs); q=unit(x*s*np.sin(an)[:,None]+dd*np.cos(an)[:,None]-UP*.16); m=rs.random(pairs)>.02; F.add(mat,PIN if near else PIN2,p[m],q[m],n[m],ln[m],np.array(ti)*tone(rs,pairs,.06,.03)[m])
def fern(v,near=True):
    rs=RNG(800+v); m=Mesh(); F=Foliage(); tw=[]; n=(10,9,10,5)[v]; L0=(.66,.47,.58,.30)[v]; q=(20,17,18,12)[v] if near else (12,10,11,8)[v]
    for i in range(n):
        az=i*2.39996+rs.uniform(-.3,.3) if v!=2 else -np.pi/2+rs.uniform(-1.15,1.15); L=L0*rs.uniform(.68,1.15); old=rs.random()<.24; yo=rs.random()<.2; half=not old and rs.random()<.30; rise=np.radians(rs.uniform(38,78) if not old else rs.uniform(2,26)) if v!=2 else np.radians(rs.uniform(5,55)); arch=rs.uniform(1.0,1.75) if v!=2 else rs.uniform(1.3,2.0); ti=A(1.25,1.15,.9) if yo else A(1,1,1)*rs.uniform(.82,1.1); frond(rs,F,tw,A(rs.normal(0,.018),rs.normal(0,.018),-.01),az,L,rise,arch,q,near,(.37,.38,.34,.42)[v],'fern_old' if old else 'fern_mid' if half else 'fern',ti,roll=rs.uniform(-.35,.35))
    F.build(m,rs); rods(m,tw,'stalk',4 if near else 3,(.9,.95,.45),bucket='leaf'); keep('fern_'+'abcd'[v]+('' if near else '_mid'),m,kind='fern',r=L0)
# ---------------------------------------------------------------- sasa, ivy, grass, weeds, seedlings
SASA=[blade(.19,[(.10,.72),(.30,1.),(.62,.82),(.85,.42)],stalk=.03,edge=1.0,droop=d,fold=f,twist=t) for d,f,t in ((.25,.10,.1),(.55,.08,-.2),(.10,.14,.2),(.80,.10,.1))]
for t in SASA: t['C']=np.clip(t['C']*np.where(np.abs(t['V'][:,:1])>.02,A(1.45,1.22,1.35),A(1.05,1.05,1.)),0,1.7)      # pale dry edge in winter
def sasa(v):
    rs=RNG(830+v); m=Mesh(); F=Foliage(); tw=[]; n=(24,38,12)[v]; R=(.30,.48,.20)[v]; H=(.50,.62,.34)[v]
    for i in range(n):
        a=rs.uniform(0,6.28); r=R*np.sqrt(rs.uniform()); o=A(r*np.cos(a),r*np.sin(a),-.02); h=H*rs.uniform(.55,1.15); e=A(np.cos(a),np.sin(a),0)*rs.uniform(.05,.45)+ball(rs,1)[0]*(.12,.12,0); u=np.linspace(0,1,6)[:,None]; P=o+UP*h*u+e*h*u**1.8; tw.append((P,np.linspace(.0024,.0012,6))); k=rs.integers(6,10); az=rs.uniform(0,6.28)
        for j in range(k): t=1-.10*j*rs.uniform(.5,1.2); p=A(*[np.interp(t,u[:,0],P[:,c]) for c in range(3)]); w=az+(j%2)*np.pi+rs.normal(0,.5); d=unit(A(np.cos(w),np.sin(w),rs.uniform(.15,.75) if j>1 else rs.uniform(.5,1.2))); F.add('sasa' if rs.random()>.08 else 'straw',SASA,p[None],d[None],unit(UP+.25*ball(rs,1)),rs.uniform(.14,.235),tone(rs,1,.12,.06))
    F.build(m,rs); rods(m,tw,'stalk',4,(.65,1.25,1.2),bucket='leaf'); keep('sasa_'+'abc'[v],m,kind='sasa',r=R)
IVY=[blade(.52,[(.20,.72),(.45,1.),(.74,.66)],stalk=.14,droop=d,fold=f,twist=t) for d,f,t in ((.25,.12,.1),(.5,.10,-.2),(.10,.16,.2))]
def ivy(v):
    """patch for a wall: wall in the x-z plane at y=0, leaves towards -y, foot at z=0; a about 1 x 1.1 m, b hangs over an edge at z=0 downwards, c small"""
    rs=RNG(860+v); m=Mesh(); F=Foliage(); tw=[]; s=Skel(); n=(9,11,4)[v]; W=(.5,.7,.22)[v]; H=(1.1,.75,.45)[v]; sg=-1 if v==1 else 1; O=[];D=[]
    for i in range(n):
        x=rs.uniform(-W,W)*.8; L=H*rs.uniform(.45,1.1)*(1-.45*abs(x)/W); k=max(5,int(L/.05)); w=np.cumsum(rs.normal(0,.016,k))+np.linspace(0,rs.normal(0,.25),k); P=np.c_[x+w,-.006-.004*np.abs(np.sin(np.arange(k)*.9+i)),sg*np.linspace(0,L,k)]; tw.append((P,np.linspace(.0032,.0010,k)))
        for j in range(1,k-1):
            if rs.random()<.42: l=rs.uniform(.06,.22); q=int(l/.03)+2; a=rs.choice([-1,1])*rs.uniform(.5,1.2); g=np.linspace(0,1,q); B=P[j]+np.c_[np.sin(a)*l*g,-.006*np.sin(g*3),sg*np.cos(a)*l*g+rs.normal(0,.004,q)]; tw.append((B,np.linspace(.0016,.0007,q))); O+=list(B[1:]); D+=[A(np.sin(a),0,sg*np.cos(a))]*(q-1)
            O.append(P[j]); D.append(A(0,0,sg))
    O=np.repeat(np.array(O),2,0); D=np.repeat(np.array(D),2,0); n=len(O); sd=np.tile([-1,1],n//2); x=np.cross(D,A(0,-1.,0)); q=unit(D*rs.uniform(.1,.9,n)[:,None]+x*sd[:,None]+A(0,-1,0)*rs.uniform(.1,.6,n)[:,None]-UP*.35); nn=unit(A(0,-1,0)+UP*.55+ball(rs,n)*.35); z=rs.random(n); ok=z>.06
    for mt,g in (('ivy',ok&(z<.97)),('momiji_wine',z>=.97)): F.add(mt,IVY,O[g],q[g],nn[g],rs.uniform(.030,.058,g.sum()),tone(rs,g.sum(),.14,.07))
    F.build(m,rs); rods(m,tw,'stalk',3,(.6,.7,.5),bucket='leaf'); keep('ivy_'+'abc'[v],m,kind='ivy',w=W,h=H)
GR=[]
for d in (.5,1.1,1.8,.15):      # a grass blade: 3 parts, bowed
    V=[];y=np.linspace(0,1,4); an=d*y; py=np.r_[0,np.cumsum(np.cos(an[:-1]*1.)/3)]; pz=-np.r_[0,np.cumsum(np.sin(an[:-1])/3)]
    for i,w in enumerate((.020,.018,.012)): V+=[(-w,py[i],pz[i]),(w,py[i],pz[i])]
    V.append((0,py[3],pz[3])); q=tpl(V,[(0,1,3),(0,3,2),(2,3,5),(2,5,4),(4,5,6)]); q['C']=np.array([.7,.7,.9,.9,1.05,1.05,1.2])[:,None]*np.ones(3); GR.append(q)
def grass(v):
    rs=RNG(880+v); m=Mesh(); F=Foliage(); n=(46,90,22)[v]; R=(.045,.11,.02)[v]; H=(.16,.24,.075)[v]; a=rs.uniform(0,6.28,n); r=R*np.sqrt(rs.uniform(0,1,n)); O=np.c_[r*np.cos(a),r*np.sin(a),0*r-.008]; az=a+rs.normal(0,.8,n); el=np.radians(rs.uniform(42,86,n)); d=np.c_[np.cos(az)*np.cos(el),np.sin(az)*np.cos(el),np.sin(el)]; nn=np.c_[-np.cos(az)*np.sin(el),-np.sin(az)*np.sin(el),np.cos(el)]; z=rs.random(n); sz=H*rs.uniform(.45,1.15,n)
    for mt,g in (('grass',z>.26),('straw',z<=.26)): F.add(mt,GR,O[g],d[g],nn[g],sz[g],tone(rs,g.sum(),.12,.08))
    F.build(m,rs); keep('grass_'+'abc'[v],m,kind='grass',r=R)
def weed(v):
    """a: rosette of plantain, b: oxalis-like low mat, c: small upright herb in a joint"""
    rs=RNG(900+v); m=Mesh(); F=Foliage(); tw=[]
    if v==0: n=11; a=np.arange(n)*2.4+rs.normal(0,.2,n); el=np.radians(rs.uniform(8,38,n)); F.add('fern',[blade(.50,[(.28,.5),(.55,1.),(.82,.72)],stalk=.30,droop=.35,fold=.10)],np.zeros((n,3)),np.c_[np.cos(a)*np.cos(el),np.sin(a)*np.cos(el),np.sin(el)],UP[None]+.1*ball(rs,n),rs.uniform(.05,.10,n),tone(rs,n,.1,.08))
    elif v==1:
        n=52; a=rs.uniform(0,6.28,n); r=.085*np.sqrt(rs.uniform(0,1,n)); h=rs.uniform(.010,.035,n); C=np.c_[r*np.cos(a),r*np.sin(a),h]; tw=[(np.array([c*(.8,.8,0)-(0,0,.005),c]),A(.0006,.0004)) for c in C]
        for j in range(3): b=a+j*2.0944; F.add('fern',[blade(.95,[(.45,.8),(.85,1.)],droop=.3,fold=.25)],C,np.c_[np.cos(b),np.sin(b),0*b+.05],UP[None]+.25*ball(rs,n),rs.uniform(.007,.013,n),tone(rs,n,.12,.08))
    else:
        for i in range(5):
            a=rs.uniform(0,6.28); h=rs.uniform(.06,.16); u=np.linspace(0,1,5)[:,None]; P=A(rs.normal(0,.012),rs.normal(0,.012),-.005)+UP*h*u+A(np.cos(a),np.sin(a),0)*h*.35*u**2; tw.append((P,np.linspace(.0011,.0005,5))); k=int(h/.011); t=rs.uniform(.15,1,k); p=np.stack([np.interp(t,u[:,0],P[:,c]) for c in range(3)],-1); w=np.arange(k)*2.4; F.add('grass',[blade(.34,[(.3,.9),(.65,.8)],droop=.4,fold=.1)],p,np.c_[np.cos(w),np.sin(w),.45+0*w],UP[None]+.1*ball(rs,k),rs.uniform(.016,.034,k)*(1.15-.5*t),tone(rs,k,.1,.07))
    F.build(m,rs); rods(m,tw,'stalk',3,(.6,1.1,.8),bucket='leaf'); keep('weed_'+'abc'[v],m,kind='weed')
def seedling(v):
    rs=RNG(920+v); from trees import KASHI,SAKAKI,MOM; m=Mesh(); F=Foliage(); tw=[]; h=(.16,.24,.13)[v]; k=(6,9,7)[v]; u=np.linspace(0,1,6)[:,None]; P=UP*(h*u-.01)+A(.25,.1,0)*h*u**2; tw.append((P,np.linspace(.0019,.0009,6))); t=np.sort(rs.uniform(.45,1,k)); t[-3:]=1.; p=np.stack([np.interp(t,u[:,0],P[:,c]) for c in range(3)],-1); a=np.arange(k)*2.4; d=np.c_[np.cos(a),np.sin(a),rs.uniform(.05,.7,k)]; F.add(('kashi','under','momiji_orange')[v],(KASHI,SAKAKI,MOM[:3])[v],p,d,UP[None]+.15*ball(rs,k),rs.uniform(.055,.085,k)*(1,1.,.75)[v],tone(rs,k,.1,.07)); F.build(m,rs); rods(m,tw,'stalk',4,(.7,.8,.6),bucket='leaf'); keep('seedling_'+'abc'[v],m,kind='seedling')
# ---------------------------------------------------------------- moss
def moss(v):
    """cushion: low dome with a ragged edge, lumps, and a pile of short shoots that catches the light"""
    rs=RNG(940+v); m=Mesh(); R=(.045,.09,.15,.22,.38)[v]; H=R*(.42,.34,.27,.22,.16)[v]; na,nr=(36,48,64,80,110)[v],(8,10,14,18,26)[v]; a=np.linspace(0,2*np.pi,na+1)[:-1]; k=rs.integers(0,99,4); ed=1+.16*np.sin(2*a+k[0])+.12*np.sin(3*a+k[1])+.07*np.sin(5*a+k[2])+.04*np.sin(9*a+k[3]); sx=rs.uniform(.75,1.)
    C=rs.uniform(-1,1,(int(10+R*160),2))*R; cr=rs.uniform(.25,.6,len(C))*(.05+.12*R/.38)
    def height(x,y,t): b=np.maximum(1-t**2.4,0)**.75*H; l=np.max(np.maximum(0,1-((x[...,None]-C[:,0])**2+(y[...,None]-C[:,1])**2)/cr**2)*cr*.30,-1); return b*(.72+.28*np.sin(x/R*3.1+k[0])*np.cos(y/R*2.7+k[1]))+l*np.clip(4*(1-t),0,1)-.010*(t>=.999)-.004
    t=np.linspace(0,1,nr+1)[1:]**.9; X=np.r_[0,(t[:,None]*ed*np.cos(a)*R).ravel()]; Y=np.r_[0,(t[:,None]*ed*np.sin(a)*R*sx).ravel()]; tt=np.r_[0,np.repeat(t,na)]; Z=height(X,Y,tt); P=np.c_[X,Y,Z]; T=[(0,1+i,1+(i+1)%na) for i in range(na)]
    for r in range(nr-1):
        for i in range(na): p,q=1+r*na+i,1+r*na+(i+1)%na; T+=[(p,p+na,q+na),(p,q+na,q)]
    T=np.array(T); N=np.zeros_like(P); f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); [np.add.at(N,T[:,j],f) for j in range(3)]; m.add('solid',P,T,P[:,:2],'moss',nrm=unit(N),tint=np.clip(.85+.5*(Z/H)[:,None],.7,1.3)*np.ones(3),size=(0,0))
    n=int(min(52000,R*R*3.14*sx*(520000 if v<3 else 260000)))*1; u=rs.uniform(0,1,n)**.5; b=rs.uniform(0,6.28,n); e=np.interp(b,np.r_[a,6.2832],np.r_[ed,ed[0]]); x=u*e*np.cos(b)*R; y=u*e*np.sin(b)*R*sx; z=height(x,y,u); dx=(height(x+.004,y,u)-z)/.004; dy=(height(x,y+.004,u)-z)/.004; nn=unit(np.c_[-dx,-dy,1+0*dx]); d=unit(nn+ball(rs,n)*.55); F=Foliage(); tf=tpl([(-.20,0,0),(.20,0,0),(0,1,.1)],[(0,1,2)]); tf['C']=np.array([.55,.55,1.25])[:,None]*np.ones(3); big=rs.random(n)<.5; lump=.85+.3*np.sin(x*40/ (R/.15)+k[0])*np.sin(y*37/(R/.15)+k[1]); F.add('mossy',[tf],np.c_[x,y,z-.0008],d,ball(rs,n),rs.uniform(.0035,.0075,n)*(1+1.2*R),tone(rs,n,.14,.10)*lump[:,None]); F.build(m,rs); keep('moss_'+'abcde'[v],m,kind='moss',r=R,h=H)
def moss_post(v=0):
    """thin fringe of moss round a stone foot: inner radius 0.15 m (scale it), 15 to 45 mm wide, broken in places"""
    rs=RNG(980+v); m=Mesh(); n=120; a=np.linspace(0,2*np.pi,n,endpoint=False); k=rs.uniform(0,6.28,5); w=.026+.011*np.sin(2*a+k[0])+.010*np.sin(5*a+k[1])+.006*np.sin(11*a+k[2])+.004*np.sin(19*a+k[3]); w=np.maximum(w,.003); h=.35*w+.004; R=.149; pr=((0.,1.),(.35,.95),(.75,.55),(1.,-.25)); P=np.concatenate([np.c_[(R+w*u)*np.cos(a),(R+w*u)*np.sin(a),h*q-.002] for u,q in pr]); T=[]
    for r in range(3):
        for i in range(n): p,q=r*n+i,r*n+(i+1)%n; T+=[(p,p+n,q+n),(p,q+n,q)]
    T=np.array(T); N=np.zeros_like(P); f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); [np.add.at(N,T[:,j],f) for j in range(3)]; m.add('solid',P,T,P[:,:2],'moss',nrm=unit(N),size=(0,0)); K=9000; b=rs.uniform(0,6.28,K); u=rs.uniform(0,1,K); wb=np.interp(b,np.r_[a,6.2832],np.r_[w,w[0]]); hb=.35*wb+.004; z=hb*np.interp(u,[q[0] for q in pr],[q[1] for q in pr])-.003; r=R+wb*u; out=np.c_[np.cos(b),np.sin(b),0*b]; tf=tpl([(-.20,0,0),(.20,0,0),(0,1,.1)],[(0,1,2)]); tf['C']=np.array([.55,.55,1.25])[:,None]*np.ones(3); F=Foliage(); g=wb>.006; F.add('mossy',[tf],(out*r[:,None]+UP*z[:,None])[g],unit(out*.5+UP*.8+ball(rs,K)*.5)[g],ball(rs,K)[g],rs.uniform(.0035,.007,K)[g],tone(rs,K,.14,.10)[g]); F.build(m,rs); keep('moss_post'+('' if v==0 else '_b'),m,kind='moss',r_in=.15)
# ---------------------------------------------------------------- fallen leaves
def curl(t,rs,roll,lift,tw=0.,flat=1.):
    """a dry leaf: rolls across its rib and lifts at the edges; rests on its lowest points"""
    V=t['V'].copy(); x,y,z=V.T; c=y.mean(); z2=z*.4+roll*np.abs(x)**1.5*1.5+lift*(y-c)**2*.75+tw*x*(y-c)*.9+.02*np.sin(x*23+rs.uniform(0,6))*np.abs(x)/.3; z2=z2*flat; q=tpl(np.c_[x*(1-.25*abs(roll)),y-c,z2-z2.min()],t['T'].copy(),UV=np.clip((t['UV']-(.5,0))*(rs.choice([-1,1])*rs.uniform(.86,1.),rs.uniform(.92,1.))+(.5,0),0,1),tint=t['C']*rs.uniform(.84,1.14,(len(x),1))); return q
def library():
    rs=RNG(960); R=lambda:(rs.uniform(-.2,.6),rs.uniform(-.2,.35),rs.uniform(-.4,.4)); D={}
    D['maple']=[curl(maple(7,2,.42,RNG(970+i),droop=0.,curl=rs.uniform(-.15,.25),serr=.010),rs,*R(),flat=rs.uniform(.25,.6)) for i in range(6)]; D['maple1']=[curl(maple(7,1,.42,RNG(980+i),droop=0.,curl=rs.uniform(-.15,.25)),rs,*R(),flat=rs.uniform(.25,.6)) for i in range(6)]
    big=lambda w,st,stalk,n:[curl(blade(w*rs.uniform(.9,1.1),st,stalk=stalk,droop=0.,fold=rs.uniform(-.05,.1),twist=rs.uniform(-.2,.2)),rs,*R()) for _ in range(n)]
    D['camphor']=big(.44,[(.08,.35),(.20,.72),(.40,1.),(.60,.88),(.80,.48),(.92,.16)],.20,4); D['oak']=big(.34,[(.06,.3),(.20,.66),(.45,.97),(.62,1.),(.82,.60),(.93,.22)],.12,4); D['long']=big(.27,[(.07,.30),(.22,.72),(.42,1.),(.62,.94),(.80,.58),(.93,.20)],.09,7); D['shii']=big(.32,[(.08,.35),(.25,.75),(.50,1.),(.75,.68),(.91,.24)],.10,4); return D
MIX=dict(maple=[('maple','momiji_red',.46),('maple','momiji_orange',.20),('maple','momiji_gold',.13),('maple','momiji_wine',.13),('shii','lit_brown',.05),('camphor','kusu_old',.03)],gold=[('maple','momiji_gold',.52),('maple','momiji_orange',.26),('maple','momiji_red',.08),('maple','momiji_green',.05),('oak','lit_brown',.09)],
    forest=[('long','lit_brown',.20),('long','lit_red',.16),('oak','lit_brown',.14),('camphor','kusu_old',.10),('shii','lit_dark',.20),('camphor','ever_old',.08),('oak','ever_old',.06),('maple','momiji_red',.04),('shii','shii',.02)])
SZ=dict(long=(.062,.105),maple=(.055,.085),maple1=(.055,.085),camphor=(.085,.125),oak=(.08,.13),shii=(.065,.115))
def cedar_twig(rs,F,tw,o,az,s,mat):
    from conifers import CORD
    e=A(np.cos(az),np.sin(az),0); sd=np.cross(UP,e); k=int(7*s/.14)+2; u=np.linspace(.1,1,k); g=rs.choice([-1,1],k); tw.append((o+e*(np.linspace(0,1,4)*s)[:,None]+sd*(.06*s*np.sin(np.linspace(0,3,4)))[:,None]+UP*.004,A(.0018,.0016,.0012,.0008))); F.add(mat,CORD,o+e*(u*s)[:,None]+UP*.006,unit(e*.9+sd*(g*.7)[:,None]+UP*rs.uniform(-.02,.16,k)[:,None]),UP[None]+.3*ball(rs,k),rs.uniform(.045,.085,k),tone(rs,k,.12,.05))
def scatter(rs,F,tw,LIB,mix,P,z,tilt,near=True,dark=None):
    """lay leaves down at P with heights z; tilt = how unevenly they lie"""
    n=len(P); c=rs.random(n); cum=0; az=rs.uniform(0,6.28,n)
    for lf,mat,sh in mix:
        g=(c>=cum)&(c<cum+sh); cum+=sh; k=int(g.sum())
        if not k: continue
        nn=unit(UP+ball(rs,k)*tilt); nn=np.where(rs.random(k)[:,None]<.38,-nn,nn); d=np.c_[np.cos(az[g]),np.sin(az[g]),0*az[g]]; d=unit(d-nn*(d*nn).sum(1)[:,None]); sz=rs.uniform(*SZ[lf],k); up=np.where(nn[:,2]<0,.16,.0)*sz+.35*tilt*sz; F.add(mat,LIB[lf if near or lf!='maple' else 'maple1'],np.c_[P[g],z[g]+up+.0015],d,nn,sz,tone(rs,k,.16,.08)*(1 if dark is None else dark[g][:,None]))
def fallen():
    """single leaves, lying, each about its own middle"""
    L=library(); rs=RNG(990)
    for nm,lf,mat,i in (('maple_red','maple','momiji_red',0),('maple_orange','maple','momiji_orange',1),('maple_gold','maple','momiji_gold',2),('maple_wine','maple','momiji_wine',3),('camphor','camphor','kusu_old',0),('camphor_b','camphor','ever_old',1),('oak','oak','dry_tan',0),('shii','shii','dry_brown',1),('long_a','long','dry_tan',0),('long_b','long','dry_red',1),('long_c','long','dry_brown',2),('long_d','long','dry_pale',3),('long_e','long','dry_grey',4),('long_f','long','dry_brown',5)):
        m=Mesh(); F=Foliage(); F.add(mat,[L[lf][i]],np.array([(0,0,.0012)]),A(0,1,0)[None],UP[None],np.mean(SZ[lf]),np.ones((1,3))*(.48 if mat.startswith('dry') else .75)); F.build(m,rs); keep('fallen_'+nm,m,kind='fallen')
    m=Mesh(); F=Foliage(); tw=[]; cedar_twig(rs,F,tw,A(-.08,0,0),0.,.17,'sugi_dead'); F.build(m,rs); rods(m,tw,'stalk',4,bucket='leaf'); keep('fallen_cedar',m,kind='fallen')
def strips():
    """thick dead leaves between paving and posts: 1 m along x, |y| < .30"""
    L=library(); mix=[('long','lit_brown',.36),('long','lit_red',.22),('long','lit_grey',.09),('long','lit_dark',.06),('oak','lit_brown',.09),('camphor','kusu_old',.05),('long','ever_old',.10),('maple','momiji_red',.015),('maple','momiji_orange',.015)]
    for v in range(4):
        rs=RNG(1200+v); m=Mesh(); F=Foliage(); tw=[]; n=(20,32,46,60)[v]; c=rs.uniform(-.45,.45,4); x=np.where(rs.random(n)<.45,c[rs.integers(0,4,n)]+rs.normal(0,.07,n),rs.uniform(-.5,.5,n)); y=np.clip(rs.normal(0,.13,n),-.215,.215); scatter(rs,F,tw,L,mix,np.c_[x,y],np.abs(rs.normal(0,.006,n)),.20)
        for _ in range((0,1,1,2)[v]): cedar_twig(rs,F,tw,A(rs.uniform(-.4,.4),rs.uniform(-.12,.12),.006),rs.uniform(0,6.28),rs.uniform(.06,.12),'sugi_dead')
        for _ in range((1,2,2,3)[v]): a=rs.uniform(0,6.28); o=A(rs.uniform(-.45,.45),rs.uniform(-.15,.15),.004); e=A(np.cos(a),np.sin(a),.02); l=rs.uniform(.04,.11); tw.append((np.array([o,o+e*l*.5+A(.004,.003,.002),o+e*l]),A(.0014,.0012,.0007)))
        F.build(m,rs); rods(m,tw,'stalk',3,(.7,.7,.7),bucket='leaf'); keep('strip_'+'abcd'[v],m,kind='strip')
def shrub():
    """bare-stemmed young evergreen that stands between the two tunnels: stems 1.5 to 2.3 m, leaves only in the upper half"""
    from trees import SAKAKI,small_wood
    for v in range(2):
        rs=RNG(1300+v); H=(2.25,1.6)[v]; s=Skel()
        for i in range((3,2)[v]): a=rs.uniform(0,6.28); z=np.linspace(-.1,H*rs.uniform(.38,.52),9); u=np.clip(z/z[-1],0,1)[:,None]; s.path(np.c_[0*z,0*z,z]+A(np.cos(a),np.sin(a),0)*(.03+.16*u**1.4)+rs.normal(0,.006,(9,3)))
        k=(200,120)[v]; z=rs.uniform(.40,1,k); a=rs.uniform(0,6.28,k); q=np.sqrt(rs.uniform(.02,1,k))*.42*np.sin(np.pi*np.clip((z-.34)*1.35+.1,0,1))**.6; s.grow(rs,np.c_[q*np.cos(a),q*np.sin(a),z*H],.08,3.,.13,up=.35,wob=.16,low=H*.3); s.finish((.015,.012)[v],.0015); m=Mesh(); timber(m,s,'bark_shii',RNG(5),'none',(.72,.70,.60),None,thick=.03); I=np.nonzero((s.cnt<=2)&(s.Par>=0))[0]; F=Foliage(); w=[]; J=np.repeat(I,2); o,d=s.P[J],unit(s.dir[J]+ball(rs,len(J))*.7); l=rs.uniform(.05,.13,len(J)); w=shoots(o,d,l,.0013); o2,p,q,t=along(rs,o,d,l,5,.1,ang=60,flat=.4); F.add('under',SAKAKI,p,unit(q-UP*.2),unit(UP+ball(rs,len(p))*.45),rs.uniform(.045,.080,len(p)),tone(rs,len(p))); F.build(m,rs); small_wood(m,w,'bark_shii',(.6,.75,.45)); keep('shrub_%s_near'%'ab'[v],m,kind='shrub',height=H)
def patch():
    """litter: 1 m2 scattered; drift: 0.5 m along an edge (the edge is the line y=0, leaves lie on the -y side)"""
    L=library()
    for j,mix in enumerate(MIX):
        for v in (0,1):
            rs=RNG(1000+10*j+v); m=Mesh(); F=Foliage(); tw=[]; n=(95,230)[v] if mix!='forest' else (150,330)[v]; c=rs.uniform(-.42,.42,(7,2)); own=rs.integers(0,7,n); P=np.where(rs.random(n)[:,None]<.6,c[own]+rs.normal(0,.15,(n,2)),rs.uniform(-.55,.55,(n,2))); P=P[(np.abs(P)<.62).all(1)]; scatter(rs,F,tw,L,MIX[mix],P,np.abs(rs.normal(0,.003,len(P))),.16)
            for _ in range((3,6)[v] if mix=='forest' else (1,2)[v]): cedar_twig(rs,F,tw,np.r_[rs.uniform(-.45,.45,2),.002],rs.uniform(0,6.28),rs.uniform(.09,.22),'sugi_dead')
            F.build(m,rs); rods(m,tw,'stalk',3,bucket='leaf'); keep('litter_%s_%s'%(mix,'ab'[v]),m,kind='litter')
            rs=RNG(1100+10*j+v); m=Mesh(); F=Foliage(); tw=[]; n=(260,420)[v]; x=rs.uniform(-.27,.27,n)+rs.normal(0,.02,n); D=(.075,.12)[v]; y=-np.abs(rs.normal(0,D,n))-.012; hp=(.030,.055)[v]*np.exp(-(y/D)**2)*(.65+.35*np.cos(x*9+v))*np.clip((.33-np.abs(x))/.12,0,1); z=hp*rs.uniform(0,1,n); scatter(rs,F,tw,L,MIX[mix],np.c_[x,y],z,.38,dark=np.clip(.62+.5*z/np.maximum(hp,.004),.6,1.1))
            for _ in range(2 if mix!='forest' else 5): cedar_twig(rs,F,tw,A(rs.uniform(-.2,.2),rs.uniform(-.1,-.03),.02),rs.uniform(-.5,.5),rs.uniform(.08,.16),'sugi_dead')
            F.build(m,rs); rods(m,tw,'stalk',3,bucket='leaf'); keep('drift_%s_%s'%(mix,'ab'[v]),m,kind='drift')
if __name__=='__main__':
    leaves_json(); W=sys.argv[1:] or 'fern sasa ivy grass weed moss seedling fallen patch strips shrub'.split()
    if 'fern' in W: [fern(v,n) for v in range(4) for n in (True,False)]
    for k,f,n in (('sasa',sasa,3),('ivy',ivy,3),('grass',grass,3),('weed',weed,3),('moss',moss,5),('seedling',seedling,3)):
        if k in W: [f(v) for v in range(n)]
    if 'moss' in W: moss_post(0); moss_post(1)
    if 'fallen' in W: fallen()
    if 'patch' in W: patch()
    if 'strips' in W: strips()
    if 'shrub' in W: shrub()
