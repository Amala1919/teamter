"""The great tower gate (Romon, 1589): three bays, one passage, two storeys, three-step brackets, hip-and-gable roof of cypress bark.
Sizes were measured on two photographs (both cameras solved together, rafter spacing .19 m) and agree with the recorded 9.6 x 15 m. Frame: origin in the middle of the plan at floor height, front towards -y."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from halls.wood import *; from halls.fittings import *
X1,X2,Y1=4.72,2.35,2.63      # posts of the lower storey
U1,U2,V1=23*S,11*S,12*S      # posts of the upper storey: 12 + 22 + 12 and 12 + 12 rafter spaces
R1,R2=.23,.18
FL=5.705                     # floor of the balcony
ZN,ZK,ZT=(3.35,3.68),(4.00,4.32),4.32      # tie beam, head beam, top of the lower posts
K1=Kumi(4.49,p=.275,h=.178,step=.33,sp=.35,daito=.47,dz=.17); K2=Kumi(7.20,p=.283,h=.195,step=.40,sp=.38,daito=.42,dz=.15)
ROOF=Roof(8.29,6.20,[(0,8.85),(1,9.33),(2,9.83),(3,10.36),(3.7,10.74),(4.37,11.13),(4.95,11.56),(5.3,11.92),(5.6,12.35),(5.85,12.80),(6.0,13.0),(6.2,13.05)])
OG,ZG=1.20,8.70              # purlin: distance outside the posts, top
COLS=(-X1,-X2,X2,X1); ROWS=(-Y1,0.,Y1); UC=(-U1,-U2,U2,U1)
LOW,UPP=side_places(X1,Y1),side_places(U1,V1)
def posts_of(H,X,X_): return (-H,-X_,X_,H) if H==X else (-H,0.,H)
# ---- brackets --------------------------------------------------------------------------------------------------------------------
def out_low(m,M=I4,f=1.,own=True):
    """three steps outwards below the balcony; f = 1.414 on the diagonal"""
    k=K1
    for i in range(3): tesaki(m,.25,(k.step*(i+1))*f+.115,k.Z[i],k.a,k.h,M=M)
    many(m,k.M1,[M@move(0,-k.step*f,k.Z[0]+k.h-.001)]); many(m,k.M0,[M@move(0,-k.step*f*j,k.Z[j-1]+k.h-.001) for j in (2,3)])
def low_mid():
    m=Mesh(); k=K1; wall_set(m,k); m.join(k.M0,move(0,0,k.Z[1]+k.h-.001)); out_low(m); hijiki(m,k.l(),k.Z[2],k.a,k.h,M=move(0,-2*k.step,0)); many(m,k.M0,[move(s*k.sp,-2*k.step,k.Z[2]+k.h-.001) for s in (-1,1)]); return m
def low_corner():
    """corner at +x, front: two ordinary sets, the arms of the second step run on to the third, and the diagonal"""
    m=Mesh(); k=K1; wall_set(m,k); wall_set(m,Kumi_nob(k),turn('z',90)); m.join(k.M0,move(0,0,k.Z[1]+k.h-.001)); T=turn('z',90)
    for M in (I4,T@np.diag([-1,1,1,1.])):      # front; then the side, mirrored so that +x is the free end again
        out_low(m,M); e=3*k.step+.115; tesaki(m,k.l(),e,k.Z[2],k.a,k.h,M=M@move(0,-2*k.step,0)@turn('z',90)); many(m,k.M0,[M@move(x,-2*k.step,k.Z[2]+k.h-.001) for x in (-k.sp,k.step,3*k.step)])
    many(m,k.M0,[move(2*k.step,-2*k.step,k.Z[2]+k.h-.001)]); out_low(m,turn('z',45),1.4142); return m
def Kumi_nob(k):
    q=Kumi(k.Z[0],k.p,k.h,k.a,k.step,k.sp,k.mw,k.daito,k.dz); q.D=Mesh(); return q
def tail(m,M,o0,z0,o1,sl,w=.19,h=.265):
    """tail rafter: underside passes o0 at height z0, falls by sl, ends at o1; gilt shoe with a notched edge"""
    a=-.10; z=lambda o:z0-sl*(o-o0); P,Q=A(0,-a,z(a)),A(0,-o1,z(o1)); bar(m,P,Q,w,h,RED,M=M); d=unit(Q-P); cap(m,Q,d,w,h,.155,M=M,mark='rim'); u=unit(A(0,0,1)-d*d[2])
    g=Polygon([(.15,0),(.15,h),(.235,h),(.185,h*.5),(.235,0)])      # swallow tail on both faces
    for s in (-1,1): N=A(s,0,0); F=frame(Q+u*0+N*(w/2),-d,u,np.cross(-d,u)); off=F if np.cross(-d,u)[0]*s>0 else F; q=Mesh(); plate(q,g,PROUD,GILT,.001,1,None); B=F if np.cross(-d,u)[0]*s>0 else F@np.diag([1,1,-1,1.]); m.join(q,M@B)
def up_wall(m,k,M=I4):
    m.join(k.D,M@move(0,0,k.bottom)); hijiki(m,k.l(),k.Z[0],k.a,k.h,M=M); many(m,k.M0,[M@move(x,0,k.Z[i]+k.h-.001) for i in (0,1,2) for x in (-k.sp,0,k.sp) if i or x])
def out_up(m,M=I4,f=1.):
    k=K2
    for i in range(2): tesaki(m,.25,k.step*(i+1)*f+.115,k.Z[i],k.a,k.h,M=M)
    m.join(k.M1,M@move(0,-k.step*f,k.Z[0]+k.h-.001)); m.join(k.M0,M@move(0,-2*k.step*f,k.Z[1]+k.h-.001))
TL=dict(o0=2*K2.step,z0=K2.Z[2]-.002,o1=1.69,sl=.235); Z3=8.015      # tail rafter; arm of the third step
def up_mid():
    m=Mesh(); k=K2; up_wall(m,k); out_up(m); hijiki(m,k.l(),k.Z[2],k.a,k.h,M=move(0,-2*k.step,0)); many(m,k.M0,[move(x,-2*k.step,k.Z[2]+k.h-.001) for x in (-k.sp,k.sp)]); tail(m,I4,**TL); third(m,I4,-1,1); return m
def third(m,M,a,b,ext=.28):
    """on the tail rafter: block, arm with three blocks, short arm below the purlin with gilt ends. a, b = -1/1 ordinary ends, 2 = runs on over the corner"""
    k=K2; o=3*k.step; m.join(part(masu,k.mw,.16),M@move(0,-o,TL['z0']+.265-TL['sl']*k.step-.012)); xs=[-k.sp,0,k.sp]
    if b<2: hijiki(m,k.l(),Z3,k.a,.17,M=M@move(0,-o,0)); g=arm_shape(0,.74,.135,True,.25,1.3); plate(m,affinity.affine_transform(g,(0,1,1,0,0,0)),.16,RED,.005,1,stand(M@move(0,-o-.08,8.268)),tint=tone())
    else: tesaki(m,k.l(),o+ext,Z3,k.a,.17,M=M@move(0,-o,0)@turn('z',90)); xs=[-k.sp,0,k.sp,2*k.sp,o]; tesaki(m,.74,o+ext+.06,8.268,.16,.135,M=M@move(0,-o,0)@turn('z',90))
    for s in ((-1,1) if b<2 else (-1,)): bar(m,(s*.60,-o,8.268+.030),(s*.745,-o,8.268+.030),.168,.108,GILT,b=.003,M=M,tint=(1,1,1))
    many(m,part(masu,k.mw,.155),[M@move(x,-o,Z3+.169) for x in xs])
def up_corner():
    m=Mesh(); k=K2; up_wall(m,k); up_wall(m,Kumi_nob(k),turn('z',90)); T=turn('z',90)@np.diag([-1,1,1,1.])
    for M in (I4,T): out_up(m,M); tail(m,M,**TL); third(m,M,-1,2); tesaki(m,k.l(),3*k.step+.115,k.Z[2],k.a,k.h,M=M@move(0,-2*k.step,0)@turn('z',90)); many(m,k.M0,[M@move(x,-2*k.step,k.Z[2]+k.h-.001) for x in (-k.sp,k.step,3*k.step)])
    m.join(k.M0,move(2*k.step,-2*k.step,k.Z[2]+k.h-.001)); D=turn('z',45); f=1.4142; out_up(m,D,f); tail(m,D,.8*f,k.Z[2],1.82*f,.29/f); tail(m,D,1.2*f,8.235,2.12*f,.29/f); m.join(part(masu,.27,.16),D@move(0,-1.2*f,7.905)); m.join(part(hijiki,.30,8.0,.17,.17),D@move(0,-1.2*f,0)); m.join(part(masu,.30,.20),D@move(0,-1.66*f,8.235+.265-.29*.46-.01)); return m
# ---- storeys ---------------------------------------------------------------------------------------------------------------------
def panels(m,M,xs,zs,o=.03,mat=WHITE,size=(.5,1)):
    """white wall between heights zs along x from xs[0] to xs[1], seen from both sides"""
    for y,s in ((-o,0),(o,1)): q=[(xs[0],y,zs[0]),(xs[1],y,zs[0]),(xs[1],y,zs[1]),(xs[0],y,zs[1])]; q=q if not s else [q[1],q[0],q[3],q[2]]; r=Mesh(); r.quad('solid',q,mat,size=size); m.join(r,M)
def lower(m,q=1.):
    for x in COLS:
        for y in ROWS: post(m,x,y,ZT,R1,OLD if abs(y)>.1 else RED,z0=.034); shoe(m,x,y,R1,rivets=abs(x)<3 or y>0)
    mid,cor=low_mid(),low_corner(); k=K1; fl=np.diag([-1,1,1,1.])
    for i_,(M,H,_) in enumerate(LOW):
        M=M@move(0,0,.004*(i_%2))      # crossing timbers of two sides never share a face
        xs=posts_of(H,X1,X2); many(m,mid,[M@move(x,0,0) for x in xs[1:-1]]); m.join(cor,M@move(H,0,0))
        for a,b in zip(xs[:-1],xs[1:]):
            bar(m,(a,0,ZK[0]),(b,0,ZK[0]),.19,ZK[1]-ZK[0],OLD,b=.008,M=M)
            n=3 if b-a>3 else 2
            for j in range(1,n):
                x=a+(b-a)*j/n; strut(m,ZT,k.Z[1],k,M@move(x,0,0)); strut(m,k.Z[1]+k.h,k.Z[3],k,M@move(x,0,0))
        bar(m,(-H-.30,0,k.Z[1]),(H+.30,0,k.Z[1]),.165,k.h,M=M); bar(m,(-H-.33,0,k.Z[3]),(H+.33,0,k.Z[3]),.165,k.h,M=M); panels(m,M,(-H,H),(ZT-.02,k.Z[3]+.02))
        o2=2*k.step; bar(m,(-H-o2-.30,-o2,k.Z[3]),(H+o2+.30,-o2,k.Z[3]),.165,k.h,M=M)
        o3=3*k.step; e=H+o3+.55; bar(m,(-e,-o3,k.Z[3]),(e,-o3,k.Z[3]),.17,FL-.135-k.Z[3],b=.008,M=M); [cap(m,(s*e,-o3,k.Z[3]),(s,0,0),.17,FL-.135-k.Z[3],.12,M=M,mark='rim') for s in (-1,1)]
def balcony(m,q=1.):
    o,t=1.13,.13; tip=Mesh(); plate(tip,rect(-.079,-.061,.079,.061),.008,GILT,.002,1,upright(),back=False); g=part(lathe,[(.036,0),(.036,.003),(.026,.0045),(.022,.002),(.014,.002),(.013,.005),(0,.007)],GILT,n=12); tip.join(g,upright((0,-.007,0))@np.diag([1.25,.9,1,1]))
    for s in (-1,1): plate(tip,Polygon([(s*.062,0),(s*.048,.022),(s*.044,0),(s*.048,-.022)]),.003,GILT,0,1,upright((0,-.0075,0)),back=False)
    for i_,(M,H,_) in enumerate(LOW):
        M=M@move(0,0,.004*(i_%2))      # crossing timbers of two sides never share a face
        n=int(round((2*(H+o))/.1695)); w=2*(H+o)/n; at=[]
        for i in range(n):
            x=-(H+o)+(i+.5)*w; y0=max(-.9,abs(x)-H-.02); bar(m,(x,-y0,FL-t),(x,-o,FL-t),w-.013,t,RED,b=.004,M=M); at.append(M@move(x,-o,FL-t/2))
        many(m,tip,at,tint=(1,1,1)); xs=[j*H/4 for j in range(-4,5)] if H==X1 else [j*H/2 for j in range(-2,3)]; L=H+1.03; railing(m,L,1.03,FL,[-L,*xs,L],M=M,hh=.42)
    m.quad('solid',[(-U1,-V1,FL-.02),(U1,-V1,FL-.02),(U1,V1,FL-.02),(-U1,V1,FL-.02)],'wood_dark')
def upper(m,q=1.):
    k=K2; zp=7.05
    for x in UC:
        for y in (-V1,0,V1):
            if y==0 and abs(x)<U1-.1: continue
            post(m,x,y,zp-FL,R2,RED,z0=FL,base=False,n=36)
    mid,cor=up_mid(),up_corner(); zn=(6.69,7.01); nail=nail_cover(.088)
    for i_,(M,H,_) in enumerate(UPP):
        M=M@move(0,0,.004*(i_%2))
        xs=posts_of(H,U1,U2); many(m,mid,[M@move(x,0,0) for x in xs[1:-1]]); m.join(cor,M@move(H,0,0)); f=R2+.055
        bar(m,(-H-f-.05,-f+.05,zn[0]),(H+f+.05,-f+.05,zn[0]),.10,zn[1]-zn[0],b=.008,M=M); many(m,nail,[M@move(x,-f,(zn[0]+zn[1])/2+.01) for x in xs],tint=(1,1,1)); bar(m,(-H-.2,0,zn[0]+.02),(H+.2,0,zn[0]+.02),.20,zp-zn[0]-.02,M=M)
        for a,b in zip(xs[:-1],xs[1:]):
            n=3 if b-a>3 else 2
            for j in range(1,n): strut(m,zp,k.Z[1],k,M@move(a+(b-a)*j/n,0,0)); many(m,k.M0,[M@move(a+(b-a)*j/n,0,k.Z[i]+k.h-.001) for i in (1,2)])
        for z in k.Z[1:4]: bar(m,(-H-.32,0,z),(H+.32,0,z),.165,k.h+.005,M=M)
        panels(m,M,(-H,H),(zp-.02,k.Z[3]+.05)); o2=2*k.step; bar(m,(-H-o2-.32,-o2,k.Z[3]),(H+o2+.32,-o2,k.Z[3]),.165,k.h,M=M)
        # little coffered ceiling between wall and second step: white squares between red bars
        zc=k.Z[3]+.03; L=H+o2
        for o in (.13,.30,.47,.64): bar(m,(-H-o,-o,zc),(H+o,-o,zc),.10,.03,b=.002,M=M)
        n=int(L/S)
        for i in range(-n,n): x=(i+.5)*S; a=max(.08,abs(x)-H); bar(m,(x,-a,zc+.004),(x,-.74,zc+.004),.10,.026,b=.002,M=M) if a<.7 else None
        r=Mesh(); r.quad('solid',[(-H-.05,-.05,zc+.032),(H+.05,-.05,zc+.032),(L,-o2,zc+.032),(-L,-o2,zc+.032)],WHITE); m.join(r,M)
        # ribbed cove up to the purlin
        u=np.linspace(0,1,6); oo,zz=.895+.215*(1-np.cos(u*np.pi/2)),k.Z[3]+k.h-.005+.185*np.sin(u*np.pi/2)
        for i in range(-n-2,n+2):
            x=(i+.5)*S
            if abs(x)<H+oo[0]-.02: bow(m,np.c_[np.full(6,x),-oo,zz],.09,.03,b=.003,up=np.c_[0*u,np.cos(u*np.pi/2),np.sin(u*np.pi/2)],M=M)
        r=Mesh(); x=np.linspace(-1,1,25); skin(r,np.stack([np.c_[x*(H+o-.012),np.full(25,-(o-.012)),np.full(25,z+.006)] for o,z in zip(oo,zz)]),WHITE,flip=False); m.join(r,M)
        e=H+OG+.34; bar(m,(-e,-OG,8.40),(e,-OG,8.40),.19,ZG-8.40,b=.008,M=M); [cap(m,(s*e,-OG,8.40),(s,0,0),.19,ZG-8.40,.11,M=M,mark='rim') for s in (-1,1)]
# ---- what fills the bays ---------------------------------------------------------------------------------------------------------
def screen(m,M,a,b,green=True):
    """low front of a side bay between x=a and x=b: sill, upright bars, rail, pickets"""
    w=b-a; bar(m,(a,0,.016),(b,0,.016),.17,.405,OLD,b=.008,M=M,size=(1,2)); bar(m,(a,0,1.29),(b,0,1.29),.20,.24,OLD,b=.008,M=M)
    n=int(round(w/.1075)); xs=[a+(i+.5)*w/n for i in range(n)]
    r=.036; k=part(lathe,[(r,.42),(r,1.29)],GREEN,n=14); many(m,k,[M@move(x,-.015,0) for x in xs])
    p=part(lathe,[(r*.95,1.53),(r*.95,1.755),(r*.72,1.765),(r*.70,1.775),(r*.95,1.787),(r*.95,1.818),(r*.7,1.832),(0,1.836)],GREEN,n=14); many(m,p,[M@move(x,-.01,0) for x in xs])
def white_bay(m,M,a,b,zs,rails,studs=()):
    """plastered wall with red rails: zs lowest and highest, rails (z, height), studs x"""
    panels(m,M,(a,b),zs,o=.025,size=(.3,.8)); [bar(m,(a,0,z),(b,0,z),.13,h,M=M) for z,h in rails]; [bar(m,(x,0,zs[0]),(x,0,zs[1]),.13,.13,up=(0,1,0),mid=True,M=M) for x in studs]
def paving(m,x0,x1,y0,y1,top=.014,s=(.9,.6),seed=4,mat='granite_pave'):
    """slabs with open joints, every one a little off"""
    r=np.random.default_rng(seed); j=0; y=y0
    while y<y1-.05:
        d=min(s[1]*r.uniform(.92,1.08),y1-y); d=y1-y if y1-y-d<.25 else d; x=x0-(j%2)*s[0]*.5
        while x<x1-.02:
            w=s[0]*r.uniform(.85,1.2); a,b=max(x,x0),min(x+w,x1); b=x1 if x1-b<.2 else b
            if b-a>.05: t=r.uniform(-.0012,.0012); g=r.uniform(.90,1.06); q=Mesh(); plate(q,rect(a+.003,y+.003,b-.003,y+d-.003),.06,mat,.005,2,None,back=False,tint=(g,g*.995,g*.985),uv0=tuple(r.uniform(0,2,2)),size=(1,1.4)); m.join(q,move(0,0,top-.06+t))
            x=b if b==x1 else x+w
        y+=d; j+=1
def inside(m,q=1.):
    """passage, niches, doors, curtain, lanterns"""
    fr=Y1
    for s in (-1,1):
        a,b=(X2+R1-.03,X1-R1+.03); a,b=(a,b) if s>0 else (-b,-a); F=move(0,-fr,0); screen(m,F,a,b); bar(m,(a-.1,-fr,ZN[0]),(b+.1,-fr,ZN[0]),.165,ZN[1]-ZN[0],OLD,b=.008)
        for x in (a+.035,b-.035): bar(m,(x,-fr+.02,1.53),(x,-fr+.02,ZN[0]),.07,.10,RED,up=(0,1,0),mid=True)
        m.join(blind(b-a-.14,.79),move((a+b)/2,-fr+.03,ZN[0]-.005))
        # towards the passage: the same low screen, open above with a blind; beams on both heights
        G=place((s*X2,-fr/2,0),-s*math.pi/2); w=fr/2-R1+.02; screen(m,G,-w,w); m.join(blind(2*w-.1,.79,2),G@move(0,.02,ZN[0]-.005))
        for y0,y1 in ((-fr,0),(0,fr)):
            for x in (s*X2,s*X1): bar(m,(x,y0,ZN[0]),(x,y1,ZN[0]),.165,ZN[1]-ZN[0]); bar(m,(x,y0,ZK[0]+.01),(x,y1,ZK[0]+.01),.18,ZK[1]-ZK[0]-.02) if x==s*X2 else None
        # outer wall, back wall of the niches
        W=place((s*X1,0,0),s*math.pi/2); rails=((.016,.37),(1.27,.23)); 
        for y0,y1 in ((-fr,0),(0,fr)): white_bay(m,W,y0,y1,(.3,ZK[0]+.05),rails)
        white_bay(m,I4,*((X2,X1) if s>0 else (-X1,-X2)),(.3,ZK[0]+.05),rails+((ZN[0],ZN[1]-ZN[0]),)); [bar(m,(x,-.07,1.5),(x,-.07,ZN[0]),.16,.09,up=(0,1,0),mid=True) for x in (s*3.535-.62,s*3.535+.62)]
        # bench with the guard
        block(m,(s*3.535-.78,-1.60,.62),(s*3.535+.78,-.25,1.02),'wood_dark',.01,tint=(1.2,.9,.8)); bar(m,(s*3.535-.86,-1.0,1.02),(s*3.535+.86,-1.0,1.02),1.42,.07,RED); plate(m,rect(-.62,-.55,.62,.45),.05,'cloth_white',.01,2,move(s*3.535,-.80,1.092),tint=(.45,.55,.35))
        g=guardian((.045,.30,.35) if s>0 else (.22,.75,1.1),open_mouth=s>0); M=move(s*3.535,-.62,1.36)@np.diag([.98,.98,.98,1.]); m.join(g,M)
        m.join(part(block,(-.36,-.30,1.142),(.36,.30,1.40),'sumi',.012),move(s*3.535,-.62,0))
        # jambs, doors standing open towards the back
        bar(m,(s*1.975,0,.03),(s*1.975,0,3.60),.29,.26,RED,up=(0,1,0),mid=True,b=.008); m.join(part(shoe_jamb),move(s*1.975,0,.03)); D=door_leaf(1.80,3.42); M=place((s*1.80,.16,.11),math.radians(90-s*3)); m.join(D,M if s<0 else M@np.diag([1,-1,1,1.]))
        # ceiling pieces: joists of the balcony floor above the niches
        for y in np.arange(-fr+.3,fr,.47): bar(m,(s*X2,y,5.16),(s*X1,y,5.16),.10,.13)
    for x0,x1 in ((-X1,-X2),(-X2,X2),(X2,X1)): r=Mesh(); r.quad('solid',[(x0,-fr,5.29),(x0,fr,5.29),(x1,fr,5.29),(x1,-fr,5.29)],RED,tint=(.8,.8,.8)); m.join(r)
    for y in np.arange(-fr+.3,fr,.47): bar(m,(-X2,y,5.16),(X2,y,5.16),.10,.13)
    # middle row: threshold, lintel, head beam, white panels above as on the outside
    bar(m,(-1.84,0,.016),(1.84,0,.016),.24,.095,OLD,size=(1,3)); bar(m,(-X2,0,3.60),(X2,0,3.60),.26,.36,b=.01); bar(m,(-X1,0,ZK[0]),(X1,0,ZK[0]),.19,ZK[1]-ZK[0]); k=K1; panels(m,I4,(-X1,X1),(ZT-.02,5.30))
    for x in COLS[1:3]: wall_set(m,k,move(x,0,0)); m.join(k.M0,move(x,0,k.Z[1]+k.h-.001))
    for z in (k.Z[1],k.Z[3]-.16): bar(m,(-X1,0,z),(X1,0,z),.165,k.h)
    for x in (-X2/3,X2/3,-3.535,3.535): strut(m,ZT,k.Z[1],k,move(x,0,0))
    # ceiling over the back half of the passage
    zc=4.36; r=Mesh(); r.quad('solid',[(-X1,.1,zc),(-X1,fr-.05,zc),(X1,fr-.05,zc),(X1,.1,zc)],RED,tint=(.85,.85,.85)); m.join(r); [bar(m,(-X1,y,zc-.032),(X1,y,zc-.032),.035,.03,b=.003) for y in np.arange(.40,fr,.40)]
    m.join(curtain(3.62,1.12),move(0,-.19,3.585))
    paving(m,-X1-.45,X1+.45,-Y1-.45,Y1+.45)
    for s in (-1,1):
        for y,t in ((-fr,0),(fr,math.pi)): L,P=lantern(); M=place((s*X2,y,2.52),t)@move(0,-R1-.002,0); m.join(L,M); LAMP.join(P,M)
    for x in (-X1,X1):      # small gilt plates on the corner posts
        for z in (1.45,3.45):
            for y,t in ((-fr,0),(fr,math.pi)): wrap(m,rect(-.055,-.085,.055,.085),R1,.010,GILT,place((x,y,z),t),n=48)
LAMP=Mesh()
def shoe_jamb(m,w=.29,d=.26):
    for t,a,b in ((0,w,d),(math.pi/2,d,w),(math.pi,w,d),(-math.pi/2,d,w)): g=shoe_shape(4*a/(2*np.pi),.42,.72).intersection(rect(-a/2,0,a/2,2)); plate(m,g,.010,'sumi_old',.003,1,turn('z',math.degrees(t))@upright((0,-b/2+.001,0)),back=False,tint=(.8,.8,.85))
def upper_walls(m):
    """between balcony floor and the long gilt-studded beam: windows with green slats, a wide door, white strips beside the posts"""
    z0,z1=FL,6.72; h=z1-z0
    for M,H,n in ((place((0,-V1,0)),U1,0),(place((0,V1,0),math.pi),U1,0),(place((U1,0,0),math.pi/2),V1,1),(place((-U1,0,0),-math.pi/2),V1,1)):
        xs=posts_of(H,U1,U2); panels(m,M,(-H,H),(z0,z1),o=.02); bar(m,(-H,0,z0),(H,0,z0),.15,.16,M=M)
        for i,(a,b) in enumerate(zip(xs[:-1],xs[1:])):
            c=(a+b)/2; w=b-a
            if n: bar(m,(c,0,z0),(c,0,z1),.13,.13,up=(0,1,0),mid=True,M=M); bar(m,(a,0,z0+.50),(b,0,z0+.50),.12,.11,M=M); continue
            if w<3: m.join(slat_window(1.40,h-.14,fr=.075),M@move(c,-.03,z0+.15))
            else:
                e=1.44
                for s in (-1,1): bar(m,(c+s*(e+.045),-.02,z0),(c+s*(e+.045),-.02,z1),.11,.16,up=(0,1,0),mid=True,M=M); bar(m,(c+s*(e-.035),-.07,z0+.16),(c+s*(e-.035),-.07,z1-.06),.05,.05,GILT,up=(0,1,0),mid=True,M=M,tint=(.9,.85,.7)); bar(m,(c+s*(e+.33),-.0,z0),(c+s*(e+.33),-.0,z1),.10,.13,up=(0,1,0),mid=True,M=M)
                bar(m,(c-e-.06,-.07,z1-.09),(c+e+.06,-.07,z1-.09),.05,.05,GILT,M=M,tint=(.9,.85,.7))
                for j in range(4):
                    x0=c-e+.0+j*(2*e)/4; x1=x0+2*e/4; q=Mesh(); plate(q,rect(x0+.004,z0+.16,x1-.004,z1-.10),.05,RED,.004,1,upright((0,-.02,0)),tint=tone()); plate(q,rect(x0+.004,z0+.16,x1-.004,z1-.10).difference(rect(x0+.09,z0+.26,x1-.09,z1-.2)),.02,RED,.004,1,upright((0,-.069,0)),back=False)
                    for s,x in ((1,x0+.012),(-1,x1-.012)):
                        for zz,v in ((z0+.17,1),(z1-.11,-1)): plate(q,Polygon([(x,zz),(x+s*.30,zz),(x+s*.25,zz+v*.05),(x+s*.12,zz+v*.06),(x+s*.06,zz+v*.12),(x+s*.05,zz+v*.25),(x,zz+v*.30)][::1]).buffer(0),.009,GILT,.002,1,upright((0,-.0880,0)),back=False)
                    m.join(q,M)
def gable(m):
    """under both verges: barge boards that follow the roof, pendant, gilt fittings, white field with red bars, tie beam"""
    R=ROOF; t=np.linspace(Xv_t()-.1,R.Yc,90); z=R.F(t,np.full(90,1.74)); y=R.Yc-t; d=np.gradient(z)/np.gradient(t); nl=np.hypot(1,d); off=lambda a:np.c_[y+d/nl*(-a)*-1*-1,z-a/nl]
    def band(a,b):      # strip between two parallels of the roof line, both halves
        o=lambda q:np.c_[y-d/nl*q,z-q/nl]; P=np.r_[o(a),o(b)[::-1]]; h=Polygon(P).buffer(0).intersection(rect(0,0,9,20)); return unary_union([h,affinity.scale(h,-1,1,origin=(0,0))])
    low=lambda x:float(R.F(R.Xc-x,4.))
    for s in (-1,1):
        x=R.xv-.60; M=place((s*x,0,0),s*math.pi/2); top=band(.33,.36+.36); up=rect(-9,low(x)+.02,9,20); B=top.intersection(up)
        for g in getattr(B,'geoms',[B]): plate(m,g,.09,RED,.008,1,M@upright((0,.045,0)))
        e=band(.36+.30,.36+.335).intersection(up); plate(m,e,.10,RED,.004,1,M@upright((0,.045,0))); gl=band(.345,.375).intersection(up); plate(m,gl,.009,GILT,.002,1,M@upright((0,-.044,0)),back=False)
        # gilt: apex, middle, foot of the boards
        mid=band(.40,.64); zt=float(R.f(R.Yc))
        for a,b in ((zt-1.62,zt+.1),(11.02,11.40),(low(x)+.10,low(x)+.42)):
            g=mid.intersection(rect(-9,a,9,b))
            for p in getattr(g,'geoms',[g]):
                if p.area<1e-3: continue
                c=p.representative_point(); H=[Point(c.x+u,c.y+v).buffer(.020) for u,v in ((0,.09),(0,-.09),(.05,0),(-.05,0))]; plate(m,p.buffer(-.012).difference(unary_union(H)),.010,GILT,.002,1,M@upright((0,-.044,0)),back=False); m.join(nail_cover(.07),M@move(c.x,-.053,c.y))
        m.join(pendant(1.02),M@move(0,-.075,zt-.98))
        xf=R.xg-.02; N=place((s*xf,0,0),s*math.pi/2); F=band(.30,9.).intersection(rect(-3.4,low(xf)-.05,3.4,20)); F=unary_union([F,Polygon([(-.5,zt-.6),(.5,zt-.6),(1.3,low(xf)),(-1.3,low(xf))])]); plate(m,F,.03,WHITE,0,1,N@upright((0,.03,0)),back=False,tint=(.95,.93,.9))
        for i in range(-17,18):
            y0=i*.155; h=F.intersection(rect(y0-.001,0,y0+.001,20))
            if h.is_empty: continue
            b0,b1=max(h.bounds[1],low(xf)+.15),h.bounds[3]
            if b1-b0>.03: bar(m,(y0,-.03,b0),(y0,-.03,b1),.075,.05,up=(0,1,0),mid=True,M=N)
        for zz,w in ((low(xf)-.04,.32),(low(xf)+.85,.16)):
            h=F.intersection(rect(-9,zz+w*.5-.001,9,zz+w*.5+.001)); bar(m,(h.bounds[0],-.06,zz),(h.bounds[2],-.06,zz),.14,w,M=N)
        # purlin ends that carry the boards
        for yy,zz in ((0,zt-.98),(1.05,float(R.f(R.Yc-1.05))-.95),(-1.05,float(R.f(R.Yc-1.05))-.95)): bar(m,(s*(xf-.1),yy,zz),(s*(x-.02),yy,zz),.20,.24)
        E=ridge_end(); m.join(E,place((s*6.05,0,12.66),s*math.pi/2))
def Xv_t(): return ROOF.Xc-ROOF.xv
def eaves(m,q=1.):
    fn=eave_frame(m,ROOF,U1,V1,OG,ZG); hip_rafters(m,ROOF,U1,V1,fn,OG,(2.45,3.32))
    for (M,H,_),L in zip(UPP,(8.20,3.35,7.25,3.35)): o=(ROOF.Yc-V1)-.12; gutter(m,L,o,8.56 if H==U1 else 8.46,M,drop=.14 if H==U1 else .04,zs=8.53)
def roof(m,q=1.):
    bark_roof(m,ROOF); ridge_box(m,-5.95,5.95,13.02,lift=.20,bosses=[(i-1.5)*2.55 for i in range(4)])
def old_front():
    """the middle bay as it looked until the repair of 2010-11: bowed beam with drawn scrolls and green edge, white board with a green frog-leg strut, two small struts in the side bays. Stands a hand's breadth in front of the present beam"""
    m=Mesh(); y=-Y1-.100; U=lambda d:upright((0,y-d,0)); a=X2-R1+.01; x=np.linspace(-a,a,61); q=np.abs(x)/a
    bot=3.69-.19*np.clip((q-.62)/.38,0,1)**1.5; top=4.035-.085*np.clip((q-.86)/.14,0,1)**1.6; B=Polygon(np.r_[np.c_[x,bot],np.c_[x,top][::-1]]); plate(m,rect(-a,3.93,a,ZT+.415),.02,WHITE,0,1,U(0),back=False,size=(0,.3)); plate(m,B,.075,OLD,.012,2,U(0)); plate(m,B,.14,OLD,.010,1,upright((0,-Y1+.10,0)))
    e=.115; k=np.abs(x)<a*.66; g=Polygon(np.r_[np.c_[x[k],bot[k]+.002],np.c_[x[k],bot[k]+e*np.minimum(1,(1-np.abs(x[k])/(a*.66))*9)**.5][::-1]]).buffer(0); plate(m,g,.004,GREEN,.001,1,U(.0745),back=False)
    for s in (-1,1):
        for c,r,t0,n in (((1.18,3.865),.115,.3,2.1),((1.02,3.93),.055,3.6,1.8)):
            t=np.linspace(0,n*2*np.pi/1.6,40); k=r*(1-t/t[-1]*.8); tube(m,np.c_[s*(c[0]+k*np.cos(t+t0)),np.full(40,y-.076),c[1]+k*np.sin(t+t0)],np.linspace(.011,.005,40),'sumi',8)
        for P in ([(1.72,3.99),(1.60,3.93),(1.45,3.90),(1.33,3.80),(1.27,3.70)],[(1.06,3.88),(.92,3.94),(.80,3.90),(.70,3.95),(.62,3.99)]):
            from scipy.interpolate import splprep,splev
            c=np.array(splev(np.linspace(0,1,30),splprep(np.array(P).T,s=0,k=3)[0])).T; tube(m,np.c_[s*c[:,0],np.full(30,y-.076),c[:,1]],.0035+.008*np.sin(np.linspace(0,np.pi,30)),'sumi',8)
        b=Polygon([(a,3.66),(a,3.30),(a-.08,3.30),(a-.16,3.34),(a-.22,3.42),(a-.33,3.45),(a-.38,3.53),(a-.50,3.56),(a-.56,3.62),(a-.50,3.66)]).buffer(.012).buffer(-.012); b=b if s>0 else affinity.scale(b,-1,1,origin=(0,0)); plate(m,b,.13,GREEN,.008,2,U(-.07)); plate(m,b.difference(b.buffer(-.014)),.133,GILT,.002,1,U(-.07),back=False)
        K=frog(.62,.30); m.join(K,move(s*(X1+X2)/2,-Y1+.03,ZN[1]-.005))
    m.join(frog(1.30,.66,True),move(0,y-.002,4.03)); return m
def frog(w,h,boss=False):
    """frog-leg strut (kaerumata), green with gilt and black rims; foot at z=0"""
    m=Mesh(); a=w/2
    if boss: half=[(0,1.),(.26,1.),(.44,.97),(.50,.84),(.44,.72),(.33,.72),(.30,.60),(.34,.42),(.50,.34),(.72,.40),(.92,.34),(1.,.20),(.92,.10),(.80,.10),(.66,.0),(0,0)]
    else: half=[(0,.72),(.20,.78),(.45,.98),(.72,1.),(.82,.86),(.62,.72),(.45,.50),(.62,.30),(.98,.18),(1.,.04),(.80,0),(.50,.06),(.24,.22),(0,.28)]
    from scipy.interpolate import PchipInterpolator as I
    p=np.array(half); t=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; u=np.linspace(0,t[-1],120); q=np.c_[I(t,p[:,0])(u)*a,I(t,p[:,1])(u)*h]; G=Polygon(np.r_[q,(q*[-1,1])[::-1]]).buffer(0); M=upright((0,.05,0)); plate(m,G,.10,GREEN,.010,2,M); plate(m,G.difference(G.buffer(-.016)),.104,'sumi',.002,1,M,back=False); plate(m,G.buffer(-.016).difference(G.buffer(-.024)),.103,GILT,.001,1,M,back=False)
    if boss:
        m.join(flower(.125,14,t=.03),move(0,-.052,h*.50)); lathe(m,[(.150,0),(.150,.006),(.135,.012),(.128,.004)],GILT,n=36,M=upright((0,-.05,h*.50)))
        for s in (-1,1):
            for x,z,r in ((.34,.84,.055),(.80,.26,.045)): t=np.linspace(0,3*np.pi,30); k=r*(1-t/t[-1]*.8); tube(m,np.c_[s*(x*a+k*np.cos(t)),np.full(30,-.052),z*h+k*np.sin(t)],np.linspace(.007,.004,30),'sumi',8)
    return m
def build(q=1.):
    m=Mesh(); lower(m,q); balcony(m,q); upper(m,q); upper_walls(m); m.join(plaque(),place((0,-3.20,7.60))@turn('x',11)); eaves(m,q); roof(m,q); gable(m); inside(m,q); return m
if __name__=='__main__':
    import time; t=time.time(); m=build(); finish(m); print('healed',heal(m)); check(m,'gate'); save('halls/gate_raw',m,height=14.0,eaves=[16.58,12.4]); save('halls/gate_lamps',LAMP,note='lit panes of the four lanterns, for yoi'); o=old_front(); finish(o); heal(o); check(o,'old'); save('halls/gate_old_front',o,note='optional: the middle bay before the repair of 2010-11, to be placed with the gate'); print('%.0f s'%(time.time()-t))
