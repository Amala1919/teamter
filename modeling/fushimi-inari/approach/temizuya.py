"""The basin house: four red posts, gabled copper roof with curved slopes, basin with ladles -> geo/approach/temizuya. Own frame: middle of the plan on the floor, front -y, ridge along x"""
from common import *
RED,GILT='shu_new','gold'; XE,YE=3.95,3.35; XP,YP=2.17,1.95; ZE=3.08; RISE=1.62      # half eaves, posts, upper edge of the roof at the eave, rise to the ridge
def lift(x): return .065*np.clip((np.abs(x)-1.2)/(XE-1.2),0,1)**2.6
def zr(x,y):
    """upper face of the roof"""
    t=1-np.clip(np.abs(y)/YE,0,1); return ZE+RISE*(.60*t+.40*t**2.1)+lift(x)*(1-.55*t)-.085*np.clip((np.abs(x)-(XE-.42))/.42,0,1)**2.2
def sec(w,h,b=.005,y0=0.): a=w/2; return [(-a+b,y0),(a-b,y0),(a,y0+b),(a,y0+h-b),(a-b,y0+h),(-a+b,y0+h),(-a,y0+h-b),(-a,y0+b)]
TN=[(1,1,1),(.95,.95,.95),(1.04,1.03,1.02),(.98,.97,.97),(.92,.92,.93),(1.02,1.02,1.03)]; _i=[0]
def tn(): _i[0]+=1; return TN[(_i[0]*7+_i[0]//5)%6]
def bar(m,p,q,w,h,mat=RED,up=(0,0,1),b=.005,**k): k.setdefault('tint',tn()); sweep(m,sec(w,h,b),[p,q],up,mat,**k)
def sheets(m,s,seed):
    """one slope of copper sheets in rows, each row laps over the one below; s=-1 front, 1 back"""
    R=RNG(seed); nr=17; ys=np.linspace(YE,.14,nr+1); q=Mesh()
    for i in range(nr):
        y0,y1=ys[i],ys[i+1]-.012; n=9; c=np.linspace(-XE,XE,n+1); c=np.r_[-XE,c[1:-1]+(XE/n if i%2 else 0)+R.normal(0,.006,n-1),XE]
        for a,b in zip(c[:-1],c[1:]):
            if b-a<.05: continue
            nx=max(3,int((b-a)/.13)); x=np.linspace(a+.0012,b-.0012,nx+1); v=np.linspace(0,1,4); dz=R.normal(0,.0012); wv=R.uniform(0,6.28,2); P=np.zeros((5,nx+1,3)); lap=.0075
            for j,t in enumerate(v): y=y0+(y1-y0)*t; P[j+1]=np.stack([x,np.full(nx+1,s*y),zr(x,y)+lap*(1-t)+.002+dz*(1-t)+.0011*np.sin(x*9+wv[0])*np.sin(t*3+wv[1])],-1)
            P[0]=P[1]-(0,0,.0085); P[0,:,1]-=s*.001; tone=R.uniform(.90,1.10)*(1+R.normal(0,.02,3)); tint=A(1.92,1.72,1.50)*tone*(1+.10*(i/nr-.5)); skin(q,P[:,::-1] if s>0 else P,'copper_green',tint=tint,size=(.6,1.3))
    m.join(q)
def roof(m):
    for s in (-1,1): sheets(m,s,5+s)
    ys=np.linspace(-YE,YE,41); xs=np.linspace(-XE,XE,33); DK=(.34,.40,.38)
    eave=[(0,0),(.012,-.022),(.004,-.10),(-.03,-.115),(-.035,-.17),(-.30,-.19),(-.30,0)][::-1]; red=[(-.05,-.17),(-.055,-.245),(-.09,-.25),(-.16,-.262),(-.16,-.17)][::-1]
    for s in (-1,1):      # thick edge of the eaves: dark copper over red boards
        p=np.stack([xs,np.full(33,s*YE),zr(xs,YE)+.004],-1); p=p if s<0 else p[::-1]; sweep(m,eave,p,(0,0,1),'copper_green',tint=DK,caps=True,size=(.5,1.5)); sweep(m,red,p,(0,0,1),RED,caps=True)
        yv=ys[(np.abs(ys)>.40)|(np.abs(ys)<1e-9)]; nv=len(yv); v=np.stack([np.full(nv,s*XE),yv,zr(np.full(nv,s*XE),yv)+.004],-1); v=v if s>0 else v[::-1]; nn=np.gradient(v,axis=0); ic=nv//2; ct=math.hypot(1,(v[ic,2]-v[ic+1,2])/abs(v[ic+1,1])); sc=np.ones((nv,2)); sc[ic,1]=ct      
        u=unit(np.cross(A(s,0,0)[None],nn)*(1 if s<0 else 1)); u=u*np.sign(u[:,2:]); sweep(m,eave,v,u,'copper_green',scale=sc,tint=DK,caps=True,size=(.5,1.5)); sweep(m,red,v,u,RED,scale=sc,caps=True)
        # bargeboard below the edge, white line, gilt shoes
        w=v.copy(); w[:,0]=s*(XE-.26); w-=u*.262*sc[:,1:]; board=lambda a,b,t,top=0.:[(-t/2,-b),(t/2,-b),(t/2,-a),(-t/2,-a)]
        k=np.abs(w[:,1])<YE-.06; w=w[k]; uu=u[k]; sw=sc[k]; sweep(m,board(.05,.31,.05),w,uu,RED,scale=sw,crease=10); sweep(m,board(0,.055,.07),w,uu,'plaster',scale=sw,crease=10,tint=(.95,.95,.92)); sweep(m,board(.298,.318,.062),w,uu,'sumi',scale=sw,crease=10)
        n=len(w); g=lambda a,b,c0=.045,c1=.325,t=.060:sweep(m,board(c0,c1,t),w[a:b],uu[a:b],GILT,scale=sw[a:b],crease=10)
        g(0,4); g(n-4,n); g(n//2-1,n//2+2); g(9,12); g(n-12,n-9)
        zt=float(zr(s*XE,0))-.262-.30; pend=unary_union([Point(0,-.16).buffer(.15,16),Point(-.13,-.06).buffer(.10,12),Point(.13,-.06).buffer(.10,12),Polygon([(-.05,-.28),(.05,-.28),(0,-.42)]),rect(-.10,-.10,.10,.10)]).difference(unary_union([Point(-.08,-.19).buffer(.032,8),Point(.08,-.19).buffer(.032,8),Point(0,-.28).buffer(.026,8)])); M=frame((s*(XE-.222),0,zt),(0,s,0),(0,0,1),(s,0,0)); plate(m,pend,.045,RED,.006,2,M); plate(m,pend.buffer(.014).difference(pend.buffer(-.012)),.052,GILT,.003,1,M); lathe(m,[(.05,0),(.045,.012),(.02,.02),(0,.024)],GILT,M=M@move(0,-.10,.052),n=18)
        for y0 in (-1.72,1.72):      # small pendants over the purlins
            z0=float(zr(s*XE,y0))-.262-.28; pz=unary_union([Point(0,-.07).buffer(.085,12),Polygon([(-.06,-.10),(.06,-.10),(0,-.22)]),rect(-.07,-.06,.07,.06)]); plate(m,pz,.04,RED,.005,2,frame((s*(XE-.222),y0,z0),(0,s,0),(0,0,1),(s,0,0))); plate(m,pz.buffer(.010).difference(pz.buffer(-.009)),.046,GILT,.003,1,frame((s*(XE-.222),y0,z0),(0,s,0),(0,0,1),(s,0,0)))
    # ridge: copper box on a wider foot, end plates with a scroll
    zt=float(zr(0,0)); L=XE-.02; xr=np.linspace(-L,L,21); rl=lambda x:.035*(np.abs(x)/L)**2.6; line=lambda z:np.stack([xr,0*xr,zt-.06+z+rl(xr)],-1)
    for w,h,z,t in ((.56,.10,0.,(.95,.95,.9)),(.34,.07,.098,(.55,.6,.56)),(.40,.05,.166,(1.1,1.1,1.)),(.32,.09,.214,(.62,.66,.62)),(.42,.055,.302,(1.3,1.2,1.05))): sweep(m,sec(w,h,.010),line(z),(0,0,1),'copper_green',tint=t,size=(.6,1.2))
    for x in np.linspace(-L+.5,L-.5,8): sweep(m,sec(.026,.10,.004),[(x-.0,-.165,zt-.06+.255+rl(x)),(x,.165,zt-.06+.255+rl(x))],(0,0,1),'copper_green',tint=(.9,.95,.9))
    for s in (-1,1):
        P=Polygon([(-.34,-.06),(.34,-.06),(.38,.02),(.33,.09),(.27,.10),(.28,.20),(.34,.27),(.31,.36),(.24,.37),(.25,.46),(.13,.52),(0,.50),(-.13,.52),(-.25,.46),(-.24,.37),(-.31,.36),(-.34,.27),(-.28,.20),(-.27,.10),(-.33,.09),(-.38,.02)]).buffer(.012).buffer(-.012); M=frame((s*(L-.02),0,zt-.06+.09),(0,s,0),(0,0,1),(s,0,0)); plate(m,P,.10,'copper_green',.010,2,M,tint=(.75,.82,.78)); lathe(m,[(.105,0),(.10,.018),(.075,.02),(.07,.012),(0,.012)],'copper_green',M=M@move(0,.24,.10),n=24,tint=(.95,1,.95)); 
        for y in (-.15,0,.15): tube(m,[(s*(L+.16),y,zt+.33+rl(L)+.05*(y==0)),(s*(L-.34),y,zt+.33+rl(L)-.01+.05*(y==0))],.052,'copper_green',n=20,tint=(.85,.92,.88))
ZK=float(zr(0,YP))-.445-.215      # underside of the purlins
def arm(m,o,d,l,h,w=.145):
    """boat-shaped bracket arm, lower corners rounded off"""
    d=A(*d); g=Polygon([(-l,h),(l,h),(l,h*.55)]+[(l-l*.42*(1-math.cos(a)),h*.55*(1-math.sin(a))) for a in np.linspace(0,math.pi/2,7)]+[(-l+l*.42*(1-math.cos(a)),h*.55*(1-math.sin(a))) for a in np.linspace(math.pi/2,0,7)]+[(-l,h*.55)]); n=np.cross(d,A(0,0,1)); plate(m,g,w,RED,.006,2,frame(A(*o)-n*w/2,d,A(0,0,1),n),tint=tn())
def frame_work(m):
    for x in (-XP,XP):
        for y in (-YP,YP):
            lathe(m,[(.215,.02),(.215,1.2),(.212,1.9),(.205,2.25),(.188,2.36),(0,2.36)],RED,at=(x,y,0),n=48,tint=tn()); lathe(m,[(.222,.0),(.222,.30),(.219,.304),(.216,.304)],'sumi',at=(x,y,0),n=48); lathe(m,[(.34,-.06),(.34,.012),(.33,.022),(.24,.030),(0,.030)],'granite_smooth',at=(x,y,-.01),n=40,size=(.7,1.3))
            lathe(m,[(.226,1.62),(.226,1.635),(.222,1.64)],GILT,at=(x,y,0),n=40) if False else None
            lathe(m,[(.15*1.414*.72,2.345),(.155*1.414,2.40),(.155*1.414,2.50),(0,2.50)],RED,M=place((x,y,0),math.pi/4),n=4,crease=10,tint=tn()); arm(m,(x,y,2.50),(1,0,0),.50,.17); arm(m,(x,y,2.50),(0,1,0),.42,.17); arm(m,(x,y,2.67),(1,0,0),.86,ZK-2.67); [block(m,(x+e*.40-.085,y-.085,2.655),(x+e*.40+.085,y+.085,2.685),RED,.008,tint=tn()) for e in (-1,1)]      # capital, two arms
    for s in (-1,1):
        bar(m,(-XP-.52,s*YP,2.06),(XP+.52,s*YP,2.06),.13,.26); bar(m,(-XP+.1,s*YP,2.322),(XP-.1,s*YP,2.322),.20,.085); bar(m,(s*XP,-YP-.48,2.03),(s*XP,YP+.48,2.03),.13,.22)      # tie beams through the heads of the posts, noses in gilt shoes
        for e in (-1,1):
            bar(m,(e*(XP+.42),s*YP,2.056),(e*(XP+.525),s*YP,2.056),.138,.268,GILT,tint=(1,1,1)); bar(m,(s*XP,e*(YP+.38),2.026),(s*XP,e*(YP+.485),2.026),.138,.228,GILT,tint=(1,1,1))
        bar(m,(-XE+.30,s*YP,ZK),(XE-.30,s*YP,ZK),.18,.212); [bar(m,(e*(XE-.42),s*YP,ZK-.004),(e*(XE-.295),s*YP,ZK-.004),.188,.220,GILT,tint=(1,1,1)) for e in (-1,1)]
        x=np.linspace(-1,1,17); pts=np.stack([np.full(17,s*XP),x*(YP+.1),2.68+.11*(1-x*x)],-1); sweep(m,sec(.17,.27,.01),pts,(0,0,1),RED,tint=tn())      # bowed beam across
        for y in (-.9,0,.9) : zb=2.68+.27+.11*(1-(y/(YP+.1))**2); zt=float(zr(s*XP,y))-.60; lathe(m,[(.07,zb-.01),(.105,zb+(zt-zb)*.35),(.085,zt-.05),(.085,zt)],RED,at=(s*XP,y,0),n=24) if y==0 else None; block(m,(s*XP-.11,y-.11,zt-.07),(s*XP+.11,y+.11,zt),RED,.01) if y==0 else None
        fl=Polygon([(-.55,0),(-.40,.0),(-.30,.10),(-.16,.16),(0,.17),(.16,.16),(.30,.10),(.40,0),(.55,0),(.50,.07),(.36,.10),(.27,.22),(.15,.29),(0,.31),(-.15,.29),(-.27,.22),(-.36,.10),(-.50,.07)]).buffer(.01).buffer(-.01)      # frog-leg strut with painted filling, in front and behind
        fill=Polygon([(-.36,0),(-.28,.10),(-.15,.155),(0,.165),(.15,.155),(.28,.10),(.36,0)]); M=frame((0,s*(YP+.05*1),2.408),(-s,0,0),(0,0,1),(0,s,0)); k=(ZK-2.408)/.31; Mk=M@np.diag([1.12,k,1,1]); plate(m,fl,.05,'green',.006,2,Mk@move(0,0,-.02)); plate(m,fl.buffer(.008).difference(fl.buffer(-.012)),.05,GILT,.002,1,Mk@move(0,0,-.016)); plate(m,fill,.02,'plaster',.003,1,Mk@move(0,0,-.03),tint=(.55,.72,.95)); [plate(m,Point(a,b).buffer(r,10),.02,c,.005,2,Mk@move(0,0,-.018),tint=t) for a,b,r,c,t in ((0,.075,.055,'plaster',(1,1,1)),(-.13,.055,.04,RED,(1,1,1)),(.13,.055,.04,RED,(1,1,1)),(-.22,.035,.028,GILT,(1,1,1)),(.22,.035,.028,GILT,(1,1,1)),(0,.075,.022,GILT,(1,1,1)))]
    bar(m,(-XE+.30,0,float(zr(0,0))-.60),(XE-.30,0,float(zr(0,0))-.60),.18,.20)      # ridge purlin
    n=35; X=np.linspace(-XE+.37,XE-.37,n)
    for s in (-1,1):      # two rows of rafters, gilt tips, white boards above
        for x in X:
            dz=lambda y:float(zr(x,y)); ya,yb,yc=YE-.72,YE-.16,1.0; z1,z0=dz(ya)-.445,dz(0)-.44; ym=YP; zm=dz(ym)-.445
            sweep(m,sec(.070,.085,.004),[(x,s*.02,z0),(x,s*1.0,dz(1.)-.45),(x,s*ym,zm),(x,s*ya,z1)],(0,0,1),RED,tint=tn()); bar(m,(x,s*(ya-.05),z1-.003),(x,s*(ya+.006),z1-.003),.077,.093,GILT,tint=(1,1,1))
            bar(m,(x,s*(ya-.55),dz(ya-.55)-.338),(x,s*yb,dz(yb)-.345),.062,.075); bar(m,(x,s*(yb-.05),dz(yb)-.348),(x,s*(yb+.006),dz(yb)-.349),.068,.082,GILT,tint=(1,1,1))
        for (y0,y1),off,t in (((.02,ya+.03),-.352,(1,1,1)),((ya-.5,yb+.05),-.284,(1,1,1))):
            yy=np.linspace(y0,y1,12); xx=np.linspace(-XE+.30,XE-.30,20); XX,YY=np.meshgrid(xx,yy); P=np.stack([XX,s*YY,zr(XX,YY)+off+(.018 if y0>1 else 0)],-1); skin(m,P if s>0 else P[:,::-1],'plaster',flip=s>0 if False else False,tint=(.97,.96,.93)) if False else None
            N=unit(np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0))); f=N[...,2].mean()>0; skin(m,P[:,::-1] if f else P,'plaster',tint=(.97,.96,.93))
        y=YE-.72; bar(m,(-XE+.30,s*(y-.02),float(zr(0,y))-.358),(XE-.30,s*(y-.02),float(zr(0,y))-.358),.07,.05)      # lath over the lower row
def ladle(m,M,R):
    q=Mesh(); lathe(q,[(.027,0),(.029,.004),(.029,.058),(.0255,.060),(.0245,.010),(0,.008)],'bamboo',n=18,tint=(1.5,1.25,.95)); tube(q,[(.020,0,.034),(.20,0,.040),(.385,0,.046)],[.0062,.0060,.0055],'bamboo',n=8,tint=(1.45,1.2,.9)); m.join(q,M)
def basin(m,q=1.):
    R=RNG(4); L,D,H=3.5,1.10,.74; w=.13
    for a,b in (((-L/2,-D/2),(L/2,-D/2+w)),((-L/2,D/2-w),(L/2,D/2)),((-L/2,-D/2+w-.002),(-L/2+w,D/2-w+.002)),((L/2-w,-D/2+w-.002),(L/2,D/2-w+.002))): block(m,(*a,0),(*b,H),'granite_old',.016,3,size=(1.6,2.2),tint=(.80,.78,.72))
    m.add('solid',[(-L/2+w,-D/2+w,H-.07),(L/2-w,-D/2+w,H-.07),(L/2-w,D/2-w,H-.07),(-L/2+w,D/2-w,H-.07)],[(0,1,2),(0,2,3)],[(0,0),(L,0),(L,D),(0,D)],'sumi',nrm=(0,0,1),tint=(.8,1.,.95),size=(0,0)); block(m,(-L/2-.10,-D/2-.10,-.02),(L/2+.10,D/2+.10,.07),'granite_old',.014,size=(2.,2.),tint=(.72,.70,.64))
    for y in (-D/2+.06,D/2-.06): tube(m,[(x,y+.003*math.sin(x*3),H+.030) for x in np.linspace(-L/2-.16,L/2+.16,9)],.026,'bamboo',n=18,tint=(1.25,1.05,.8))
    for y in (-.14,.14): tube(m,[(x,y,H+.072) for x in np.linspace(-L/2+.1,L/2-.1,7)],.018,'bamboo',n=14,tint=(1.3,1.1,.8))
    for x in np.linspace(-L/2+.16,L/2-.16,9): tube(m,[(x,-D/2+.0,H+.069),(x,D/2-.0,H+.069)],.014,'bamboo',n=12,tint=(1.3,1.1,.8)); [tube(m,[(x+d,y-.03,H+.03),(x+d,y-.03,H+.088),(x+d,y+.03,H+.088),(x+d,y+.03,H+.03)],.0028,'rope',n=6,tint=(.5,.45,.4)) for y in (-D/2+.06,D/2-.06) for d in (-.006,.006)]
    for s in (-1,1):
        for i,x in enumerate(np.linspace(-L/2+.34,L/2-.34,8)): ladle(m,place((x+R.normal(0,.015),s*(.10+R.normal(0,.008)),H+.092),math.radians(-90*-s+R.normal(0,4)))@turn('y',1.5)@turn('x',R.choice([0,180],p=[.35,.65])+R.normal(0,4))@move(0,0,0),R)
    x=L/2-.05; tube(m,[(x+.34,0,-.05),(x+.34,0,H+.52)],.034,'bamboo',n=20,tint=(1.05,.95,.7)); tube(m,[(x+.38,0,H+.44),(x+.1,0,H+.39),(x-.30,0,H+.33)],.024,'bamboo',n=18,tint=(1.1,1.,.75))      # spout
def shide(m,M,s=1.):
    """folded paper lightning"""
    q=Mesh(); z=0.; x=0.
    for i in range(4):
        w,h=.055*s,.085*s; a=math.radians((18,-22,20,-16)[i]); c,si=math.cos(a),math.sin(a); P=[(x-w/2*c,-w/2*si,z-h),(x+w/2*c,w/2*si,z-h*1.18),(x+w/2*c,w/2*si,z-h*.18),(x-w/2*c,-w/2*si,z)]; q.quad('solid',P,'paper'); q.quad('solid',[P[1],P[0],P[3],P[2]],'paper'); z-=h*.86; x+=w*.62*(1 if i%2==0 else 1)
    m.join(q,M)
def rope(m,p,q,r,sag,n=24,tails=0,seed=0,tint=(1.1,1.05,.9)):
    """two-strand straw rope with hanging ends of straw"""
    p,q=A(*p),A(*q); t=np.linspace(0,1,n); c=p+(q-p)*t[:,None]-A(0,0,1)*(4*sag*t*(1-t))[:,None]; L=np.linalg.norm(q-p); d=unit(q-p); s=np.cross(d,A(0,0,1)); 
    for k in (0,1): ph=t*L/(r*9)*2*np.pi+k*np.pi; tube(m,c+(s*np.cos(ph)[:,None]+A(0,0,1)*np.sin(ph)[:,None])*r*.5,r*.62,'rope',n=8,tint=tint)
    R=RNG(seed)
    for u in np.linspace(.06,.94,tails) if tails else []:
        o=p+(q-p)*u-A(0,0,1)*4*sag*u*(1-u)
        for _ in range(5): e=A(R.normal(0,.014),R.normal(0,.014),-R.uniform(.16,.27)); tube(m,[o,o+e*.5+A(R.normal(0,.004),0,0),o+e],.0016,'rope',n=4,ends=False,tint=(1.2,1.1,.85))
def cloth(m,M,w=.33,h=.52,seed=0,tint=(1,1,1),mat='cloth_white'):
    """hand cloth over a pole: hangs down in front and behind"""
    R=RNG(seed); x=np.linspace(-w/2,w/2,13); t=np.r_[np.linspace(-h,-.02,9),np.linspace(0,np.pi,7)[1:-1]*.0-0,np.linspace(.02,h*.92,9)]; a=R.uniform(0,6.28,3); P=[]
    for i,v in enumerate(np.r_[np.linspace(1,.05,9),[0,0,0],np.linspace(.05,1,9)]): side=-1 if i<9 else 1 if i>11 else (i-10); f=v*v**.3; P.append(np.stack([x*(1-.07*v),side*.019+np.sin(x*26+a[0])*.016*f*1.+np.sin(x*13+a[1]+v*2)*.012*f,(.019 if side==0 else .011 if 9<=i<=11 else 0)-v*h*(1 if i<9 else .9)+0*x],-1))
    P=np.array(P); q=Mesh(); skin(q,P,mat,tint=tint); skin(q,P[:,::-1]-np.array([0,0,0]),mat,tint=tint); 
    B=q.b['solid']; B['pos'][1]=(B['pos'][1]-B['nrm'][0].reshape(P.shape)[:,::-1].reshape(-1,3)*.0012).astype('f4'); m.join(q,M)
def floor(m):
    X,Y=3.35,2.75; R=RNG(9); Q=[]; ys=np.linspace(-Y+.24,Y-.24,8)
    for i,(a,b) in enumerate(zip(ys[:-1],ys[1:])):
        xs=np.linspace(-X+.24,X-.24,8); xs=np.r_[xs[0],xs[1:-1]+(.45 if i%2 else 0)+R.normal(0,.03,6),xs[-1]]; Q+=[[(c,a),(d,a),(d,b),(c,b)] for c,d in zip(xs[:-1],xs[1:])]
    slabs(m,np.array(Q),np.full((len(Q),4),-.005),'granite_old',joint=.008,seed=3,tint=(.92,1.1),moss=(.4,2.4)); E=[]
    for s in (-1,1):
        xs=np.linspace(-X,X,6); E+=[[(a,min(s*Y,s*(Y-.24))),(b,min(s*Y,s*(Y-.24))),(b,max(s*Y,s*(Y-.24))),(a,max(s*Y,s*(Y-.24)))] for a,b in zip(xs[:-1],xs[1:])]; ys=np.linspace(-Y+.24,Y-.24,5); E+=[[(min(s*X,s*(X-.24)),a),(max(s*X,s*(X-.24)),a),(max(s*X,s*(X-.24)),b),(min(s*X,s*(X-.24)),b)] for a,b in zip(ys[:-1],ys[1:])]
    slabs(m,np.array(E),np.zeros((len(E),4)),'granite_old',joint=.007,round_=.016,deep=.42,bump=.002,seed=5,tint=(1.,1.18),moss=(.6,2.6))
def build():
    m=Mesh(); floor(m); frame_work(m); roof(m); basin(m); y=-YP-.10
    rope(m,(-XP+.25,y,2.02),(XP-.25,y,2.02),.011,.05,60,18,3)
    for x in (-1.35,-.45,.45,1.35): shide(m,frame((x,y-.016,1.985),(1,0,0),(0,1,0),(0,0,1)),1.15)
    yb=YP-.30; tube(m,[(-XP-.1,yb,1.83),(0,yb,1.822),(XP+.1,yb,1.83)],.017,'bamboo',n=14,tint=(1.2,1.05,.8)); [tube(m,[(s*XP*.96,yb,1.84),(s*XP*.96,yb+.16,2.04)],.004,'rope',n=6) for s in (-1,1)]
    for i,x in enumerate(np.linspace(-1.75,1.75,9)): cloth(m,place((x,yb,1.826)),seed=i,tint=(1,1,.98) if i%3 else (.96,.90,.80))
    return m
if __name__=='__main__': done('temizuya',build())
