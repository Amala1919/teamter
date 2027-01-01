"""Things along the approach: ornate cast-iron lamp (off and on), granite bollards, drain, manhole, notice boards, dark memorial stone, wine barrels on their rack, rope fence -> geo/approach/*"""
from common import *
from temizuya import rope,shide,sec
SG=json.load(open(TEX+'/signs.json')).get('approach',{}).get('items',{})
def sign(m,item,w,h,M,glow=0.,tint=(1,1,1),z=0.):
    """printed field w x h, lower middle at the origin of M, facing -y"""
    u=SG[item]['uv']; P=A((-w/2,-z,0),(w/2,-z,0),(w/2,-z,h),(-w/2,-z,h)); P=P@M[:3,:3].T+M[:3,3]; m.quad('sign',P,'approach',uv=[(u[0],u[1]),(u[2],u[1]),(u[2],u[3]),(u[0],u[3])],glow=glow,tint=tint)
def octa(m,prof,mat,n=8,crease=30.,M=None,**k):
    """piece with n flat sides: prof=[(distance of the side from the axis, z), ...] from below upwards"""
    p=np.asarray(prof,float); a,b=smooth_line(p,crease); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; q=Mesh(); tg=math.tan(math.pi/n)
    for j in range(n):
        t=2*math.pi*(j+.5)/n-math.pi/2; o=A(math.cos(t),math.sin(t),0); s=A(-math.sin(t),math.cos(t),0)
        for i in range(len(p)-1):
            (r0,z0),(r1,z1)=p[i],p[i+1]; P=[o*r0-s*r0*tg+(0,0,z0),o*r0+s*r0*tg+(0,0,z0),o*r1+s*r1*tg+(0,0,z1),o*r1-s*r1*tg+(0,0,z1)]; na=-o*a[i,0]-A(0,0,a[i,1]); nb=-o*b[i,0]-A(0,0,b[i,1]); T=([(0,1,2)] if r0>1e-6 else [])+([(0,2,3)] if r1>1e-6 else [])
            if r0<=1e-6: T=[(0,2,3)]
            if T: q.add('solid',P,T,[(-r0*tg,L[i]),(r0*tg,L[i]),(r1*tg,L[i+1]),(-r1*tg,L[i+1])],mat,nrm=[na,na,nb,nb],**k)
    m.join(q,M)
def curl(r,w=.008,turns=1.15,n=22,flip=1):
    """spiral scroll as a flat polygon, outer radius r"""
    t=np.linspace(0,1,n); a=t*turns*2*np.pi; rr=r*(1-.78*t); c=np.c_[flip*rr*np.cos(a),rr*np.sin(a)]; return LineString(c).buffer(w/2,3)
def panel_relief(w,h):
    """invented leaf scroll for the foot of the lamp: a stem, pairs of scrolls, leaves, in a frame"""
    g=[LineString([(0,-h*.42),(0,h*.42)]).buffer(.004)]
    for z in (-.30,-.10,.10,.30):
        for s in (-1,1): g+=[affinity.translate(affinity.rotate(curl(w*.17,.007,flip=s),s*30,origin=(0,0)),s*w*.20,z*h),affinity.translate(affinity.rotate(affinity.scale(Point(0,0).buffer(1,8),.008,.026),-s*48,origin=(0,0)),s*w*.10,z*h+h*.085)]
    g+=[Point(0,z*h).buffer(.011,6) for z in (-.20,0,.20)]+[affinity.translate(affinity.scale(Point(0,0).buffer(1,8),.011,.030),0,z*h) for z in (-.42,.42)]; return unary_union(g).intersection(rect(-w*.46,-h*.48,w*.46,h*.48))
def finial(h=.085,w=.07): return unary_union([Polygon([(-w*.5,0),(w*.5,0),(w*.32,h*.30),(-w*.32,h*.30)]),Point(0,h*.52).buffer(h*.26,10),Point(-w*.36,h*.36).buffer(h*.16,8),Point(w*.36,h*.36).buffer(h*.16,8),Polygon([(-h*.10,h*.68),(h*.10,h*.68),(0,h)])]).difference(Point(0,h*.52).buffer(h*.09,8))
def lamp(on=False):
    m=Mesh(); BR,DK='sumi_old','sumi_old'; b=dict(tint=(9.8,5.2,3.3),size=(0,.8)); d=dict(tint=(3.5,2.8,2.4),size=(.2,1.)); e=dict(tint=(6.8,3.9,2.7),size=(0,.9))
    octa(m,[(.475,-.12),(.475,.085),(.462,.10),(0,.10)],'granite_old',size=(1.2,1.6),tint=(.9,.9,.9))
    octa(m,[(.375,.10),(.375,.25),(.372,.262),(.36,.275),(.265,.345),(.252,.355),(.252,.365),(.238,.372),(.238,.945),(.244,.955),(.252,.962),(.225,.985),(.222,1.02),(.24,1.045),(.285,1.065),(.318,1.075),(.325,1.085),(.325,1.145),(.318,1.158),(.30,1.165),(.28,1.17),(0,1.17)],DK,**d)
    for j in range(8):      # panels with a raised frame and leaf scrolls
        M=turn("z",45*j+22.5)@frame((0,-.238,.66),(1,0,0),(0,0,1),(0,-1,0)); fr=rect(-.082,-.245,.082,.245); plate(m,fr.difference(rect(-.067,-.230,.067,.230)),.011,DK,.003,1,M,back=False,**d); plate(m,panel_relief(.130,.452),.009,DK,.0035,2,M,back=False,tint=(5.5,3.9,3.0),size=(0,.8))
    lathe(m,[(.272,1.17),(.285,1.185),(.288,1.20),(.275,1.222),(.235,1.235),(.222,1.24),(.225,1.255),(.215,1.285),(.18,1.300),(.172,1.305),(.176,1.318),(.165,1.33),(.158,1.335),(.150,1.38),(.128,1.46),(.112,1.53),(.110,1.55),(.120,1.56),(.124,1.575),(.118,1.59),(.108,1.595),(.100,1.605),(.098,1.64),(.090,1.66),(.088,1.90),(.094,1.905),(.097,1.92),(.092,1.935),(.084,1.94),(.080,1.95)],DK,n=64,**d)
    bead=Mesh(); lathe(bead,[(.0,-.020),(.014,-.014),(.020,0),(.014,.014),(0,.020)],DK,n=10,**d); many(m,bead,[turn('z',a)@move(.268,0,1.212) for a in np.arange(0,360,15)]); small=Mesh(); lathe(small,[(0,-.011),(.008,-.007),(.0115,0),(.008,.007),(0,.011)],DK,n=8,**e); many(m,small,[turn('z',a+(i%2)*11.25)@move(r,0,z) for i,(r,z) in enumerate(((.149,1.385),(.137,1.425),(.126,1.465),(.117,1.505))) for a in np.arange(0,360,22.5)]); many(m,small,[turn('z',a+(i%2)*22.5)@move(.0885,0,1.69+i*.036) for i in range(6) for a in np.arange(0,360,45)])
    leaf=Mesh(); plate(leaf,Polygon([(0,-.032),(.014,-.012),(.016,.008),(.007,.030),(0,.038),(-.007,.030),(-.016,.008),(-.014,-.012)]),.007,DK,.003,1,**e); many(m,leaf,[turn('z',a)@frame((0,-.2165,1.268),(1,0,0),(0,.30,.95),(0,-.95,.30)) for a in np.arange(0,360,20)])
    th=np.linspace(0,2*np.pi,145); z=np.r_[1.945,1.96,1.975,np.linspace(2.0,2.90,8),2.915,2.93]; rf=lambda z:.079-.010*(z-1.95)/2.1
    def flute(z0,z1):
        zz=np.r_[z0,z0+.012,z0+.035,np.linspace(z0+.06,z1-.06,7),z1-.035,z1-.012,z1]; k=np.r_[0,0,.55,np.ones(7),.55,0,0]; P=np.stack([np.stack([(rf(q)*(1-.115*w*np.abs(np.sin(6*th))**.8+.02*w))*np.cos(th),(rf(q)*(1-.115*w*np.abs(np.sin(6*th))**.8+.02*w))*np.sin(th),np.full(145,q)],-1) for q,w in zip(zz,k)]); skin(m,P,BR,uv=np.stack([np.broadcast_to(th*.075,(len(zz),145)),np.repeat(zz[:,None],145,1)],-1),**b)
    flute(1.95,2.90); flute(3.04,4.02); lathe(m,[(.072,2.895),(.080,2.90),(.084,2.912),(.080,2.925),(.086,2.935),(.100,2.96),(.103,2.975),(.097,3.0),(.084,3.012),(.080,3.02),(.083,3.032),(.078,3.045),(.070,3.05)],BR,n=48,**b); many(m,leaf,[turn('z',a)@frame((0,-.0985,2.972),(1,0,0),(0,0,1),(0,-1,0))@np.diag([.8,.72,.8,1]) for a in np.arange(0,360,36)],tint=(1.45,1.1,1.))
    lathe(m,[(.066,4.01),(.078,4.018),(.082,4.03),(.078,4.045),(.070,4.05),(.072,4.09),(.084,4.14),(.104,4.175),(.110,4.185),(.110,4.20),(.096,4.21)],BR,n=48,**e); many(m,leaf,[turn('z',a+(k*18))@frame((0,-.078-k*.014,4.10+k*.035),(1,0,0),(0,-.45,.89),(0,-.89,-.45)) for k in (0,1) for a in np.arange(0,360,36)],tint=(1.2,1.1,1.))
    octa(m,[(.09,4.20),(.105,4.21),(.150,4.245),(.158,4.25),(.158,4.262),(.150,4.268)],BR,**e)      # foot of the lantern
    g=4. if on else 0.; gt=(1.,.78,.50) if on else (.66,.74,.70)
    octa(m,[(.118,4.222),(.146,4.262),(.1462,4.275),(.196,4.64)],'paper',tint=gt,glow=g,size=(0,0))      # milk glass
    r0,r1=.152,.200
    for j in range(8):
        a=math.radians(45*j); c=A(math.cos(a),math.sin(a),0)/math.cos(math.pi/8); u=A(-math.sin(a),math.cos(a),0); p0,p1=c*r0+(0,0,4.265),c*r1+(0,0,4.645); sweep(m,sec(.020,.018,.003,-.007),[p0,p1],c*1.+A(0,0,-.13),BR,**e); t=math.radians(45*j+22.5); o=A(math.cos(t),math.sin(t),0); s=A(-math.sin(t),math.cos(t),0); w=.150*math.tan(math.pi/8)
        for z,r,h in ((4.262,.150,.018),(4.300,.1535,.012),(4.600,.1935,.022),(4.632,.197,.016)): w=r*math.tan(math.pi/8); sweep(m,sec(.014,h,.003),[o*r-s*w+(0,0,z),o*r+s*w+(0,0,z)],(0,0,1),BR,caps=False,**e)
        ar=Polygon([(-w,0),(w,0),(w,-.05),(w*.72,-.024),(w*.35,-.012),(0,-.030),(-w*.35,-.012),(-w*.72,-.024),(-w,-.05)]); plate(m,ar,.006,BR,.002,1,frame(o*.197+(0,0,4.632),s,(0,0,1),o),**e)
    octa(m,[(.185,4.640),(.318,4.628),(.330,4.632),(.336,4.645),(.336,4.700),(.328,4.712),(.30,4.716),(.22,4.745),(.10,4.79),(.03,4.80),(0,4.80)],BR,**b); octa(m,[(.341,4.655),(.345,4.66),(.345,4.668),(.341,4.673),(.336,4.675)],BR,**b); lathe(m,[(.045,4.79),(.05,4.80),(.028,4.815),(.030,4.83),(.018,4.845),(0,4.85)],BR,n=20,**b)
    f1,f2=finial(.105,.075),finial(.058,.045)
    for j in range(8):
        t=math.radians(45*j+22.5); o=A(math.cos(t),math.sin(t),0); s=A(-math.sin(t),math.cos(t),0); w=.322*math.tan(math.pi/8); up=unit(A(0,0,1)+o*.30); n=np.cross(s,up)
        for x,f in ((-.68,f2),(-.34,f2),(0,f1),(.34,f2),(.68,f2)): plate(m,f,.010,BR,.003,1,frame(o*.322+s*w*x+(0,0,4.708),s,up,n),**b)
        a=math.radians(45*j); c=A(math.cos(a),math.sin(a),0); v=A(-math.sin(a),math.cos(a),0); up=unit(A(0,0,1)+c*.55); plate(m,finial(.125,.07),.012,BR,.003,1,frame(c*.345+(0,0,4.70),v,up,np.cross(v,up)),**b)
    for s in (-1,1):      # a fan of rays over the front and the back, round an invented flower
        M=frame((0,s*.300,4.735),(-s,0,0),(0,0,1),(0,s,0)); rays=unary_union([affinity.rotate(affinity.translate(affinity.scale(Point(0,0).buffer(1,8),.0062,.034),0,.072),a,origin=(0,0)) for a in np.arange(-118,119,13.1)]); plate(m,rays,.009,BR,.003,1,M@move(0,.060,0),**b); plate(m,Point(0,.060).buffer(.052,16),.012,BR,.004,2,M,**b); plate(m,unary_union([affinity.translate(Point(.030*math.cos(t),.030*math.sin(t)).buffer(.013,8),0,.060) for t in np.arange(0,6.28,1.0472)]+[Point(0,.060).buffer(.010,8)]),.020,BR,.004,2,M,**b); plate(m,rect(-.03,-.03,.03,.03),.010,BR,.002,1,M,**b)
    return m
def bollard(h=.74,a=.115,seed=2,c=.022,head=None,low=-.16,tint=1.08,wav=.0026):
    """square granite post, corners cut, low domed head (or head = rows (share of the width, height))"""
    m=Mesh(); R=RNG(seed); w=_wave(R,1,6,(1.,9.)); n=14; zs=np.r_[low,0,.02,np.linspace(.08,h-.13,8),h-.115,h-.10]; base=[(-a+c,-a),(a-c,-a),(a,-a+c),(a,a-c),(a-c,a),(-a+c,a),(-a,a-c),(-a,-a+c)]
    def ringpts(k,z): return np.array([(x*k,y*k,z) for x,y in base])
    rows=[(1.,z) for z in zs]+([(.97,h-.095),(.90,h-.092)]+[(.90*math.cos(t),h-.092+.092*math.sin(t)) for t in np.linspace(.25,1.45,7)] if head is None else head)
    for j in range(8):
        i=(j+1)%8; L=np.linalg.norm(np.array(base[i])-base[j]); q=max(1,int(L/.05)); u=np.linspace(0,1,q+1); G=np.stack([ringpts(k,z)[j]*(1-u[:,None])+ringpts(k,z)[i]*u[:,None] for k,z in rows]); nn=unit(np.cross(G[3,-1]-G[3,0],A(0,0,1))); G[:len(zs)]+=nn*(w(G[:len(zs),:,0].reshape(1,-1)*3+j*.0,G[:len(zs),:,2].reshape(1,-1)*3)*wav).reshape(len(zs),q+1,1)*(np.abs(u-.5)<.499)[None,:,None]; s0=np.linalg.norm(np.array(base[i])+base[j])/2; k=len(zs); UV=np.stack([np.broadcast_to(u*L+j*.21,G.shape[:2]),G[...,2]],-1); skin(m,G[:k+1],'granite_old',uv=UV[:k+1],size=(1.2,2.),tint=(tint,)*3); skin(m,G[k:],'granite_old',uv=G[k:,:,:2]+.37,size=(1.6,2.),tint=(tint*1.02,)*3)
    return m
from common import _wave
def manhole(r=.31):
    """cast iron cover with an invented rice-ear pattern, flush with the setts"""
    m=Mesh(); ear=[affinity.rotate(affinity.translate(affinity.rotate(affinity.scale(Point(0,0).buffer(1,6),.0075,.019),s*28,origin=(0,0)),s*.012,.075+i*.026),a,origin=(0,0)) for a in range(0,360,45) for i in range(7) for s in (-1,1)]+[affinity.rotate(rect(-.0025,.05,.0025,.255),a,origin=(0,0)) for a in range(0,360,45)]; dots=[Point(.262*math.cos(t),.262*math.sin(t)).buffer(.008,5) for t in np.linspace(0,2*np.pi,49)[:-1]]; raised=unary_union(ear+dots+[Point(0,0).buffer(.046,16).difference(Point(0,0).buffer(.036,16)),Point(0,0).buffer(.020,10),Point(0,0).buffer(r-.004,40).difference(Point(0,0).buffer(r-.022,40))]); disc=Point(0,0).buffer(r-.003,48)
    k=dict(tint=(1.5,1.3,1.2),size=(.6,1.6)); plate(m,disc,.030,'iron',.0015,1,move(0,0,-.0345),**k); plate(m,raised,.006,'iron',.002,1,move(0,0,-.005),back=False,tint=(1.7,1.5,1.4),size=(.2,1.)); plate(m,Point(0,0).buffer(r+.035,48).difference(Point(0,0).buffer(r+.001,48)),.05,'iron',.0025,1,move(0,0,-.049),**k); return m
def drain(L=1.,w=.11):
    """narrow slotted drain that runs along the setts: two rails with cross bars, flush"""
    m=Mesh(); k=dict(tint=(1.35,1.05,.9),size=(.7,1.5))
    for s in (-1,1): a,b=sorted((s*(w/2-.008),s*w/2)); block(m,(-L/2,a,-.05),(L/2,b,.0),'iron',.0015,1,**k)
    bar=Mesh(); block(bar,(-.0065,-w/2+.0085,-.022),(.0065,w/2-.0085,-.001),'iron',.0015,1,**k); many(m,bar,[move((i+.5)*L/int(L/.024)-L/2,0,0) for i in range(int(L/.024))]); m.box((-L/2,-w/2,-.14),(L/2,w/2,-.139),'soil',tint=(.35,.32,.3),skip='xXyYz'); return m
def board_roof(item,w,h,top,post=.055,seed=1,mat='wood_old'):
    """notice under a little gable roof on one post"""
    m=Mesh(); block(m,(-post/2,0,-.3),(post/2,post*.8,top+.02),mat,.004,size=(1.,1.)); M=move(0,0,top-h); block(m,(-w/2,-.026,top-h),(w/2,-.001,top),'wood_hinoki',.003,tint=(.95,.9,.82)); sign(m,item,w-.05,h-.06,move(0,-.0305,top-h+.03)); pk=.10
    g=Polygon([(-w/2+.004,0),(w/2-.004,0),(0,pk)]); plate(m,g,.025,'wood_hinoki',.003,1,upright((0,-.0005,top)),tint=(.95,.9,.82))
    for s in (-1,1): a=math.atan2(pk,w/2); L=(w/2+.14)/math.cos(a); d=A(s*math.cos(a),0,-math.sin(a)); n=A(s*math.sin(a),0,math.cos(a)); o=A(0,-.095,top+pk+.004); q=Mesh(); block(q,(0,0,0),(L,.17,.020),mat,.004,tint=(.72,.68,.66)); m.join(q,frame(o+(0 if s>0 else 0,0,0),d,(0,1,0),np.cross(d,A(0,1,0))) if s>0 else frame(o+A(0,.17,0),d,(0,-1,0),np.cross(d,A(0,-1,0))))
    block(m,(-.03,-.10,top+pk+.012),(.03,.08,top+pk+.040),mat,.005,tint=(.7,.66,.64)); return m
def light_post(on=False):
    """low square lamp along the approach: dark post, milk glass in the upper third"""
    m=Mesh(); a=.055; k=dict(tint=(2.2,2.1,2.1),size=(.2,.8)); block(m,(-a-.012,-a-.012,-.2),(a+.012,a+.012,.03),'sumi_old',.004,**k); [block(m,(x-.012*(x>0)*2+.0,y-.024*(y>0),.03),(x+.024*(x<0),y+.024*(y<0),1.30),'sumi_old',.003,**k) for x in (-a,a) for y in (-a,a)]; block(m,(-a+.006,-a+.006,.03),(a-.006,a-.006,.86),'sumi_old',.002,**k); block(m,(-a+.008,-a+.008,.862),(a-.008,a-.008,1.275),'paper',.003,tint=(1.,.76,.46) if on else (.86,.86,.80),glow=5. if on else 0.,size=(0,0)); block(m,(-a-.004,-a-.004,1.275),(a+.004,a+.004,1.315),'sumi_old',.004,**k); return m
def board_small(item,w=.26,h=.54,top=1.55):
    m=Mesh(); block(m,(-.025,0,-.3),(.025,.04,top+.02),'wood_old',.004); block(m,(-w/2,-.022,top-h),(w/2,-.001,top),'wood_hinoki',.003,tint=(.9,.85,.78)); sign(m,item,w-.02,h-.02,move(0,-.0265,top-h+.01)); return m
def board_wide(item='notice_water',w=1.1,h=.56,top=1.45):
    m=Mesh(); [block(m,(s*w*.38-.02,.0,-.3),(s*w*.38+.02,.035,top+.03),'iron',.003,tint=(1.1,1,1)) for s in (-1,1)]; block(m,(-w/2-.02,-.022,top-h-.02),(w/2+.02,-.001,top+.02),'plaster',.004,tint=(.9,.9,.9)); sign(m,item,w,h,move(0,-.0265,top-h)); return m
def way_board():
    m=Mesh(); [block(m,(s*.52-.045,-.045,-.3),(s*.52+.045,.045,.62),'wood_old',.008,size=(1.4,1.)) for s in (-1,1)]; block(m,(-.60,-.075,.16),(.60,-.046,.56),'wood_hinoki',.004); sign(m,'way_board',1.18,.38,move(0,-.0795,.17)); block(m,(-.72,-.02,.60),(.72,.02,.64),'wood_old',.005); return m
def stele():
    """dark slate slab, split edges, on a two-step base"""
    m=Mesh(); q=Mesh(); n,k=18,26; R=RNG(6); w=_wave(R,2,8,(.5,6.)); X,Z=np.meshgrid(np.linspace(-1,1,n),np.linspace(0,1,k)); hw=lambda z:.56-.05*z+.012*np.sin(z*17); top=lambda x:2.02+.06*x-.05*np.abs(x)**3; P0=np.stack([X*hw(Z),0*X,Z*top(X)],-1)
    f=lambda i:w(P0[...,0].reshape(1,-1).repeat(2,0),P0[...,2].reshape(1,-1).repeat(2,0))[i].reshape(k,n); F=P0.copy(); F[...,1]=-.10+.010*f(0)+.05*np.clip((np.abs(X)-.9)/.1,0,1); Bk=P0.copy(); Bk[...,1]=.10+.018*f(1)-.05*np.clip((np.abs(X)-.9)/.1,0,1); kw=dict(tint=(.34,.35,.37),size=(.9,2.4)); skin(q,F,'granite_old',**kw); skin(q,Bk[:,::-1],'granite_old',**kw)
    for a,b in ((F[:,0][::-1],Bk[:,0][::-1]),(F[:,-1],Bk[:,-1]),(F[-1][::-1],Bk[-1][::-1])): skin(q,np.stack([a,a+(b-a)*.5,b],1),'granite_old',**kw)
    m.join(q,move(0,0,.52)); stoneb=Mesh(); slabs(stoneb,np.array([[(-.92,-.40),(.92,-.40),(.92,.40),(-.92,.40)]]),np.full((1,4),.52),'granite_old',deep=.24,round_=.02,seed=3,tint=(.5,.52),moss=(1.2,2.8)); slabs(stoneb,np.array([[(-1.2,-.6),(0,-.6),(0,.6),(-1.2,.6)],[(0,-.6),(1.2,-.6),(1.2,.6),(0,.6)]]),np.full((2,4),.28),'granite_old',deep=.5,round_=.02,seed=4,tint=(.5,.6),moss=(1.2,2.8)); m.join(stoneb); return m
def barrels():
    """two rows of wine barrels in straw wraps on a dark rack, 3.2 m long"""
    m=Mesh(); R=RNG(8); r,h=.285,.52
    for z in (.10,.72): block(m,(-1.62,-.34,z),(1.62,.34,z+.06),'wood_dark',.006,tint=(.6,.55,.5))
    for x in (-1.6,0,1.6): [block(m,(x-.045,y-.04,-.05),(x+.045,y+.04,1.34),'wood_dark',.006,tint=(.6,.55,.5)) for y in (-.30,.30)]
    for row_,z in enumerate((.162,.782)):
        for i in range(5):
            k=int(R.integers(4)); u=SG['barrel_%d'%k]['uv']; q=Mesh(); n=40; z_=np.linspace(0,1,12); t=np.linspace(-np.pi,np.pi,n+1); rr=r*(1+.045*np.sin(np.pi*z_)); T,Z=np.meshgrid(t,z_); P=np.stack([rr[:,None]*np.sin(T),-rr[:,None]*np.cos(T),Z*h],-1); uu=(T/ (np.pi*1.0)*.5+.5); uu=np.where(np.abs(T)<np.pi/2,(T/np.pi+.5),np.where(T>0,1.5-T/np.pi,-.5-T/np.pi)); U=np.stack([u[0]+(u[2]-u[0])*uu,u[1]+(u[3]-u[1])*Z],-1); skin(q,P,'approach',uv=U,bucket='sign')
            lathe(q,[(r*.99,h),(r*.95,h+.018),(r*.80,h+.026),(0,h+.030)],'rope',n=30,tint=(1.3,1.2,1.)); lathe(q,[(0,.004),(r,.004)][::-1],'rope',n=24) if False else None
            for zz in (.05,.16,h-.16,h-.05): ph=np.linspace(0,2*np.pi,41); rz=r*(1+.045*math.sin(math.pi*zz/h))+.006; tube(q,np.c_[rz*np.cos(ph),rz*np.sin(ph),zz+.004*np.sin(ph*12)],.0085,'rope',n=6,ends=False,tint=(1.35,1.25,1.05))
            m.join(q,place((-1.28+i*.64+R.normal(0,.008),R.normal(0,.008),z),R.normal(0,.05)))
    return m
def rope_post(h=2.9):
    m=Mesh(); R=RNG(4); z=np.linspace(-.3,h,10); tube(m,np.c_[R.normal(0,.006,10),R.normal(0,.006,10),z],np.linspace(.055,.047,10),'wood_old',n=20,size=(1.2,1.)); return m
def fence(L=1.8,h=.98,seed=3):
    """open bamboo fence: one wooden post, four rails, uprights in front and behind by turns, tied with black palm rope"""
    m=Mesh(); R=RNG(seed); tn=lambda:A(1.25,1.02,.72)*R.uniform(.8,1.15); tube(m,[(-L/2,0,-.3),(-L/2,0,h+.02)],[.042,.040],'wood_old',n=14,tint=(.6,.55,.5)); zs=(.22,.45,.68,.88)
    for i,z in enumerate(zs): tube(m,[(-L/2,0,z+R.normal(0,.004)),(0,0,z+R.normal(0,.006)),(L/2,0,z+R.normal(0,.004))],[.0145,.0135,.0125],'bamboo',n=12,tint=tn())
    for j in range(6):
        x=-L/2+.15+j*.30; s=(-1)**j; d=.026; t=tn(); H=h+R.uniform(-.02,.03); S=np.unique(np.r_[0.,H,np.arange(R.uniform(.1,.2),H,.21)]); tube(m,[(x+R.normal(0,.002),s*d,-.15 if z==0 else z) for z in S],[.0128]*len(S),'bamboo',n=12,tint=t); [lathe(m,[(.0128,-.004),(.0148,0),(.0128,.004)],'bamboo',at=(x,s*d,z),n=12,tint=t*.8) for z in S[1:-1]]
        for z in zs: [tube(m,[(x-.020*c,s*(d+.014),z-.020),(x+.020*c,s*(d+.016),z+.020),(x+.016*c,-s*.017,z+.018),(x-.016*c,-s*.017,z-.018),(x-.020*c,s*(d+.014),z-.020)],.0021,'rope',n=4,ends=False,tint=(.10,.09,.08)) for c in (-1,1)]
    return m
def rope_span(L=2.6,z=2.62,sag=.16):
    """thin shrine rope between two posts with paper strips; origin in the middle on the ground"""
    m=Mesh(); rope(m,(-L/2,0,z),(L/2,0,z),.012,sag,46,9,2); [shide(m,frame((x,-.012,z-4*sag*(x/L+.5)*(.5-x/L)-.01),(1,0,0),(0,1,0),(0,0,1)),1.5) for x in (-L*.25,L*.25)]; return m
LIST=dict(lamp_off=lamp,lamp_on=lambda:lamp(True),bollard=bollard,light_off=light_post,light_on=lambda:light_post(True),manhole=manhole,drain=drain,board_gate=lambda:board_roof('notice_gate',.90,.72,2.45),board_way=lambda:board_small('small_1'),board_keep=lambda:board_small('small_0'),board_water=board_wide,way_board=way_board,stele=stele,barrels=barrels,rope_post=rope_post,fence_bamboo=fence,rope_span=rope_span)
if __name__=='__main__':
    for n,f in LIST.items():
        if len(sys.argv)<2 or n in sys.argv[1:]: done(n,f())
