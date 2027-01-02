"""From the stairs behind the halls to the great torii: Tamayama shrine on its stone base behind a red roofed fence, small old shrines, Byakko shrine, side walls and rails of the stairs, lanterns, notices. terrace.py [names] -> geo/precinct/*, entries for out/place_precinct.json"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from parts import *; from common import ashlar,coping,rubble; from plan import STAIRS
WHO=sys.argv[1:]; DK=dict(mat='copper_green',tint=(.20,.20,.19)); DR=dict(mat='copper_green',tint_=(.42,.44,.42))
def curve_roof(m,prof,D,XV,seed=0,tone_=(.50,.52,.50),th=.11,inner=.22,lift=.0,h=.30,rafters=.16,board='wood_hinoki',red=RED,verge=.05,wb=.16):
    """two-sided copper roof along x with a curved slope: prof(t) height t metres in from the eave, D half depth; rafters, boards, verge boards"""
    tt=np.linspace(0,D,100); LT=np.r_[0,np.cumsum(np.hypot(np.diff(tt),np.diff(prof(tt))))]; up=lambda u:lift*np.clip(1-(XV-np.abs(u))/max(.9,XV*.55),0,1)**2.4
    for s in (-1,1):
        S_=lambda u,v:(lambda t:np.stack([-s*u,s*(D-t),prof(t)+up(u)*(1-t/D)],-1))(np.interp(v,LT,tt)+np.minimum(v,0)); copper(m,S_,-XV,XV,0,LT[-1],seed=seed+s+2,du=.5,h=h,w=.8,tone_=tone_); x=np.linspace(-XV,XV,24); thick_edge(m,np.c_[-s*x,0*x+s*D,prof(0)+up(x)-.004],(0,0,-1),(0,s,0),th,inset=.03,n=2,inner=inner,seed=4)
        for a in np.arange(-XV+.14,XV-.08,rafters): bow(m,[(a,s*(D-t),float(prof(t)+up(a)*(1-t/D))-th-.068) for t in (.10,D*.35,D*.7,D-.04)],.045,.06,red); cap(m,(a,s*(D-.10),float(prof(.1)+up(a)*.9)-th-.068),(0,s,-.2),.045,.06,.02)
        q=Mesh(); skin(q,np.array([[(x_,s*(D-t),float(prof(t)+up(x_)*(1-t/D))-th-.010) for x_ in np.linspace(-XV+.05,XV-.05,13)] for t in (.06,D*.35,D*.7,D)]),board,flip=s>0,tint=(.95,.9,.85)); m.join(q)
        for e in (-1,1): yy=np.linspace(0,D,20); z_=prof(D-yy)+lift*(yy/D); thick_edge(m,np.c_[0*yy+e*XV,s*yy,z_-.004],(0,0,-1),(e,0,0),th,inset=.03,n=2,inner=.2,seed=5); bow(m,np.c_[0*yy+e*(XV-verge),s*yy,z_-th-wb-.01],.04,wb,red,b=.005)
    bow(m,[(-XV+.05,0,float(prof(D))-.02),(0,0,float(prof(D))-.025),(XV-.05,0,float(prof(D))-.02)],.17,.13,'copper_green',b=.02,tint=(.40,.42,.40)); bow(m,[(-XV+.03,0,float(prof(D))+.10),(XV-.03,0,float(prof(D))+.10)],.24,.045,'copper_green',b=.015,tint=(.40,.42,.40))
def redfence(m,L,M,h=1.28,roof=True,pitch=.155,bw=.118):
    """fence of upright red boards with gaps, two rails, posts, a little copper roof over it; along x from 0 to L"""
    R=np.random.default_rng(int(L*100)); n=max(1,int(round(L/1.6))); q=Mesh()
    for i in range(n+1): x=i*L/n; block(q,(x-.055,-.055,0),(x+.055,.055,h+.02),RED,.006)
    for z in (.10,h*.52,h-.16): bar(q,(0,.0,z),(L,.0,z),.05,.085)
    k=int(L/pitch)
    for i in range(k):
        x=(i+.5)*L/k
        if min(abs(x-j*L/n) for j in range(n+1))>.10: block(q,(x-bw/2,-.045,.05),(x+bw/2,-.026,h-.05),RED,.003,1,tint=tone())
    if roof:
        for s in (-1,1): g=Mesh(); P=np.array([[(-.06,s*.26,h+.055),(L+.06,s*.26,h+.055)],[(-.06,s*.13,h+.105),(L+.06,s*.13,h+.105)],[(-.06,0,h+.185),(L+.06,0,h+.185)]]); skin(g,P,'copper_green',flip=s>0,tint=(.50,.53,.50)); skin(g,P-A(0,0,.030),RED,flip=s<0,tint=(.9,.9,.9)); q.join(g); bar(q,(-.06,s*.255,h+.018),(L+.06,s*.255,h+.018),.022,.045,**DK)
        bar(q,(-.07,0,h+.175),(L+.07,0,h+.175),.075,.055,**DK); bar(q,(0,0,h),(L,0,h),.09,.05)
    m.join(q,M)
def side(a,b,z): d=unit(A(b[0]-a[0],b[1]-a[1])); return frame((a[0],a[1],z),(d[0],d[1],0),(-d[1],d[0],0),(0,0,1)),math.hypot(b[0]-a[0],b[1]-a[1])
def base(m,x0,x1,y0,y1,h,seed=1,gap=None,mat='granite_old'):
    """stone terrace: dressed blocks in courses, cover stones, slabs on top; gap = (a,b) along the front left open for the stairs"""
    for (a,b) in (((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))):
        L=math.hypot(b[0]-a[0],b[1]-a[1]); d=unit(A(b[0]-a[0],b[1]-a[1])); M=frame((a[0],a[1],0),(d[0],d[1],0),(0,0,1),(d[1],-d[0],0)); ashlar(m,M,L,h-.14,seed=seed+int(abs(a[0]*3+b[1]*7)),course=(.24,.31),length=(.45,.95),mat=mat,green=.6); coping(m,M@move(0,h-.14,0),L,seed=seed+3,w=.34,t=.14,mat=mat)
    block(m,(x0+.03,y0+.03,-.9),(x1-.03,y1-.03,.02),mat,.01,tint=(.7,.7,.66),size=(1.8,1.))      # foot in the ground
    R=np.random.default_rng(seed); y=y0+.3
    while y<y1-.3:
        w=min(.5,y1-.3-y); w=y1-.3-y if y1-.3-y-w<.25 else w; x=x0+.3
        while x<x1-.3: L=min(R.uniform(.6,1.1),x1-.3-x); L=x1-.3-x if x1-.3-x-L<.35 else L; block(m,(x+.002,y+.002,h-.12),(x+L-.002,y+w-.002,h-.012+R.normal(0,.002)),'granite_pave',.006,1,tint=tuple(A(.96,.95,.92)*R.uniform(.85,1.06)),size=(.7,1.1)); x+=L
        y+=w
def steps(m,w,n,h,tread=.34,M=I4,seed=0,cheek=True,mat='granite_old'):
    """n stone steps that rise towards +y, top edge at y=0, height h; slanting side stones"""
    R=np.random.default_rng(seed); q=Mesh()
    for i in range(n):
        z=h*(i+1)/(n+1); y=-(n-i)*tread; x=-w/2
        while x<w/2-.01: L=min(R.uniform(.7,1.2),w/2-x); L=w/2-x if w/2-x-L<.4 else L; block(q,(x+.002,y,z-(.28 if i else .9)),(x+L-.002,y+tread+.05,z),mat,.012,2,tint=tuple(A(1.,.99,.95)*R.uniform(.85,1.08)),size=(1.,1.6)); x+=L
    if cheek:
        for s in (-1,1): g=Polygon([(-n*tread-.28,-.9),(.02,-.9),(.02,h+.02),(-.15,h+.02),(-n*tread-.06,.20),(-n*tread-.28,.20)]); plate(q,g,.24,mat,.014,2,frame((s*(w/2+.13)-.12,0,0),(0,1,0),(0,0,1),(1,0,0)),tint=tuple(A(.97,.96,.92)*R.uniform(.9,1.05)),size=(1.2,1.1))
    m.join(q,M)
def tamayama():
    """precinct of 9.3 x 5.9 m on a stone base, front to the west (-y here): five steps, gate porch with its gable to the front, roofed fence, sanctuary with a curved roof, a second small one beside it"""
    m=Mesh(); R=np.random.default_rng(5); X0,X1,Y0,Y1=-3.0,3.0,-4.7,4.7; h=1.02; base(m,X0,X1,Y0,Y1,h,3); steps(m,2.3,5,h,.34,move(0,Y0,0),4)
    for (a,b),rf in ((((-1.55,Y0+.25),(X0+.22,Y0+.25)),1),(((X1-.22,Y0+.25),(1.55,Y0+.25)),1),(((X0+.22,Y0+.25),(X0+.22,Y1-.25)),1),(((X1-.22,Y1-.25),(X1-.22,Y0+.25)),1),(((X0+.22,Y1-.25),(X1-.22,Y1-.25)),1)): M,L=side(b,a,h); redfence(m,L,M)
    # porch: four posts, gable to the front, white lattice in the gable, open below with low gates
    zp=h+2.32; 
    for x in (-1.22,1.22):
        for y in (Y0+.28,Y0+2.35): sqpost(m,x,y,h,zp,.155,.015); block(m,(x-.14,y-.14,h-.03),(x+.14,y+.14,h+.05),'granite_smooth',.015)
        bar(m,(x,Y0-.35,zp-.04),(x,Y0+2.95,zp-.04),.12,.15); cap(m,(x,Y0-.35,zp-.04),(0,-1,0),.12,.15,.05); bar(m,(x,Y0+.28,h+1.98),(x,Y0+2.35,h+1.98),.08,.11); bar(m,(x,Y0+.28,h+.12),(x,Y0+2.35,h+.12),.08,.10); [block(m,(x-.012,Y0+.45+i*.155,h+.2),(x+.012,Y0+.55+i*.155,h+1.0),RED,.003,1,tint=tone()) for i in range(12)]; bar(m,(x,Y0+.28,h+1.0),(x,Y0+2.35,h+1.0),.07,.08)
    for y in (Y0+.28,Y0+2.35): bar(m,(-1.62,y,zp-.03),(1.62,y,zp-.03),.13,.17); bar(m,(-1.22,y,h+1.94),(1.22,y,h+1.94),.09,.13)
    rf=Mesh(); pr=Pc([0,.5,1.05,1.95],[2.62,2.80,3.06,3.72]); curve_roof(rf,lambda t:pr(np.clip(t,0,1.95)),1.95,2.05,seed=3,lift=.10); m.join(rf,place((0,Y0+1.32,h-.14),math.pi/2))
    for s,y in ((-1,Y0+.26),(1,Y0+2.37)):      # gable field
        g=Polygon([(-1.05,2.46+h)]+[(x,float(pr(1.95-abs(x)))-.14+h-.17) for x in np.linspace(-1.3,1.3,15)]+[(1.05,2.46+h)]).buffer(0); N=place((0,y,0),0 if s<0 else math.pi); lattice(m,g,pv=.085,bv=.032,ph=.085,bh=.032,mat='sumi',M=N,dv=.03,y=0.) ; bar(m,(0,-.05,2.45+h),(0,-.05,3.30+h),.09,.07,up=(0,1,0),mid=True,M=N)
    m.join(gegyo(.40,RED,neck=.15),move(0,Y0-.66,h+3.18)); 
    for s in (-1,1): q=Mesh(); [block(q,(i*.118+.02,-.012,.10),(i*.118+.118,.012,.92),RED,.003,1,tint=tone()) for i in range(8)]; [bar(q,(.02,.022,z),(1.0,.022,z),.03,.07) for z in (.2,.78)]; m.join(q,place((-s*1.12,Y0+.28,h),0 if s>0 else math.pi)@rot(0))
    sx=np.linspace(-1.15,1.15,31); rope(m,np.c_[sx,0*sx+Y0+.16,h+2.02-.13*np.cos(sx/1.15*np.pi/2)],.028,3,7.5,n=9,seg=10); [m.join(shide(.30,.10,4,.0015,seed=i+40),move(a,Y0+.13,h+1.90)) for i,a in enumerate((-.6,0,.6))]; m.join(box_offer(.85,.42,.52,'wood_old',(.8,.66,.52)),move(0,Y0+1.5,h))
    # sanctuary on its own little base, doors, railing
    yc=Y1-2.35; block(m,(-1.15,yc-1.15,h-.02),(1.15,yc+1.05,h+.34),'granite_rough',.02); zf=h+.78; zk=zf+1.42
    for x in (-.70,.70):
        for y in (yc-.62,yc+.62): tube(m,[(x,y,h+.34),(x,y,zk)],.075,RED,28)
    for y in (yc-.62,yc+.62): bar(m,(-1.0,y,zk-.12),(1.0,y,zk-.12),.11,.14); bar(m,(-.70,y,zf+1.08),(.70,y,zf+1.08),.07,.10)
    for x in (-.70,.70): bar(m,(x,yc-1.2,zk-.12),(x,yc+1.0,zk-.12),.11,.14); block(m,(x-.015,yc-.55,zf+.05),(x+.015,yc+.55,zk-.12),WHITE,.003)
    block(m,(-.62,yc+.605,zf+.05),(.62,yc+.635,zk-.12),WHITE,.003); block(m,(-1.08,yc-1.1,zf-.05),(1.08,yc+.72,zf),RED,.006); gilt_door(m,.94,1.0,move(0,yc-.60,zf+.02)); [block(m,(-.45,yc-1.12-.22*(3-i)+.0,h+.34+.0),(.45,yc-1.10-.22*(2-i),h+.34+.11*(i+1)),'wood_hinoki',.005) for i in range(3)]
    for s in (-1,1): [bar(m,(s*1.02,yc-1.05,zf+z),(s*1.02,yc+.70,zf+z),.04,.045) for z in (.18,.36)]; [bar(m,(s*1.02,y_,zf),(s*1.02,y_,zf+.38),.045,.045,up=(0,1,0),mid=True) for y_ in (yc-1.02,yc-.2,yc+.66)]
    r2=Mesh(); p2=Pc([0,.45,1.0,1.75],[zk-.02,zk+.14,zk+.38,zk+.98]); curve_roof(r2,lambda t:p2(np.clip(t,0,1.75)),1.75,1.45,seed=6,lift=.08,tone_=(.62,.62,.58)); m.join(r2,move(0,yc-.12,0))
    for s in (-1,1): g=Polygon([(-.70,zk-.0)]+[(y,float(p2(1.75-abs(y)))-.16) for y in np.linspace(-.95,.95,13)]+[(.70,zk-.0)]).buffer(0); plate(m,g,.02,WHITE,0,1,place((s*.70,yc-.12,0),s*math.pi/2)@upright((0,.01,0)))
    for x in (-1.02,1.02):      # crossed horns on the ridge
        for e in (-1,1): bar(m,(x,yc-.12-e*.10,float(p2(1.75))-.05),(x,yc-.12+e*.40,float(p2(1.75))+.52),.035,.10,RED if False else 'copper_green',tint=(.5,.52,.5))
    [tube(m,[(x-.0,yc-.36,float(p2(1.75))+.20),(x,yc+.12,float(p2(1.75))+.20)],.052,'copper_green',14,tint=(.5,.52,.5)) for x in (-.55,0,.55)]
    # the smaller one at the side
    q=Mesh(); small_shrine(q,1,.9); m.join(q,place((1.75,Y1-1.05,h),0)) 
    done('tamayama',m)
def small_shrine(m,n=1,w=.95,base_=.30,seed=0,bark=True):
    """old little shrine of n bays: body on a plank table, long front roof of bark, doors, blinds; front -y, foot at 0"""
    R=np.random.default_rng(seed+n); X=n*w/2; d=.62; zt=base_+.62; zk=zt+.98; base(m,-X-.45,X+.45,-1.02,.80,base_,seed+11); xs=np.linspace(-X,X,n+1)
    for x in xs: [block(m,(x-.045,y-.045,base_),(x+.045,y+.045,zk),RED,.006,tint=(.92,.9,.88)) for y in (0,d)]; block(m,(x-.04,-.62,base_),(x+.04,-.54,zk-.30),RED,.006,tint=(.92,.9,.88)); bar(m,(x,-.60,zk-.36),(x,.05,zk-.20),.055,.075)
    block(m,(-X-.14,-.50,zt-.05),(X+.14,d+.08,zt),'wood_old',.006,tint=(.85,.72,.6)); [bar(m,(-X-.18,y,z),(X+.18,y,z),.07,.09) for y,z in ((0,zk-.04),(d,zk-.04),(-.58,zk-.36))]; block(m,(-X,d-.012,zt),(X,d+.012,zk),WHITE,.002); [block(m,(s*X-.01,.03,zt),(s*X+.01,d-.03,zk),WHITE,.002) for s in (-1,1)]
    for a,b in zip(xs[:-1],xs[1:]): gilt_door(m,b-a-.12,zk-zt-.14,move((a+b)/2,.01,zt+.02)); block(m,(a+.12,-.36,zt),(b-.12,-.16,zt+.14),'wood_hinoki',.004); [lathe(m,[(.022,0),(.026,.03),(.016,.07),(.02,.085),(0,.086)],'cloth_white',at=((a+b)/2+e*.11,-.27,zt+.14),n=12) for e in (-1,1)]
    F=Flow([(-1.10,zk-.16),(-.62,zk-.02),(-.2,zk+.20),(d/2,zk+.66),(d/2+.35,zk+.36),(d+.50,zk+.06)],X+.34,d/2,drop=.02,lift=.05,th=.13,run=.9,roll=.5); flow_roof(m,F,step=.10,seed=seed+4,moss=1.4,old=.7); bow(m,[(-X-.34,d/2,zk+.645),(X+.34,d/2,zk+.645)],.15,.12,'copper_brown',b=.02,tint=(.7,.68,.66)); xs_=np.arange(-X-.24,X+.28,.12)
    for x in xs_: bow(m,[(x,y,float(F.z(x,y))-.215) for y in (-1.0,-.6,-.2,d/2-.05)],.032,.045,tint=(.9,.88,.86)); bow(m,[(x,y,float(F.z(x,y))-.215) for y in (d+.42,d,d/2+.05)],.032,.045,tint=(.9,.88,.86))
def byakko():
    """Byakko shrine: one bay, gable to the front with a lean-to roof before it (kasuga form), bark roof with moss, on a stone base with a red fence"""
    m=Mesh(); R=np.random.default_rng(8); h=.62; X0,X1,Y0,Y1=-2.45,2.45,-3.75,3.6; base(m,X0,X1,Y0,Y1,h,7); steps(m,1.7,3,h,.33,move(0,Y0,0),5)
    for a,b in (((-1.05,Y0+.22),(X0+.2,Y0+.22)),((X1-.2,Y0+.22),(1.05,Y0+.22)),((X0+.2,Y0+.22),(X0+.2,Y1-.2)),((X1-.2,Y1-.2),(X1-.2,Y0+.22)),((X0+.2,Y1-.2),(X1-.2,Y1-.2))): M,L=side(b,a,h); fence(m,L/2,M@move(L/2,0,0),h=1.05,pitch=.125,a=.058,big=.10,every=8,last=True)
    X=.98; ya,yb=-.35,1.75; zf=h+1.05; zk=zf+1.95; block(m,(-1.5,ya-1.6,h-.02),(1.5,yb+.45,h+.16),'granite_rough',.02)
    for x in (-X,X): [tube(m,[(x,y,h+.16),(x,y,zk)],.10,RED,32) for y in (ya,yb)]; sqpost(m,x,ya-1.35,h+.16,zk-.62,.14,.016); bow(m,[(x,ya-1.35,zk-.62),(x,ya-.7,zk-.42),(x,ya,zk-.36)],.09,.15)
    for z,t in ((zk-.16,.17),(zf+1.45,.11),(zf-.10,.15)): [bar(m,(-X-(.35 if t>.16 else 0),y,z),(X+(.35 if t>.16 else 0),y,z),t*.75,t) for y in (ya,yb)]; [bar(m,(x,ya-(.3 if t>.16 else 0),z),(x,yb+(.45 if t>.16 else 0),z),t*.75,t) for x in (-X,X)]
    bar(m,(-X-.3,ya-1.35,zk-.64),(X+.3,ya-1.35,zk-.64),.12,.16); [block(m,(s*X-.015,ya+.1,zf),(s*X+.015,yb-.1,zk-.16),WHITE,.003) for s in (-1,1)]; block(m,(-X+.1,yb-.015,zf),(X-.1,yb+.015,zk-.16),WHITE,.003); gilt_door(m,1.30,1.40,move(0,ya-.01,zf+.03)); block(m,(-X-.5,ya-.62,zf-.05),(X+.5,yb+.40,zf),RED,.006)
    for s in (-1,1): [bar(m,(s*(X+.44),ya-.58,zf+z),(s*(X+.44),yb+.36,zf+z),.05,.055) for z in (.24,.46)]; [bar(m,(s*(X+.44),y,zf),(s*(X+.44),y,zf+.48),.06,.06,up=(0,1,0),mid=True) for y in (ya-.52,(ya+yb)/2,yb+.30)]; [bar(m,(s*(X+.40),y,h+.16),(s*(X+.40),y,zf-.05),.08,.08,up=(0,1,0),mid=True) for y in (ya-.45,yb+.25)]
    for i in range(5): block(m,(-.72,ya-.62-.22*(5-i),h+.16),(.72,ya-.60-.22*(4-i),h+.16+.145*(i+1)),'wood_hinoki',.006,tint=(.9,.85,.8))
    q=Mesh(); Dp=1.85; PR=[(0,zk-.02),(.5,zk+.16),(1.0,zk+.46),(1.5,zk+.93),(Dp,zk+1.42)]; gable_roof(q,-1.72,1.72,Dp,PR,thick=.20,lift=.06,verge=(1,1),seed=12,moss=1.8); m.join(q,place((0,(ya+yb)/2+.1,0),math.pi/2)); ridge_y=(ya+yb)/2+.1; rb=Mesh(); ridge_box(rb,-1.45,1.45,zk+1.40,lift=.04,w=.28,h=(.06,.16,.09),bosses=(-.8,.8),r=.07); m.join(rb,place((0,ridge_y,0),math.pi/2)); f=Pc(*np.array(PR).T)
    for s in (-1,1):
        N=place((0,ridge_y+s*1.42,0),0 if s<0 else math.pi); yy=np.linspace(-Dp+.05,Dp-.05,41); bow(m,np.c_[yy,0*yy,f(Dp-np.abs(yy))-.23-.20],.05,.20,RED,b=.006,M=N); m.join(gegyo(.36,OLD,neck=.1),N@move(0,-.03,zk+.84)); g=Polygon([(-1.1,zk)]+[(y,max(zk+.01,float(f(Dp-abs(y)))-.28)) for y in np.linspace(-1.1,1.1,21)]+[(1.1,zk)]).buffer(0); plate(m,g,.03,WHITE,0,1,place((0,(ya-.02) if s<0 else (yb+.02),0),0 if s<0 else math.pi)@upright((0,.015,0)))
        for y in np.arange(ridge_y-1.55,ridge_y+1.6,.17): bow(m,[(s*(Dp-t),y,float(f(t))-.30) for t in (.16,.8,1.4,Dp-.05)],.05,.07); 
        q=Mesh(); skin(q,np.array([[(s*(Dp-t),ridge_y-1.6,float(f(t))-.226),(s*(Dp-t),ridge_y+1.6,float(f(t))-.226)] for t in (.14,.8,1.4,Dp)]),'wood_hinoki',flip=s<0); m.join(q)
    # lean-to before the gable
    L_=Flow([(-3.05,zk-.55),(-2.3,zk-.34),(-1.35,zk-.04),(-.75,zk+.16),(-.70,zk+.14),(-.66,zk+.12)],1.75,-.75,drop=.02,lift=.12,th=.16,run=1.2,roll=.6) if False else None; g=Mesh(); x=np.linspace(-1.72,1.72,31); yy=np.linspace(ya-2.0,ya-.30,12); Z=lambda x_,y_:zk-.52+.58*((y_-(ya-2.0))/1.7)**1.25+.10*np.clip((np.abs(x_)-.9)/.82,0,1)**2; XX,YY=np.meshgrid(x,yy); skin(g,np.stack([XX,YY,Z(XX,YY)],-1),'hiwada',size=(1.8,1)); bark_edge(g,np.c_[x,0*x+ya-2.0,Z(x,0*x+ya-2.0)-.01],(0,0,-1),(0,-1,0),.16,seed=3); [bark_edge(g,np.c_[0*yy+s*1.72,yy,Z(0*yy+1.72,yy)-.004],(0,0,-1),(s,0,0),.15,inner=.3,seed=4) for s in (-1,1)]; m.join(g)
    for a in np.arange(-1.6,1.65,.15): bow(m,[(a,y,float(Z(a,y))-.245) for y in (ya-1.88,ya-1.3,ya-.35)],.045,.06); cap(m,(a,ya-1.88,float(Z(a,ya-1.88))-.245),(0,-1,-.15),.045,.06,.02)
    q=Mesh(); skin(q,np.array([[(a,y,float(Z(a,y))-.182) for a in np.linspace(-1.68,1.68,9)] for y in (ya-1.9,ya-1.1,ya-.3)]),'wood_hinoki',flip=True); m.join(q); m.join(bell(.07),move(0,ya-1.40,zk-.64)); m.join(box_offer(.9,.42,.5,'wood_old',(.8,.66,.52)),move(0,ya-1.95,h)); done('byakko',m)
def shrines():
    """three little old shrines side by side"""
    for n,name,sd_ in ((1,'small_shrine_1',0),(2,'small_shrine_2',3),(3,'small_shrine_3',5)): m=Mesh(); small_shrine(m,n,.95 if n<3 else .80,seed=sd_); done(name,m)
    m=Mesh(); redfence(m,1.9,I4,1.0,False); done('red_fence_190',m)
def stairsides():
    """for the three flights of stairs: slanting side stones with a post at the foot and the head, walls of rough stones up to the bank, steel rails"""
    for k,nr in (('back1',3),('back2',3),('hill',2)):
        S=STAIRS[k]; p,q=A(*map(float,S['foot'][0])),A(*map(float,S['foot'][1])); run=S['n']*S['tread']; z0,z1=S['z0'],S['z1']; d=unit(q-p); up=A(-d[1],d[0]); mid=(p+q)/2
        if up@A(1,0)<0: up=-up
        m=Mesh(); R=np.random.default_rng(len(k)); W=float(np.linalg.norm(q-p)); sl=(z1-z0)/run; o3=lambda xy,z:A(*xy,z)-A(*mid,z0)
        for s in (-1,1):
            e=mid+d*s*(W/2+.20); L=run+.25; n=max(3,int(round(L/1.25))); 
            for i in range(n): a,b=i*L/n,(i+1)*L/n; f=lambda t:o3(e+up*t,z0+.10+sl*max(t-.1,0)); g=Polygon([(a+.003,-.55),(b-.003,-.55),(b-.003,float(f(b)[2])+.14),(a+.003,float(f(a)[2])+.14)]); plate(m,g,.34,'granite_old',.016,2,frame(o3(e-d*s*.17,z0),(up[0],up[1],0),(0,0,1),tuple(np.cross((up[0],up[1],0),(0,0,1)))) if s*np.cross((up[0],up[1],0),(0,0,1))[:2]@d>0 else frame(o3(e+d*s*.17,z0),(up[0],up[1],0),(0,0,1),tuple(np.cross((up[0],up[1],0),(0,0,1)))),tint=tuple(A(1.,.99,.95)*R.uniform(.84,1.08)),size=(1.3,1.1))
            for t,z in ((-.18,z0),(run+.28,z1)):
                c=o3(e+up*t,z); block(m,c+A(-.20,-.20,-.5),c+A(.20,.20,.74),'granite_old',.016,tint=tuple(A(.98,.97,.93)*R.uniform(.9,1.05)),size=(1.3,1.)); u=np.linspace(-1,1,9); U,V=np.meshgrid(u,u); skin(m,np.stack([c[0]+U*.198,c[1]+V*.198,c[2]+.738+.07*(1-np.maximum(np.abs(U),np.abs(V)))],-1),'granite_old',tint=(.95,.95,.9),size=(1.6,1))
        for j in range(nr):      # hand rails: round steel, painted dark green, on posts
            y=(-W/2+.30,0,W/2-.30)[j] if nr==3 else (-W/2+.30,W/2-.30)[j]; B=mid+d*y; pt=lambda t,h:o3(B+up*t,z0+np.clip(t,0,run)*sl+h); kw=dict(tint=(.50,.72,.60)); ts=np.linspace(.15,run-.10,max(3,int(round(run/1.55))+1)); [tube(m,[pt(t,-.05),pt(t,.86)],.019,'iron',12,**kw) for t in ts]; [tube(m,[pt(ts[0]-.28,h_-.16),pt(ts[0]-.20,h_)]+[pt(t,h_) for t in ts]+[pt(ts[-1]+.22,h_)],r_,'iron',12,**kw) for h_,r_ in ((.86,.021),(.50,.014))]
        done('sides_'+k,m)
LOC=dict(back=A(82.,33.3,42.5),hill=A(108.,21.7,48.))      # origins near the walls: the pictures load things by the distance of their origin
def bankpaths():
    """the four walls of field stones along the stairs: name, number, path, top, base, level"""
    pro=lambda L:(lambda x:np.interp(x,[a for a,_ in L],[b for _,b in L])); B1,B2,HI=[STAIRS[k] for k in ('back1','back2','hill')]; e=lambda S:(float(S['foot'][0][0]),float(S['foot'][0][0])+S['n']*S['tread'])
    for name,S,x0,x1,L in (('back',B1,71.9,93.0,[(e(B1)[0],B1['z0']),(e(B1)[1],B1['z1']),(e(B2)[0],B2['z0']),(e(B2)[1],B2['z1'])]),('hill',HI,102.2,115.3,[(e(HI)[0],HI['z0']),(e(HI)[1],HI['z1'])])):
        ys=sorted(float(p[1]) for p in S['foot']); st=pro(L); z0=S['z0']
        for sd_ in (1,-1):
            y=(ys[1]+.52) if sd_>0 else (ys[0]-.52); P_=Path([(x0,y),((x0+x1)/2,y),(x1,y)] if sd_>0 else [(x1,y),((x0+x1)/2,y),(x0,y)],.01); X=np.linspace(0,P_.len,120); px=P_.at(X)[0]; g=ground(px+A(0,sd_*1.5)); g=np.maximum(g,ground(px+A(0,sd_*.9))); top=np.maximum(g+.06,st(px[:,0])+.16); top=np.convolve(np.pad(top,8,'edge'),np.ones(17)/17,'valid'); en=np.clip(np.minimum(X,P_.len-X)/1.1,0,1); top=st(px[:,0])+.10+(top-st(px[:,0])-.10)*(en*en*(3-2*en)*.85+.15*(en>0)); gn=np.max([ground(px+A(0,sd_*o)) for o in (.25,.55,.85)],0)+.07; top=np.maximum(top,np.convolve(np.pad(gn,5,'edge'),np.ones(11)/11,'valid')+.02); top=np.maximum(top,gn); t_=lambda q,X=X,top=top:np.interp(q,X,top-z0); bs=lambda q,X=X,px=px:np.interp(q,X,st(px[:,0])-z0-.25)
            yield name,sd_,P_,t_,bs,z0
def bankwalls():
    """walls of rough field stones along the stairs and the landing between them, as high as the bank behind them"""
    M={}
    for name,sd_,P_,t_,bs,z0 in bankpaths():
        m,b=M.setdefault(name,(Mesh(),Mesh())); cobbles(m,P_,t_,bs,(.44,.31),31+sd_+len(name),.10,z0=z0,green=1.2,foot=0); coping_line(m,P_,t_,.06,P_.len-.06,z0=z0,w=.40,h=.13,tint=(.72,.72,.68)); bank(b,P_,t_,2.8,z0)
    for name,(m,b) in M.items(): c=LOC[name]; mm,bb=Mesh(),Mesh(); mm.join(m,move(*(O-c))); bb.join(b,move(*(O-c))); done('bankwall_'+name,mm); done('bank_'+name,bb)
def things():
    """signposts, box with fire buckets, hydrant box, fence of stone posts"""
    for it,name in (('way_hill','sign_hill'),('way_senbon','sign_senbon')):
        m=Mesh(); block(m,(-.055,-.055,-.3),(.055,.055,1.95),'wood_old',.008,tint=(.75,.62,.5),size=(1.,2.)); q=Mesh(); boardplate(q,it,1.05,.30,.035,move(0,-.075,1.58),'wood_dark',(1.4,1.1,.9),.02); m.join(q); [bar(m,(s*.66,-.04,1.80),(0,-.04,1.90),.16,.022,'wood_old',tint=(.6,.5,.42)) for s in (-1,1)]; done(name,m)
    m=Mesh(); R=np.random.default_rng(6); L=1.98      # pale fence of pointed concrete posts with two rails (okumiya01.jpg, left)
    for i in range(9): x=-L/2+.11+i*.22; h_=1.02+R.normal(0,.004); g=Polygon([(x-.05,-.3),(x+.05,-.3),(x+.05,h_-.05),(x,h_),(x-.05,h_-.05)]); plate(m,g,.085,'concrete_old',.008,1,upright((0,.043,0)),tint=tuple(A(1.15,1.13,1.05)*R.uniform(.82,1.08)),size=(1.5,1.4))
    for z in (.28,.74): block(m,(-L/2,-.018,z),(L/2,.018,z+.065),'concrete_old',.006,1,tint=(1.05,1.03,.96),size=(1.3,1.2))
    done('fence_pale',m)
    m=Mesh(); R=np.random.default_rng(2); [block(m,(x-.03,-.16,0),(x+.03,-.10,1.28),'wood_dark',.005,tint=(1.3,.8,.6)) for x in (-.62,.62)]; [block(m,(x-.03,.10,0),(x+.03,.16,1.36),'wood_dark',.005,tint=(1.3,.8,.6)) for x in (-.62,.62)]; [block(m,(-.66,-.17,z),(.66,.17,z+.03),'wood_dark',.004,tint=(1.2,.8,.6)) for z in (.26,.74)]; bar(m,(-.78,0,1.34),(.78,0,1.34),.52,.025,'sumi_old')
    for z in (.29,.77):
        for x in (-.44,-.15,.15,.44): lathe(m,[(.085,0),(.115,.235),(.120,.24),(.112,.236),(.083,.02),(0,.02)],RED,at=(x+.006*R.normal(),.0,z),n=22,tint=(.72,.50,.45)); t=np.linspace(0,np.pi,9); tube(m,[(x+.115*np.cos(a),-.02-.10*np.sin(a)*.3,z+.22+.02*np.sin(a)) for a in t],.004,'iron',6)
    sgn(m,'fire_water',.34,.13,move(0,-.175,1.17),.012); done('fire_buckets',m)
    m=Mesh(); block(m,(-.33,-.13,.14),(.33,.13,1.20),RED,.014,tint=(.72,.50,.45)); block(m,(-.29,-.137,.18),(.29,-.128,1.16),RED,.004,tint=(.66,.45,.41)); sgn(m,'fire_box',.0001,.0001,move(0,0,.5)) if False else None; lathe(m,[(.05,0),(.05,.03),(.035,.045),(0,.05)],'glow_red' if False else 'cloth_red',M=move(0,-.137,1.02)@turn('x',90),n=18); tube(m,[(.22,-.14,.62),(.22,-.15,.70)],.008,'iron',8,tint=(2,2,2)); [block(m,(s*.26-.03,-.10,-.1),(s*.26+.03,.10,.14),'concrete_old',.006) for s in (-1,1)]; done('hydrant_box',m)
def places():
    R_=np.random.default_rng(5); W=AX-math.pi/2
    def P(name,x,y,yaw=W,z=None,**k): z=gz(x,y) if z is None else z; put(name,place((x,y,z),yaw,k.pop('s',1.)),**k)
    S='precinct/'
    for k in ('back1','back2','hill'): f=STAIRS[k]['foot']; c=(A(*map(float,f[0]))+A(*map(float,f[1])))/2; put(S+'sides_'+k,move(*c,STAIRS[k]['z0']))
    for n in ('back','hill'): [put(S+a+n,move(*LOC[n])) for a in ('bankwall_','bank_')]
    for name,sd_,P_,t_,bs,z0 in bankpaths(): joints(P_,t_,lambda q,f=bs:f(q)+.27,2.0,40+sd_+len(name),z0)
    ferns(S+'bank_back',LOC['back'],26,5); ferns(S+'bank_hill',LOC['hill'],22,6)
    P(S+'tamayama',105.9,33.75,W,47.0); P(S+'torii_small',99.0,33.35,W,47.0,s=.96); P('props/lantern_red_off',98.7,30.7,W,47.0,s=.80,lit='props/lantern_red_on')
    for x,y,g in ((99.9,31.6,'lantern_stone_old_off'),(99.9,35.9,'lantern_stone_old_b_off'),(99.3,29.9,'lantern_stone_off'),(94.6,40.2,'lantern_stone_off'),(91.9,38.6,'lantern_stone_old_b_off'),(91.6,28.0,'lantern_stone_b_off'),(119.4,25.3,'lantern_stone_old_off'),(119.4,29.4,'lantern_stone_old_b_off'),(117.0,10.2,'lantern_stone_off')): P('props/'+g,x,y,W+R_.normal(0,.05))
    for g,x in (('small_shrine_1',88.3),('small_shrine_3',92.2),('small_shrine_2',96.6)): P(S+g,x,44.3,0.)
    for i in range(7): P(S+'red_fence_190',86.3+i*1.9,45.75,0.)
    put('halls/okumiya',place((125.35,17.7,52.10),W)); [put('halls/gilt_lamp_off',place((125.35,17.7,52.10),W)@move(s*1.27*.79,-3.50*.79,2.95*.79),dry=1) for s in (-1,1)]
    put(S+'torii_first',place((118.85,13.75,gz(118.85,13.75)-.02),math.radians(-173.)))
    P(S+'byakko',124.9,27.3,W,gz(121.5,27.3)-.02)
    for a,b in (((130.6,11.8),(130.6,30.5)),((130.6,30.9),(120.5,31.0))):      # pale post fence behind the two shrines
        a,b=A(*a),A(*b); L=np.linalg.norm(b-a); n=int(round(L/1.98)); an=math.atan2(b[1]-a[1],b[0]-a[0]); [put(S+'fence_pale',place((*(a+(b-a)*(i+.5)/n),gz(*(a+(b-a)*(i+.5)/n))-.02),an)@np.diag([L/n/1.98,1,1,1])) for i in range(n)]
    P(S+'sign_senbon',116.7,26.2,W+.1); P(S+'sign_hill',91.5,37.9,W-.1); P(S+'fire_buckets',119.0,24.0,W) if False else P(S+'fire_buckets',101.2,26.6,0.); P(S+'hydrant_box',116.6,12.6,W); P(S+'notice_stand',97.9,36.4,W+.2); P('props/notice_board',95.6,39.2,W) ; P('props/bench',93.4,25.0,math.pi/2); P('props/bench',93.4,22.6,math.pi/2)
    for x,y in ((94.2,29.4),(100.9,18.6),(116.2,14.4)): P('props/lamp_street_off',x,y,W)
    f=OUT+'/place_precinct.json'; old=[e for e in (json.load(open(f)) if os.path.exists(f) else []) if e.get('by')!='terrace']; [e.update(by='terrace') for e in PL]; json.dump(old+PL,open(f,'w')); miss={e['geo'] for e in PL if not os.path.exists(GEO+'/%s.npz'%e['geo'])}; print('placed',len(PL),'missing',miss)
from plan import AX
ALL=dict(tamayama=tamayama,byakko=byakko,shrines=shrines,stairsides=stairsides,bankwalls=bankwalls,things=things)
if __name__=='__main__':
    for n in (WHO or list(ALL)):
        if n in ALL: ALL[n]()
    places()
