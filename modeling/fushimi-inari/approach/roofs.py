"""Tiled roofs: every pantile is a piece with its own step, tone and place; eaves with round ends, ridge of flat tiles under a round cap, gable boards, rafters, gutters"""
from common import *
from temizuya import sec
DARK=(.52,.44,.38)
def tiles(m,M,W,S,seed=0,w=.265,l=.235,q=1.,tint=(1.,1.,1.),both=True,eave=True,wild=1.):
    """pantiles on the plane M (x along the eave, y up the slope, z outwards), W wide, S long"""
    w,l=(w,l) if q>.3 else (w*1.5,l*2); R=RNG(seed); nx,ny=max(1,round(W/w)),max(1,round(S/l)); w,l=W/nx,S/ny; u=np.array([0,.10,.24,.42,.60,.74,.80,.87,.94,1.]) if q>.6 else np.array([0,.2,.45,.72,.80,.87,1.]) if q>.3 else np.array([0,.36,.74,.87,1.]); f=np.where(u<.74,-.016*np.sin(np.pi*u/.74),.030*np.sin(np.pi*(u-.74)/.26)); nu=len(u); v=np.array([0.,0.,.5,1.]) if q>.6 else np.array([0.,0.,1.]); nv=len(v)
    I,J=np.meshgrid(np.arange(nx),np.arange(ny)); I,J=I.ravel(),J.ravel(); k=len(I); dz=R.normal(0,.0016*wild,k)[:,None,None]; dy=R.normal(0,.0025*wild,k)[:,None,None]; rt=R.normal(0,.006*wild,k)[:,None,None]
    X=(I[:,None,None]+u[None,None,:])*w*np.ones((1,nv,1)); Y=(J[:,None,None]+v[None,:,None])*l+dy*(v[None,:,None]<.9)+rt*(u[None,None,:]-.5)*w; Z=f[None,None,:]+.026*(1-v[None,:,None])+dz; Z=np.broadcast_to(Z,(k,nv,nu)).copy(); Z[:,0]-=.024; P=np.stack([np.broadcast_to(X,Z.shape),np.broadcast_to(Y,Z.shape),Z],-1); N=unit(np.cross(np.gradient(P[:,1:],axis=2),np.gradient(P[:,1:],axis=1))); N=np.concatenate([np.broadcast_to(A(0,-1,.05),(k,1,nu,3)),N],1)      # lip at the lower edge, then the curved face
    P=np.concatenate([P[:,:1],P[:,1:2],P[:,1:]],1); N=np.concatenate([N[:,:1],N[:,:1],N[:,1:]],1); r=nv+1; T=np.concatenate([grid_tri(2,nu),grid_tri(r-2,nu)+2*nu]); T=(T[None]+np.arange(k)[:,None,None]*r*nu).reshape(-1,3); off=R.uniform(0,7,(k,1,1,2)); uv=np.stack([P[...,0],P[...,1]+np.where(np.arange(r)[None,:,None]==0,-.024,0)],-1)+off; tn=(R.uniform(.80,1.16,(k,1))*np.ones((k,3))*(1+R.normal(0,.012,(k,3))))*A(*tint); tn=np.where((R.random(k)<.03)[:,None],tn*1.25,tn); q_=Mesh(); q_.add('solid',P.reshape(-1,3),T,uv.reshape(-1,2),'kawara',nrm=N.reshape(-1,3),tint=np.repeat(tn,r*nu,0),size=np.tile(np.c_[.9*np.ones(r*nu),np.ones(r*nu)],(k,1)))
    if eave:      # round ends on the rolls of the first row, hanging lip
        d=Mesh(); lathe(d,[(.043,-.03),(.043,.008),(.040,.012),(.033,.013),(.030,.008),(.012,.008),(.010,.013),(0,.014)],'kawara',n=20 if q>.6 else 8,tint=A(*tint)*.95); q>.3 and many(q_,d,[frame(((i+.87)*w,-.004,.026+.022-.010),(1,0,0),(0,0,1),(0,-1,0)) for i in range(nx)],tint=[[t]*3 for t in R.uniform(.85,1.12,nx)]); x=np.linspace(0,W,nx*6+1); fx=np.interp((x/w)%1,[0,.37,.74,.87,1],[0,-.016,0,.03,0]); skin(q_,np.stack([np.stack([x,0*x-.006,fx+.026-.055-.004*np.sin(x/w*np.pi)**2],-1),np.stack([x,0*x-.006,fx+.028],-1)]),'kawara',tint=A(*tint)*.92)
    m.join(q_,M)
def ridge(m,p,q,seed=0,layers=4,w=.17,tint=(1,1,1),end=True,q_=1.,capr=.075):
    """ridge from p to q: layers of flat tiles with plaster in the lowest joint, a row of round caps, end tiles"""
    p,q=A(*p),A(*q); L=np.linalg.norm(q-p); d=unit(q-p); s=unit(np.cross(d,A(0,0,1))); up=np.cross(s,d); M=frame(p,d,-s,up); R=RNG(seed); o=Mesh(); block(o,(.02,-w*.72,-.03),(L-.02,w*.72,.045),'plaster',.01,tint=(.88,.87,.84)); z=.045; n=max(1,int(L/.30))
    for i in range(layers):
        ww=w*(1.05-.09*i); xs=np.linspace(0,L,n+1)+(.15 if i%2 else 0); xs=np.unique(np.clip(np.r_[0,xs,L],0,L)); b=Mesh()
        if q_>.5: [block(o,(a+.0015,-ww,z+R.normal(0,.001)),(c-.0015,ww,z+.021),'kawara',.004,1,tint=A(*tint)*R.uniform(.85,1.12)) for a,c in zip(xs[:-1],xs[1:]) if c-a>.01]
        else: block(o,(0,-ww,z),(L,ww,z+.021),'kawara',.004,1,tint=tint)
        z+=.027
    n=max(1,round(L/.24)); c=L/n; t=np.linspace(-.25,np.pi+.25,13 if q_>.5 else 7); cap=Mesh(); xx=np.array([0.,.02,.045,.05,c+.012]); rr=np.array([.006,.010,.010,0,0.])+capr; P=np.stack([np.stack([np.full(len(t),x),r*np.cos(t),r*np.sin(t)*.92],-1) for x,r in zip(xx,rr)],1); skin(cap,P,'kawara'); cap2=Mesh(); many(cap2,cap,[move(i*c,0,z+.004) for i in range(n)],tint=[A(*tint)*k for k in R.uniform(.86,1.12,n)]); o.join(cap2)
    if end:
        for e in (0,1): g=unary_union([Polygon([(-.20,-.10),(.20,-.10),(.17,.10),(.13,.26),(.06,.35),(0,.38),(-.06,.35),(-.13,.26),(-.17,.10)]),Point(-.20,-.04).buffer(.07,8),Point(.20,-.04).buffer(.07,8)]); Me=frame((0 if e==0 else L,0,.03),(0,-1 if e==0 else 1,0),(0,0,1),(-1 if e==0 else 1,0,0)); plate(o,g,.055,'kawara',.012,2,Me,tint=A(*tint)*.9); plate(o,Point(0,.13).buffer(.075,14).difference(Point(0,.13).buffer(.052,12)),.070,'kawara',.008,2,Me,tint=A(*tint)*.95); plate(o,Point(0,.13).buffer(.026,10),.075,'kawara',.008,2,Me,tint=tint)
    m.join(o,M)
def gable(m,W,D,z,pitch=.42,ov=.65,side=.45,seed=0,q=1.,tint=(1,1,1),wood='wood_dark',wt=(.9,.85,.8),gutter=True,rafters=True,soffit='wood_dark',pipes=((-1,-1),(1,-1)),zg=None,ridge_layers=4,drop=0.):
    """roof over a house W (x, along the ridge) by D, walls z high, pitch = rise/run. Returns the height of the ridge"""
    H=D/2+ov; a=math.atan(pitch); S=H/math.cos(a); L=W+2*side; zr=z+pitch*D/2+.10; zt=zr+.10
    for s in (-1,1):
        M=frame((-s*L/2*-1*(1) if False else (-L/2 if s<0 else L/2),s*H,zt-pitch*H),(1 if s<0 else -1,0,0),(0,-s*math.cos(a),math.sin(a)),(0,s*math.sin(a),math.cos(a))); tiles(m,M,L,S-.03,seed+s,q=q,tint=tint)
        bd=lambda y:zt-pitch*abs(y); P=A((-L/2+.02,s*(H-.03),bd(H)-.045),(L/2-.02,s*(H-.03),bd(H)-.045),(L/2-.02,0,zt-.045),(-L/2+.02,0,zt-.045)); n=A(0,-s*math.sin(a),-math.cos(a)); P=P if np.cross(P[1]-P[0],P[2]-P[0])@n>0 else P[::-1]; m.quad('solid',P,soffit,uv=[(p[1],p[0]) for p in P],tint=wt)
        f=Mesh(); block(f,(-L/2+.02,-.016,-.075),(L/2-.02,.016,.0),wood,.003,tint=wt); m.join(f,move(0,s*(H-.045),bd(H)-.022))
        if rafters:
            r=Mesh(); sweep(r,sec(.048,.068,.004),[(0,s*(H-.075),bd(H-.075)-.118),(0,s*.02,zt-.118)],(0,0,1),wood); k=max(2,round(L/.455)); many(m,r,[move(x,0,0) for x in np.linspace(-L/2+.10,L/2-.10,k+1)],tint=[A(*wt)*t for t in RNG(seed).uniform(.85,1.1,k+1)])
        if gutter:
            t=np.linspace(np.pi,2*np.pi,9); gp=np.r_[np.c_[.055*np.cos(t),.055*np.sin(t)],np.c_[.050*np.cos(t[::-1]),.050*np.sin(t[::-1])]]; gy=s*(H+.045); gz_=bd(H)-.06; sweep(m,gp,[(-L/2+.0,gy,gz_),(L/2,gy,gz_-.02)],(0,0,1),'copper_brown',tint=(.42,.36,.34)); [tube(m,[(x,s*(H-.02),gz_+.01),(x,gy,gz_-.062),(x,gy+s*.058,gz_)],.004,'iron',n=5) for x in np.arange(-L/2+.3,L/2,.9)]
            for e,sd in pipes:
                if sd==s: x=e*(W/2-.06); tube(m,[(x,gy,gz_-.05),(x,gy,gz_-.16),(x,s*(D/2+.07),gz_-.16-(ov-.02)*.45),(x,s*(D/2+.07),gz_-.45-(ov-.02)*.45),(x,s*(D/2+.07),drop)],.032,'copper_brown',n=12,tint=(.42,.36,.34)); [block(m,(x-.045,s*(D/2+.03)-.035,zz),(x+.045,s*(D/2+.03)+.035,zz+.025),'iron',.003) for zz in np.arange(drop+.4,z-.6,1.1)]
    for e in (-1,1):      # gable ends: boards, a row of round tiles over them
        for s in (-1,1):
            p0,p1=A(e*(L/2-.03),s*(H-.02),zt-pitch*H-.05),A(e*(L/2-.03),0,zt-.05); b=Mesh(); sweep(b,sec(.035,.19,.004,-.15),[p0,p1],(0,0,1),wood,tint=wt); m.join(b); cap=[(.062*math.cos(t),.062*math.sin(t)) for t in np.linspace(-.3,np.pi+.3,12)]; x=e*(L/2+.005); sweep(m,cap,[(x,s*(H+.01),zt-pitch*(H+.01)+.055),(x,s*.10,zt-pitch*.1+.055)],(0,0,1),'kawara',tint=A(*tint)*.95)
            n=int(S/.235); ring=Mesh(); sweep(ring,[(x_*1.10,y_*1.10) for x_,y_ in cap],[(0,0,0),(0,s*-.022*math.cos(a)*1,.022*math.sin(a))],(0,0,1),'kawara',tint=A(*tint)); many(m,ring,[move(x,s*(H-i*.235*math.cos(a)),zt-pitch*H+i*.235*math.sin(a)+.055) for i in range(n)]) if q>.3 else None
    ridge(m,(-L/2+.02,0,zt+.03),(L/2-.02,0,zt+.03),seed,ridge_layers,tint=tint,q_=q); return zt
def hood(m,M,W,out=.55,seed=0,q=1.,tint=(1,1,1),rise=.22):
    """small lean-to roof over a door or window; M: origin in the middle of the wall at the height of its upper edge, front -y"""
    a=math.atan(rise/out); S=math.hypot(out,rise)+.05; o=Mesh(); tiles(o,frame((-W/2,-out-.04,-rise),(1,0,0),(0,math.cos(a),math.sin(a)),(0,-math.sin(a),math.cos(a))),W,S,seed,q=q,tint=tint); block(o,(-W/2+.02,-out,-rise-.075),(W/2-.02,-out+.03,-rise-.012),'wood_dark',.004,tint=(.8,.75,.7)); P=A((-W/2+.02,-out,-rise-.02),(W/2-.02,-out,-rise-.02),(W/2-.02,0,-.02),(-W/2+.02,0,-.02))[::-1]; o.quad('solid',P,'wood_dark',tint=(.7,.65,.6)); block(o,(-W/2,-.10,-.02),(W/2,.0,.07),'kawara',.01,tint=tint)
    for x in np.linspace(-W/2+.08,W/2-.08,max(2,round(W/.9)+1)): sweep(o,sec(.05,.06,.004),[(x,-out+.02,-rise-.085),(x,0,-.095)],(0,0,1),'wood_dark',tint=(.8,.75,.7)); sweep(o,sec(.045,.05,.004),[(x,-.0,-.48),(x,-out*.72,-rise*.8-.13)],(0,0,1),'wood_dark',tint=(.8,.75,.7))
    m.join(o,M)
