"""Builds what stands in the picture `q_romon` -> geo/match/rm_*.npz, all in the frame of the gate (x right, y away from the viewer, z up, 0 = floor of the gate).
Places and sizes were read from the photograph with romon.on(); surfaces are our own."""
from romon import *
sys.path[:0]=[HERE+'/halls',HERE+'/approach',HERE+'/stone',HERE]
from shapely.geometry import Polygon,Point,box as rect; from shapely import affinity; from shapely.ops import unary_union
RNG=np.random.default_rng
# ---- a rough stone ----------------------------------------------------------------------------------------------------------------
class Wave:
    """smooth noise in space: sums of waves between two sizes (metres), mean 0, about -1..1"""
    def __init__(s,seed,a,b,n=26): r=RNG(seed); d=unit(r.normal(0,1,(n,3))); l=np.exp(r.uniform(np.log(a),np.log(b),n)); s.k=d*(2*np.pi/l)[:,None]; s.p=r.uniform(0,6.28,n); s.w=(l/b)**.35; s.w/=np.sqrt((s.w**2).sum()/2)
    def __call__(s,P): return np.sin(P@s.k.T+s.p)@s.w
W1,W2,W3=Wave(1,.25,.9),Wave(2,.05,.16),Wave(3,.018,.05)
def cuts(a,b,r,step):
    """places along one edge, denser where it is rounded"""
    n=max(1,int((b-a-2*r)/step)); return np.unique(np.r_[a,a+r*.25,a+r*.6,np.linspace(a+r,b-r,n+1),b-r*.6,b-r*.25,b].round(5))
def rbox(m,lo,hi,mat,r=.014,step=.06,amp=(.004,.002,.001),tint=(1,1,1),size=(1,1),M=None,skip='zY',shade=None,uv0=(0,0),chip=0.,seed=0):
    """stone with rounded, uneven edges. shade(P,N) -> colour factor per point; chip = depth of the knocked-off places along the edges. skip: faces left out (x X y Y z Z, small = low side)"""
    lo,hi=np.asarray(lo,float),np.asarray(hi,float); c=(lo+hi)/2; h=(hi-lo)/2; r=min(r,h.min()*.9); wc=Wave(900+seed%50,.05,.30)
    for ax in range(3):
        u,v=[(1,2),(2,0),(0,1)][ax]
        for s in (-1,1):
            if 'xyz'[ax] in skip and s<0 or 'XYZ'[ax] in skip and s>0: continue
            A_,B_=cuts(-h[u],h[u],r,step),cuts(-h[v],h[v],r,step); U,V=np.meshgrid(A_,B_); P=np.zeros((*U.shape,3)); P[...,u]=U; P[...,v]=V; P[...,ax]=s*h[ax]; q=np.clip(P,-(h-r),h-r); N=unit(P-q); rr=r
            X=q+N*r+c
            if chip: e=np.sort(np.abs(X-c)/h,axis=-1)[...,1]; k=np.clip(wc(X.reshape(-1,3)).reshape(U.shape)-.9,0,1)*np.exp(-((1-e)*h.min()/.022)**2)*chip; X=X-N*k[...,None]
            flat=X.reshape(-1,3); d=amp[0]*W1(flat+seed*.37)+amp[1]*W2(flat+seed*.11)+amp[2]*W3(flat); X=X+N*d.reshape(U.shape)[...,None]
            du,dv=np.gradient(X,axis=1),np.gradient(X,axis=0); G=unit(np.cross(du,dv))*s; N2=unit(.55*N+.45*G); T=grid_tri(*U.shape); T=T if s>0 else T[:,::-1]
            uv=np.stack([X[...,0],X[...,2]],-1) if ax==1 else np.stack([X[...,1],X[...,2]],-1) if ax==0 else np.stack([X[...,0],X[...,1]],-1); t=np.broadcast_to(np.asarray(tint,float),(U.size,3)).copy()
            if shade is not None: t*=shade(X.reshape(-1,3),N.reshape(-1,3))
            P3,N3=X.reshape(-1,3),N2.reshape(-1,3)
            if M is not None: P3=P3@M[:3,:3].T+M[:3,3]; N3=N3@M[:3,:3].T
            m.add('solid',P3,T,uv.reshape(-1,2)+uv0,mat,nrm=N3,tint=t,size=size)
def g3(a): return np.repeat(np.asarray(a,float)[:,None],3,1)
def fix(m):
    from wood import heal; print('healed',heal(m)); return m
def keep(name,m,**k): fix(m); check(m,name); save('match/'+name,m,**k)
# ---- stairs ----------------------------------------------------------------------------------------------------------------------
T_,CURB,F0,TR=2.293,.06,-13.51,.5; RI=(T_-CURB)/13; Y_=lambda i:F0+TR*(i-1); Z_=lambda i:-T_+RI*i      # height of the gate floor over the foot, tread, riser
JOINTS=[[-4.55,-2.77,-.53,1.83,3.93,4.30],[-4.67,-2.86,-1.03,.69,2.51,4.24],[-4.63,-2.04,-.2,1.59,3.36,4.23],[-4.55,-2.88,-1.12,.71,2.43,4.18],[-4.49,-3.62,-1.94,-.21,1.57,3.27,4.11],[-4.46,-2.75,-1.04,.66,2.35,4.08],[-4.40,-3.59,-1.92,-.2,1.52,3.19,4.04],[-4.37,-2.68,-.98,.7,2.37,4.0],[-4.33,-3.48,-1.87,-.17,1.48,3.15,3.98],[-4.27,-2.62,-1.02,.64,2.27,3.94],[-4.25,-3.11,-1.43,.22,1.70,3.2,3.93],[-4.19,-2.55,-.92,.67,2.26,3.90],[-4.13,-2.27,-.79,.99,1.5,2.95,3.87]]
XI=lambda s,y:(-4.03+.103*(y+7.02)) if s<0 else (3.69-.083*(y+7.02))      # inner edges of the side stones
def stairs():
    m=Mesh(); R=RNG(5)
    for i,J in enumerate(JOINTS,1):
        J=list(J); J[0]=min(J[0],XI(-1,Y_(i))-.12); J[-1]=max(XI(1,Y_(i))+.12,J[-2]+.2)
        for j,(a,b) in enumerate(zip(J[:-1],J[1:])):
            dy,dz,g=R.normal(0,.006),R.normal(0,.004),R.uniform(.004,.010); s=i*17+j; tone=np.exp(R.normal(0,.07)); warm=R.normal(0,.02); zt,zb=Z_(i)+dz,Z_(i-1)-.03 if i>1 else -T_-.05; wb=Wave(300+s,.05,.35); wt=Wave(400+s,.2,1.2)
            def shade(P,N,zt=zt,zb=zb,wb=wb,wt=wt):
                up=np.clip(N[:,2],0,1); f=np.clip(-N[:,1],0,1); h=(zt-P[:,2])/(zt-zb-.03); edge=np.exp(-((zt-P[:,2])/.016)**2)      # dark face with a pale worn edge, grime in the corner below
                face=(.56+.05*wb(P)-.45*np.clip((h-.78)/.22,0,1)+.05*wt(P))*(1-edge)+1.15*edge; back=np.clip((P[:,1]-(Y_(i)+TR-.12))/.12,0,1); top=1.68+.08*wt(P)-.95*back**1.5
                side=.45; v=np.where(up>.5,top,face*f+side*(1-f)*(up<.5)); return g3(v)*A(1+warm,1,1-warm*1.3)*tone
            rbox(m,(a+g/2,Y_(i)+dy,zb),(b-g/2,Y_(i)+TR+.05,zt),'q_step',.013,.05,(.0025,.0015,.0008),shade=shade,size=(.35,.35),skip='zY',chip=.012,seed=s,uv0=(R.uniform(0,2),R.uniform(0,2)))
    # the low kerb of the gate floor and the floor behind it
    for a,b in zip((-4.2,-2.35,-.6,1.25,3.0),(-2.35,-.6,1.25,3.0,4.0)): wt=Wave(int(70+a*9)%97,.2,1.); rbox(m,(a+.003,-7.01,-.14),(b-.003,-6.35,-.002),'q_stone',.014,.06,(.003,.002,.001),shade=lambda P,N,wt=wt:g3(1.02+.08*wt(P)),size=(.3,.4),seed=int(40+a*7),chip=.008)
    for k in range(14):
        for a,b in zip(np.arange(-5.2,5.2,1.3),np.arange(-5.2,5.2,1.3)+1.3): rbox(m,(a+.004,-6.34+k*.95,-.12),(b-.004,-6.34+(k+1)*.95-.006,.004),'q_stone',.006,.3,(.001,.001,0),shade=lambda P,N:g3(np.full(len(P),.85)),size=(.2,.3),seed=k)
    return m
def cheeks():
    """slanting side stones, smooth and pale, and the posts at their feet"""
    m=Mesh(); a=math.atan(RI/TR); 
    for s in (-1,1):
        L=5.62; p0=A(0,-7.83,-.08); d=A(0,-math.cos(a),-math.sin(a)); up=A(0,-math.sin(a),math.cos(a)); Ls=[0,1.35,3.4,L] if s<0 else [0,1.75,3.3,L]
        for j,(u0,u1) in enumerate(zip(Ls[:-1],Ls[1:])):
            w=Wave(500+j+10*s,.3,1.6); w2=Wave(540+j,.05,.3); q=Mesh(); rbox(q,(0,0,-.5),(1,u1-u0-.005,0),'q_smooth',.012,.07,(.0015,.0008,.0005),shade=lambda P,N,w=w,w2=w2:g3((1.13+.04*w(P)-.10*np.clip(w2(P)-.6,0,1))*np.where(N[:,2]>.3,1,.80)),size=(.25,.25),skip='z',seed=j+5)
            for B in q.b.values():
                for i_,(P,Nn) in enumerate(zip(B['pos'],B['nrm'])):
                    P=P.astype(float); O=p0+d*(u0+P[:,1:2])+up*P[:,2:]; xi=XI(s,O[:,1]); O[:,0]=xi+s*.45*(P[:,0] if s>0 else 1-P[:,0]); B['pos'][i_]=O.astype('f4'); B['nrm'][i_]=(Nn@np.stack([A(1,0,0),d,up],1).T).astype('f4')
                if np.linalg.det(np.stack([A(1,0,0),d,up],1))<0: B['tri']=[T[:,::-1] for T in B['tri']]
            m.join(q)
        x0,x1=sorted((XI(s,-7.83),XI(s,-7.83)+s*.45)); rbox(m,(x0,-7.84,-.5),(x1,-7.0,-.08),'q_smooth',.01,.1,(.001,.001,0),size=(.25,.25),skip='zY',seed=3)
        # post with a low pyramid on top
        c,w_,z0,z1=((-4.83,-13.05),.255,Z_(1),-1.50) if s<0 else ((4.44,-12.98),.255,Z_(1),-1.50); wv=Wave(610+s,.06,.5); dark=.0 if s<0 else .42
        sh=lambda P,N:g3(np.where(N[:,2]>.35,1.5,np.clip(1.22+.12*wv(P)-dark*2.6*np.exp(-((P[:,0]-c[0]-.02)/.15)**2)*np.clip(.9+.5*wv(P*.7),0,1.2)*(N[:,1]<-.3),.22,1.5)))
        q=Mesh(); rbox(q,(c[0]-w_,c[1]-w_,z0-.03),(c[0]+w_,c[1]+w_,z1),'q_step',.022,.05,(.003,.002,.001),shade=lambda P,N:sh(P,N)*.86,size=(.6,.6),skip='z',seed=77+s,chip=.01)
        for B in q.b.values():
            for i_,P in enumerate(B['pos']): r=np.maximum(np.abs(P[:,0]-c[0]),np.abs(P[:,1]-c[1]))/w_; k=np.clip((P[:,2]-(z1-.06))/.06,0,1); P[:,2]+=(k*.085*(1-r)).astype('f4')
        m.join(q)
    return m
# ---- pedestals of the foxes --------------------------------------------------------------------------------------------------------
PED=dict(z=[(1.692,2.02),(1.366,1.689),(1.046,1.363),(.743,1.014),(.443,.713),(.144,.413),(-.06,.114)],hw=[.84,1.03,1.20,1.19,1.235,1.285,1.33],fy=[-6.62,-6.74,-6.86,-6.85,-6.89,-6.94,-6.99],dp=[1.22,1.42,1.60,1.60,1.68,1.78,1.86])      # courses from the top: heights, half width, front, depth
def pedestal(s):
    """six courses of pale dressed granite, the upper three stepped, the lower ones leaning in; drips below the cornice"""
    m=Mesh(); xc=-5.42 if s<0 else 5.21; R=RNG(20+s); sp=[[],[],[],[-.92,.80],[-.80,.12,1.0],[-.55,.35,1.05],[-.2,.9]]
    for i,((z0,z1),hw,fy,dp) in enumerate(zip(PED['z'],PED['hw'],PED['fy'],PED['dp'])):
        X=[-hw]+[x*(hw/1.2)*(1 if s<0 else -1) for x in sp[i]][::(1 if s<0 else -1)]+[hw]
        for j,(a,b) in enumerate(zip(X[:-1],X[1:])):
            w=Wave(700+i*9+j+50*(s>0),.25,1.4); w2=Wave(760+i*9+j,.04,.22); tone=np.exp(R.normal(0,.035)); wr=R.uniform(-.012,.022) if i>2 else 0
            def shade(P,N,w=w,w2=w2,i=i,z0=z0,z1=z1,tone=tone,wr=wr):
                h=(z1-P[:,2])/(z1-z0); run=np.clip(w2(P*A(1.,1.,.12))-.55,0,1)*np.exp(-h*(1.2 if i==3 else 2.2))*(.9 if i==3 else .35); foot=np.exp(-((1-h)/.10)**2)*(.10 if i<3 else .05); return g3((1+.035*w(P)+.04*w2(P*A(1,1,.5)))*(1-.62*run-foot-.30*np.exp(-((1-h)/.05)**2)*(i>2))*tone*(.93 if i>2 else 1.02))*np.stack([1+wr+.03*np.clip(w(P*1.3)-.4,0,1)*(i>3),np.ones(len(P)),1-wr*2.2-.10*np.clip(w(P*1.3)-.4,0,1)*(i>3)],-1)
            rbox(m,(xc+a+.003,fy,z0),(xc+b-.003,fy+dp,z1),'q_smooth',.009,.07,(.0012,.0006,.0003),shade=shade,size=(.15,.25),skip='zY' if i else 'z',seed=i*7+j,chip=.004)
        if i>1: m.box((xc-hw+.05,fy+.05,z0-.04),(xc+hw-.03,fy+dp-.03,z0+.01),'soil',tint=(.35,.33,.3))
    # cut letters of the dedication, darkened
    from halls.fittings import letters_gilt
    for t,x in (('奉',-.50),('献',.44)): g=letters_gilt(t,.34,.34,seed=9); L=Mesh(); plate(L,g,.0025,'q_smooth',0,1,frame((xc+x,PED['fy'][0]-.0005,1.855),(1,0,0),(0,0,1),(0,-1,0)),back=False,tint=(.55,.53,.50)); m.join(L)
    return m
# ---- kerbs, walls, beds ----------------------------------------------------------------------------------------------------------
def course(m,y,z0,z1,X,depth=.35,mat='q_stone',seed=0,tone=(.8,1.1),shade=None,hue=.03,r=.016,amp=(.006,.005,.002),chip=.015,gap=.008,step=.06,size=(1.,.8),zf=None,cream=0.):
    """row of stones along x on the face y (towards the viewer); zf(x) lifts the row"""
    R=RNG(seed)
    for j,(a,b) in enumerate(zip(X[:-1],X[1:])):
        t=R.uniform(*tone); h=R.normal(0,hue)+cream*R.random(); dy=R.normal(0,.008); zz=zf((a+b)/2) if zf else 0.; sh=(lambda P,N,t=t,h=h,s=seed*31+j:(shade(P,N,s) if shade else 1.)*g3(np.full(len(P),t))*A(1+h,1,1-1.6*h)); rbox(m,(a+gap/2,y+dy,z0+zz),(b-gap/2,y+depth,z1+zz),mat,r,step,amp,shade=sh,size=size,chip=chip,seed=seed*13+j,uv0=(R.uniform(0,2),R.uniform(0,2)))
def split(a,b,lo,hi,R):
    X=[a]
    while X[-1]<b-.01: x=X[-1]+R.uniform(lo,hi); X.append(b if b-x<lo*.6 else x)
    return X
SW=Wave(41,.10,.7); SV=Wave(42,.03,.12)
def stain(k=.6,lo=.0,drip=.25):
    """black weathering that hangs down from the upper edge in clouds"""
    def f(P,N,s): v=np.clip(.55*SW(P*A(1.,1.,drip)+s*.7)+.35*SV(P+s*.3)+lo,0,1); return g3(1-k*v)
    return f
course_=lambda *a,**k:course(*a,**dict(k,hue=.008))
def kerbs():
    m=Mesh(); R=RNG(8); zl=lambda x:.021*(x-4.)
    X=[3.94,4.90,5.93,6.52,7.35,8.05,8.9]; 
    def sh(P,N,s): up=N[:,2]>.5; e=np.exp(-((P[:,2]-(-2.145+zl(P[:,0])))/.02)**2); mo=(np.exp(-((P[:,2]-(-2.285+zl(P[:,0])))/.03)**2)*np.clip(.3+.8*SW(P*1.7),0,1)*(~up))[:,None]; return (1-mo*A(.15,.25,.75))*g3(np.where(up,1.45+.08*SW(P),(.66+.10*SV(P*1.3))*(1-e)+1.05*e))
    course_(m,-13.5,-2.37,-2.135,X,.42,seed=3,tone=(.50,.60),shade=sh,zf=zl,mat='q_smooth',chip=.02,r=.022,amp=(.008,.006,.003),size=(.6,.6))
    def sh2(P,N,s): up=N[:,2]>.5; b=np.clip(.60*SW(P*1.2+.3)+.12+.95*np.clip((P[:,0]-6.35)/.15,0,1),0,1)*.9; return g3(np.where(up,1.45,1.35-1.05*b*np.clip(.55+.5*SV(P*1.6),0,1)))
    course_(m,-13.06,-2.19,-1.965,[4.72,6.55,8.4,10.],.26,seed=4,tone=(.56,.62),shade=sh2,zf=lambda x:.024*(x-5.),mat='q_smooth',chip=.008,size=(.5,.5))
    # left: low kerb before the basin house, plinth of the lantern
    course_(m,-13.33,-2.36,-2.245,split(-8.3,-5.2,.9,1.5,R),.16,seed=5,tone=(.75,.95),r=.014,mat='q_step',size=(.8,.8)); course_(m,-13.47,-2.36,-2.118,[-5.42,-4.52],.55,seed=6,tone=(.98,1.),shade=lambda P,N,s:g3(np.where(N[:,2]>.5,1.5,.85+.1*SV(P))),r=.02,mat='q_step',chip=.02)
    return m
def stain_(q,k,lo,drip):
    f=stain(k,lo,drip); w=Wave(47,.25,1.1)
    for B in q.b.values():
        for i,(P,t) in enumerate(zip(B['pos'],B['tint'])): P=P.astype(float); B['tint'][i]=(np.repeat(t.mean(1,keepdims=True),3,1)*f(P,None,0)*np.stack([1.05+.05*w(P),np.ones(len(P)),.86-.08*w(P)],-1)).astype('f4')
def terraces():
    """walls left and right as the picture shows them"""
    m=Mesh(); R=RNG(12)
    # left, upper wall: cover stones, two courses of pale stones of all shapes
    course(m,-7.72,-.19,-.045,split(-15,-4.5,1.1,1.9,R),.40,seed=21,tone=(.95,1.15),shade=stain(.42,.0),size=(.6,.7),r=.01,amp=(.003,.003,.001),chip=.008); 
    Y=-7.62; m.box((-15,Y+.05,-1.4),(-4.5,Y+.1,-.15),'soil',tint=(.3,.28,.25),skip='xXYzZ')
    from common import rubble,wallframe
    q=Mesh(); rubble(q,wallframe((-15.,Y+.02,-1.2),(1,0)),10.5,1.0,.27,22,'q_smooth',.005,.004,(.70,.88),flat=2.0,green=.1); stain_(q,.45,-.25,.4); m.join(q)
    for k,(z0,z1) in enumerate(()): course(m,Y,z0,z1,split(-15,-4.5,.30,.95,R),.2,seed=22+k,mat='q_smooth',tone=(.62,.92),shade=stain(.42,-.22,.5),cream=.13,r=.012,amp=(.006,.006,.002),gap=.004,size=(.9,.8))
    # left, lower wall: large dark blocks, run with black
    course(m,-9.02,-1.265,-1.14,split(-15,-4.5,1.2,2.,R),.45,seed=31,tone=(.95,1.15),shade=stain(.5,.0),size=(.7,.8),r=.01,amp=(.003,.003,.001),chip=.008); Y=-8.95; m.box((-15,Y+.05,-2.5),(-4.5,Y+.1,-1.2),'soil',tint=(.3,.28,.25),skip='xXYzZ')
    for k,(z0,z1) in enumerate(((-1.60,-1.27),(-1.95,-1.605),(-2.36,-1.955))): course(m,Y,z0,z1,split(-15,-4.5,.7,1.3,R),.2,seed=32+k,tone=(.50,.60),shade=stain(.55,.12,.16),r=.010,gap=.004,amp=(.004,.004,.002),chip=.006,size=(.7,1.0),cream=-.02)
    # right: cover stones, a course of pale blocks, below them rough dark stones with moss
    course(m,-7.42,-.235,-.085,split(4.55,16,1.2,2.,R),.40,seed=41,tone=(.68,.85),shade=stain(.5,.1),size=(1,1),r=.012,amp=(.004,.003,.001),chip=.01); Y=-7.32; m.box((4.55,Y+.06,-1.7),(16,Y+.1,-.15),'soil',tint=(.28,.26,.22),skip='xXYzZ')
    X=split(4.55,16,.26,.52,R); course(m,Y,-.60,-.245,X,.2,seed=42,tone=(.95,1.35),shade=stain(.70,-.05,.35),cream=.09,r=.016,amp=(.008,.007,.003),gap=.008,size=(1.2,1))
    q=Mesh(); rubble(q,wallframe((4.55,Y+.02,-1.7),(1,0)),11.4,1.09,.35,45,'q_step',.018,.008,(.50,.72),flat=1.5,green=.8); stain_(q,.75,.22,.45); m.join(q)
    for k,(z0,z1) in enumerate(()): course(m,Y-.01*k,z0,z1,split(4.55,16,.42,.95,R),.25,seed=43+k,tone=(.50,.78),shade=stain(.72,.25,.5),r=.05,amp=(.03,.018,.004),gap=.03,size=(3.0,1.2),step=.05)
    return m
def sheet_(m,f,X,Y,mat,shade=None,size=(1,1)):
    """ground as a height field; rows run away from the viewer"""
    Xg,Yg=np.meshgrid(X,Y); P=np.stack([Xg,Yg,f(Xg,Yg)],-1); t=(shade(P.reshape(-1,3)) if shade else (1,1,1)); skin(m,P,mat,uv=P[...,:2],tint=t,size=size)
GW=Wave(51,.5,2.4); GV=Wave(52,.10,.4)
def garden_z(x,y): t=np.clip((y+12.8)/5.4,0,1); return -2.02+.024*(x-5)+.62*t**1.1
def beds():
    m=Mesh(); z=lambda X,Y:garden_z(X,Y)+.03*GW(np.stack([X,Y,0*X],-1).reshape(-1,3)).reshape(X.shape)
    def sh(P): a=np.clip(.5+.6*GW(P*1.1)+.25*GV(P),0,1)[:,None]; return A(2.0,1.15,1.1)*(1-a)+A(1.35,1.05,.8)*a
    sheet_(m,z,np.arange(4.5,16,.10),np.arange(-12.85,-7.2,.10),'moss',sh,size=(1,1))
    sheet_(m,lambda X,Y:0*X-1.17,np.arange(-15,-4.5,.2),np.arange(-8.7,-7.6,.15),'soil'); sheet_(m,lambda X,Y:0*X-.07,np.arange(-15,-4.5,.2),np.arange(-7.4,-6.,.2),'soil'); sheet_(m,lambda X,Y:0*X-.10,np.arange(4.5,16,.2),np.arange(-7.1,-6.,.2),'soil')
    return m
# ---- the ground in front ---------------------------------------------------------------------------------------------------------
Z0=-T_
def paving():
    """lane of smooth pale slabs that widens towards the stairs, slabs to the left of it, setts to the right, a strip of rough paving at the foot"""
    m=Mesh(); R=RNG(61); gx,gy=.0065,.0022; L=lambda y:-4.3+(y+13.67)*(-3.78+4.3)/(-17.6+13.67); Rr=lambda y:4.01+(y+13.91)*(3.41-4.01)/(-17.71+13.91); g=.005
    def slab(c,tone,mat='q_pave',sz=(.25,.35)):
        c=np.asarray(c,float); k=c.mean(0); c=c+(k-c)*np.minimum(.5,A(gx,gy)/2/np.maximum(np.abs(c-k),1e-6)); z=Z0+R.normal(0,.0012); w=Wave(int(R.integers(1e6)),.3,1.5)
        n=5; u=np.linspace(0,1,n); U,V=np.meshgrid(u,u); P=(c[0]*(1-U)[...,None]+c[1]*U[...,None])*(1-V)[...,None]+(c[3]*(1-U)[...,None]+c[2]*U[...,None])*V[...,None]; P3=np.concatenate([P,np.full((n,n,1),z)],-1); skin(m,P3,mat,uv=P,tint=g3(tone*(1+.02*w(P3.reshape(-1,3)))),size=sz)
    y=-13.56; k=0
    while y>-27.5:
        d=.53; y2=y-d; W_=(Rr(y)-L(y)-.66)/8
        for a,b in ((0,1),(9,10)): x=lambda yy,t:(L(yy)+.33*t if a==0 else Rr(yy)-.33*(1-t)); slab([(x(y2,0),y2),(x(y2,1),y2),(x(y,1),y),(x(y,0),y)],R.uniform(.96,1.03))
        xs=[0]+[(i+(.5 if k%2 else 0.)) for i in range(0 if k%2 else 1,8)]+[8]
        for a,b in zip(xs[:-1],xs[1:]): X=lambda yy,t:L(yy)+.33+t*(Rr(yy)-L(yy)-.66)/8; slab([(X(y2,a),y2),(X(y2,b),y2),(X(y,b),y),(X(y,a),y)],R.uniform(.955,1.045))
        y=y2; k+=1
    y=-14.92; k=0
    while y>-27.5:
        y2=y-.53; x1=L(y); x=x1-.9*(.5 if k%2 else 1.); xs=[x1]
        while xs[-1]>-16: xs.append(xs[-1]-(1.0 if len(xs)>1 else (.5 if k%2 else 1.)))
        for b,a in zip(xs[:-1],xs[1:]): dx=L(y2)-L(y) if b==x1 else 0; slab([(a,y2),(b+dx,y2),(b,y),(a,y)],R.uniform(.94,1.05))
        y=y2; k+=1
    # rough strip at the foot, bed below everything, gravel and the floor of the basin house
    sheet_(m,lambda X,Y:Z0-.012+.004*GV(np.stack([X,Y,0*X],-1).reshape(-1,3)).reshape(X.shape),np.arange(-16,-4.1,.07),np.arange(-14.92,-13.3,.07),'q_step',lambda P:g3(1.12+.10*GW(P)+.07*GV(P)),size=(.3,.6))
    sheet_(m,lambda X,Y:0*X+Z0-.016,np.linspace(-30,30,61),np.linspace(-30,-5,26),'soil',lambda P:g3(np.full(len(P),.55)))
    sheet_(m,lambda X,Y:0*X+Z0+.03,np.arange(-9,-4.4,.08),np.arange(-13.2,-8.9,.08),'q_gravel',lambda P:g3(.55+.06*GW(P)),size=(0,.3))
    P=[(-16,-13.25),(-7.72,-13.25),(-7.02,-9.5),(-16,-9.5)]; q=Mesh(); plate(q,Polygon(P),.12,'q_pave',.008,2,move(0,0,Z0-.03),tint=(.52,.52,.55),size=(.3,.5)); m.join(q)
    return m
def setts():
    """small square stones in flat arcs to the right of the lane"""
    m=Mesh(); R=RNG(71); S=Mesh(); r=Wave(5,.02,.05); k=[]; T=[]; s=.128; Rr=lambda y:4.01+(y+13.91)*(3.41-4.01)/(-17.71+13.91); zg=lambda x:Z0+.020*np.maximum(x-4.,0)-.004; rad=2.2
    for v in range(6):      # low cushion with a skirt, 48 faces
        q=Mesh(); h=s/2-.0047; u=A(-1,-.86,0,.86,1); U,V=np.meshgrid(u,u); P=np.stack([U*h,V*h,-.006*(np.abs(U)>.9)-.006*(np.abs(V)>.9)+.0012*r(np.stack([U.ravel()*h,V.ravel()*h,np.full(25,v*.3)],-1)).reshape(5,5)],-1); P[[0,0,-1,-1],[0,-1,0,-1],:2]*=.90; skin(q,P,'q_pave',uv=P[...,:2],tint=(.80,.80,.78),size=(.2,.4)); E_=np.r_[P[0],P[1:,-1],P[-1,-2::-1],P[-2:0:-1,0]]; E_=np.r_[E_,E_[:1]]; lo=E_.copy(); lo[:,2]=-.05; skin(q,np.stack([lo,E_]),'q_pave',tint=(.34,.34,.34),size=(.4,.5)); k.append(q)
    for ix in range(0,12):
        for iy in range(-4,112):      # columns of arcs, each 1.3 m wide
            x0=4.0+1.41*ix; y0=-26.5+iy*s*1.02; n=11+iy%2
            for j in range(n):
                a=(j-(n-1)/2)*s*1.0/rad; x=x0+rad*math.sin(a); y=y0+rad*(math.cos(a)-1); 
                if y<-25 or y>-13.53 or x<Rr(y)+.01: continue
                T.append((R.integers(6),place((x+R.normal(0,.003),y+R.normal(0,.003),zg(x)+R.normal(0,.003)),-a+R.normal(0,.05)+math.pi/2*R.integers(4)),np.exp(R.normal(0,.055))))
    from wood import many
    for v in range(6): Q=[(M,t) for i,M,t in T if i==v]; many(m,k[v],[q[0] for q in Q],tint=[(q[1],q[1],q[1]*1.0) for q in Q])
    sheet_(m,lambda X,Y:zg(X)-.022,np.linspace(3.0,18,40),np.linspace(-26,-13.4,40),'q_pave',lambda P:g3(np.full(len(P),.42))); print('setts',len(T)); return m
# ---- small things ------------------------------------------------------------------------------------------------------------------
def feet():
    """stones below the two red lanterns, the dark stone with the inscription side turned away, the fence of the gate floor"""
    m=Mesh(); R=RNG(91); pale=lambda P,N,s:g3(np.where(N[:,2]>.5,1.05,.80+.05*SW(P)))
    for x,z,sd in ((-5.73,-1.49,1),(5.25,-1.455,2)):
        wv=Wave(820+sd,.05,.5); sh=lambda P,N,wv=wv:g3(np.where(N[:,2]>.5,1.04,.80+.05*wv(P)-.10*np.clip(wv(P*A(1,1,.2)),0,1)))*A(1,1,.95); rbox(m,(x-.44,-12.40,z-.33),(x+.44,-11.5,z),'q_smooth',.02,.07,(.003,.002,.001),shade=sh,size=(.5,.5),seed=sd,chip=.006,skip='z'); rbox(m,(x-.60,-12.55,z-.72),(x+.55,-11.35,z-.335),'q_smooth',.02,.07,(.003,.002,.001),shade=sh,size=(.6,.5),seed=sd+4,chip=.006,skip='z')
        if x<0: rbox(m,(x-.74,-12.9,z-.80),(x+1.3,-11.3,z-.66),'q_stone',.02,.07,(.004,.003,.001),shade=lambda P,N:g3(np.where(N[:,2]>.5,.95,.6)),size=(.6,.5),seed=9)
    # dark slab, run with white
    w=Wave(830,.05,.4); w2=Wave(831,.02,.09)
    def dark(P,N): v=np.clip(w(P*A(3.5,1.,.06))*.55+.30*w2(P*A(1.6,1,.10))+.55*np.exp(-((P[:,0]-8.40)/.10)**2)+.3*np.exp(-((P[:,0]-8.68)/.05)**2)-.20,0,1); return A(.105,.10,.115)*(1-v[:,None])+A(.40,.44,.50)*v[:,None]
    q=Mesh(); rbox(q,(8.13,-8.64,-.62),(9.19,-8.36,1.30),'q_smooth',.02,.04,(.008,.004,.001),shade=dark,size=(.5,.2),chip=.02,skip='z',seed=3)
    for B in q.b.values():
        for P in B['pos']: P[:,2]+=((P[:,2]+.62)/1.92*(.10*(P[:,0]-8.13)+.03*np.sin(P[:,0]*9))).astype('f4')
    m.join(q); rbox(m,(7.72,-8.95,-1.45),(9.50,-8.05,-.56),'q_smooth',.02,.08,(.004,.003,.001),shade=lambda P,N:g3(.155+.03*SW(P)),size=(.8,.6),seed=6,chip=.015)
    # fence of stone posts with a flat rail behind the hedges, barrels behind it stand on wood
    for a,b in ((-15.,-4.95),(5.2,16.)):
        course(m,-6.36,.60,.745,split(a,b,1.3,1.9,R),.24,seed=int(95+a),tone=(.66,.85),shade=stain(.45,.05),size=(1.2,1))
        for x in np.arange(a+.1,b,.40): rbox(m,(x-.11,-6.33,.0),(x+.11,-6.16,.61),'q_stone',.015,.09,(.004,.003,.001),tint=(.78,.77,.74),size=(1.,1.),skip='zZY',seed=int(x*10)%90)
    for a,b in ((-15.,-4.95),(5.2,16.)): m.quad('solid',[(a,-6.02,-.05),(b,-6.02,-.05),(b,-6.02,.72),(a,-6.02,.72)],'plaster',size=(0,.4))      # whitewashed boards behind the posts
    for x in np.arange(5.5,7.,.5): rbox(m,(x*1.0-.3,-10.45,-1.78),(x+.19,-10.15,-1.42+.10*(x-5.5)),'q_step',.012,.08,(.003,.002,.001),tint=(.95,.93,.88),size=(.6,.6),seed=int(x*10))
    bar_=lambda a,b,r,mat,t:tube(m,[a,b],r,mat,12,tint=t); bar_((5.3,-5.95,.80),(16,-5.95,.80),.06,'sumi_old',(1.2,1.2,1.3)); return m
def things_():
    """what people put there: cones with a striped bar, a notice with drawings, bamboo stand, wires"""
    m=Mesh(); W_='paper'; 
    for x,y,t in ((-7.86,-13.15,.14),(-5.55,-13.52,-.08)):
        M=place((x,y,Z0+.005),t); M=M@np.array([[1,0,.02,0],[0,1,0,0],[0,0,1,0],[0,0,0,1.]]); lathe(m,[(.165,.022),(.150,.03),(.033,.70),(.030,.715),(.016,.732),(0,.735)],W_,M=M,n=28,tint=(1.10,1.13,1.18)); plate(m,rect(-.20,-.20,.20,.20).buffer(.01),.022,W_,.005,2,M,tint=(1.05,1.08,1.12)); plate(m,rect(-.215,-.215,.215,.215),.008,'sumi_old',.002,1,M@move(0,0,-.004),tint=(.9,.9,.9))
        for i,c in enumerate('伏見稲荷大社'):      # lettering of the place, in red, down the front
            from halls.fittings import letters_gilt; z=.50-i*.062; r=.150-(z-.03)*(.117/.67); g=letters_gilt(c,.050,.050,seed=30+i); q=Mesh(); plate(q,g,.0012,'cloth_red',0,1,frame((0,-r-.001,z),(1,0,0),unit(A(0,.172,.98)),unit(A(0,-.98,.172))),back=False,tint=(1.0,2.2,2.6)); m.join(q,M)
    a,b=A(-9.6,-13.12,-1.68),A(-5.57,-13.5,-1.655); n=18; L=b-a
    for i in range(n): p,q=a+L*i/n,a+L*(i+1)/n; s=lambda t:A(0,0,-.012*math.sin(math.pi*t)); tube(m,[p+s(i/n),q+s((i+1)/n)],.0155,W_ if i%2 else 'cloth_red',12,ends=False,tint=(1.1,1.12,1.15) if i%2 else (1.2,1.3,1.3))
    # notice: how to use the basin, invented drawing of lines only
    F=frame((-8.95,-12.45,-1.0),(1,0,0),(0,0,1),(0,-1,0)); plate(m,rect(-.60,0,.66,.52),.012,W_,.002,1,F,tint=(.40,.43,.49)); R=RNG(7)
    from halls.fittings import letters_gilt
    for i,c in enumerate('つかいかた'): g=letters_gilt(c,.085,.085,seed=50+i); plate(m,affinity.translate(g,.02+i*.105,.43),.003,'sumi',0,1,F@move(0,0,.0115),back=False)
    for k,(x,y) in enumerate(((-.05,.20),(.22,.18),(.47,.19))):
        t=np.linspace(0,2*np.pi,24); tube(m,[(F@A(x-.07+.05*math.cos(v),y+.06+.055*math.sin(v),.014,1))[:3] for v in t],.0025,'sumi',5,ends=False); 
        for j in range(5): p=np.cumsum(R.normal(0,.022,(7,2)),0)+(x+R.uniform(-.06,.06),y+R.uniform(-.14,.05)); tube(m,[(F@A(u_,np.clip(v_,.02,.5),.014,1))[:3] for u_,v_ in p],.002,'sumi',5,ends=False)
    for x in (-9.3,-8.45): tube(m,[(x,-12.40,-2.3),(x,-12.40,-.9)],.02,'sumi_old',10,tint=(4,4,4.2))
    for p,q,r in (((-8.50,-13.0,-2.3),(-8.46,-13.0,-1.03),.032),((-8.75,-12.98,-1.24),(-8.28,-13.02,-1.20),.030),((-8.60,-13.06,-1.10),(-8.33,-12.96,-1.06),.026)): tube(m,[A(*p)+(A(*q)-A(*p))*t for t in (0,.3,.31,.32,.66,.67,.68,1)],[r,r,r*1.15,r,r,r*1.15,r,r],'bamboo',14,tint=(2.1,1.35,1.0))
    tube(m,[(-8.9,-9.1,-1.80),(-7.6,-9.1,-1.80)],.012,'paper',8)
    # rain chains' wires from the gutters, lightning conductors on the roofs
    for s,x0,x1 in ((-1,-8.10,-8.17),(1,8.09,8.19)): t=np.linspace(0,1,9); tube(m,np.c_[x0+(x1-x0)*t,np.full(9,-3.4),7.98-4.55*t],.0085,'iron',6,tint=(5,5,5.3))
    from halls.gate import ROOF
    for s in (-1,1):
        t=np.linspace(0,1,40); x=5.25+.25*t+.95*t**2.2; y=.30+(3.9-.30)*t**1.25; z=ROOF.F(6.2-y,8.29-x); P=np.c_[s*x,-y,z+.035]; P=gate_z(P); tube(m,P,.017,'iron',8,tint=(9,9,9)); tube(m,gate_z(np.array([(s*5.25,-.31,13.05),(s*5.25,-.42,13.35),(s*5.25,-.30,13.62)],float)),.014,'iron',6,tint=(4,3.8,3.6))
    for p,q in ((on(957,438,1,-.30),on(990,476,1,-1.8)),(on(318,443,1,-.30),on(286,490,1,-1.9))): t=np.linspace(0,1,14)[:,None]; P=p+(q-p)*t; P[:,2]-=.05*np.sin(np.pi*t[:,0]); tube(m,P,.014,'paper',7,tint=(.55,.55,.56))
    return m
def notes():
    """small signs and papers: two plates at the posts of the passage, a wooden board behind the hedge, four paper zigzags"""
    m=Mesh(); R=RNG(17)
    for u in (561,720):
        c=on(u,609,1,-3.05); M=frame(c,(1,0,0),(0,0,1),(0,-1,0)); plate(m,rect(-.05,-.15,.05,.12),.02,'paper',.004,1,M,tint=(1.1,1.1,1.1)); plate(m,rect(-.030,-.115,.030,.09),.022,'cloth_red',.002,1,M,back=False,tint=(1.3,2.,2.)); plate(m,rect(-.008,-.09,.008,.07),.024,'paper',0,1,M,back=False)
    c=on(213,598,1,-7.15); M=frame(c,(1,0,0),(0,0,1),(0,-1,0)); plate(m,Polygon([(-.14,-.30),(.14,-.30),(.14,.20),(0,.27),(-.14,.20)]),.025,'wood_hinoki',.004,1,M,tint=(.95,.80,.52)); plate(m,Point(0,-.14).buffer(.085).difference(Point(0,-.14).buffer(.062)),.028,'sumi',0,1,M,back=False); plate(m,affinity.rotate(rect(-.07,-.15,.07,-.13),40),.028,'sumi',0,1,M,back=False); plate(m,rect(-.018,-.02,.018,.18),.028,'sumi_old',0,1,M,back=False,tint=(2,2,2))
    for u in (587,622,660,696):
        c=on(u,537,1,13.3); x=0.; 
        for i in range(4): w=.11; P=[(c[0]+x-.02-w/2*(1 if i else .5),c[1],c[2]-.14*(i+1)),(c[0]+x-.02+w/2,c[1],c[2]-.14*(i+1)-.03),(c[0]+x+w/2,c[1],c[2]-.14*i+.02),(c[0]+x-w/2,c[1],c[2]-.14*i+.05)]; m.quad('solid',P,'paper',tint=(1.1,1.1,1.1)); x+=(.045 if i%2 else -.045)
    for _ in range(26):      # crumbs and bits of leaf on the swept stone
        x,y=R.uniform(-6.5,6.5),R.uniform(-17.5,-13.7); r=R.uniform(.006,.016); a=R.uniform(0,6.28); m.add('solid',[(x+r*k_*math.cos(a+t),y+r*math.sin(a+t),Z0+.004+.004*(t>2)) for t,k_ in ((0,1.6),(1.6,.6),(3.1,1.5),(4.6,.5))],[(0,1,2),(0,2,3)],[(0,0),(.01,0),(.01,.01),(0,.01)],'wood_dark',nrm=(0,0,1),tint=(1.,.8,.6) if _%3 else (2.5,1.8,.9))
    for i,u in enumerate((612,624,635,648,660,671,682)):
        c=on(u+R.normal(0,1),571+R.normal(0,2),1,20.5); tube(m,[c+A(.07*math.sin(t),0,.30*math.cos(t)) for t in np.linspace(0,2*np.pi,16)],.035,'paper',6,tint=(.85,.85,.85),ends=False)
    for u0,u1 in ((577,597),(608,628),(632,655),(660,678),(688,703)): a_,b_=on(u0,589,1,21.),on(u1,589,1,21.); m.quad('solid',[a_-A(0,0,.12),b_-A(0,0,.12),b_+A(0,0,.12),a_+A(0,0,.12)],'paper',tint=(.55,.54,.52))
    for u in (588,695): c=on(u,584,1,13.6); rbox(m,(c[0]-.16,13.5,c[2]-.9),(c[0]+.16,13.8,c[2]+.05),'q_shu',.01,.3,(0,0,0),skip='z'); rbox(m,(c[0]-.24,13.45,c[2]+.05),(c[0]+.24,13.85,c[2]+.14),'plaster',.01,.3,(0,0,0),skip='z')
    for u0,u1 in ((571,601),(603,629),(661,684),(686,714)):
        a_,b_=on(u0,617.5,1,13.45),on(u1,606,1,13.45); w_,h_=b_[0]-a_[0],b_[2]-a_[2]; n_=max(2,int(round(w_/.155))); plate(m,rect(0,0,w_,h_).difference(unary_union([Point((i_+.5)*w_/n_,h_*.55).buffer(.045,8) for i_ in range(n_)])),.03,'q_shu',.004,1,frame(a_,(1,0,0),(0,0,1),(0,-1,0)),tint=(1.1,1.1,1.1))
    a_,b_=on(631,607,1,12.9),on(657,600,1,12.9); rbox(m,(a_[0],12.9,a_[2]),(b_[0],13.3,b_[2]),'plaster',.02,.3,(0,0,0),skip='z',tint=(.8,.8,.8))
    return m
# ---- plants ----------------------------------------------------------------------------------------------------------------------
def recolor(m,f):
    for b,B in m.b.items():
        for i,t in enumerate(B['tint']): B['tint'][i]=f(b,np.asarray(B['pos'][i],float),np.array(t,float)).astype('f4')
    return m
def hedges():
    """the clipped rows on the walls: shaggy, olive above, dark between the stems, with shoots that stand out"""
    from plants import hedge,coat,dome,azalea
    m=Mesh(); R=RNG(5)
    def row(x0,x1,y,z,h,seed,ends,base=(1.75,1.02,.58),w=.58,lump=.060):
        L=x1-x0; q=hedge(L,w,h,(.021,.012),seed,base,mat='grass',foot=.13,rnd=.10,lump=lump,cover=1.5,sprig=.030,ends=ends,deep=.13,old=.07,oldc=(1.9,.75,.55)); v=Wave(seed+60,.4,2.2); c2=Wave(seed+160,.035,.13); c3=Wave(seed+170,.10,.45)
        recolor(q,lambda b,P,t:t*(g3((.52+1.75*np.clip((P[:,2]-.10)/(h*.80),0,1)**1.6)*(1+.16*v(P))*np.exp(.30*c2(P)))*np.stack([1+.16*np.clip(v(P*1.7),-1,1),np.ones(len(P)),1-.1*np.clip(v(P*1.7),-1,1)],-1) if b=='leaf' else 1.))
        for B in q.b.values():
            for P in B['pos']: k_=np.clip(P[:,2]/h,0,1); w_=c3(P*A(1,.6,0)); P[:,1]-=(.045*c3(P+.7)*k_).astype('f4'); P[:,2]+=((.030*v(P*A(1,0,0))+.050*w_)*k_).astype('f4')
        m.join(q,place(((x0+x1)/2,y,z)))
    row(-15,-4.60,-7.42,-.06,.47,11,'r'); row(4.78,7.95,-7.12,-.10,.44,12,'lr',(1.68,1.00,.56)); row(9.3,16.,-7.12,-.10,.46,13,'l',(1.0,1.15,.55)); row(-15,-4.95,-8.72,-1.17,.47,14,'r',(1.42,.98,.46),.62,.018)
    q=Mesh(); m_=m; m=q; row(-2.1,2.1,0,-.12,.50,15,'lr',(.92,.66,.36),.34,.03); m=m_; t=math.atan2(-1.05+2.02,3.7); m.join(q,frame((-5.03,-10.30,-1.46),(0,math.cos(t),math.sin(t)),(-1,0,0),(0,-math.sin(t),math.cos(t))))
    return m
AZ=[(7.84,-8.6,-1.48,1.15,.75,0),(9.49,-7.6,-1.32,.94,.53,1),(10.48,-8.,-1.34,1.14,.62,2),(7.08,-9.7,-1.64,.96,.58,0),(8.90,-8.55,-1.45,1.,.50,1),(8.30,-9.65,-1.60,.94,.44,2),(9.90,-9.35,-1.52,.92,.42,0),(5.53,-12.62,-2.03,.84,.47,3),(6.22,-11.65,-1.88,.68,.40,4),(6.63,-12.40,-1.95,.84,.53,3),(7.46,-12.0,-1.88,.67,.52,4),(8.09,-12.3,-1.91,1.07,.58,4),(10.9,-8.9,-1.45,.72,.66,1),(11.6,-10.2,-1.6,1.,.6,2)]
def cull(q,M,c):
    """leaves on the far side of a bush are never seen"""
    B=q.b['leaf']; a={k:np.concatenate(v) for k,v in B.items() if k!='n'}; P=a['pos']@M[:3,:3].T+M[:3,3]; d=unit(EYE-c); g=((P-c)@d)>-.10; t=a['tri'][g[a['tri']].all(1)]; u=np.unique(t); r=np.zeros(len(P),int); r[u]=np.arange(len(u)); B.update({k:[v[u]] for k,v in a.items() if k!='tri'},tri=[r[t]],n=[len(u)])
def azaleas():
    """round bushes, each clipped by hand: yellow-green above, rust and holes below"""
    from plants import azalea
    m=Mesh(); R=RNG(6); base=[(1.30,1.22,.42),(1.60,1.48,.38),(1.50,1.36,.40),(1.72,1.20,.45),(1.50,1.20,.45)]
    for i,(x,y,z,w,h,c) in enumerate(AZ):
        q=azalea(w/2*.98,h*1.02,40+i,1.55,base=base[c]); v=Wave(640+i,.12,.6); c2=Wave(740+i,.028,.085); ang=R.uniform(0,6.28); M=place((x,y,z-.02),ang); cull(q,M,A(x,y,z+h*.35))
        recolor(q,lambda b,P,t,v=v,c2=c2,c=c,h=h:t*(g3((.30+.88*np.clip(P[:,2]/h,0,1)**1.1)*(1+.14*v(P))*np.exp(.36*c2(P)))*(1+np.clip(v(P*1.4)-.55-(.0 if c==3 else .45),0,1)[:,None]*A(.32,-.22,-.2)) if b=='leaf' else 1.)); m.join(q,M)
    return m
PADS=[(1188,205,18,12),(1172,212,14,10),(1205,198,14,14),(1216,190,12,11),(1246,186,12,10),(1258,178,8,6),(1262,205,16,12),(1240,212,14,12),(1185,226,16,8),(1202,232,16,8),(1158,250,14,9),(1180,255,16,9),(1195,250,12,8),(1180,274,16,6),(1205,270,12,8),(1255,240,18,10),(1277,226,12,10),(1232,272,16,10),(1185,292,14,8),(1201,300,14,8),(1215,297,10,8),(1165,316,16,8),(1185,319,18,9),(1205,319,14,8),(1262,285,18,13),(1280,280,10,12),(1255,302,14,8),(1215,345,10,9),(1238,350,16,11),(1262,335,16,8),(1280,330,12,10),(1160,355,14,7),(1180,362,16,8),(1200,355,16,8),(1158,371,14,7),(1176,376,18,7),(1205,371,18,8),(1131,378,11,5),(1143,386,12,6),(1156,393,14,7),(1260,370,18,10),(1280,366,12,10),(1150,406,18,10),(1170,401,20,11),(1190,396,20,11),(1205,411,22,13),(1180,416,22,11),(1146,426,16,7),(1166,428,18,7),(1216,391,16,10),(1262,401,16,10),(1278,396,14,10),(1252,421,16,10),(1278,421,14,12)]
PADF=[(1180,450,26,13),(1206,460,24,12),(1165,466,14,9),(1226,466,18,11),(1256,446,22,14),(1277,456,14,13),(1250,476,26,12),(1142,480,16,7),(1151,491,20,10),(1181,493,26,12),(1216,496,28,12),(1256,491,28,14),(1135,512,12,6),(1161,520,22,9),(1191,523,24,11),(1226,526,26,12),(1263,521,24,14),(1096,546,10,7),(1124,531,20,6),(1191,556,20,11),(1184,573,22,9),(1276,571,18,11),(1200,606,24,9),(1241,621,18,10),(1266,613,18,11)]
def pines():
    """black pine as it stands at the edge of the picture: trunk, limbs to both sides, flat clouds at the places read from the photograph"""
    import pine as PN; from veg import Skel,timber,UP; from scipy.spatial import cKDTree
    M_=Mesh()
    def tree(seed,stem,pads,y0,dy,r0,dens,bright,candles,low):
        R=RNG(seed); s=Skel(); Tr=np.array([on(u,v,1,y0) for u,v in stem]); from scipy.interpolate import PchipInterpolator as I; t=np.linspace(0,1,70); Tr=I(np.linspace(0,1,len(Tr)),Tr)(t); foot=Tr[0].copy(); Tr=Tr-foot; tr=s.path(np.r_[[[0,0,-.3]],Tr])[1:]; Pads=[]
        for u,v,a,b in pads:
            dep=R.normal(0,dy); c=on(u,v,1,y0+dep)-foot; k_=(y0+dep+27.3)/FPX; aa,bb=a*k_*1.12,b*k_*1.1; 
            if c[2]>Tr[-1,2]-.15: k=tr[-1]; o=Tr[-1]
            else: h=np.hypot(c[0],c[1]); z=np.clip(c[2]-.10-.10*h,low,Tr[-1,2]); j=int(np.argmin(np.abs(Tr[:,2]-z))); k=tr[j]; o=Tr[j]
            q=np.linspace(0,1,12)[:,None]; w=np.cumsum(R.normal(0,1,(12,3)),0); w=w-q*w[-1]; L=np.linalg.norm(c-o); Q=o+(c-o)*q+UP*(-.10*L*np.sin(np.pi*q))+w*.022*L**.5; s.path(Q[1:],k); Pads.append((c,aa,bb))
        At=[]
        for c,a,b in Pads:
            n=int(np.pi*a*a*dens)+14; r=a*np.sqrt(R.random(n)); f=R.uniform(0,6.28,n); q_=R.normal(0,1,3); At.append(c+np.c_[r*np.cos(f),r*np.sin(f)*.8,b*((1-(r/a)**2)*R.uniform(-.75,1.15,n)+.55*np.sin(r/a*3.2*np.cos(f-q_[0])+q_[1])+.25*R.normal(0,1,n))])
        At=np.concatenate(At); n0=s.grow(R,At,.055,.55,.058,up=.06,keepdir=.45,wob=.18,iters=90,low=low*.8); s.finish(r0,.0032,smooth=1); m=Mesh(); c0=next(c for c in s.ch if c[0]==0); PN.trunk(m,s.P[c0],s.R[c0],R,1.,tint=(.42,.38,.37)); s.ch=[c for c in s.ch if c[0]!=0]; timber(m,s,'bark_kusu',R,'matsu',tint=(.42,.38,.36),moss=.2,q=1.,nmax=60,thick=.02,cut=0.)
        term=np.array([i for i in range(n0,len(s.P)) if s.main[i]<0 or (s.R[i]<.0062 and R.random()<.45)]); O=s.P[term]; D=unit(s.dir[term]*.7+UP*.85+R.normal(0,.34,(len(term),3))); PC=np.array([p[0] for p in Pads]); PA=np.array([p[1] for p in Pads]); j=np.argmin(np.linalg.norm((O[:,None]-PC[None])*A(1,1,1.5),axis=2)/PA,1); out=unit((O-PC[j])/PA[j][:,None]*A(1,1,.5)+UP*.75); dpt=np.clip((O-PC[j])[:,2]/.2,-.6,1); v=R.normal(0,.12,len(O)); tn=np.exp(R.normal(0,.16,len(O)))*(.62+.40*dpt)*bright; tint=np.c_[tn*(1.60+1.3*np.maximum(v,0)),tn*(.88+.35*v),tn*(.60-.4*v)]
        num=40; PN.tufts(m,R,O,D,num,R.uniform(.085,.120,len(O))[np.repeat(np.arange(len(O)),num)],.0052,tint,out,False)
        if candles:
            i=np.where((R.random(len(O))<candles)&(dpt>.3))[0]; 
            for p,d in zip(O[i],D[i]): l=R.uniform(.04,.13); dd=unit(d*.3+UP); tube(m,[p,p+dd*l*.6,p+dd*l],[.0055,.006,.002],'bamboo',5,tint=(2.3,1.5,.7))
        print('tufts',len(O)); M_.join(m,place(foot))
    tree(3,[(1246,655),(1241,560),(1235,470),(1233,410),(1232,340),(1229,300),(1227,262),(1226,246)],PADS,-8.9,.45,.22,520,.90,.0,1.2)
    tree(4,[(1252,640),(1246,590),(1238,540),(1228,500),(1215,470),(1205,455)],[(u,v,a*1.3,b*1.25) for u,v,a,b in PADF],-9.9,.45,.10,330,1.70,.09,.3)
    return M_
# ---- other coats for things that exist -------------------------------------------------------------------------------------------
def variant(src,out,mats={},tint={},bend=None,drop=(),size={}):
    """copy of a stored mesh: mats old -> new surface (the tint the halls lay on the paint is taken off again), tint new surface -> factor or f(P,N,tint), bend = f(points)"""
    from wood import PAINT
    m=Mesh.load(GEO+'/%s.npz'%src); q=Mesh()
    for b,B in m.arrays().items():
        for k,n in enumerate(m.names):
            z=B['mat'][:,0]==k
            if not z.any() or n in drop: continue
            T=B['tri'][z[B['tri'][:,0]]]; re=np.cumsum(z)-1; ti=B['tint'][z].astype(float); N=mats.get(n,n); P=B['pos'][z].astype(float); nr=B['nrm'][z].astype(float); sz=B['size'][z].astype(float)
            if N!=n and n in PAINT and src.startswith('halls/'): ti=ti/np.array(PAINT[n])
            f=tint.get(N); ti=ti if f is None else f(P,nr,ti) if callable(f) else ti*np.array(f)
            if N in size: sz=sz*0+np.array(size[N])
            if bend is not None: P=bend(P)
            q.add(b,P,re[T],B['uv'][z],N,nrm=nr,tint=ti,glow=B['glow'][z],size=sz)
    save('match/'+out,q); return q
def gate_z(P):
    """small corrections read from the picture: the whole 2 % taller, a few floors shifted by centimetres"""
    Q=P.copy(); z=P[:,2]; Q[:,2]=z*1.019+np.interp(z,[0,1.6,4.3,5.7,6.9,7.7,8.6,9.6,13.,14.5],[0,0,.075,.05,.03,-.07,-.03,.02,-.06,-.08]); return Q
GN=Wave(81,.5,3.); GF=Wave(82,.08,.5)
def paint_low(P,N,t): v=1+.022*GN(P)+.012*GF(P*A(1,1,.25)); foot=np.clip(1-P[:,2]/2.2,0,1)*np.clip(.5+.6*GN(P*1.7),0,1); beam=((P[:,2]>3.25)&(P[:,2]<4.5)&(N[:,1]<-.6)&(np.abs(P[:,0])<4.6))[:,None]; return (1+(t-1)*.5)*g3(v)*(1+foot[:,None]*A(.10,.45,.60))*np.where(beam,A(1.42,1.75,2.1),1.)
CREAM=(.95,1.12,1.32)      # old gilding under a white sky: pale, not orange
def plaque_dress(M):
    """the carved frame of the name board: scrolls, gold over deep green and blue"""
    m=Mesh(); W_,H_=1.19,1.80; U=M@upright_((0,-.030,0)); R=RNG(4)
    def curl(x,y,r,a0,s,w,mat=GILT_,n=26,turn_=2.3): t=np.linspace(0,turn_*np.pi,n); k=r*(1-.82*t/t[-1]); tube(m,[(U@A(x+k_*math.cos(a0+s*t_),y+k_*math.sin(a0+s*t_),.008,1))[:3] for t_,k_ in zip(t,k)],np.linspace(w,w*.45,n),mat,6)
    for sx in (-1,1):
        for y in np.linspace(-H_/2+.16,H_/2-.16,9): curl(sx*(W_/2-.115),y,.062,R.uniform(0,6),sx,.0085)
        for y in np.linspace(-H_/2+.22,H_/2-.22,8): curl(sx*(W_/2-.06),y,.036,R.uniform(0,6),-sx,.006)
    for sy in (-1,1):
        for x in np.linspace(-.34,.34,5): curl(x,sy*(H_/2-.12),.062,R.uniform(0,6),sy,.0085)
    return m
GILT_='gold'; upright_=lambda o:frame(o,(1,0,0),(0,0,1),(0,-1,0))
def guards(P):
    """the two figures sit higher than built: heads behind the blinds, sleeves and white trousers above the pickets"""
    Q=P.copy(); sx=np.sign(P[:,0]); L=(np.abs(np.abs(P[:,0])-2.35)<.42)&(P[:,1]<-2.875)&(P[:,1]>-3.5)&(P[:,2]<3.72)&(P[:,2]>2.44)
    Q[L]=np.stack([sx[L]*2.35+(P[L,0]-sx[L]*2.35)*1.10,-2.875+(P[L,1]+2.875)*1.10,3.60+(P[L,2]-3.68)*1.06-.02],-1)
    C=(np.abs(P[:,0])<1.90)&(P[:,1]<-.05)&(P[:,1]>-.34)&(P[:,2]>2.2)&(P[:,2]<3.60); Q[C,2]=3.555+(P[C,2]-3.585)*.87
    d=np.abs(P[:,0])-3.535; k=(np.abs(d)<.98)&(P[:,1]>-1.75)&(P[:,1]<-.14)&(P[:,2]>1.37)&(P[:,2]<3.2); Q[k,0]=np.sign(P[k,0])*3.535+(P[k,0]-np.sign(P[k,0])*3.535)*1.12; Q[k,2]=1.37+.40+(P[k,2]-1.37)*1.12; return Q
def comb(q):
    """takes the upright pickets out of the red fence: this picture shows rails only"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as CC
    k=q.names.index('q_shu'); B=q.b['solid']
    for i,(P,T,mt) in enumerate(zip(B['pos'],B['tri'],B['mat'])):
        o=sum(B['n'][:i]); T=T-o; z=(mt[:,0]==k)&(np.abs(P[:,1]+5.575)<.14)&(np.abs(P[:,0])<4)
        if not z.any(): continue
        _,w=np.unique(np.round(P*2000).astype(int),axis=0,return_inverse=True); w=w.ravel(); n=w.max()+1; E=np.r_[w[T[:,:2]],w[T[:,1:]]]; _,c=CC(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)),False); c=c[w]; m_=c.max()+1
        lo=np.full((m_,3),1e9); hi=-lo
        for a in range(3): np.minimum.at(lo[:,a],c,P[:,a]); np.maximum.at(hi[:,a],c,P[:,a])
        h=hi-lo; out=(h[:,2]>.35)&(h[:,0]<.10)&(np.abs((lo+hi)[:,1]/2+5.575)<.12); B['tri'][i]=(T[~out[c[T[:,0]]]]+o); print('pickets',int(out.sum()))
def outer():
    """the hall behind the passage: ochre blinds, red rails, dark beyond"""
    Gi=np.linalg.inv(G); q=variant('halls/outer','rm_outer',dict(shu_new='q_shu'),{'wood_hinoki':lambda P,N,t:t*A(1.45,1.20,.70),'gold':CREAM,'q_shu':(1.05,1.05,1.05)}); B=Gi@plan.at('outer'); comb(q); m=Mesh(); m.quad('solid',[(-9,6.1,-1),(9,6.1,-1),(9,6.1,5.5),(-9,6.1,5.5)],'sumi_old',tint=(1.1,.9,.8)); m.quad('solid',[(-9,-3.5,1.2),(9,-3.5,1.2),(9,6,1.2),(-9,6,1.2)],'sumi_old'); q.join(m); save('match/rm_outer',q)
def board(): variant('approach/board_gate','rm_board',{},bend=lambda P:np.where(((P[:,2]<1.72)&(np.abs(P[:,0])<.09))[:,None],P*A(1.75,1,1),P),tint={'wood_old':(.55,.58,.70),'wood_hinoki':(1.22,1.55,2.1),'approach':(1.12,1.3,1.6)})
def gate():
    up=dict(shu_new='q_shu',shu_mid='q_shu_low',hiwada='q_bark',hiwada_cut='q_cut',copper_green='q_patina',green='q_green',gate_cloth='q_cloth',sumi_old='sumi_old'); inp=lambda P:(np.abs(P[:,0])<.66)&(P[:,1]<-2.85)&(P[:,2]>6.4)&(P[:,2]<8.7)
    tn={'q_shu':paint_low,'q_shu_low':paint_low,'gold':lambda P,N,t:np.where(((P[:,2]>8.0)&(P[:,2]<9.1)&(np.abs(N[:,2])<2))[:,None],A(.66,.66,.52),A(*CREAM)),'plaster':lambda P,N,t:np.where(inp(P)[:,None],t*.35,A(1.17,1.34,1.40)),'q_green':lambda P,N,t:np.where(inp(P)[:,None],A(.34,.34,.55),(1+(t-1)*.3)*A(1.45,1.65,1.75)),'q_patina':(.72,.95,1.0),'copper_brown':(1.35,1.55,1.9),'sumi':lambda P,N,t:np.where(inp(P)[:,None],t*A(1.3,1.4,1.7),t),'iron':(2.5,2.4,2.3),'q_bark':(1.0,.87,.80),'q_cut':(.90,.66,.60),'cloth_red':lambda P,N,t:np.where(((P[:,1]<-.14)&(P[:,1]>-1.75))[:,None],np.where((P[:,0]>0)[:,None],t*A(1.6,1.6,1.7)+.02,t*A(2.6,1.9,2.6)),t),'cloth_white':(1.15,1.12,1.1),'paper':(1.12,1.06,.72),
        'gate':lambda P,N,t:np.where((P[:,2]>3.18)[:,None],t*A(1.,1.,1.05),t*A(.88,.72,.42)),'q_cloth':(1.42,1.38,1.27)}
    q=variant('halls/gate','rm_gate',up,tn,guards,size=dict(plaster=(0,.06),q_shu=(.1,.25),q_shu_low=(.1,.35))); d=plaque_dress(place((0,-3.20,7.60))@turn('x',11)); recolor(d,lambda b,P,t:t*A(*CREAM)); q.join(d)
    k=q.names.index('q_patina')
    for B in q.b.values():
        for i,(p,mt,ti) in enumerate(zip(B['pos'],B['mat'],B['tint'])):
            p=p.astype(float); g_=(mt[:,0]==k)&(np.abs(p[:,0])>7.95)&(np.abs(p[:,1])<3.9)&(p[:,2]>8.0)&(p[:,2]<8.9)
            if g_.any(): p[g_,0]-=np.sign(p[g_,0])*.17; p[g_,2]+=.14; ti=ti.copy(); ti[g_]*=.35; B['tint'][i]=ti
            B['pos'][i]=gate_z(p).astype('f4')
    save('match/rm_gate',q); variant('halls/gate_wing','rm_wing',up,tn,gate_z,size=dict(plaster=(0,.1),q_shu=(.1,.3),q_shu_low=(.1,.35)))
def lantern():
    def post(P,N,t): k=np.clip(1-(P[:,2]-.5)/.9,0,1)[:,None]; e=np.clip((P[:,2]-1.9)/.3,0,1)[:,None]; return (1+(t-1)*.5)*(1+k*A(.04,.40,.65))*(1-e*A(.16,.50,.55))*g3(1+.04*GF(P))
    def f(P): Q=P.copy(); k=np.clip((P[:,2]-3.0)/.15,0,1); Q[:,0]*=1+.075*k; return Q
    variant('props/lantern_red_off','rm_lantern',dict(shu_mid='q_shu_rot',copper_green='q_patina',copper_brown='q_patina'),{'q_shu_rot':post,'gold':lambda P,N,t:np.where(((P[:,2]<2.28)&(np.hypot(P[:,0],P[:,1])>.30))[:,None],t*A(.13,.62,1.35),t*A(*CREAM)),'props':(.13,.155,.165),'q_patina':(1.25,1.3,1.35),'green':(1.3,1.45,1.8)},f,drop=('granite_smooth',))
def foxes():
    w=Wave(970,.05,.22)
    def skin_(P,N,t): d=np.clip(w(P*A(1,1,.6))*.8+.5*w(P*2.7)-.75,0,1)[:,None]; return A(1,1,1)*(1-.72*d)*g3(1+.10*N[:,2])
    for a in ('key','jewel'): variant('props/fox_bronze_'+a,'rm_fox_'+a,dict(bronze='q_fox'),{'q_fox':skin_,'cloth_red':(1.75,8.5,8.5)})
def basin():
    """the near end of the basin house: gable with its thick copper edge, white and red boards, rafters, purlins, painted noses; the rest is out of the picture"""
    from wood import bar,bow,masu,tone,cap,hijiki,arm_shape,stand
    from halls.fittings import letters_gilt
    m=Mesh(); XG,YR=-7.6,-11.39; RD='q_shu'; from scipy.interpolate import PchipInterpolator as I
    F_=I([0,.13,.5,1.02,1.58,2.21,2.9,3.54,4.0],[3.36,3.28,2.74,2.31,2.03,1.81,1.70,1.70,1.74]); K_=I([0,.34,.83,1.28,2.17,2.64,3.3,3.9],[3.30,2.85,2.27,1.95,1.60,1.45,1.36,1.38]); prof=lambda y:np.where(y<YR,F_(np.clip(YR-y,0,4.)),K_(np.clip(y-YR,0,3.9)))
    Zr=lambda x,y:prof(y)+np.where(y<YR,np.clip((YR-y)/1.1,0,1),0)*(-.36*(1-np.exp(-np.maximum(XG-.45-x,0)/1.0))+.11*np.exp(-((XG-.42-x)/.22)**2))+.02      # rows sink towards the middle of the house and roll over at the verge
    R=RNG(33)
    for s,D in ((-1,3.95),(1,3.85)):      # copper sheets in rows, lapped; a dark line under every lap
        nr=31; ds=np.linspace(D,.10,nr+1)
        for i in range(nr):
            c=[XG+.0]; 
            while c[-1]>-16: c.append(c[-1]-R.uniform(.55,.75) if len(c)>1 else XG-.30-.25*(i%2))
            for b_,a_ in zip(c[:-1],c[1:]):
                x=np.linspace(a_+.002,b_-.002,7); v=A(0,0,.5,1); P=np.zeros((5,7,3)); 
                for j,t in enumerate(v): y=YR+s*(ds[i]+(ds[i+1]-ds[i])*t); P[j+1]=np.stack([x,np.full(7,y),Zr(x,np.full(7,y))+.015*(1-t)+.002],-1)
                P[0]=P[1]-A(0,0,.024); P[1]=P[1]-A(0,0,.004); tn=R.uniform(.90,1.08); q=Mesh(); skin(q,P if s<0 else P[:,::-1],'q_copper',tint=np.repeat(np.array([.07,.07,.74,.74,.72])*tn,7)[:,None]*A(1,1,1)*(1+R.normal(0,.02,3)),size=(.2,.5)); m.join(q)
    # edge: bands that follow the curve. inset from the gable plane, top and bottom measured square to the curve
    yy=np.r_[np.linspace(YR-3.95,YR-.02,70),np.linspace(YR+.02,YR+3.85,70)]; zz=prof(yy); d=np.gradient(zz)/np.gradient(yy); nl=np.hypot(1,d); ny,nz=d/nl,-1/nl; ic=70
    def band(x,t0,t1,th,mat,tint=(1,1,1),size=(.3,.5)):
        for a,b in ((0,70),(70,140)):
            lo=np.stack([np.full(b-a,x),yy[a:b]+ny[a:b]*t1,zz[a:b]+nz[a:b]*t1],-1); hi=np.stack([np.full(b-a,x),yy[a:b]+ny[a:b]*t0,zz[a:b]+nz[a:b]*t0],-1)
            for P in (lo,hi): P[:,1]=np.minimum(P[:,1],YR) if a==0 else np.maximum(P[:,1],YR)
            skin(m,np.stack([lo,hi]),mat,tint=tint,size=size); in_=lo.copy(); in_[:,0]-=th; skin(m,np.stack([in_,lo]),mat,tint=tuple(.8*q for q in tint),size=size)
    for k,(x,t0,t1) in enumerate(((XG,-.01,.07),(XG-.015,.07,.15),(XG-.03,.15,.215))): band(x,t0,t1,.30,'q_patina',(1.15,1.2,1.15) if k==0 else (.55,.62,.62) if k==1 else (.85,.9,.9))
    band(XG-.05,.205,.31,.1,'sumi_old',(.9,.9,1.)); band(XG-.10,.31,.385,.08,'plaster',(.95,.95,1.0),(0,.1)); band(XG-.15,.385,.52,.05,RD); band(XG-.18,.52,.60,.07,RD,(.9,.85,.85)); band(XG-.20,.595,.63,.06,'sumi',(2.2,2.2,3.0))
    # under the roof: white boards, rafters, purlins
    for s,D in ((-1,3.7),(1,3.6)):
        y=YR+s*np.linspace(.02,D,24); z=prof(y)-.56+(.50 if s>0 else .0)*np.clip((np.abs(y-YR)-.25)/1.6,0,1)*(1-.75*np.clip((np.abs(y-YR)-2.05)/1.2,0,1)); X=A(-16,XG-.34); P=np.stack([np.c_[np.full(2,X),np.full(2,a),np.full(2,b)] for a,b in zip(y,z)]); q=Mesh(); skin(q,P,'plaster',flip=s<0,tint=(1.0,1.0,1.06),size=(0,.1)); m.join(q)
        for i in range(22): x=XG-.62-.44*i; bow(m,np.c_[np.full(24,x),y,z-.085],.12,.08,RD)
    zp=lambda y:float(prof(np.array(y)))-.60-.14
    for y,x1,z in ((YR,-7.98,zp(YR)-.20),(-9.45,-8.28,1.21),(-13.35,-7.87,1.15)): bar(m,(-16,y,z),(x1,y,z),.24,.34 if y>-13 else .26,RD,b=.01); cap(m,(x1,y,z),(1,0,0),.24,.34 if y>-13 else .26,.05,M=None)
    # posts, capitals, arms
    for px in (-9.52,-14.):
        for py in (-9.45,-13.35):
            r=.205; lathe(m,[*[(r,z_) for z_ in np.linspace(-2.2,.2,13)],(r*.93,.95),(0,.95)],RD,at=(px,py,0),n=40); lathe(m,[(r*1.5,-2.24),(r*1.5,-2.19),(r*1.1,-2.17),(0,-2.17)],'q_smooth',at=(px,py,0),n=32)
            M=place((px,py,.93)); m.join(part_(masu,.62,.22,RD),M); M=place((px,py,1.10)); hijiki(m,.62,0,.24,.24,RD,M=M@turn('z',90)); hijiki(m,.70,-.02,.24,.22,RD,M=M)
    # beams: the long one towards the viewer, the cross beam with its carved nose
    for px in (-9.52,-14.): bar(m,(px,-13.4,.53),(px,-9.4,.53),.24,.36,RD,b=.012); t=np.linspace(0,1,13); bow(m,np.c_[np.full(13,px),-13.3+3.8*t,1.26+.16*np.sin(np.pi*t)],.26,.36,RD,b=.02)
    for py in (-9.45,-13.35): bar(m,(-14.1,py,.50),(-9.30,py,.50),.24,.36,RD,b=.012)
    nose=Polygon([(0,0),(.20,-.02),(.24,.06),(.34,.08),(.38,.17),(.46,.20),(.50,.31),(.42,.37),(.30,.35),(.20,.40),(0,.40)]).buffer(.015).buffer(-.01)
    for py in (-9.45,):
        M=frame((-9.36,py+.10,.50),(1,0,0),(0,0,1),(0,-1,0)); plate(m,nose,.20,'gold',.012,2,M,tint=(.85,.70,.40)); plate(m,nose.buffer(-.035),.212,'sumi',.004,1,M,tint=(1.5,2.6,5.)); 
        for x,y,r in ((.12,.28,.07),(.26,.24,.06),(.10,.10,.06)): t=np.linspace(0,2.4*np.pi,24); k=r*(1-.8*t/t[-1]); tube(m,[(M@A(x+a*math.cos(b),y+a*math.sin(b),.216,1))[:3] for a,b in zip(k,t)],.010,'green',6,tint=(1.6,1.9,2.2))
    # frog-leg strut with painted scrolls between the beams
    M=frame((-9.52+.10,-11.55,.89),(0,1,0),(0,0,1),(1,0,0)); g=Polygon([(-.72,0),(-.55,.02),(-.42,.30),(-.20,.46),(.20,.46),(.42,.30),(.55,.02),(.72,0),(.72,-.02),(-.72,-.02)]); plate(m,g,.10,RD,.01,2,M@move(0,0,-.05)); gi=Polygon([(-.40,.02),(-.30,.27),(-.14,.38),(.14,.38),(.30,.27),(.40,.02)]); plate(m,gi.buffer(.018),.008,'plaster',.001,1,M@move(0,0,.051)); plate(m,gi,.012,'sumi',.001,1,M@move(0,0,.051),tint=(1.2,2.4,7.))
    for x,y,r,c,tt in ((0,.27,.075,'cloth_red',(1.5,5.,5.)),(-.17,.20,.075,'green',(1.5,1.9,2.4)),(.17,.20,.075,'green',(1.5,1.9,2.4)),(-.26,.08,.06,'sumi',(4,9,26)),(.26,.08,.06,'sumi',(4,9,26)),(-.08,.09,.065,'green',(2.,2.6,3.2)),(.08,.09,.065,'sumi',(4,9,26))): t=np.linspace(0,2.6*np.pi,26); k=r*(1-.85*t/t[-1]); tube(m,[(M@A(x+a*math.cos(b),y+a*math.sin(b),.066,1))[:3] for a,b in zip(k,t)],np.linspace(.016,.008,26),c,6,tint=tt)
    # pendant: pale pink with gilt rim
    o=Polygon([(-.10,.34),(.10,.34),(.15,.22),(.09,.10),(.19,.02),(.21,-.12),(.12,-.22),(.03,-.24),(0,-.31),(-.03,-.24),(-.12,-.22),(-.21,-.12),(-.19,.02),(-.09,.10),(-.15,.22)]).buffer(.02).buffer(-.02).difference(unary_union([Point(-.09,-.09).buffer(.028),Point(.09,-.09).buffer(.028)])); gp=on(113,473,0,-7.70); M=frame(gp,(0,1.2,0),(0,0,1.15),(1,0,0)); plate(m,o,.05,'cloth_white',.006,2,M,tint=(1.25,.72,.68)); plate(m,o.buffer(.016).difference(o.buffer(-.012)),.046,'gold',.004,1,M,tint=CREAM); lathe(m,[(.065,0),(.06,.02),(.03,.03),(0,.032)],'sumi',M=M@move(0,.20,.05),n=20,tint=(1.5,1.5,1.8))
    # ridge: three layers, end block with a ring and a folded gable
    for z0,z1,w,c in ((3.34,3.46,.52,(.34,.40,.42)),(3.46,3.51,.60,(1.7,1.75,1.5)),(3.51,3.68,.50,(.32,.40,.42)),(3.68,3.76,.62,(1.5,1.6,1.4))): bar(m,(-16,YR,z0),(-8.06,YR,z0),w,z1-z0,'q_patina',b=.012,tint=c)
    e=Polygon([(-.34,-.02),(.34,-.02),(.34,.42),(.20,.50),(-.20,.50),(-.34,.42)]); M=frame((-8.20,YR,3.36),(0,1,0),(0,0,1),(1,0,0)); plate(m,e,.44,'q_patina',.02,2,M,tint=(.75,.85,.82)); 
    for s in (-1,1): bar(m,(M@A(0,.44,.44,1))[:3],(M@A(s*.30,.06,.44,1))[:3],.05,.045,'q_patina',up=(1,0,0),tint=(1.2,1.25,1.2)); bar(m,(M@A(0,.33,.44,1))[:3],(M@A(s*.22,.05,.44,1))[:3],.03,.035,'q_patina',up=(1,0,0),tint=(.5,.6,.6))
    for M2 in (M@move(0,.10,.44),frame((-8.0,YR-.345,3.60),(1,0,0),(0,0,1),(0,-1,0))): lathe(m,[(.085,0),(.085,.025),(.060,.025),(.055,.006),(.02,.008),(0,.01)],'q_patina',M=M2,n=24,tint=(1.5,1.6,1.5))
    for i in range(5): tube(m,[(-8.02+.045*i,YR-.36,3.86+.005*i),(-8.02+.045*i,YR+.36,3.86+.005*i)],.030,'q_patina',10,tint=(.7,.8,.78))
    # rope with paper, hung along the long beam
    t=np.linspace(0,1,9)
    for i,y in enumerate(np.linspace(-13.2,-9.6,13)): tube(m,np.c_[np.full(9,-9.36),y+.01*np.sin(t*4+i),.90-t*(.95 if i<12 else .75)],.0055,'rope',5,tint=(1.5,1.2,.9))
    for k,(a,b) in enumerate(((.0,.06),(.05,-.02),(-.05,-.08))): plate(m,affinity.rotate(rect(-.07,-.055,.07,.055),25*k-20),.006,'paper',0,1,frame((-9.30,-9.78+a,.80+b),(.2,.98,0),(0,0,1),(.98,-.2,0)),tint=(1.1,1.1,1.15))
    rbox(m,(-13.,-10.9,-2.22),(-9.98,-10.2,-1.86),'q_step',.02,.08,(.003,.002,.001),tint=(.85,.84,.82),size=(.6,.6),seed=5); rbox(m,(-12.6,-12.6,-2.2),(-10.4,-10.95,-1.35),'q_smooth',.03,.1,(.004,.002,.001),tint=(.6,.6,.6),size=(1.,1.),seed=6)
    def sheen(b,P,t): z=(np.hypot(P[:,0]+9.52,P[:,1]+9.45)<.24)&(P[:,2]<.5); k=np.exp(-((P[:,2]+.15)/.55)**2)*np.clip(.55+.45*np.sin((P[:,0]+9.52)*9+.6),0,1); return np.where(z[:,None],t*(1+k[:,None]*A(.15,2.5,4.4)),t)
    recolor(m,sheen); keep('rm_basin',m)
part_=lambda f,*a,**k:(lambda q:(f(q,*a,**k),q)[1])(Mesh())
def camphor():
    """evergreen crowns behind the corridor in their new leaves: one yellow-green, one still olive and rust"""
    for src,out,c in (('plants/kusu_a_near','rm_camphor_a',(1.9,1.18,.42)),('plants/kusu_c_near','rm_camphor_b',(1.35,.78,.40))):
        m=Mesh.load(GEO+'/%s.npz'%src); q=Mesh(); w=Wave(950,.6,2.5)
        for b,B in m.arrays().items():
            k=B['pos'][:,2][B['tri']].max(1)>7.; T=B['tri'][k]; u=np.unique(T); re=np.zeros(len(B['pos']),int); re[u]=np.arange(len(u)); P=B['pos'][u].astype(float); ti=B['tint'][u].astype(float)
            if b=='leaf': ti=ti*A(*c)*(1+.45*w(P))[:,None]
            for j,n in enumerate(m.names):
                z=B['mat'][u][:,0]==j
                if z.any(): t=z[re[T[:,0]]]; r2=np.cumsum(z)-1; q.add(b,P[z],r2[re[T[t]]],B['uv'][u][z],n,nrm=B['nrm'][u][z],tint=ti[z],size=B['size'][u][z])
        save('match/'+out,q)
if __name__=='__main__':
    want=sys.argv[1:]
    for n,f in dict(stairs=stairs,cheeks=cheeks,ped_l=lambda:pedestal(-1),ped_r=lambda:pedestal(1),kerbs=kerbs,terraces=terraces,beds=beds,paving=paving,setts=setts,feet=feet,small=things_,notes=notes,hedges=hedges,azaleas=azaleas,pines=pines).items():
        if not want or n in want: keep('rm_'+n,f())
    for n,f in dict(gate=gate,lantern=lantern,basin=basin,camphor=camphor,foxes=foxes,outer=outer,board=board).items():
        if not want or n in want: f()
