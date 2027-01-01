"""Buildings beside the approach: the white storehouse on its stone base with the garden wall, the shops and offices on the north side, simple neighbours -> geo/approach/storehouse, garden_wall, base_south, shop_*, town_*"""
from common import *; from roofs import *; from street import sign,SG
WD=(.55,.50,.46)
def infill(m,M,W,H,holes,mat,t=.05,tint=(1,1,1),vertical=False,pitch=.30,q=1.):
    """wall field with openings; boards: upright planks with cover strips"""
    g=rect(-W/2,0,W/2,H).difference(unary_union([rect(*h) for h in holes])) if holes else rect(-W/2,0,W/2,H); U=M@upright(); plate(m,g,t,mat,.002,1,U@move(0,0,-t),back=False,tint=tint,size=(1.,1.2))
    if vertical and q>.3:
        s=Mesh(); block(s,(-.016,0,0),(.016,1.,.014),mat,.003,1); n=max(1,round(W/pitch))
        for x in np.linspace(-W/2,W/2,n+1)[1:-1]:
            for a in getattr(LineString([(x,0),(x,H)]).intersection(g),'geoms',[LineString([(x,0),(x,H)]).intersection(g)]):
                if a.length>.1: b=a.bounds; m.join(s,U@move(x,b[1],0)@np.diag([1,b[3]-b[1],1,1]))
def opening(m,M,x0,z0,x1,z1,kind,seed=0,depth=.22,wood='wood_dark',wt=WD,q=1.):
    """what fills an opening: frame, and behind it lattice, glass, paper screens, a shop, boards"""
    R=RNG(seed); w,h=x1-x0,z1-z0; o=Mesh(); f=.045
    for a,b in (((0,-.02,0),(f,.10,h)),((w-f,-.02,0),(w,.10,h)),((f,-.02,h-f),(w-f,.10,h)),((f,-.03,0),(w-f,.10,f*.8))): block(o,a,b,wood,.004,1,tint=wt)
    def bars(n,y,bw,t,hor=0,z=(f,h-f)):
        b=Mesh(); block(b,(-bw/2,y,z[0]),(bw/2,y+t,z[1]),wood,.003,1,tint=wt); many(o,b,[move(x,0,0) for x in np.linspace(f,w-f,n+2)[1:-1]]); [block(o,(f,y+.004,zz-.012),(w-f,y+t+.006,zz+.012),wood,.003,1,tint=wt) for zz in np.linspace(z[0],z[1],hor+2)[1:-1]]
    def room(y,tint=(.10,.09,.08)): [o.quad('solid',p,'plaster',tint=tint) for p in ([(0,y,0),(w,y,0),(w,y,h),(0,y,h)],[(0,y,0),(0,.02,0),(w,.02,0),(w,y,0)][::-1],[(0,.02,0),(0,y,0),(0,y,h),(0,.02,h)],[(w,y,0),(w,.02,0),(w,.02,h),(w,y,h)],[(0,.02,h),(0,y,h),(w,y,h),(w,.02,h)][::-1])]
    glass=lambda a,b,y,t=(.55,.62,.66),z0_=f,z1_=h-f:(o.quad('solid',[(a,y,z0_),(b,y,z0_),(b,y,z1_),(a,y,z1_)],'sumi',tint=t,size=(0,.3)))
    if kind=='lattice': bars(max(3,int(w/.062)),.0,.024,.030,1); room(.5)
    elif kind=='glass':
        n=max(2,round(w/.9)); ws=(w-2*f)/n
        for i in range(n):
            y=.035+.032*(i%2); a=f+i*ws; [block(o,p0,p1,wood,.003,1,tint=wt) for p0,p1 in (((a,y,f),(a+.045,y+.028,h-f)),((a+ws-.045,y,f),(a+ws,y+.028,h-f)),((a,y,f),(a+ws,y+.028,f+.07)),((a,y,h-f-.05),(a+ws,y+.028,h-f)),((a,y+.004,h*.42),(a+ws,y+.024,h*.42+.025)))]; glass(a+.04,a+ws-.04,y+.014)
        
    elif kind=='paper':
        n=max(2,round(w/.9)); ws=(w-2*f)/n
        for i in range(n):
            y=.05+.03*(i%2); a=f+i*ws; o.quad('solid',[(a,y+.018,f),(a+ws,y+.018,f),(a+ws,y+.018,h-f),(a,y+.018,h-f)],'paper',tint=(.95,.92,.85)); [block(o,p0,p1,'wood_hinoki',.002,1,tint=(.8,.7,.55)) for p0,p1 in [((a+ws*k/4-.005,y+.006,f),(a+ws*k/4+.005,y+.016,h-f)) for k in range(1,4)]+[((a,y+.006,f+(h-2*f)*k/6-.005),(a+ws,y+.016,f+(h-2*f)*k/6+.005)) for k in range(1,6)]]
    elif kind in('board','shutter'):
        n=max(2,round(w/(.9 if kind=='board' else 3.))); ws=(w-2*f)/n
        for i in range(n):
            y=.03+.03*(i%2); a=f+i*ws
            if kind=='board': infill(o,move(a+ws/2,y+.03,f),ws,h-2*f,[],wood,.03,wt,True,.16)
            else: z=np.linspace(f,h-f,max(3,int((h-2*f)/.075)+1)); zz=np.repeat(z,2)[1:-1]; yy=y+.03+.008*np.tile([0,1],len(zz)//2+1)[:len(zz)]; skin(o,np.stack([np.stack([np.full(len(zz),xx),yy,zz],-1) for xx in (a,a+ws)],1),'iron',crease=10,smooth=False,tint=(5.,5.,4.8),size=(.2,1.4))
    elif kind=='shop':      # open front: counter, shelves with boxes and bags, warm light inside
        D=1.9; room(D,(.42,.34,.24)); block(o,(.15,.35,0),(w-.15,.95,.82),wood,.008,tint=(.9,.85,.8)); block(o,(.10,.30,.82),(w-.10,1.0,.86),'wood_hinoki',.006,tint=(.85,.78,.65)); C=((.75,.12,.08),(.85,.80,.68),(.16,.24,.14),(.82,.55,.15),(.20,.10,.07),(.9,.88,.84),(.55,.30,.35))
        for z in (.86,1.30,1.72):
            y0=(.45 if z<1 else D-.42); 
            if z>1: block(o,(.1,D-.45,z-.03),(w-.1,D-.03,z),'wood_hinoki',.004,tint=(.7,.6,.5))
            x=.22
            while x<w-.35:
                bw,bh,bd=R.uniform(.09,.24),R.uniform(.05,.20 if z<1 else .30),R.uniform(.14,.28); c=C[int(R.integers(len(C)))]; block(o,(x,y0,z+.001),(x+bw,y0+bd,z+bh),'paper',.004,1,tint=A(*c)*1.05,size=(0,0)); x+=bw+R.uniform(.01,.05)
        for x in np.linspace(.6,w-.6,max(1,int(w/1.3))): lathe(o,[(.05,0),(.085,.03),(.10,.09),(.085,.15),(.05,.18)],'paper',at=(x,.75,h-.42),n=18,tint=(1,.80,.52),glow=2.2)
    elif kind=='none': room(.6)
    m.join(o,M@move(x0,0,z0))
def noren(m,M,item,w,h,seed=0,fold=.02):
    """shop curtain on a pole: three printed panels, each with soft folds"""
    u=SG[item]['uv']; R=RNG(seed); o=Mesh(); tube(o,[(-w/2-.12,0,0),(w/2+.12,0,0)],.013,'bamboo',n=12,tint=(1.1,.95,.75))
    for i in range(3):
        a,b=-w/2+w*i/3+.006,-w/2+w*(i+1)/3-.006; x=np.linspace(a,b,15); z=np.linspace(-h,0,8); X,Z=np.meshgrid(x,z); p=R.uniform(0,6.28,2); k=(-Z/h)**.8; Y=np.sin((X-a)*17+p[0])*fold*k+np.sin((X-a)*9+p[1]+Z*2)*fold*.8*k-.016+.03*k*math.sin(p[0]); U=np.stack([u[0]+(u[2]-u[0])*(X+w/2)/w,u[3]+(u[3]-u[1])*Z/h],-1); P=np.stack([X,Y,Z],-1); skin(o,P,'approach',uv=U,bucket='sign'); P2=P[:,::-1]+A(0,.002,0); skin(o,P2,'approach',uv=U[:,::-1],bucket='sign',tint=(.75,.75,.75))
    m.join(o,M)
def awning(m,M,w,out=1.1,drop=.38,val=.20,tint=(.95,.88,.70),mat='cloth_white'):
    """cloth blind over the shop front, scalloped edge, thin steel arms"""
    o=Mesh(); x=np.linspace(-w/2,w/2,int(w/.12)+1); t=np.linspace(0,1,7); X,T=np.meshgrid(x,t); P=np.stack([X,-out*(1-T),-drop*(1-T)-.035*np.sin(np.pi*T)*(1+.25*np.cos(X*2*np.pi/.9))],-1); skin(o,P,mat,tint=tint); skin(o,P[:,::-1]-A(0,0,.004),mat,tint=A(*tint)*.8); s=np.abs(np.sin(x*np.pi/.24)); V=np.stack([np.stack([x,0*x-out-.004,-drop-val*(.72+.28*s)],-1),np.stack([x,0*x-out-.002,0*x-drop-.0],-1)]); skin(o,V,mat,tint=A(*tint)*.97); skin(o,V[:,::-1]+A(0,.004,0),mat,tint=A(*tint)*.8)
    for e in np.linspace(-w/2+.05,w/2-.05,max(2,int(w/1.6)+1)): tube(o,[(e,0,-.45),(e,-out,-drop-.01)],.011,'iron',n=8,tint=(1.5,1.5,1.5))
    tube(o,[(-w/2,-out,-drop-.005),(w/2,-out,-drop-.005)],.013,'iron',n=8,tint=(1.5,1.5,1.5)); m.join(o,M)
def meter(m,M):
    o=Mesh(); block(o,(-.11,-.012,-.17),(.11,0,.17),'wood_old',.003); block(o,(-.085,-.10,-.13),(.085,-.012,.12),'plaster',.012,tint=(.75,.76,.74)); lathe(o,[(.066,0),(.066,.035),(.055,.05),(0,.053)],'sumi',n=24,M=upright((0,-.10,.02)),tint=(1.5,1.6,1.6)); tube(o,[(0,-.05,.12),(0,-.05,.42),(.0,-.02,.50)],.016,'plaster',n=10,tint=(.7,.7,.68)); m.join(o,M)
def cooler(m,M):
    """outdoor part of an air conditioner with its pipe cover"""
    o=Mesh(); block(o,(-.40,-.33,.06),(.40,-.05,.62),'plaster',.014,tint=(.84,.83,.78),size=(.3,2.)); lathe(o,[(.215,0),(.215,.012),(.205,.016),(.20,.004),(.05,.006),(0,.007)],'plaster',n=32,M=upright((-.10,-.33,.34)),tint=(.45,.45,.44)); [tube(o,[(-.10+r*math.cos(t),-.348,.34+r*math.sin(t)) for t in np.linspace(0,2*np.pi,25)],.003,'plaster',n=5,ends=False,tint=(.7,.7,.66)) for r in np.linspace(.05,.20,6)]; [block(o,(x-.05,-.36,0),(x+.05,-.02,.06),'concrete_old',.006,tint=(.5,.5,.5)) for x in (-.28,.28)]; block(o,(.30,-.05,.50),(.37,-.0,2.3),'plaster',.008,tint=(.80,.78,.72)); m.join(o,M)
def frame_wall(m,M,W,H,bays,seed=0,post=.12,base=.22,mat='plaster',tint=(1,1,1),wood='wood_dark',wt=WD,low=None,q=1.,top=.16,skirt=1.7):
    """timber wall: posts, sill, plate, filled fields. bays=[(width share, [(kind, x0, z0, x1, z1 in shares of the field)], low?)]. M: middle of the foot, front -y"""
    tot=sum(b[0] for b in bays); x=-W/2; o=Mesh(); xs=[x]
    for i,b in enumerate(bays):
        w=W*b[0]/tot; c=x+w/2; holes=[]; iw=w-post; ih=H-base-top
        for k,(kind,a0,b0,a1,b1) in enumerate(b[1]): r=(-iw/2+iw*a0,ih*b0,-iw/2+iw*a1,ih*b1); holes.append(r); opening(o,move(c,.02,base),*r,kind,seed*31+i*7+k,wood=wood,wt=wt,q=q)
        lo=b[2] if len(b)>2 else low; full=any(r[3]-r[1]>ih*.97 and r[2]-r[0]>iw*.97 for r in holes)
        if not full:
            if lo: infill(o,move(c,.02,base),iw,ih*lo,[h for h in holes],'wood_dark' if wood!='wood_old' else wood,.05,A(*wt)*1.05,True,.22,q); infill(o,move(c,.025,base+ih*lo),iw,ih*(1-lo),[(h[0],h[1]-ih*lo,h[2],h[3]-ih*lo) for h in holes],mat,.05,tint); block(o,(c-iw/2,-.005,base+ih*lo-.04),(c+iw/2,.05,base+ih*lo+.03),wood,.005,tint=wt)
            else: infill(o,move(c,.025,base),iw,ih,holes,mat,.05,tint)
        x+=w; xs.append(x)
    for x in xs: block(o,(x-post/2,-.012,base-.02),(x+post/2,.11,H),wood,.006,tint=wt)
    block(o,(-W/2-post/2,-.02,base-.02),(W/2+post/2,.12,base+.11),wood,.006,tint=wt); block(o,(-W/2-post/2,-.02,H-top),(W/2+post/2,.13,H),wood,.006,tint=wt); block(o,(-W/2-post/2-.02,-.035,-skirt),(W/2+post/2+.02,.14,base-.02),'concrete_old',.012,tint=(.72,.70,.66),size=(1.6,2.)); m.join(o,M)
def sides(W,D): return (place((0,-D/2,0)),place((W/2,0,0),math.pi/2),place((0,D/2,0),math.pi),place((-W/2,0,0),-math.pi/2))      # front, right, back, left
def gable_field(m,W,D,z,pitch,mat='plaster',wood='wood_dark',wt=WD,tint=(1,1,1),struts=True):
    for e in (-1,1):
        M=frame((e*(W/2-.025),0,z),(0,e,0),(0,0,1),(e,0,0)); h=pitch*D/2; plate(m,Polygon([(-D/2,0),(D/2,0),(0,h)]),.02,mat,.002,1,M,tint=tint)
        if struts:
            for x in (-D/4,0,D/4): hh=h*(1-abs(x)/(D/2)); b=Mesh(); block(b,(x-.05,0,0),(x+.05,hh,.05),wood,.005,tint=wt); m.join(b,M)
            b=Mesh(); block(b,(-D/4-.05,h*.5-.05,0),(D/4+.05,h*.5+.05,.055),wood,.005,tint=wt); m.join(b,M)
def storehouse():
    """white walls in a dark frame on a stone plinth; window bay with its own little roof in the gable that looks at the gate"""
    m=Mesh(); W,D,H=5.2,4.5,2.92; BL=(.30,.26,.24); k=dict(wt=BL,tint=(1.06,1.06,1.05),post=.15,base=.10,top=.17); S=sides(W,D); f=lambda s,b,seed: frame_wall(m,S[s],W if s%2==0 else D,H,b,seed,**k); rail=lambda M,w,z:[block(q:=Mesh(),(-w/2,-.014,z),(w/2,.06,z+.11),'wood_dark',.005,tint=BL),m.join(q,M)]
    f(0,[(1,[]),(1,[]),(1,[('lattice',.25,.55,.75,.86)])],1); f(1,[(1,[('board',.1,.0,.9,.78)]),(1,[]),(1,[('lattice',.2,.5,.8,.8)])],2); f(2,[(1,[]),(1,[]),(1,[])],3); f(3,[(1.25,[]),(1.,[('none',.05,.35,.95,.80)]),(.65,[])],4)
    for s,w in ((0,W),(1,D),(2,W),(3,D)): rail(S[s],w,.62); rail(S[s],w,2.36)
    gable_field(m,W,D,H,.43,wt=BL,tint=(1.06,1.06,1.05)); gable(m,W,D,H,.43,.72,.95,7,1.,tint=(.92,.94,.97),wt=BL,drop=-.0,pipes=((1,-1),(-1,1)))
    M=S[3]@move(.12,-.02,0); o=Mesh()      # the bay
    block(o,(-.86,-.52,.98),(.86,.02,1.05),'wood_dark',.006,tint=BL); block(o,(-.86,-.52,2.12),(.86,.02,2.20),'wood_dark',.006,tint=BL); [block(o,(x-.045,-.52,1.05),(x+.045,-.43,2.12),'wood_dark',.005,tint=BL) for x in (-.815,0,.815)]; s=Mesh(); block(s,(-.014,-.50,1.05),(.014,-.47,2.12),'wood_dark',.003,tint=BL); many(o,s,[move(x,0,0) for x in np.linspace(-.77,.77,27)]); [o.quad('solid',p,'wood_dark',tint=(.12,.11,.1)) for p in ([(-.8,-.42,1.05),(.8,-.42,1.05),(.8,-.42,2.12),(-.8,-.42,2.12)],)]; [infill(o,place((e*.84,-.24,1.05),e*math.pi/2),.46,1.07,[],'wood_dark',.03,BL,True,.15) for e in (-1,1)]; [sweep(o,sec(.07,.09,.005),[(x,.0,.62),(x,-.46,.90)],(0,0,1),'wood_dark',tint=BL) for x in (-.7,.7)]; m.join(o,M); hood(m,M@move(0,0,2.44),2.05,.66,3,tint=(.92,.94,.97))
    return m
def garden_wall(L=3.6,seed=0,H=1.95,low=.92,stone=0.):
    """white wall with dark boards below and a cap of tiles, L long, front -y; stone = height of a granite foot"""
    m=Mesh(); t=.15; BL=(.34,.30,.27)
    for s in (-1,1):
        M=place((0,s*t,0),0 if s<0 else math.pi); 
        if stone: q=Mesh(); ashlar(q,wallframe((-L/2,-.05,-.3),(1,0)),L,stone+.3,seed+s,mat='granite_pave',course=(.30,.36),length=(.55,.65),joint=.006,round_=.005,bump=.002,tint=(.95,1.12),green=.15); m.join(q,M); block(q:=Mesh(),(-L/2,-.06,stone),(L/2,.05,stone+.03),'granite_pave',.006); m.join(q,M)
        infill(m,M@move(0,0,stone if stone else low),L,H-(stone or low),[],'plaster',.03,(1.04,1.04,1.02))
        if not stone: infill(m,M@move(0,-.012,.12),L,low-.12,[],'wood_dark',.03,BL,True,.21); q=Mesh(); block(q,(-L/2,-.035,low-.02),(L/2,.02,low+.06),'wood_dark',.005,tint=BL); block(q,(-L/2,-.05,-.3),(L/2,.03,.13),'granite_old',.012,tint=(.8,.8,.78),size=(1.8,2.)); [block(q,(x-.055,-.032,.12),(x+.055,.02,H-.04),'wood_dark',.005,tint=BL) for x in np.arange(-L/2,L/2-.01,1.8)+.055]; m.join(q,M)
        a=math.radians(25); w=.42; M2=frame((-L/2 if s<0 else L/2,s*w,H+.03),(1 if s<0 else -1,0,0),(0,-s*math.cos(a),math.sin(a)),(0,s*math.sin(a),math.cos(a))); tiles(m,M2,L,w/math.cos(a)-.02,seed+s*3+9,l=.22,tint=(.95,.97,1.)); q=Mesh(); block(q,(-L/2,-w+.05,H-.045),(L/2,-t+.03,H+.0),'wood_dark',.005,tint=BL); m.join(q,place((0,0,0),0 if s<0 else math.pi))
    ridge(m,(-L/2,0,H+.20),(L/2,0,H+.20),seed,2,.12,tint=(.95,.97,1.),end=False,capr=.07); return m
def base_south():
    """stone base of the storehouse and the garden behind it, front frame: rough stones, corner of long dressed blocks"""
    m=Mesh(); B=lambda z:z-BASE; x0,y0=15.72,-17.15; top=39.93
    rubble(m,wallframe((x0,y0+.3,B(37.30)),(1,0)) if False else frame((x0,y0,B(37.2)),(1,0,0),(0,0,1),(0,-1,0)),8.6,2.72,.50,5,tint=(.95,1.45),x0=.55,puff=.045,flat=1.35,green=.25); rubble(m,frame((x0+8.6,y0,B(37.0)),(1,0,0),(0,0,1),(0,-1,0)),17.,2.92,.75,6,tint=(.85,1.3),puff=.05,nb=16,rings=(0.,.6,.94,1.,1.))
    L=14.3; zg=lambda s:gz(y0+s,-x0+.3)-BASE-.35; M=frame((x0,y0+L,0),(0,-1,0),(0,0,1),(-1,0,0)); rubble(m,M@move(0,B(37.2),0),L,2.72,.46,7,tint=(.62,1.05),puff=.055,flat=1.3,green=.55)
    for i in range(7):      # corner stones, long and short by turns
        h=2.72/7; a,b=(.95,.52) if i%2 else (.52,.95); q=Mesh(); block(q,(x0-.05,y0-.05,B(37.2)+i*h+.004),(x0+a,y0+b,B(37.2)+(i+1)*h-.004),'granite_old',.03,3,tint=(1.25+.1*(i%3),)*3,size=(.8,1.6)); m.join(q)
    for y in (0,): kw=dict(tint=(1.05,1.25)); coping(m,frame((x0-.03,y0,B(top)-.13),(1,0,0),(0,0,1),(0,-1,0)),25.5,8,w=.40,t=.13,**kw); coping(m,M@move(0,B(top)-.13,0),L-.40,9,w=.40,t=.13,**kw)
    x=np.linspace(x0+.3,x0+25,30); y=np.linspace(y0+.3,y0+L+1.5,16); drape(m,lambda X,Y:np.maximum(B(top)-.03,0)+0*X,x,y,'gravel_brown'); return m
