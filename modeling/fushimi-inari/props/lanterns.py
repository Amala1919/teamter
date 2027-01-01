"""Lanterns with a frame: the red standing lantern of the gate (4 m with its stone base), the small black one of the tunnels, the tall paper lantern. Each in two versions: _off and _on."""
from pc import *
GREEN=dict(tint=(.30,.62,.44)); WARM=(1.,.62,.28)
def pane(m,F,w,h,item,on,glow=.28,**k): decal(m,F,w,h,item,nu=2,nv=2,out=0.,tint=WARM if on else (1,1,1),glow=glow if on else 0.,**k)
def halves(q): o=Mesh(); o.join(q); o.join(q,np.diag([-1.,1,1,1])); return o
def scroll(r0,r1,turns,c,a0,s=1,n=40):
    """a curling line"""
    t=np.linspace(0,1,n); r=r0+(r1-r0)*t; a=a0+s*t*turns*2*np.pi; return np.c_[c[0]+r*np.cos(a),c[1]+r*np.sin(a)]
sim=lambda g,e=.0005:g.simplify(e).buffer(0)
def cloud(L,H,seed=0):
    """bracket with curls: a shape in the corner between post (x=0) and beam (y=0), growing to the right and down"""
    from shapely.geometry import LineString; f=lambda t:np.c_[L*(1-t)**1.25,-H*t**1.1]; t=np.linspace(0,1,9); p=f(t); body=Polygon([(0,0),*p.tolist()]).buffer(.004); bumps=[shapely.geometry.Point(*(q*.93)).buffer(r) for q,r in zip(p[1:-1],np.tile([.034,.024],5)*(L/.2))]; g=unary_union([body,*bumps]); cuts=[]
    for q,r in zip(p[1:-1:2],[.034]*5): cuts.append(LineString(scroll(.020*L/.2,.004,1.2,q*.90,1.0)).buffer(.0028))
    return sim(g.difference(unary_union(cuts)).buffer(-.0015).buffer(.0015).intersection(box(-.01,-H-.1,L+.1,0)))
def standing(on=False):
    m=Mesh(); O='shu_mid'; R=np.random.default_rng(4)
    for a,z0,z1,s in ((.66,-.15,.07,1),(.475,.07,.29,2),(.315,.29,.50,3)): stone(m,(-a,-a,z0),(a,a,z1-.002),'granite_smooth',r=.010,amp=.0014,seed=s+60,tint=(1.6,1.78,2.05),size=(1.2,1.2),step=.1)
    zb=2.42      # post: square, edges broken, a little thinner upwards
    q=Mesh(); ch=.016; a=.145; sq=Polygon([(-a+ch,-a),(a-ch,-a),(a,-a+ch),(a,a-ch),(a-ch,a),(-a+ch,a),(-a,a-ch),(-a,-a+ch)]); g=np.array(sq.exterior.coords)[:-1]; sweep(q,g,[(0,0,z) for z in np.linspace(.50,zb,9)],(0,1,0),O,scale=np.repeat(np.linspace(1,.93,9)[:,None],2,1),crease=20,size=(.7,1.3)); m.join(q)
    block(m,(-.150,-.150,.50),(.150,.150,.512),'copper_brown',bev=.003)
    # crossing beams with curled green ends, brackets in the corners
    for k in range(4):
        M=turn('z',90*k); e=.0 if k%2==0 else .0
        g=Polygon([(-.05,0),(.30,0),(.315,.03),(.30,.085),(-.05,.085)]) if 1 else None; plate(m,Polygon([(.10,0),(.33,0),(.33,.085),(.10,.085)]),.075,O,bev=.004,M=M@move(0,.0375,zb-.085)@turn('x',90))
        from shapely.geometry import LineString,Point
        head=unary_union([Point(.385,.050).buffer(.048),Point(.435,.085).buffer(.026),Point(.345,.045).buffer(.045),Point(.425,.030).buffer(.027)]).difference(unary_union([LineString(scroll(.034,.006,1.3,(.385,.052),.4)).buffer(.0035),LineString(scroll(.016,.004,1.,(.435,.086),0)).buffer(.0025)])); plate(m,sim(head),.070,'copper_green',bev=.005,M=M@move(0,.035,zb-.088)@turn('x',90),**GREEN); plate(m,Polygon([(.318,-.004),(.336,-.004),(.336,.090),(.318,.090)]),.083,'gold',bev=.002,M=M@move(0,.0415,zb-.085)@turn('x',90))
        c=cloud(.215,.40); plate(m,c,.046,'copper_green',bev=.005,M=M@move(.139,.023,zb-.088)@turn('x',90),**GREEN); rim=c.difference(c.buffer(-.011)).difference(box(-1,-1,.008,1)).difference(box(-1,-.008,1,1)); plate(m,sim(rim),.056,'gold',bev=.002,M=M@move(.139,.028,zb-.088)@turn('x',90))
    def rail(z0,z1,a,gw=.10,bev=.006):
        """square frame with gilt plates at the corners and in the middle"""
        block(m,(-a,-a,z0),(a,a,z1),O,bev=bev,tint=(1,1,1))
        for k in range(4):
            M=turn('z',90*k); h=z1-z0; b=.10 if gw>.09 else .065
            for x0,x1 in ((-gw/2,gw/2),(-a-.002,-a+b),(a-b,a+.002)):
                if abs(x0+x1)<1e-6: g=Polygon([(x0,0),(x1,0),(x1+h*.28,h/2),(x1,h),(x0,h),(x0-h*.28,h/2)])
                else: s=np.sign(x0+x1); xo,xi=(x1,x0) if s>0 else (x0,x1); g=Polygon([(xo,0),(xi,0),(xi-s*h*.28,h/2),(xi,h),(xo,h)]).buffer(0)
                plate(m,g.buffer(-.003),.003,'gold',bev=.0008,seg=1,M=M@move(0,-a+.0002,z0)@turn('x',90))
    z=np.linspace(0,1,8); P=Mesh()
    for k in range(4): # coved underside of the platform
        pr=np.array([(.200+.095*t**1.8,zb+.078*t) for t in z]); G=np.stack([np.stack([x*r,-r*np.ones(7),h*np.ones(7)],-1) for r,h in pr for x in [np.linspace(-1,1,7)]]); P.join(_cove(G,O),turn('z',90*k))
    m.join(P); z1=zb+.078; rail(z1,z1+.082,.300); z2=z1+.082; h=.47; zt=z2+h; flare=lambda p:np.stack([p[...,0]*(1+.17*(p[...,2]-z2)/h),p[...,1]*(1+.17*(p[...,2]-z2)/h),p[...,2]],-1); b=Mesh(); a=.245
    for sx in (-1,1):
        for sy in (-1,1): x0,x1=sorted((sx*a,sx*(a-.055))); y0,y1=sorted((sy*a,sy*(a-.055))); block(b,(x0,y0,z2),(x1,y1,zt),O,bev=.005)
    for k in range(4):
        q=Mesh(); w=a-.055; l=dict(mat='copper_green',bev=.003,**GREEN); y0,y1=-a+.010,-a+.036
        for x0,x1,zz0,zz1 in ((-w,-w+.030,z2,zt),(w-.030,w,z2,zt),(-w,w,z2,z2+.034),(-w,w,zt-.034,zt)): block(q,(x0,y0,zz0),(x1,y1,zz1),l['mat'],bev=.003,**GREEN)
        zm=(z2+zt)/2
        for d in (-.011,.011): block(q,(d-.005,y0+.004,z2+.03),(d+.005,y1-.004,zt-.03),'copper_green',bev=.002,**GREEN); block(q,(-w+.02,y0+.005,zm+d-.005),(w-.02,y1-.005,zm+d+.005),'copper_green',bev=.002,**GREEN)
        pane(q,flat(0,y1-.001,zm),2*w-.03,h-.04,'pane',on); b.join(q,turn('z',90*k))
    m.join(bend(b,flare))
    if on: lathe(m,[(.0,0),(.035,.02),(.045,.06),(.035,.10),(0,.12)],'paper',at=(0,0,z2+.12),n=16,glow=2.5,tint=WARM)
    else: lathe(m,[(.0,0),(.035,.02),(.045,.06),(.035,.10),(0,.12)],'paper',at=(0,0,z2+.12),n=16)
    lathe(m,[(.02,z2),(.02,z2+.12)],'iron',n=12); at=a*1.17+.012; rail(zt,zt+.052,at,gw=.11); z3=zt+.052
    # carved green panel above the rail, orange gable boards behind it
    X,Y,zr=.80,.62,3.685
    drop=.40; prof=lambda x:zr-drop*(1-(1-np.clip(x/X,0,1.05))**2)*1.0-.045*x/X
    def S(a_,b_): x=np.abs(b_); return np.stack([-b_,a_,prof(x)+.045*np.abs(a_/Y)**3*(x/X)**1.5+.030*(x/X)**6],-1)
    def F(p): e=1e-4; s=S(p[...,0],p[...,1]); da=S(p[...,0]+e,p[...,1])-s; db=S(p[...,0],p[...,1]+e)-s; n=unit(np.cross(da,db)); return s+n*p[...,2:3]
    H=Mesh(); cg='copper_green'
    stone(H,(-Y,-X,-.045),(Y,-.02,0),cg,r=.006,amp=.0012,L=.15,seed=7,step=.035,F=F,chip=0,size=(.8,1.2)); stone(H,(-Y+.035,-X+.03,-.062),(Y-.035,-.04,-.0455),'sumi_old',r=.003,amp=0,chip=0,seed=8,step=.05,F=F)
    bs=np.linspace(-X-.004,-.03,26)
    for a_ in np.linspace(-Y+.10,Y-.10,10): tube(H,F(np.c_[np.full(26,a_),bs,np.full(26,.004)]),.0095,cg,n=10)
    for s in (-1,1):
        for o,r in ((.030,.027),(.078,.017)): tube(H,F(np.c_[np.full(26,s*(Y-o)),bs-.012,np.full(26,.008)]),r,cg,n=18,tint=(.8,.9,.88))
    tube(H,F(np.c_[np.linspace(-Y+.05,Y-.05,30),np.full(30,-X+.006),np.full(30,-.018)]),.016,cg,n=12,tint=(.75,.85,.82))
    stone(H,(-Y+.055,-X+.055,-.080),(Y-.055,-.04,-.0625),O,r=.003,amp=0,chip=0,seed=9,step=.05,F=F)      # boards and rafters below
    for a_ in np.linspace(-Y+.13,Y-.13,13): stone(H,(a_-.014,-X+.075,-.112),(a_+.014,-.08,-.0805),O,r=.003,amp=0,chip=0,step=.05,F=F); stone(H,(a_-.0145,-X+.0725,-.1125),(a_+.0145,-X+.0745,-.080),'gold',r=.0005,amp=0,chip=0,step=.05,F=F,seg=1)
    for s in (-1,1): # bargeboards with gilt fittings
        a0,a1=sorted((s*(Y-.085),s*(Y-.045))); stone(H,(a0,-X+.05,-.170),(a1,-.0,-.0635),O,r=.004,amp=0,chip=0,step=.03,F=F)
        for b0,b1 in ((-X+.045,-X+.15),(-.47,-.37),(-.12,-.0)): stone(H,(a0-.003*(s<0),b0,-.172),(a1+.003*(s>0),b1,-.118),'gold',r=.0015,amp=0,chip=0,step=.03,F=F,seg=1)
        a0,a1=sorted((s*(Y-.13),s*(Y-.10))); stone(H,(a0,-X+.14,-.150),(a1,0,-.0815),O,r=.004,amp=0,chip=0,step=.03,F=F)
    m.join(halves(H))
    from shapely.geometry import Point,LineString
    block(m,(-.235,-.235,z3),(.235,.235,z3+.125),O,bev=.003,tint=(.9,.9,.9))
    for y in (-.30,.30): block(m,(-.47,y-.032,z3+.1255),(.47,y+.032,z3+.185),O,bev=.004); [block(m,(x-.004,y-.034,z3+.1235),(x+.004,y+.034,z3+.187),'gold',bev=.001,seg=1) for x in (-.468,.468)]
    for x in (-.30,.30): block(m,(x-.032,-.50,z3+.1855),(x+.032,.50,prof(.332)-.108),O,bev=.004)
    for s in (1,-1):
        M=np.diag([s,s,1.,1.]); hexa=Polygon([(.062*np.sin(t),.072*np.cos(t)) for t in np.arange(6)*np.pi/3]); plate(m,hexa,.020,O,bev=.004,M=M@move(0,-Y+.046,zr-.285)@turn('x',90)); plate(m,hexa.buffer(.010).difference(hexa.buffer(-.010)),.026,'gold',bev=.002,M=M@move(0,-Y+.048,zr-.285)@turn('x',90)); lathe(m,[(.020,0),(.018,.008),(.008,.016),(0,.018)],'gold',M=M@move(0,-Y+.026,zr-.285)@turn('x',90),n=18)
        peak=Polygon([(0,.0),(.16,-.135),(.13,-.165),(.05,-.112),(0,-.145),(-.05,-.112),(-.13,-.165),(-.16,-.135)]); plate(m,peak.buffer(-.004).buffer(.004),.016,'gold',bev=.002,M=M@move(0,-Y+.040,zr-.075)@turn('x',90))
        xx=np.linspace(-.42,.42,25); plate(m,Polygon([(-.42,z3+.1855),(.42,z3+.1855),*[(x,prof(abs(x))-.095) for x in xx[::-1]]]),.020,O,bev=.002,M=M@move(0,-.31,0)@turn('x',90),tint=(.95,.95,.95))
        ka=Polygon([(-.215,0),(-.19,.055),(-.11,.060),(-.06,.105),(0,.118),(.06,.105),(.11,.060),(.19,.055),(.215,0)]).buffer(.008).buffer(-.004); hol=[LineString(scroll(.030,.007,1.2,(x,y),a0,d)).buffer(.0042) for x,y,a0,d in ((-.13,.030,0,1),(.13,.030,np.pi,-1),(-.045,.050,2,1),(.045,.050,np.pi-2,-1))]+[Point(0,.080).buffer(.011)]; plate(m,sim(ka.difference(unary_union(hol))),.022,cg,bev=.003,M=M@move(0,-at+.040,z3)@turn('x',90),**GREEN)
        # ridge ornament: a mask of curls with a gilt ball
        q=unary_union([Polygon([(-.072,-.12),(.072,-.12),(.060,.06),(.035,.125),(-.035,.125),(-.060,.06)])]+[Point(x,y).buffer(r) for x,y,r in ((-.085,-.085,.034),(.085,-.085,.034),(-.078,-.02,.028),(.078,-.02,.028),(-.062,.045,.025),(.062,.045,.025),(-.034,.10,.024),(.034,.10,.024),(0,.135,.022))]); sc=[LineString(scroll(r*.72,.004,1.25,(x,y),a0,d)).buffer(.0028) for x,y,r,a0,d in ((-.085,-.085,.034,0,1),(.085,-.085,.034,np.pi,-1),(-.078,-.02,.028,0,1),(.078,-.02,.028,np.pi,-1),(-.062,.045,.025,0,1),(.062,.045,.025,np.pi,-1),(-.034,.10,.024,0,1),(.034,.10,.024,np.pi,-1))]
        plate(m,sim(q.difference(unary_union(sc))),.050,cg,bev=.005,M=M@move(0,-Y+.055,zr+.075)@turn('x',90),tint=(.85,.95,.9)); plate(m,sim(q.buffer(-.004)),.03,cg,bev=.002,M=M@move(0,-Y+.060,zr+.075)@turn('x',90),tint=(.5,.6,.55)); lathe(m,[(.030,0),(.030,.006),(.024,.018),(.012,.026),(0,.028)],'gold',M=M@move(0,-Y+.004,zr+.065)@turn('x',90),n=24)
        drape=Polygon([(-.05,.02),(.05,.02),(.085,-.055),(.035,-.030),(0,-.085),(-.035,-.030),(-.085,-.055)]).buffer(.006); plate(m,drape,.016,cg,bev=.003,M=M@move(0,-Y-.002,zr+.005)@turn('x',90),tint=(.9,1,.95))
    yr=Y-.07; stone(m,(-.058,-yr,zr-.05),(.058,yr,zr+.085),cg,r=.008,amp=.001,chip=0,step=.08,seed=12); stone(m,(-.072,-yr,zr+.0855),(.072,yr,zr+.105),cg,r=.006,amp=.001,chip=0,step=.08,seed=13,tint=(.85,.92,.9)); tube(m,[(0,y,zr+.112) for y in np.linspace(-yr,yr,8)],.030,cg,n=18)
    for y in np.linspace(-yr+.14,yr-.14,5): lathe(m,[(.019,0),(.018,.005),(.010,.011),(0,.012)],'gold',M=move(.058,y,zr+.025)@turn('y',90),n=16); lathe(m,[(.019,0),(.018,.005),(.010,.011),(0,.012)],'gold',M=move(-.058,y,zr+.025)@turn('y',-90),n=16)
    return m
def _cove(G,mat): q=Mesh(); N=np.cross(np.gradient(G,axis=1),np.gradient(G,axis=0)); r,c=G.shape[:2]; q.add('solid',G.reshape(-1,3),grid_tri(r,c),np.stack([G[...,0],G[...,2]*1.3],-1).reshape(-1,2),mat,nrm=unit(N).reshape(-1,3)); return q
def hanging(on=False):
    """the tunnel lantern in true size, measured on photographs: black wooden frame widening downwards, greyish panes behind thin gilt lattices, low four-sided roof with a green-grey copper edge, bars that reach past the corners, ball, iron ring and hook, thin wires. 41 cm over the tips of the bars, body 20 cm high. Origin = top of the hook, foot at z=-.352, middle of the panes at z=-.228"""
    from shapely.geometry import Point,LineString; from sdf import curve; m=Mesh(); K="sumi"; H_=.352; z0,zt=.043,.204; a0,a1=.0835,.0765; t=.0150; b=Mesh()      # a0, a1 = half width of the body below and above
    sc=lambda p:np.stack([p[...,0]*(1+(a1/a0-1)*(p[...,2]-z0)/(zt-z0)),p[...,1]*(1+(a1/a0-1)*(p[...,2]-z0)/(zt-z0)),p[...,2]],-1); DU=(1.5,1.42,1.30)
    for sx in (-1,1):
        for sy in (-1,1): x0,x1=sorted((sx*a0,sx*(a0-t))); y0,y1=sorted((sy*a0,sy*(a0-t))); block(b,(x0,y0,.004),(x1,y1,zt),K,bev=.0015); block(b,(x0-.0032,y0-.0032,0),(x1+.0032,y1+.0032,.012),K,bev=.002); block(b,(x0-.0025,y0-.0025,.013),(x1+.0025,y1+.0025,.019),K,bev=.0015)
    w=a0-t; zp0,zp1=.073,.1745; zm=(zp0+zp1)/2; pw,ph=2*w-.004,zp1-zp0; el=lambda a,c:shapely.affinity.scale(Point(0,0).buffer(1,32),a,c); sub=lambda a,c,d:el(a,c).difference(el(a-d,c-d)); A_,C_=.0315,.0365; GO=dict(tint=(.40,.235,.045),size=(.3,1.))
    L1=[box(-pw/2,-ph/2,pw/2,ph/2).difference(box(-pw/2+.0042,-ph/2+.0042,pw/2-.0042,ph/2-.0042)),sub(A_,C_,.0030)]+[sub(A_*f,C_*f,.0009) for f in (.86,.77,.68,.59,.50)]
    for s in (-1,1): L1+=[box(min(s*A_*.97,s*pw/2),d-.0013,max(s*A_*.97,s*pw/2),d+.0013) for d in (-.0044,.0044)]+[box(d-.0013,min(s*C_*.97,s*ph/2),d+.0013,max(s*C_*.97,s*ph/2)) for d in (-.0044,.0044)]
    L1+=[LineString([(A_*.50*np.sin(u),C_*.50*np.cos(u)),(A_*.95*np.sin(u),C_*.95*np.cos(u))]).buffer(.00055) for u in (np.arange(24)+.5)*np.pi/12]; petal=lambda l,wd:shapely.affinity.scale(Point(0,0).buffer(1,10),wd,l)
    fl=unary_union([shapely.affinity.rotate(shapely.affinity.translate(petal(.0062,.0024),0,.0094),30*i,origin=(0,0)) for i in range(12)]).union(sub(.0036,.0036,.0011)).union(Point(0,0).buffer(.0012)); L1.append(shapely.affinity.scale(fl,A_/C_*1.06,1.06,origin=(0,0))); lattice=unary_union(L1).simplify(.0001)      # our own flower of twelve petals
    f0,f1=zp1+.0035,zt-.004; fw,fh=2*w,f1-f0; R=np.random.default_rng(5); holes=[]
    for i in range(13):      # leaves and tendrils cut through the board under the eaves
        x=-w+.006+i*(fw-.012)/12; y=fh*(.34 if i%2 else .66); holes.append(shapely.affinity.translate(shapely.affinity.rotate(el(.0052,.0022),38 if i%2 else -38),x,y)); holes.append(shapely.affinity.translate(shapely.affinity.rotate(el(.0034,.0015),-30 if i%2 else 30),x+.002,fh-y)); holes.append(Point(x+.0055,fh*.5).buffer(.0011))
    fret=box(-w,0,w,fh).difference(unary_union(holes).intersection(box(-w+.002,.0016,w-.002,fh-.0016)))
    from shapely.ops import unary_union as U_; h=.0195      # apron: scallops, a curl at each foot with a round eye, a thin bar that runs through
    half=Polygon([(0,0),(0,-.0125),(.004,-.0150),(.0085,-.0130),(.0115,-.0085),(.0165,-.0068),(.0225,-.0075),(.0265,-.0110),(.0315,-.0150),(.0375,-.0160),(.0425,-.0130),(.0455,-.0170),(.0500,-h-.004),(w,-h-.006),(w,0)]); ap=U_([half,shapely.affinity.scale(half,-1,1,origin=(0,0))]).buffer(.0012).buffer(-.0012); ap=ap.difference(U_([Point(s*.0520,-.0100).buffer(.0042) for s in (-1,1)]+[shapely.affinity.translate(shapely.affinity.rotate(el(.0050,.0017),s*24),s*.0345,-.0085) for s in (-1,1)]))
    for k in range(4):
        q=Mesh(); y=-a0+.0030; block(q,(-w,y,z0),(w,y+.008,zp0),K,bev=.001)
        for z_,h_ in ((z0,.005),(zp0-.006,.006),(zp1,.0035),(zt-.004,.004)): block(q,(-w,y-.0018,z_),(w,y+.010,z_+h_),K,bev=.0008)
        plate(q,fret,.004,K,bev=.0004,seg=1,M=move(0,y+.006,f0)@turn('x',90)); plate(q,ap,.0045,K,bev=.0008,seg=1,M=move(0,y+.0065,z0)@turn('x',90)); plate(q,lattice,.0016,'paper',bev=0,M=move(0,y+.0042,zm)@turn('x',90),back=False,**GO)
        x=np.linspace(-pw/2,pw/2,9); z=np.linspace(zm-ph/2,zm+ph/2,9); P=np.stack(np.meshgrid(x,z),-1); dirt=1.22-.42*np.exp(-((ph/2-np.abs(P[...,1]-zm))/.010))-.10*R.random(P.shape[:2]); N=(0,-1,0); q.add('solid',np.stack([P[...,0],np.full(P.shape[:2],y+.0050),P[...,1]],-1).reshape(-1,3),grid_tri(9,9),np.stack([P[...,0]+k*.31,P[...,1]],-1).reshape(-1,2),'paper',nrm=N,tint=np.array(WARM)*np.ones((81,1)) if on else dirt.reshape(-1,1)*A(.52,.495,.49),glow=.42 if on else 0)
        b.join(q,turn('z',90*k))
    block(b,(-w,-w,z0+.002),(w,w,z0+.006),'wood_dark',bev=.001,tint=(.8,.7,.55)); m.join(bend(b,sc))
    if on: lathe(m,[(0,0),(.012,.006),(.016,.022),(.010,.040),(0,.045)],'paper',at=(0,0,z0+.045),n=16,glow=2.5,tint=WARM)
    # roof: low, hardly hollow; soffit of boards, black eaves, a copper edge, bars on the hips
    e=.1190; zr=.2590; ze=zt+.0060; top=lambda s:ze+.0130+(zr-ze-.0130)*(1-s); lift=lambda u,s:.0030*np.abs(u)**3.2*s**4; n=12; B=Mesh(); u=np.linspace(-1,1,17); DUST=lambda P:(1+.18*wave(P,31,.05)+.12*wave(P,32,.014))[:,None]
    def sheet_(fn,mat,tt,g,s0=1):
        G=np.stack([np.stack([u*s*e,np.full(17,-s*e),fn(s)+lift(u,s)],-1) for s in g]); q=Mesh(); N=unit(np.cross(np.gradient(G,axis=1),np.gradient(G,axis=0))); w_=np.sign(N[...,2].mean())*s0; T=grid_tri(len(g),17); q.add('solid',G.reshape(-1,3),T if w_>0 else T[:,::-1],np.stack([G[...,0],G[...,1]*1.05],-1).reshape(-1,2),mat,nrm=(N*w_).reshape(-1,3),tint=DUST(G.reshape(-1,3))*np.array(tt)); return q
    def edge(z_a,z_b,out,mat,tt):
        P=np.stack([np.stack([u*(e+out),np.full(17,-e-out),np.full(17,z_)+lift(u,1.)],-1) for z_ in (z_a,z_b)]); q=Mesh(); q.add('solid',P.reshape(-1,3),grid_tri(2,17),np.stack([P[...,0],P[...,2]],-1).reshape(-1,2),mat,nrm=(0,-1,0),tint=DUST(P.reshape(-1,3))*np.array(tt)); return q
    def lip(z_,o0,o1,mat,tt,s0):
        P=np.stack([np.stack([u*(e+o),np.full(17,-e-o),np.full(17,z_)+lift(u,1.)],-1) for o in (o1,o0)]); q=Mesh(); T=grid_tri(2,17); q.add('solid',P.reshape(-1,3),T if s0>0 else T[:,::-1],np.stack([P[...,0],P[...,1]],-1).reshape(-1,2),mat,nrm=(0,0,s0),tint=tt); return q
    CU=(.74,.62,.66); g=np.linspace(.10,1,n); roof=[sheet_(top,'copper_green',(.80,.66,.72),g),sheet_(lambda s:np.interp(s,[.70,1.],[zt-.0005,ze-.002]),'wood_dark',(.75,.62,.48),np.linspace(.50,1,7),-1),edge(ze-.002,ze+.0035,-.003,K,(1,1,1)),lip(ze+.0035,-.003,.0,'copper_green',(.35,.3,.3),-1),edge(ze+.0035,ze+.0130,.0,'copper_green',CU)]
    for q in roof: [B.join(q,turn('z',90*k)) for k in range(4)]
    for k in range(4):
        s=np.linspace(.07,1.218,18); d=s*e*np.sqrt(2); z=np.where(s<=1,top(np.minimum(s,1))+lift(1.,np.minimum(s,1)),0); i=np.searchsorted(s,1.)-1; sl=(z[i]-z[i-1])/(d[i]-d[i-1]); z=np.where(s>1,z[i]+(d-d[i])*sl*.95+.6*(d-d[i])**2,z)+.0030; P=np.c_[d,0*d,z]; q=Mesh(); sweep(q,[(-.0050,-.0075),(.0050,-.0075),(.0050,.0045),(.0030,.0062),(-.0030,.0062),(-.0050,.0045)],P,(0,0,1),K); block(q,(d[-1]-.0010,-.0062,z[-1]-.0088),(d[-1]+.0035,.0062,z[-1]+.0075),K,bev=.0015); block(q,(d[i]-.004,-.0068,z[i]-.004),(d[i]+.006,.0068,z[i]+.0082),'copper_green',bev=.001,tint=(1.3,.90,1.15)); B.join(q,turn('z',45+90*k))      # the last block: copper cap over the corner
    m.join(B); zc=top(.10)
    block(m,(-.0330,-.0330,zc-.006),(.0330,.0330,zc+.0035),K,bev=.0015,tint=DU); block(m,(-.0215,-.0215,zc+.0035),(.0215,.0215,zc+.0070),K,bev=.001); ir=dict(tint=(.62,.58,.56)); zb=zc+.0070
    lathe(m,[(.0150,0),(.0158,.0025),(.0105,.0070),(.0092,.0095),(.0140,.0140),(.0166,.0205),(.0162,.0265),(.0125,.0325),(.0070,.0365),(.0030,.0392),(.0016,.0415),(0,.0420)],'iron',at=(0,0,zb),n=36,**ir)
    t_=np.linspace(0,2*np.pi,49); rc=zb+.0335+.0195; ring=np.c_[.0200*np.sin(t_),0*t_,rc-.0200*np.cos(t_)]; tube(m,ring@turn('z',28)[:3,:3].T,.0021,'iron',n=12,ends=False,**ir); zh=rc+.0200      # wide ring through the head of the ball
    block(m,(-.0085,-.0070,zh+.0060),(.0085,.0070,H_),'iron',bev=.0015,**ir); tube(m,curve([(0,0,zh+.0080),(.0035,0,zh+.0030),(.0045,0,zh-.0035),(.0015,0,zh-.0062),(-.0035,0,zh-.0045),(-.0050,0,zh+.0010)],16),.0019,'iron',n=10,**ir); tube(m,curve([(.0045,.001,zh-.001),(.0090,.002,zh-.014),(.0120,.004,zh-.024),(.0205,.006,zh-.032),(.0235,.008,zh-.044),(.0160,.010,zh-.053)],20),.0015,'iron',n=8,**ir)      # hook and the loose end of its wire
    for k in (1,3):      # thin wires from two of the bars down to the feet, one turn round the bar
        q=Mesh(); d0=e*np.sqrt(2)+.010; zw=float(top(1))+.0085; p=np.linspace(0,1,11)[:,None]; a_=A(d0,0,zw-.006); b_=A(a0*np.sqrt(2)+.001,0,.016); c_=a_*(1-p)+b_*p; c_[:,0]-=.0045*np.sin(np.pi*p[:,0]); c_[:,1]+=.0018*np.sin(3*np.pi*p[:,0]); tube(q,c_,.00055,'iron',n=6,tint=(2.2,2.1,2.0)); c=np.linspace(0,2*np.pi,15); tube(q,np.c_[np.full(15,d0),.0062*np.cos(c),zw-.001+.0092*np.sin(c)],.00055,'iron',n=6,ends=False,tint=(2.2,2.1,2.0)); m.join(q,turn('z',45+90*k))
    o=Mesh(); o.join(m,move(0,0,-H_)); o.facts=dict(origin='top of the hook',foot=-H_,pane_z=round(zm-H_,3),light_z=round(z0+.07-H_,3),width=.41); return o
def chochin(on=False,seed=0):
    """tall paper lantern on bamboo hoops, black lacquered rims, hung by an iron bow. Origin = top of the ring"""
    m=Mesh(); H=.90; R=.185; z0,z1=.045,H-.045; n=72; hoops=36; zs=np.linspace(0,1,hoops*4+1); base=lambda t:R*(.60+.40*np.sin(np.pi*np.clip(t*.94+.03,0,1))**.42); r=np.array([base(t) for t in zs])-.0032*np.abs(np.sin(np.pi*zs*hoops))**1.; th=np.linspace(0,2*np.pi,n+1); wob=1+.006*np.sin(3*th+seed)+.004*np.sin(7*th+2)
    P=np.stack([np.stack([a*wob*np.sin(th),-a*wob*np.cos(th),np.full(n+1,z0+(z1-z0)*t)+.0012*np.sin(4*th+t*9)],-1) for a,t in zip(r,zs)]); N=unit(np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0))); N[:,0]=N[:,-1]=unit(N[:,0]+N[:,-1]); a,b,c,d=sheet_items()['chochin']['uv']; U=a+(c-a)*((np.linspace(0,1,n+1)+.25)%1.0001); j=int(n*.75); V=b+(d-b)*zs
    for c0,c1,sh in ((0,j,.25),(j,n,-.75)): u=a+(c-a)*np.clip(np.linspace(0,1,n+1)[c0:c1+1]+sh,0,1); Q=P[:,c0:c1+1]; m.add('sign',Q.reshape(-1,3),grid_tri(len(zs),c1-c0+1),np.stack(np.meshgrid(u,V),-1).reshape(-1,2),'props',nrm=N[:,c0:c1+1].reshape(-1,3),tint=(1,.82,.58) if on else (1,1,1),glow=(.16+.10*np.exp(-((np.repeat(zs,c1-c0+1)-.42)/.3)**2)) if on else 0.)
    for z,s in ((z0,-1),(z1,1)): q=base(0 if s<0 else 1); lathe(m,[(q*.72,z-.045),(q+.004,z-.045),(q+.007,z-.041),(q+.007,z+.004),(q+.003,z+.008),(q-.002,z+.008)] if s<0 else [(q-.002,z-.008),(q+.003,z-.008),(q+.007,z-.004),(q+.007,z+.041),(q+.004,z+.045),(q*.72,z+.045)],'sumi',n=48); lathe(m,[(q*.72,z+.02),(q*.72,z-.045)] if s<0 else [(q*.72,z+.045),(q*.72,z-.02)],'sumi',n=48); [lathe(m,[(q+.0072,z+h),(q+.0085,z+h+.002),(q+.0072,z+h+.004)],'gold',n=48) for h in ((-.036,-.004) if s<0 else (.0,.032))]
    lathe(m,[(0,z0-.032),(base(0)*.8,z0-.032)],'wood_hinoki',M=turn('x',180)@move(0,0,-2*(z0-.032)),n=32) ; q=base(1)*.9; t=np.linspace(0,np.pi,21); tube(m,np.c_[q*np.cos(t),0*t,H-.005+.11*np.sin(t)**.8],.0035,'iron',n=10); t=np.linspace(0,2*np.pi,21); tube(m,np.c_[0*t,.013*np.sin(t),H+.105+.012-.013*np.cos(t)+.002],.0028,'iron',n=8,ends=False); o=Mesh(); o.join(m,move(0,0,-(H+.13))); o.facts=dict(origin='top of the ring',foot=-(H+.13),light_z=-.56); return o
def street(on=False):
    """the tall cast lamp of the approach: granite foot, eight-sided pedestal with scroll-work panels, fluted shaft with a leaf knop, glass lantern with a crown of palmettes. 5.35 m"""
    from shapely.geometry import LineString,Point
    m=Mesh(); C='copper_brown'; dk=dict(tint=(.30,.42,.50)); br=dict(tint=(.95,.92,.9)); O8=outline(8,r=.035); stone(m,(-.44,-.44,-.15),(.44,.44,.095),'granite_smooth',r=.012,amp=.0015,seed=3,step=.11,tint=(1.5,1.65,1.9),F=lambda p:np.stack([p[...,0]*(1-.30*np.clip(np.abs(p[...,1])/.44-.42,0,1)),p[...,1]*(1-.0*np.abs(p[...,0])),p[...,2]],-1))
    loft(m,O8,[(.345,.0955),(.345,.115),(.335,.125),(.335,.315),(.342,.325),(.342,.340),(.330,.352),(.245,.440),(.238,.452),(.238,.470),(.225,.480),(.218,.492),(.214,.505),(.212,1.180),(.220,1.195),(.232,1.205),(.234,1.225),(.222,1.240),(.226,1.262),(.250,1.300),(.276,1.322),(.283,1.335),(.283,1.385),(.276,1.395),(.10,1.400)],C,size=(.4,1.4),**dk)
    def beads(z,r,n,s,tt): [lathe(m,[(s*np.cos(a),s*.9*np.sin(a)) for a in np.linspace(-np.pi/2,np.pi/2,7)],C,at=(r*np.cos(t),r*np.sin(t),z),n=10,crease=90,**tt) for t in np.arange(n)*2*np.pi/n]
    for k in range(8):      # scroll-work in the panels
        w=.062 if k%2==0 else .030; M=turn('z',45*k)@move(0,-.212,.56)@turn('x',90); H=.56; plate(m,box(-w-.014,-.014,w+.014,H+.014).difference(box(-w,0,w,H)),.008,C,bev=.002,M=M,back=False,**dk); g=[]
        for z0 in np.arange(.045,H-.02,.086):
            for s in (-1,1): g.append(LineString(scroll(w*.48,w*.08,1.3,(s*w*.50,z0),np.pi/2,s)).buffer(.0035)); g.append(LineString([(0,z0-.035),(s*w*.30,z0+.005),(s*w*.18,z0+.040),(0,z0+.030)]).buffer(.0028))
            g.append(shapely.affinity.scale(Point(0,z0+.045).buffer(.010,6),.7,1.5))
        g.append(LineString([(0,.01),(0,H-.01)]).buffer(.0025)); plate(m,sim(unary_union(g).intersection(box(-w,0,w,H)),.0006),.005,C,bev=.0016,seg=2,M=M@move(0,0,-.0005),back=False,tint=(.50,.50,.50))
    lathe(m,[(.225,1.399),(.232,1.410),(.222,1.440),(.196,1.470),(.170,1.482),(.172,1.492),(.168,1.502),(.150,1.512),(.146,1.560),(.134,1.580),(.126,1.60),(.128,1.612),(.118,1.625),(.098,1.90),(.100,1.915),(.110,1.925),(.110,1.940),(.100,1.950),(.088,1.962),(.086,2.00),(.094,2.012),(.094,2.030),(.072,2.045)],C,n=72,size=(.4,1.4),**dk); beads(1.455,.206,20,.019,dk); beads(1.536,.149,26,.0085,dk)
    for i in range(7):      # net of leaves on the neck
        for j in range(12): a=(j+.5*(i%2))*2*np.pi/12; z=1.645+i*.036; r=np.interp(z,[1.625,1.90],[.118,.098]); lathe(m,[(.0125*np.cos(t)*(1-.3*np.sin(t)),.019*np.sin(t)) for t in np.linspace(-np.pi/2,np.pi/2,7)],C,M=turn('z',np.degrees(a))@move(r-.004,0,z)@np.diag([.55,1,1,1.]),n=8,crease=90,**dk)
    t=np.linspace(0,2*np.pi,16*8+1); fl=1-.11*np.abs(np.sin(t*8))**.7; p=np.c_[np.sin(t),-np.cos(t)][::-1]*fl[:,None]; p=np.c_[np.cos(t),np.sin(t)]*fl[:,None]; d=np.gradient(p,axis=0); d[0]=d[-1]=(p[1]-p[-2])/2; n_=unit(np.c_[d[:,1],-d[:,0]]); loft(m,(p,n_),[(.070,2.03),(.064,3.05)],C,**br); loft(m,(p,n_),[(.062,3.24),(.054,4.36)],C,**br)
    lathe(m,[(.066,3.03),(.080,3.040),(.082,3.055),(.072,3.066),(.084,3.090),(.100,3.120),(.104,3.150),(.096,3.185),(.080,3.205),(.072,3.214),(.080,3.222),(.080,3.238),(.064,3.25)],C,n=48,**br)
    for i in range(2):
        for j in range(8): a=(j+.5*i)*45; lathe(m,[(.026*np.cos(t)*(1-.55*np.sin(t)),.046*np.sin(t)) for t in np.linspace(-np.pi/2,np.pi/2,11)],C,M=turn('z',a)@move(.096-.004*i,0,3.140+.012*i)@turn('y',-14)@np.diag([.38,1,1,1.]),n=12,crease=90,**br)
    lathe(m,[(.054,4.34),(.066,4.352),(.068,4.366),(.058,4.380),(.062,4.44),(.074,4.452),(.076,4.470),(.066,4.482),(.072,4.52),(.098,4.560),(.104,4.575),(.10,4.585),(.02,4.586)],C,n=48,**br)
    for j in range(8): lathe(m,[(.022*np.cos(t)*(1+.35*np.sin(t)),.040*np.sin(t)) for t in np.linspace(-np.pi/2,np.pi/2,11)],C,M=turn('z',j*45)@move(.078,0,4.525)@turn('y',24)@np.diag([.35,1,1,1.]),n=12,crease=90,**br)
    O=outline(8,r=.02); loft(m,O,[(.03,4.585),(.115,4.590),(.120,4.598),(.120,4.612),(.110,4.620)],C,**br); loft(m,O,[(.196,4.700),(.205,4.706),(.205,4.722),(.196,4.730),(.15,4.731)],C,**br); loft(m,O,[(.15,4.699),(.196,4.700)],C,**br); loft(m,O,[(.255,5.108),(.268,5.116),(.272,5.132),(.285,5.150),(.30,5.158),(.432,5.100),(.440,5.096),(.448,5.100),(.450,5.140),(.440,5.150),(.30,5.196),(.16,5.216),(.10,5.222),(.02,5.223)],C,**br); loft(m,O,[(.20,5.107),(.255,5.108)],C,**br)
    ta=np.tan(np.pi/8); z0,z1,a0,a1=4.731,5.107,.192,.250
    for k in range(8):
        M=turn('z',45*k); M2=turn('z',45*k+22.5); ca=1/np.cos(np.pi/8); tube(m,[(0,-a0*ca*1.0,z0-.004),(0,-a1*ca*1.0,z1+.004)],.0105,C,n=10,M=M2,**br); tube(m,[(0,-.110*ca,4.612),(0,-.190*ca,4.704)],.0085,C,n=10,M=M2,**br)
        for zz0,zz1,b0,b1 in ((z0,z1,a0-.004,a1-.004),(4.614,4.703,.108,.187)):
            a,b,c,d=sheet_items()['pane']['uv']; P=np.array([(-b0*ta,-b0,zz0),(b0*ta,-b0,zz0),(b1*ta,-b1,zz1),(-b1*ta,-b1,zz1)])@M[:3,:3].T; nn=unit(np.cross(P[1]-P[0],P[3]-P[0])); m.add('sign',P,[(0,1,2),(0,2,3)],[(a,b),(c,b),(c,d),(a,d)],'props',nrm=nn,tint=WARM if on else (.80,.86,.86),glow=.34 if on else 0.)
        g=[LineString(scroll(.016,.003,1.2,(s*x,.020),np.pi/2,s)).buffer(.0028) for s in (-1,1) for x in (.022,.062)]; plate(m,sim(unary_union(g+[box(-.100,.034,.100,.041),box(-.096,-.002,.096,.004)]),.0005),.005,C,bev=.0012,seg=1,M=M@move(0,-.262,5.070)@turn('x',82),**br)
        pal=lambda w,h:unary_union([Polygon([(-w*.5,0),(w*.5,0),(w*.30,h*.35),(0,h*1.0),(-w*.30,h*.35)]),*[Point(s*w*.42,h*q).buffer(w*e) for s in (-1,1) for q,e in ((.22,.20),(.50,.17),(.72,.12))],Point(0,h*.96).buffer(w*.13)]).buffer(-.001).buffer(.001)      # the crown
        plate(m,sim(pal(.064,.095),.0005),.007,C,bev=.0018,M=M2@move(0,-.452*ca+.014,5.140)@turn('x',78),**br)
        for x,w,h in ((0,.052,.070),(-.085,.034,.040),(.085,.034,.040),(-.045,.026,.030),(.045,.026,.030),(-.125,.026,.030),(.125,.026,.030)): plate(m,sim(pal(w,h),.0005),.006,C,bev=.0015,M=M@move(x,-.446+.006,5.146)@turn('x',82),**br)
    lathe(m,[(.10,5.220),(.088,5.240),(.060,5.262),(.040,5.270),(.045,5.285),(.046,5.300),(.036,5.322),(.014,5.338),(.008,5.355),(0,5.362)],C,n=40,**br)
    for j in range(14): a=j*360/14; tube(m,np.array([(.050+.022*np.sin(t*2.6),0,5.262+.095*t) for t in np.linspace(0,1,8)]),np.linspace(.0045,.0018,8),C,n=7,M=turn('z',a),**br)
    if on: lathe(m,[(0,0),(.05,.02),(.06,.08),(.045,.15),(0,.18)],'paper',at=(0,0,4.80),n=16,glow=3.,tint=WARM)
    return m
if __name__=='__main__':
    W=sys.argv[1:]
    for n,f in (('lantern_red',standing),('lantern_black',hanging),('chochin',chochin),('lamp_street',street)):
        if W and n not in W: continue
        for s in ('off','on'): m=f(s=='on'); done('%s_%s'%(n,s),m,**getattr(m,'facts',{}))
