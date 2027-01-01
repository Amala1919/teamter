"""The front of the tower gate: steps, side stones, pedestals, walls, kerbs, beds, lane and setts, clipped plants, pines, basin house -> geo/approach/front_*, hedge_front, azalea_front, pine_front, temizuya, geo/props/pedestal_gate_l, _r.
Frame of the gate: x to the right, y away from the viewer, z up, 0 = floor of the gate. Places and sizes were read from a photograph with match/romon.on(); surfaces (q_*, tex/s_front.py) are our own. front.py [names]"""
import sys,os; HERE_=os.path.dirname(os.path.abspath(__file__)); UP_=os.path.dirname(HERE_); sys.path[:0]=[p for p in (HERE_,UP_,UP_+'/match',UP_+'/site',UP_+'/halls',UP_+'/stone') if p not in sys.path]
from romon import *
from shapely.geometry import Polygon,Point,box as rect; from shapely import affinity; from shapely.ops import unary_union
RNG=np.random.default_rng; GOLD=(1.10,.98,.78)      # old gilding: deep yellow also under a white sky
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
def gz(x,y):
    """height of the shared ground (site/ground.py) in the frame of the gate; steps are not asked for"""
    x,y=np.broadcast_arrays(np.asarray(x,float),np.minimum(np.asarray(y,float),-13.75)); W_=np.stack([x.ravel(),y.ravel()],-1)@G[:2,:2].T+G[:2,3]; return (ground(W_)-G[2,3]).reshape(x.shape)
def g3(a): return np.repeat(np.asarray(a,float)[:,None],3,1)
def fix(m):
    from halls.wood import heal; print('healed',heal(m)); return m
def keep(name,m,**k): fix(m); check(m,name); save(name if '/' in name else 'approach/'+name,m,**k)
# ---- stairs ----------------------------------------------------------------------------------------------------------------------
T_,CURB,F0,TR=2.293,.06,-13.51,.5; RI=(T_-CURB)/13; Y_=lambda i:F0+TR*(i-1); Z_=lambda i:-T_+RI*i      # height of the gate floor over the foot, tread, riser
JOINTS=[[-4.55,-2.77,-.53,1.83,3.93,4.30],[-4.67,-2.86,-1.03,.69,2.51,4.24],[-4.63,-2.04,-.2,1.59,3.36,4.23],[-4.55,-2.88,-1.12,.71,2.43,4.18],[-4.49,-3.62,-1.94,-.21,1.57,3.27,4.11],[-4.46,-2.75,-1.04,.66,2.35,4.08],[-4.40,-3.59,-1.92,-.2,1.52,3.19,4.04],[-4.37,-2.68,-.98,.7,2.37,4.0],[-4.33,-3.48,-1.87,-.17,1.48,3.15,3.98],[-4.27,-2.62,-1.02,.64,2.27,3.94],[-4.25,-3.11,-1.43,.22,1.70,3.2,3.93],[-4.19,-2.55,-.92,.67,2.26,3.90],[-4.13,-2.27,-.79,.99,1.5,2.95,3.87]]
XI=lambda s,y:(-4.03+.103*(y+7.02)) if s<0 else (3.69-.083*(y+7.02))      # inner edges of the side stones
def stairs():
    """thirteen steps of long stones, every one its own colour and grain: noses worn in waves, corners knocked off, black water runs on the faces, soil and a little moss in the open joints"""
    m=Mesh(); R=RNG(5); WR=Wave(310,.06,.30); WM=Wave(311,.12,.9)
    for i,J in enumerate(JOINTS,1):
        J=list(J); J[0]=min(J[0],XI(-1,Y_(i))-.12); J[-1]=max(XI(1,Y_(i))+.12,J[-2]+.2); zb=Z_(i-1)-.03 if i>1 else -T_-.05
        m.box((J[0],Y_(i)+.05,zb),(J[-1],Y_(i)+TR,Z_(i)-.045),'soil',tint=(.30,.27,.22),skip='zY')
        for j,(a,b) in enumerate(zip(J[:-1],J[1:])):
            dy,dz=R.normal(0,.010),R.normal(0,.006); g=R.uniform(.006,.012); s=i*17+j; tone=np.exp(R.normal(0,.045)); warm=R.normal(.034,.012); dark=R.random()**2*.35; zt=Z_(i)+dz; wb=Wave(300+s,.05,.35); wt=Wave(400+s,.2,1.2); sag=R.uniform(.001,.005); cx,hw=(a+b)/2,(b-a)/2; ph=R.uniform(0,6.28)
            def shade(P,N,zt=zt,zb=zb,wb=wb,wt=wt,dark=dark,s=s):
                up=np.clip(N[:,2],0,1); f=np.clip(-N[:,1],0,1); h=np.clip((zt-P[:,2])/(zt-zb-.03),0,1); edge=np.maximum(np.exp(-((zt-P[:,2])/(.016+.006*np.clip(wb(P),-1,1)))**2),.62*np.exp(-((hw-np.abs(P[:,0]-cx))/.020)**2))
                run=np.clip(.70*WR(P*A(1.,1.,.10)+s*.7)+.5*WM(P+s*.3)-.42+.8*dark,0,1)*np.clip(1.15-.5*h,0,1); face=(.53+.05*wb(P)-.40*np.clip((h-.74)/.26,0,1)+.04*wt(P))*(1-.46*run)*(1-edge)+.98*edge
                back=np.clip((P[:,1]-(Y_(i)+TR-.10))/.10,0,1); top=1.42+.09*wt(P)+.07*wb(P)-1.10*back**1.3; v=np.where(up>.5,top,face*f+.40*(1-f)); mo=(np.clip((h-.80)/.2,0,1)*np.clip(WM(P*1.3+9)-.35,0,1)*(up<.5))[:,None]; return np.maximum(g3(v)*A(1+warm,1,1-warm*1.4)*(1-mo*A(.35,.10,.75)),.03)*tone
            q=Mesh(); rbox(q,(a+g/2,Y_(i)+dy,zb),(b-g/2,Y_(i)+TR+.05,zt),'q_step',R.uniform(.012,.018),.045,(.0016,.0012,.0010),shade=shade,size=(.35,.35),skip='zY',chip=.014,seed=s,uv0=(R.uniform(0,2),R.uniform(0,2)))
            for B in q.b.values():      # worn down where people walk, in long waves
                for P in B['pos']: k=np.clip((P[:,2]-(zt-.05))/.05,0,1)*np.clip((Y_(i)+.20-P[:,1])/.20,0,1); u=(P[:,0]-cx)/hw; P[:,2]-=(k*(sag*(1-u*u)+.0008*(1+np.sin(P[:,0]*5.1+ph)))).astype('f4'); P[:,1]+=(k*.004*(1+np.sin(P[:,0]*3.3+ph*2))).astype('f4')
            m.join(q)
    # the low kerb of the gate floor and the floor behind it
    for a,b in zip((-4.2,-2.35,-.6,1.25,3.0),(-2.35,-.6,1.25,3.0,4.0)): wt=Wave(int(70+a*9)%97,.2,1.); rbox(m,(a+.006,-7.01,-.14),(b-.006,-6.35,-.002),'q_step',.014,.06,(.003,.002,.001),shade=lambda P,N,wt=wt:g3(1.50+.12*wt(P)),size=(.3,.4),seed=int(40+a*7),chip=.014)
    return m
def cheeks():
    """slanting side stones, smooth and pale, and the posts at their feet"""
    m=Mesh(); a=math.atan(RI/TR); 
    for s in (-1,1):
        L=5.62; xs=[XI(s,-7.9),XI(s,-7.9)+s*.43,XI(s,-12.75)+s*.43,XI(s,-12.75)]; zz=lambda y:-.10+(y+7.83)*RI/TR; m.add('solid',[(x,y,zz(y)-.03) for x,y in zip(xs,(-7.9,-7.9,-12.75,-12.75))],[(0,2,1),(0,3,2)] if s>0 else [(0,1,2),(0,2,3)],[(0,0),(0,1),(1,1),(1,0)],'soil',nrm=(0,-.3,1),tint=(.3,.27,.2))      # earth in the joints
        p0=A(0,-7.83,-.08); d=A(0,-math.cos(a),-math.sin(a)); up=A(0,-math.sin(a),math.cos(a)); Ls=[0,1.35,3.4,L] if s<0 else [0,1.75,3.3,L]
        for j,(u0,u1) in enumerate(zip(Ls[:-1],Ls[1:])):
            w=Wave(500+j+10*s,.3,1.6); w2=Wave(540+j,.05,.3); q=Mesh(); tn=(1.10,1.02,1.14)[(j+(s>0))%3]; rbox(q,(0,.007,-.5),(1,u1-u0-.007,0),'q_smooth',.014,.06,(.0025,.0015,.0008),shade=lambda P,N,w=w,w2=w2,tn=tn,L_=u1-u0:g3(tn*(1+.05*w(P)-.30*np.clip(w2(P*A(1,.4,1))-.45,0,1)-.20*np.clip(w(P*2.1+3)-.35,0,1)-.35*np.exp(-np.minimum(P[:,1],L_-P[:,1])/.018))*np.where(N[:,2]>.3,1,.74)),size=(.35,.35),skip='z',seed=j+5,chip=.022)
            for B in q.b.values():
                for i_,(P,Nn) in enumerate(zip(B['pos'],B['nrm'])):
                    P=P.astype(float); O=p0+d*(u0+P[:,1:2])+up*P[:,2:]; xi=XI(s,O[:,1]); O[:,0]=xi+s*.45*(P[:,0] if s>0 else 1-P[:,0]); B['pos'][i_]=O.astype('f4'); B['nrm'][i_]=(Nn@np.stack([A(1,0,0),d,up],1).T).astype('f4')
                if np.linalg.det(np.stack([A(1,0,0),d,up],1))<0: B['tri']=[T[:,::-1] for T in B['tri']]
            m.join(q)
        x0,x1=sorted((XI(s,-7.83),XI(s,-7.83)+s*.45)); rbox(m,(x0,-7.84,-.5),(x1,-7.0,-.08),'q_smooth',.01,.1,(.001,.001,0),size=(.25,.25),skip='zY',seed=3)
        # post with a low pyramid on top
        c,w_,z0,z1=((-4.83,-13.05),.255,Z_(1),-1.50) if s<0 else ((4.44,-12.98),.255,Z_(1),-1.50); wv=Wave(610+s,.06,.5); dark=.0 if s<0 else .42
        w5=Wave(630+s,.02,.07); w6=Wave(640+s,.10,.40)
        sh=lambda P,N,s=s,z1=z1,z0=z0:g3(np.where(N[:,2]>.35,1.05+.10*wv(P),(.70+.07*wv(P)+.05*w5(P))*(1-.35*np.exp(-((P[:,2]-z0)/.05)**2))))*A(1.,.97,.93)
        q=Mesh(); rbox(q,(c[0]-w_,c[1]-w_,z0-.16),(c[0]+w_,c[1]+w_,z1),'q_smooth' if s>0 else 'q_step',.020,.020,(.002,.0015,.001),shade=sh if s>0 else (lambda P,N:sh(P,N)*1.35),size=(.5,.8),skip='z',seed=77+s,chip=.01)
        mk=Mesh()      # blotches of black crust below the edge, ragged, paler towards the foot and the corners
        for bk,B in q.arrays().items():
            P=B['pos'].astype(float); T=B['tri']; k_=P[T].mean(1); nz=B['nrm'][T].mean(1)[:,2]; h=np.clip((z1-k_[:,2])/(z1-z0),0,1); side=np.where(np.abs(B['nrm'][T].mean(1)[:,1])>.6,np.abs(k_[:,0]-c[0]),np.abs(k_[:,1]-c[1])); k=(nz<.3)&(((1.05 if s>0 else -9.)+.55*w6(k_*A(1,1,.7))+.62*w5(k_*A(1,1,.45))-1.7*np.clip((h-.45)/.40,0,2)-1.1*np.exp(-((w_-side)/.035)**2)-1.5*np.exp(-(h/.05)**2))>0)
            if k.any(): u=np.unique(T[k]); re_=np.zeros(len(P),int); re_[u]=np.arange(len(u)); mk.add(bk,P[u],re_[T[k]],B['uv'][u]*1.7,'q_wall',nrm=B['nrm'][u],tint=(.80,.70,.72),size=(.2,.5)); o=0; [q.b[bk]['tri'].__setitem__(i,t[~k[sum(len(x) for x in [B2 for B2 in LT[:i]]):sum(len(x) for x in LT[:i])+len(t)]]) for LT in [list(q.b[bk]['tri'])] for i,t in enumerate(LT)]
        q.join(mk)
        for B in q.b.values():
            for i_,P in enumerate(B['pos']): r=np.maximum(np.abs(P[:,0]-c[0]),np.abs(P[:,1]-c[1]))/w_; k=np.clip((P[:,2]-(z1-.06))/.06,0,1); P[:,2]+=(k*.135*(1-np.clip(r,0,1)**1.35)).astype('f4')
        m.join(q)
    return m
# ---- pedestals of the foxes --------------------------------------------------------------------------------------------------------
PED=dict(z=[(1.692,2.02),(1.366,1.689),(1.046,1.363),(.743,1.014),(.443,.713),(.144,.413),(-.06,.114)],hw=[.84,1.03,1.20,1.19,1.235,1.285,1.33],fy=[-6.62,-6.74,-6.86,-6.85,-6.89,-6.94,-6.99],dp=[1.22,1.42,1.60,1.60,1.68,1.78,1.86])      # courses from the top: heights, half width, front, depth
def pedestal(s):
    """the lower four of six courses of pale dressed granite, leaning in; drips below the cornice. The two stepped ones on top, with the letters, are props/pedestal_gate_top"""
    m=Mesh(); xc=-5.42 if s<0 else 5.21; R=RNG(20+s); sp=[[],[],[],[-.92,.80],[-.80,.12,1.0],[-.55,.35,1.05],[-.2,.9]]
    for i,((z0,z1),hw,fy,dp) in enumerate(zip(PED['z'],PED['hw'],PED['fy'],PED['dp'])):
        if i<2: continue
        z1=PED['z'][i-1][0]-.005; cq=Mesh(); X=[-hw]+[x*(hw/1.2)*(1 if s<0 else -1) for x in sp[i]][::(1 if s<0 else -1)]+[hw]
        for j,(a,b) in enumerate(zip(X[:-1],X[1:])):
            w=Wave(700+i*9+j+50*(s>0),.25,1.4); w2=Wave(760+i*9+j,.04,.22); tone=np.exp(R.normal(0,.035)); wr=R.uniform(-.012,.022) if i>2 else 0
            def shade(P,N,w=w,w2=w2,i=i,z0=z0,z1=z1,tone=tone,wr=wr):
                h=(z1-P[:,2])/(z1-z0); run=np.clip(w2(P*A(1.,1.,.12))-.55,0,1)*np.exp(-h*(1.2 if i==3 else 2.2))*(.9 if i==3 else .55); foot=np.exp(-((1-h)/.10)**2)*(.10 if i<3 else .05); return g3((1+.060*w(P)+.07*w2(P*A(1,1,.5))-.30*np.clip(w(P*A(1,1,.3)*1.7+4)-.75,0,1))*(1-.62*run-foot-.30*np.exp(-((1-h)/.05)**2)*(i>2))*tone*(.93 if i>2 else 1.02))*np.stack([1+wr+.03*np.clip(w(P*1.3)-.4,0,1)*(i>3),np.ones(len(P)),1-wr*2.2-.10*np.clip(w(P*1.3)-.4,0,1)*(i>3)],-1)
            rbox(cq,(xc+a+.002,fy,z0),(xc+b-.002,fy+dp,z1),'q_smooth',.007,.07,(.0016,.0010,.0005),shade=shade,size=(.15,.25),skip='zY' if i else 'z',seed=i*7+j,chip=.004)
        nx=(PED['hw'][i-1]+.004)/hw if i>2 else 1.; bt=1-min(1.,nx) if i>2 else .012; df=max(.0,PED['fy'][i-1]-fy-.004) if i>2 else .01
        for B in cq.b.values():
            for P in B['pos']: h_=np.clip((P[:,2]-z0)/(z1-z0),0,1); P[:,0]+=(-(P[:,0]-xc)*bt*h_).astype('f4'); P[:,1]+=(df*h_*(P[:,1]<fy+dp*.5)).astype('f4')
        m.join(cq)
        if i>1: m.box((xc-hw+.05,fy+.06,z0-.03),(xc+hw-.05,fy+dp-.03,z0+.01),'soil',tint=(.35,.33,.3))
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
    """two rows of long granite stones before the garden; some are black with lichen, others pale"""
    m=Mesh(); R=RNG(8); zl=lambda x:.021*(x-4.); X=[3.94,4.90,5.93,6.52,7.35,8.05,8.9,10.2,11.3,12.6,13.7,15.]
    def sh(P,N,s): up=N[:,2]>.5; e=np.exp(-((P[:,2]-(-2.147+zl(P[:,0])))/.016)**2); mo=(np.exp(-((P[:,2]-(-2.285+zl(P[:,0])))/.03)**2)*np.clip(.3+.8*SW(P*1.7),0,1)*(~up))[:,None]; return (1-mo*A(.15,.25,.75))*g3(np.where(up,1.,.54*(1-e)+1.10*e))
    for j,(a,b) in enumerate(zip(X[:-1],X[1:])):
        k_=j%4 in (1,3,0) and j>0; course(m,-13.5,-2.37+zl((a+b)/2),-2.135+zl((a+b)/2),[a,b],.42,seed=300+j,mat='q_step' if not k_ else 'q_kerb',tone=(1.0,1.1),shade=sh,chip=.035,r=.022,amp=(.010,.007,.003),gap=.018,size=(.5,.6),hue=.01)
        m.quad('solid',[(a,-13.46,-2.15+zl(a)),(b,-13.46,-2.15+zl(b)),(b,-13.07,-2.15+zl(b)),(a,-13.07,-2.15+zl(a))],'soil',tint=(.3,.27,.2))
    for j,(a,b,mt) in enumerate(((4.72,6.55,'q_kerb'),(6.55,8.4,'q_crust'),(8.4,10.2,'q_kerb'),(10.2,12.1,'q_crust'),(12.1,13.9,'q_kerb'),(13.9,15.,'q_crust'))): z_=.024*((a+b)/2-5.); course(m,-13.06,-2.19+z_,-1.965+z_,[a,b],.26,seed=320+j,mat=mt,tone=(1.,1.08),shade=lambda P,N,s,mt=mt:g3(np.where(N[:,2]>.5,1.08,1.))*(A(.80,.70,.70) if mt=='q_crust' else A(1.,.97,.93)),chip=.02,gap=.014,size=(.4,.5),hue=.008)
    # left: low kerb before the basin house, plinth of the lantern
    course_(m,-13.30,-2.36,-2.245,split(-8.3,-5.2,.9,1.5,R),.13,seed=5,tone=(.75,.95),r=.014,mat='q_step',size=(.8,.8)); course_(m,-13.47,-2.36,-2.118,[-5.42,-4.52],.55,seed=6,tone=(.98,1.),shade=lambda P,N,s:g3(np.where(N[:,2]>.5,1.5,.85+.1*SV(P))),r=.02,mat='q_step',chip=.02)
    return m
def stain_(q,k,lo,drip):
    f=stain(k,lo,drip); w=Wave(47,.25,1.1)
    for B in q.b.values():
        for i,(P,t) in enumerate(zip(B['pos'],B['tint'])): P=P.astype(float); B['tint'][i]=(np.repeat(t.mean(1,keepdims=True),3,1)*f(P,None,0)*np.stack([1.05+.05*w(P),np.ones(len(P)),.86-.08*w(P)],-1)).astype('f4')
def odd_rows(x0,x1,rows,seed,slant=.055,cuts_=.28):
    """outlines of roughly squared blocks: rows [(lower z, upper z, width from, to, swing of the upper edge)], joints lean, tops arch; some blocks are cut in two. Coordinates from (x0, lowest z)"""
    R=RNG(seed); zb=rows[-1][0]; C=[]; lo=None; L=x1-x0; xs=np.linspace(0,L,int(L/.04))
    for z0,z1,a,b,amp in rows[::-1]:
        W_=Wave(int(R.integers(1e6)),.5,1.6); X=split(0,L,a,b,R); up=np.full(len(xs),z1-zb)+(amp*.5*W_(np.c_[xs,0*xs,0*xs]) if amp else 0); lean=R.normal(0,slant,len(X)); lean[0]=lean[-1]=0
        if amp:
            for p,q in zip(X[:-1],X[1:]): k=(xs>=p)&(xs<=q); u=(xs[k]-p)/(q-p); up[k]+=amp*(R.uniform(.2,1.)*np.sin(np.pi*u)**.6-.5)+R.normal(0,amp*.3)
        lo_=np.full(len(xs),z0-zb) if lo is None else lo
        for i,(p,q) in enumerate(zip(X[:-1],X[1:])):
            k=(xs>p+.01)&(xs<q-.01); f=lambda x,c:np.interp(x,xs,c); top=np.r_[[[p+lean[i],f(p+.012,up)]],np.c_[xs[k],up[k]],[[q+lean[i+1],f(q-.012,up)]]]; bot=np.r_[[[p-lean[i],f(p+.012,lo_)]],np.c_[xs[k],lo_[k]],[[q-lean[i+1],f(q-.012,lo_)]]]; g=Polygon(np.r_[bot,top[::-1]]).buffer(0)
            if R.random()<cuts_ and q-p>.42: t=R.uniform(.35,.65); h=(z1-z0)*R.uniform(.4,.6)+z0-zb; cut=Polygon([(p-.2,h+R.normal(0,.03)),(q+.2,h+R.normal(0,.03)),(q+.2,h+5),(p-.2,h+5)]); C+=[g.intersection(cut),g.difference(cut)]
            else: C.append(g)
        lo=up
    return C
def weather(q,x0,z0,z1,dark,drip,moss,seed):
    """what rain does to a wall: black violet clouds that start at the top and run down, pale lime drips through them, moss in the joints"""
    a,b,c,d=Wave(seed,.30,1.3),Wave(seed+1,.05,.20),Wave(seed+2,.03,.08),Wave(seed+3,.18,.7)
    for B in q.b.values():
        for i,(P,t) in enumerate(zip(B['pos'],B['tint'])):
            P=P.astype(float); t=np.array(t,float); v=np.clip(dark+.62*a(P*A(1,1,.45)+seed)+.30*b(P*A(1,1,.14)),0,1)[:,None]; pale=np.clip(1.1*c(P*A(1,1,.10))+.5*b(P*A(1,1,.2)+3)-1.15,0,1)[:,None]*drip*v; n=t.mean(1,keepdims=True); k=n*(1-v)*A(1.03,1.,.90)+n*v*A(.235,.195,.205)+pale*A(.62,.60,.58)*n; deep=(P[:,1]>q.face+.018)[:,None]; mo=(np.clip(d(P)+moss,0,1)*np.clip(.6+.5*c(P),0,1))[:,None]*np.where(deep,1.,.35); B['tint'][i]=(k*(1-mo)+mo*A(.13,.125,.030)*n*1.6).astype('f4')
def stains(q,level,seed,mat='q_wall',tint=(1.15,1.1,1.1)):
    """where water runs the stone carries the black crust of `q_wall`: whole faces change their surface, with a ragged edge"""
    a,b=Wave(seed,.35,1.5),Wave(seed+1,.05,.22); m2=Mesh()
    for bk,B in q.arrays().items():
        P=B['pos'].astype(float); T=B['tri']; c=P[T].mean(1); k=(level+.62*a(c*A(1,1,.40))+.42*b(c*A(1,1,.35)))>0
        if not k.any(): continue
        u=np.unique(T[k]); re_=np.zeros(len(P),int); re_[u]=np.arange(len(u)); m2.add(bk,P[u],re_[T[k]],B['uv'][u],mat,nrm=B['nrm'][u],tint=np.array(tint)*(.75+.35*(B['tint'][u].mean(1,keepdims=True))),size=B['size'][u]); o=0
        for i,t in enumerate(q.b[bk]['tri']): n=len(t); q.b[bk]['tri'][i]=t[~k[o:o+n]]; o+=n
    q.join(m2)
def split_wall(m,x0,x1,z0,z1,y,size,seed,mat,tone,flat=1.6,joint=.012,out=.03,cream=.1,jit=.30,cells=None,grid=.07,soft=.012):
    """stones split flat and fitted: cells of scattered points with sharp corners, each face a plane of its own"""
    import shapely; R=RNG(seed); L,H=x1-x0,z1-z0; nx,ny=int(L/(size*flat)),max(1,int(round(H/size))); gx,gy=np.meshgrid(np.arange(-1,nx+1),np.arange(-1,ny+1)); p=np.stack([(gx+.5*(gy%2)+.25+R.uniform(-jit,jit,gx.shape))*L/nx,(gy+.5+R.uniform(-jit*.66,jit*.66,gx.shape))*H/ny],-1).reshape(-1,2); S=A(1/flat,1.); m.box((x0,y+.03,z0),(x1,y+.06,z1),'soil',tint=(.30,.28,.24),skip='xXYzZ')
    for c in cells or shapely.voronoi_polygons(shapely.MultiPoint(p*S),extend_to=rect(-1,-1,L/flat+1,H+1)).geoms:
        g=(c if cells else affinity.scale(c,flat,1,origin=(0,0))).intersection(rect(0,0,L,H+.1)).buffer(-joint/2-soft/2,join_style='mitre').buffer(soft/2,3)
        if g.area<.004: continue
        g=max(getattr(g,'geoms',[g]),key=lambda h:h.area); c0=np.array(g.centroid.coords[0]); t=R.normal(0,.010); tx,ty=R.normal(0,.035,2); w=Wave(int(R.integers(1e6)),.04,.25); tn=R.uniform(*tone); h=R.normal(0,.02)+cream*R.random(); q=Mesh(); rim=g.buffer(-.012,join_style='mitre'); f=lambda P:out+t+tx*(P[:,0]-c0[0])+ty*(P[:,1]-c0[1])+.004*w(np.c_[P,0*P[:,0]])
        for cell in _grid(rim if not rim.is_empty else g,grid):
            for T in tris(cell): z=f(T); q.add('solid',np.c_[T,z],[(0,1,2)],T,mat,nrm=(0,0,1),size=(1,1))
        r=np.array(g.exterior.segmentize(min(.06,grid)).coords); r=r if g.exterior.is_ccw else r[::-1]; d=unit(np.gradient(r,axis=0)); n=np.c_[d[:,1],-d[:,0]]; r2=r-n*.013; E=np.stack([np.c_[r,np.full(len(r),-.01)],np.c_[r,f(r)-.010],np.c_[r2,f(r2)]]); skin(q,E,mat,uv=E[...,:2],size=(1,1))
        for B in q.b.values():
            for i,P in enumerate(B['pos']): v=1+.10*w(P.astype(float)*A(1,1,0)+2.); B['tint'][i]=(g3(v*tn)*A(1+h,1,1-1.6*h)).astype('f4')
        m.join(q,frame((x0,y,z0),(1,0,0),(0,0,1),(0,-1,0)))
def _grid(g,s):
    a,b,c,d=g.bounds
    for i in range(int(np.floor(a/s)),int(np.ceil(c/s))):
        for j in range(int(np.floor(b/s)),int(np.ceil(d/s))):
            h=g.intersection(rect(i*s,j*s,(i+1)*s,(j+1)*s))
            if h.area>1e-8: yield h
def terraces():
    """walls left and right as the picture shows them"""
    m=Mesh(); R=RNG(12)
    # left, upper wall: cover stones, two courses of pale stones of all shapes
    course(m,-7.72,-.19,-.045,split(-15,-4.5,1.1,1.9,R),.40,seed=21,mat='q_smooth',tone=(.42,.55),shade=stain(.62,.12,.35),size=(.3,1.),r=.01,amp=(.003,.003,.001),chip=.008); 
    Y=-7.62; m.box((-15,Y+.05,-1.4),(-4.5,Y+.1,-.15),'soil',tint=(.3,.28,.25),skip='xXYzZ')
    rows=[(-.49,-.20,.28,.85,.03),(-.80,-.49,.30,.95,.06),(-1.2,-.80,.4,.9,.05)]; q=Mesh(); split_wall(q,-15.,-4.5,-1.2,-.20,Y,.235,22,'q_smooth',(.98,1.30),cells=odd_rows(-15.,-4.5,rows,26,.065,.20),joint=.005,cream=.045,grid=.045,soft=.04,out=.035); q.face=Y-.035; weather(q,-15.,-1.2,-.2,-.20,.5,-.42,460); stains(q,-1.02,461); m.join(q)
    for k,(z0,z1) in enumerate(()): course(m,Y,z0,z1,split(-15,-4.5,.30,.95,R),.2,seed=22+k,mat='q_smooth',tone=(.62,.92),shade=stain(.42,-.22,.5),cream=.13,r=.012,amp=(.006,.006,.002),gap=.004,size=(.9,.8))
    # left, lower wall: large dark blocks, run with black
    course(m,-9.02,-1.265,-1.14,split(-15,-4.5,1.2,2.,R),.45,seed=31,mat='q_smooth',tone=(.46,.60),shade=stain(.62,.12,.35),size=(.3,1.),r=.01,amp=(.003,.003,.001),chip=.008); Y=-8.95; m.box((-15,Y+.05,-2.5),(-4.5,Y+.1,-1.2),'soil',tint=(.3,.28,.25),skip='xXYzZ')
    for k,(z0,z1) in enumerate(((-1.60,-1.27),(-1.95,-1.605),(-2.36,-1.955))): course(m,Y,z0,z1,split(-15,-4.5,.7,1.3,R),.2,seed=32+k,mat='q_step',tone=(.37,.49),shade=stain(.52,.05,.30),r=.010,gap=.004,amp=(.004,.004,.002),chip=.006,size=(.3,1.0),cream=.02)
    # right: cover stones, a course of pale blocks, below them rough dark stones with moss
    course(m,-7.42,-.235,-.085,split(4.55,16,1.2,2.,R),.40,seed=41,mat='q_smooth',tone=(.31,.44),shade=stain(.62,.15,.35),size=(.3,1.),r=.012,amp=(.004,.003,.001),chip=.01); Y=-7.32; m.box((4.55,Y+.06,-1.7),(16,Y+.1,-.15),'soil',tint=(.28,.26,.22),skip='xXYzZ')
    rows=[(-.60,-.245,.20,.70,.045),(-.99,-.60,.30,.95,.08),(-1.72,-.99,.45,1.05,.10)]; C=odd_rows(4.55,16.,rows,46); up_=[c for c in C if c.centroid.y>1.09]; dn_=[c for c in C if c.centroid.y<=1.09]
    for cs,mt,tn,dk,dr,mo,k_ in ((up_,'q_smooth',(.66,1.08),.02,.5,-.75,1.),(dn_,'q_wall',(1.15,1.60),.10,.25,-.42,1.)): q=Mesh(); split_wall(q,4.55,16.,-1.72,-.245,Y,.31,45,mt,tn,cells=cs,joint=.009,cream=.045,grid=.045,soft=.05,out=.035); q.face=Y-.035; weather(q,4.55,-1.7,-.24,dk,dr,mo+.22,430); mt=='q_smooth' and stains(q,-.30,441); recolor(q,lambda b,P,t:t*k_); m.join(q)      # the lower ones are darker and damper
    # returns at both ends
    for yaw,x0,a,b,z0,z1 in ((-math.pi/2,-15.,7.66,9.0,-2.4,-1.265),(-math.pi/2,-15.,3.2,7.66,-2.4,-.19),(math.pi/2,16.,-7.35,-3.7,-1.9,-.235)):
        e=Mesh(); zs=np.linspace(z0,z1,int(round((z1-z0)/.30))+1)
        for k,(p,q_) in enumerate(zip(zs[:-1],zs[1:])): course(e,0.,p,q_-.006,split(a,b,.5,1.1,R),.2,seed=60+k+int(a),tone=(.55,.85),shade=stain(.5,.1,.3),cream=.05,r=.012,amp=(.005,.004,.002),gap=.008,size=(1.2,1))
        course(e,-.07,z1,z1+.145,split(a,b,1.,1.7,R),.40,seed=80+int(a),tone=(.8,1.),shade=stain(.45,.05),size=(1,1),r=.01,amp=(.003,.003,.001)); m.join(e,place((x0,0,0),yaw))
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
    m=Mesh(); R=RNG(61); gx,gy=.0050,.0016; L=lambda y:-4.3+(y+13.67)*(-3.78+4.3)/(-17.6+13.67); Rr=lambda y:4.01+(y+13.91)*(3.41-4.01)/(-17.71+13.91); g=.005
    def slab(c,tone,mat='q_pave',sz=(.25,.35)):
        c=np.asarray(c,float); k=c.mean(0); c=c+(k-c)*np.minimum(.5,A(gx,gy)/2/np.maximum(np.abs(c-k),1e-6)); dz=R.normal(0,.0012); w=Wave(int(R.integers(1e6)),.3,1.5)
        n=5; u=np.linspace(0,1,n); U,V=np.meshgrid(u,u); P=(c[0]*(1-U)[...,None]+c[1]*U[...,None])*(1-V)[...,None]+(c[3]*(1-U)[...,None]+c[2]*U[...,None])*V[...,None]; P3=np.concatenate([P,(gz(P[...,0],P[...,1])+dz)[...,None]],-1); skin(m,P3,mat,uv=P,tint=g3(tone*(1+.02*w(P3.reshape(-1,3)))),size=sz)
    y=-13.56; k=0
    while y>-26.1:
        d=.53; y2=y-d; W_=(Rr(y)-L(y)-.66)/8
        for a,b in ((0,1),(9,10)): x=lambda yy,t:(L(yy)+.33*t if a==0 else Rr(yy)-.33*(1-t)); slab([(x(y2,0),y2),(x(y2,1),y2),(x(y,1),y),(x(y,0),y)],R.uniform(.96,1.03))
        xs=[0]+[(i+(.5 if k%2 else 0.)) for i in range(0 if k%2 else 1,8)]+[8]
        for a,b in zip(xs[:-1],xs[1:]): X=lambda yy,t:L(yy)+.33+t*(Rr(yy)-L(yy)-.66)/8; slab([(X(y2,a),y2),(X(y2,b),y2),(X(y,b),y),(X(y,a),y)],R.uniform(.955,1.045))
        y=y2; k+=1
    y=-14.92; k=0
    while y>-26.1:
        y2=y-.53; x1=L(y); x=x1-.9*(.5 if k%2 else 1.); xs=[x1]
        while xs[-1]>-16: xs.append(xs[-1]-(1.0 if len(xs)>1 else (.5 if k%2 else 1.)))
        for b,a in zip(xs[:-1],xs[1:]): dx=L(y2)-L(y) if b==x1 else 0; slab([(a,y2),(b+dx,y2),(b,y),(a,y)],R.uniform(.94,1.05))
        y=y2; k+=1
    # rough strip at the foot, bed below everything, gravel and the floor of the basin house
    sheet_(m,lambda X,Y:0*X+Z0-.011,np.arange(-16,-4.1,.10),np.arange(-14.92,-13.28,.10),'q_rough',lambda P:g3(.94+.05*GW(P))*A(1.02,.98,.90),size=(.1,.2))
    sheet_(m,lambda X,Y:np.where(Y<-13.4,gz(X,Y),Z0)-np.where((Y>-15.5)&(X<-3.9),.045,.008),np.linspace(-16,4.2,41),np.linspace(-26.3,-9.,70),'q_pave',lambda P:g3(np.full(len(P),.30)))
    sheet_(m,lambda X,Y:0*X+Z0+.03,np.arange(-9,-4.4,.08),np.arange(-13.2,-8.9,.08),'q_gravel',lambda P:g3(.55+.06*GW(P)),size=(0,.3))
    P=[(-16,-13.25),(-7.72,-13.25),(-7.02,-9.5),(-16,-9.5)]; q=Mesh(); plate(q,Polygon(P),.12,'q_pave',.008,2,move(0,0,Z0-.03),tint=(.52,.52,.55),size=(.3,.5)); m.join(q)
    return m
def setts():
    """small square stones in flat arcs to the right of the lane"""
    m=Mesh(); R=RNG(71); S=Mesh(); r=Wave(5,.02,.05); k=[]; T=[]; s=.098; Rr=lambda y:4.01+(y+13.91)*(3.41-4.01)/(-17.71+13.91); zg=lambda x,y:gz(x,y)+.020*np.clip(x-4.,0,8)*np.clip((y+21.)/4.,0,1)-.004; rad=2.2
    for v in range(6):      # low cushion with a skirt, 48 faces
        q=Mesh(); h=s/2-.0056; u=A(-1,-.84,.84,1); U,V=np.meshgrid(u,u); P=np.stack([U*h,V*h,-.006*(np.abs(U)>.9)-.006*(np.abs(V)>.9)+.0012*r(np.stack([U.ravel()*h,V.ravel()*h,np.full(16,v*.3)],-1)).reshape(4,4)],-1); P[[0,0,-1,-1],[0,-1,0,-1],:2]*=.90; skin(q,P,'q_pave',uv=P[...,:2],tint=(.80,.80,.78),size=(.2,.4)); E_=np.r_[P[0],P[1:,-1],P[-1,-2::-1],P[-2:0:-1,0]]; E_=np.r_[E_,E_[:1]]; lo=E_.copy(); lo[:,2]=-.03; skin(q,np.stack([lo,E_]),'q_pave',tint=(.62,.61,.60),size=(.4,.5)); k.append(q)
    for ix in range(-2,12):
        for iy in range(-4,149):      # columns of arcs, each 1.3 m wide
            x0=4.0+1.41*ix; y0=-26.2+iy*s*1.02; n=14+iy%2
            for j in range(n):
                a=(j-(n-1)/2)*s*1.0/rad; x=x0+rad*math.sin(a); y=y0+rad*(math.cos(a)-1); 
                if y<-26.25 or y>-13.53 or x<Rr(y)+.01: continue
                T.append((R.integers(6),(x+R.normal(0,.0015),y+R.normal(0,.0015),R.normal(0,.0015)),-a+R.normal(0,.018)+math.pi/2*R.integers(4),np.exp(R.normal(0,.09))))
    from halls.wood import many
    Pxy=A(*[t[1] for t in T]); zz=zg(Pxy[:,0],Pxy[:,1])+Pxy[:,2]; sl=np.degrees(np.arctan((gz(Pxy[:,0],Pxy[:,1]+.3)-gz(Pxy[:,0],Pxy[:,1]-.3))/.6)); T=[(i,place((p[0],p[1],z))@turn('x',s_)@turn('z',math.degrees(a)),t) for (i,p,a,t),z,s_ in zip(T,zz,sl)]
    for v in range(6): Q=[(M,t) for i,M,t in T if i==v]; many(m,k[v],[q[0] for q in Q],tint=[(q[1],q[1],q[1]*1.0) for q in Q])
    sheet_(m,lambda X,Y:zg(X,Y)-.013,np.linspace(2.0,20,50),np.linspace(-26.3,-13.4,60),'q_pave',lambda P:g3(np.full(len(P),.46))); print('setts',len(T)); return m
# ---- small things ------------------------------------------------------------------------------------------------------------------
def feet():
    """stones below the two red lanterns, the dark stone with the inscription side turned away, the fence of the gate floor"""
    m=Mesh(); R=RNG(91); pale=lambda P,N,s:g3(np.where(N[:,2]>.5,1.05,.80+.05*SW(P)))
    for x,z,sd in ((-5.73,-1.49,1),(5.25,-1.455,2)):
        wv=Wave(820+sd,.05,.5); sh=lambda P,N,wv=wv:g3(np.where(N[:,2]>.5,1.04,.80+.05*wv(P)-.10*np.clip(wv(P*A(1,1,.2)),0,1)))*A(1,1,.95); rbox(m,(x-.44,-12.40,z-.33),(x+.44,-11.5,z),'q_smooth',.02,.07,(.003,.002,.001),shade=sh,size=(.5,.5),seed=sd,chip=.006,skip='z'); rbox(m,(x-.60,-12.55,z-.72),(x+.55,-11.35,z-.335),'q_smooth',.02,.07,(.003,.002,.001),shade=sh,size=(.6,.5),seed=sd+4,chip=.006,skip='z')
        if x<0: rbox(m,(x-.74,-12.9,z-.80),(x+1.3,-11.3,z-.66),'q_smooth',.02,.07,(.004,.003,.001),shade=lambda P,N:g3(np.where(N[:,2]>.5,.95,.6)),size=(.6,.5),seed=9)
    # dark slab, run with white
    w,w2,w3=Wave(830,.03,.16),Wave(831,.012,.035),Wave(833,.15,.6)
    x0,x1=on(1110.5,600,1,-8.08)[0],on(1171,600,1,-8.08)[0]; zt,zb=on(1130,533.5,1,-8.08)[2],on(1146,647.5,1,-8.34)[2]; a0,a1=on(1097,655,1,-7.62)[0],on(1196,655,1,-8.34)[0]
    def dark(P,N):
        x=P[:,0]-x0-.03*(P[:,2]-zb); big=.60*np.exp(-((x-.13)/.07)**2)+.42*np.exp(-((x-.33)/.05)**2)*np.clip((zt-.8-P[:,2])/.6,0,1)+.25*np.exp(-((x-.66)/.05)**2); fine=np.clip(.55*w(P*A(1.,1.,.045))+.45*w2(P*A(1.,1,.06))+.25*w3(P*A(1,1,.4)),-1,1.6); v=np.clip(big*(1+.45*fine)+.20*np.clip(fine-.10,0,1)+.02,0,.85); return A(.108,.098,.108)*(1-v[:,None])+A(.34,.36,.40)*v[:,None]
    q=Mesh(); rbox(q,(x0,-8.08,zb-.05),(x1,-7.84,zt),'q_smooth',.02,.022,(.0016,.0010,.0006),shade=dark,size=(.3,.2),chip=.012,skip='z',seed=3)
    for B in q.b.values():
        for P in B['pos']: P[:,2]+=((P[:,2]-zb)/(zt-zb)*.10*(P[:,0]-x0)).astype('f4')
    m.join(q); rbox(m,(a0,-8.34,-1.60),(a1,-7.62,zb),'q_wall',.02,.06,(.003,.002,.001),shade=lambda P,N:A(.62,.55,.55)*g3(1+.12*SW(P)),size=(.3,.6),seed=6,chip=.010)
    # fence of stone posts with a flat rail behind the hedges, barrels behind it stand on wood
    for a,b in ((-15.,-4.95),(5.2,16.)):
        course(m,-6.36,.60,.745,split(a,b,1.3,1.9,R),.24,seed=int(95+a),tone=(.66,.85),shade=stain(.45,.05),size=(1.2,1))
        for x in np.arange(a+.1,b,.40): rbox(m,(x-.11,-6.33,.0),(x+.11,-6.16,.61),'q_stone',.015,.09,(.004,.003,.001),tint=(.78,.77,.74),size=(1.,1.),skip='zZY',seed=int(x*10)%90)
    for a,b in ((-15.,-4.95),(5.2,16.)): m.quad('solid',[(a,-6.02,-.05),(b,-6.02,-.05),(b,-6.02,.72),(a,-6.02,.72)],'plaster',size=(0,.4))      # whitewashed boards behind the posts
    for x in np.arange(5.5,7.,.5): rbox(m,(x*1.0-.3,-10.45,-1.78),(x+.19,-10.15,-1.42+.10*(x-5.5)),'q_step',.012,.08,(.003,.002,.001),tint=(.95,.93,.88),size=(.6,.6),seed=int(x*10))
    bar_=lambda a,b,r,mat,t:tube(m,[a,b],r,mat,12,tint=t); bar_((5.3,-5.95,.80),(16,-5.95,.80),.06,'sumi_old',(1.2,1.2,1.3)); return m
def wires():
    """what hangs on the gate all year: wires of the gutters, lightning conductors down both roofs, a pipe on the lower wall"""
    m=Mesh()
    tube(m,[on(5,711.5,1,-9.06),on(39,711,1,-9.06)],.009,'paper',8,tint=(.8,.8,.8))
    # a small funnel at the front end of both side gutters, held by a strap; the wire hangs from its rim
    from halls.gate import ROOF; from coat import gate_z
    for s in (-1,1):
        c=A(s*8.13,-3.46,8.50); c[2]=gate_z(c[None])[0,2]; lathe(m,[(.030,-.33),(.036,-.33),(.040,-.14),(.050,-.10),(.092,-.03),(.100,0),(.092,0),(.044,-.09),(.034,-.14)],'q_patina',at=c,n=20,tint=(.75,.95,1.05)); tube(m,[c+A(-s*.07,.10,-.03),c+A(-s*.16,.24,.0)],.022,'q_patina',8,tint=(.35,.35,.35)); tube(m,[c+A(s*.07,-.05,-.325),c+A(0,0,-.315),c+A(-s*.16,.22,-.25)],.013,'sumi_old',6,tint=(.9,.9,1.)); t=np.linspace(0,1,9); e=A(s*8.19,-3.42,3.43); w=c+A(s*.045,-.04,-.32); tube(m,w+(e-w)*t[:,None],.0060,'iron',6,tint=(8,8,8.6))
    # lightning conductors: over the ridge, down its face, in a bow across the bark
    grey=(.27,.25,.24)
    for s in (-1,1):
        t=np.linspace(0,.80,36); x=5.25+.25*t+.95*t**2.2; y=.30+(3.9-.30)*t**1.25; z=ROOF.F(6.2-y,8.29-x); tube(m,gate_z(np.c_[s*x,-y,z+.016]),.0088,'paper',8,tint=tuple(1.35*g for g in grey)); tube(m,gate_z(np.array([(s*5.25,.30,13.62),(s*5.25,0,13.66),(s*5.25,-.30,13.62),(s*5.25,-.42,13.35),(s*5.25,-.33,13.05)],float)),.0070,'paper',6,tint=grey)
    mw=Mesh.load(GEO+'/halls/gate_wing.npz'); RF=[]
    for b_,B in mw.arrays().items(): k=np.isin(B['mat'][:,0],[mw.names.index(n) for n in ('q_bark','sumi_old','copper_brown') if n in mw.names]); t_=B['tri'][k[B['tri'][:,0]]]; RF.append(B['pos'][t_].astype(float))
    RF=np.concatenate(RF); RF=RF[(np.abs(RF[:,0,0])<11.5)&(RF[:,:,2].max(1)>2.8)&(RF[:,:,1].min(1)<.4)]; e1,e2=RF[:,1]-RF[:,0],RF[:,2]-RF[:,0]
    def touch(u,v,up=.022):
        d=unit(on(u,v,1,0.)-EYE); h=np.cross(d,e2); a=(e1*h).sum(1); f=1/np.where(np.abs(a)<1e-12,1e-12,a); s_=EYE-RF[:,0]; x=f*(s_*h).sum(1); q_=np.cross(s_,e1); y=f*(q_@d); t_=f*(e2*q_).sum(1); ok=(x>=-1e-6)&(y>=-1e-6)&(x+y<=1+1e-6)&(t_>1); return EYE+d*(t_[ok].min()-up) if ok.any() else None
    for top,foot,end in (((318.5,434.5),(317,451.5),(286,487.5)),((962.5,434.),(964,449.),(989.5,477.))):
        t=np.linspace(0,1,22)[:,None]; L_=np.array(foot)+(np.array(end)-foot)*t; d=np.array(end)-foot; L_=L_+unit(A(-d[1],d[0]))*(1 if d[0]>0 else -1)*np.sin(np.pi*t)*2.2; P=[touch(*q) for q in np.r_[[top+(np.array(foot)-top)*k for k in (.06,.3,.55,.8)],L_]]; P=np.array([p for p in P if p is not None]); a=P[0]; tube(m,np.r_[[a+A(0,.50,.0),a+A(0,.16,.03)],P],.0105,'paper',7,tint=grey)
    return m
# ---- plants ----------------------------------------------------------------------------------------------------------------------
def recolor(m,f):
    for b,B in m.b.items():
        for i,t in enumerate(B['tint']): B['tint'][i]=f(b,np.asarray(B['pos'][i],float),np.array(t,float)).astype('f4')
    return m
def clumps(m,s,amp,seed,val=.25,hole=.06,axis='line',h=.45,pal=((1.,1.,1.),(1.35,1.,.8),(.80,.95,.9),(1.9,1.25,.75)),twig=.5,mixed=.30,dark=.42,dust=.0,nv=6):
    """breaks a clipped surface up into the heads it is made of: every clump swells, has its own colour, some are missing; leaves of mixed size, dark gaps, bare twigs that stand out"""
    from scipy.spatial import cKDTree; from plants import twigset
    R=RNG(seed); B=m.b['leaf']; O=np.concatenate([p.reshape(-1,nv,3)[:,0] for p in B['pos']]).astype(float); n=max(8,int(len(O)*0+np.ptp(O[:,0])*(np.ptp(O[:,1])+2*np.ptp(O[:,2]))/(s*s)*1.25)); C=O[R.choice(len(O),min(n,len(O)),replace=False)]; T=cKDTree(C); big=R.random(len(C)); col=np.exp(R.normal(0,val,len(C)))[:,None]*np.array(pal)[R.choice(len(pal),len(C),p=[.45,.25,.22,.08])]; lack=R.random(len(C))<hole
    ax=(lambda P:unit(np.stack([0*P[:,0],P[:,1],(P[:,2]-h*.45)*1.2],-1)+1e-6)) if axis=='line' else (lambda P:unit(P-A(0,0,h*.30)))
    for i in range(len(B['pos'])):
        P=B['pos'][i].reshape(-1,nv,3).astype(float); o=P[:,0]; d,k=T.query(o); u=np.clip(1-(d/s)**2,0,1); nn=ax(o); z=R.lognormal(0,mixed,len(o)); P=o[:,None]+(P-o[:,None])*z[:,None,None]+(nn*(amp*(u*(.35+.9*big[k])-.45)-np.where(lack[k],amp*1.3,0))[:,None])[:,None]; B['pos'][i]=P.reshape(-1,3).astype('f4')
        t=B['tint'][i].reshape(-1,nv,3)*(col[k]*((1-dark)+1.5*dark*u)[:,None]*np.where(lack[k],.35,1.)[:,None])[:,None]; 
        if dust: v=np.clip(nn[:,2],0,1)*dust; t=t*(1-v[:,None,None])+v[:,None,None]*A(2.1,1.45,1.15)
        B['tint'][i]=t.reshape(-1,3).astype('f4')
    k=np.where(R.random(len(C))<twig)[0]; nn=ax(C[k]); D=unit(nn+A(0,0,.45)+R.normal(0,.35,(len(k),3))); twigset(m,C[k]-nn*.05,D,R.uniform(.07,.15,len(k)),.0026,tint=(1.5,1.35,1.15)); return m
PARTS=[]
def part_at(name,m,M): PARTS.append((name,m,np.asarray(M)))
def hedges():
    """the clipped rows on the walls: shaggy, olive above, dark between the stems, with shoots that stand out"""
    from plants import hedge,coat,dome,azalea
    m=Mesh(); R=RNG(5)
    def row(x0,x1,y,z,h,seed,ends,base=(1.95,1.16,.90),w=.58,lump=.060,amp=.065,M_h=None):
        L=x1-x0; q=hedge(L,w,h,(.027,.0135),seed,base,mat='grass',foot=.13,rnd=.10,lump=lump,cover=1.9,hexa=False,sprig=.030,ends=ends,deep=.13,old=.07,oldc=(1.9,.75,.55)); v=Wave(seed+60,.4,2.2); c2=Wave(seed+160,.035,.13); c3=Wave(seed+170,.10,.45)
        recolor(q,lambda b,P,t:t*(g3((.78+1.05*np.clip((P[:,2]-.10)/(h*.80),0,1)**1.3)*(1+.16*v(P))*np.exp(.30*c2(P)))*np.stack([1+.16*np.clip(v(P*1.7),-1,1),np.ones(len(P)),1-.1*np.clip(v(P*1.7),-1,1)],-1) if b=='leaf' else 1.))
        clumps(q,.095,amp,seed+300,.13,.10,'line',h,twig=.55,mixed=.34,dark=.28,nv=4,pal=((1.,1.,1.),(1.14,.97,.88),(.88,.95,.95),(1.22,1.02,.84)))
        for B in q.b.values():
            for P in B['pos']: k_=np.clip(P[:,2]/h,0,1); w_=c3(P*A(1,.6,0)); P[:,1]-=(.045*c3(P+.7)*k_).astype('f4'); P[:,2]+=((.030*v(P*A(1,0,0))+.050*w_)*k_).astype('f4')
        part_at('hedge_front_%d'%(seed-11),q,M_h if M_h is not None else place(((x0+x1)/2,y,z)))
    row(-15,-4.60,-7.42,-.06,.47,11,'r'); row(4.78,7.95,-7.12,-.10,.44,12,'lr',(1.95,1.16,.90)); row(9.3,16.,-7.12,-.10,.46,13,'l',(1.0,1.15,.55)); row(-15,-4.95,-8.72,-1.17,.47,14,'r',(1.22,.80,.58),.62,.018,.030)
    t=math.atan2(-1.05+2.02,3.7); row(-2.1,2.1,0,-.12,.50,15,'lr',(1.10,.74,.54),.34,.03,.035,frame((-5.03,-10.30,-1.46),(0,math.cos(t),math.sin(t)),(-1,0,0),(0,-math.sin(t),math.cos(t)))@move(0,0,-.12))
AZ=[(7.84,-8.6,-1.48,1.15,.75,0),(9.49,-7.6,-1.32,.94,.53,1),(10.48,-8.,-1.34,1.14,.62,2),(7.08,-9.7,-1.64,.96,.58,0),(8.90,-8.55,-1.45,1.,.50,1),(8.30,-9.65,-1.60,.94,.44,2),(9.90,-9.35,-1.52,.92,.42,0),(5.53,-12.62,-2.03,.84,.47,3),(6.22,-11.65,-1.88,.68,.40,4),(6.63,-12.40,-1.95,.84,.53,3),(7.46,-12.0,-1.88,.67,.52,4),(8.09,-12.3,-1.91,1.07,.58,4),(10.9,-8.9,-1.45,.72,.66,1),(11.6,-10.2,-1.6,1.,.6,2)]
def azaleas():
    """round bushes, each clipped by hand: yellow-green above, rust and holes below"""
    from plants import azalea
    m=Mesh(); R=RNG(6); base=[(1.42,1.16,.46),(1.72,1.42,.42),(1.62,1.30,.44),(1.85,1.14,.50),(1.62,1.14,.50)]
    for i,(x,y,z,w,h,c) in enumerate(AZ):
        q=azalea(w/2*.98,h*1.02,40+i,1.15,base=base[c]); v=Wave(640+i,.12,.6); c2=Wave(740+i,.028,.085); ang=R.uniform(0,6.28); M=place((x,y,z-.02),ang)
        clumps(q,.058,.016,500+i,.13,.025,'dome',h,twig=.10,mixed=.26,dark=.26,dust=.03,pal=((1.,1.,1.),(1.15,1.02,.85),(.88,.96,.95),(1.35,1.1,.85))); recolor(q,lambda b,P,t,v=v,c2=c2,c=c,h=h:t*(g3((.30+.88*np.clip(P[:,2]/h,0,1)**1.1)*(1+.14*v(P))*np.exp(.16*c2(P)))*(1+np.clip(v(P*1.4)-.55-(.0 if c==3 else .45),0,1)[:,None]*A(.32,-.22,-.2)) if b=='leaf' else 1.)); part_at('azalea_front_%02d'%i,q,M)
PADS=[(1188,205,18,12),(1172,212,14,10),(1205,198,14,14),(1216,190,12,11),(1246,186,12,10),(1258,178,8,6),(1262,205,16,12),(1240,212,14,12),(1185,226,16,8),(1202,232,16,8),(1158,250,14,9),(1180,255,16,9),(1195,250,12,8),(1180,274,16,6),(1205,270,12,8),(1255,240,18,10),(1277,226,12,10),(1232,272,16,10),(1185,292,14,8),(1201,300,14,8),(1215,297,10,8),(1165,316,16,8),(1185,319,18,9),(1205,319,14,8),(1262,285,18,13),(1280,280,10,12),(1255,302,14,8),(1215,345,10,9),(1238,350,16,11),(1262,335,16,8),(1280,330,12,10),(1160,355,14,7),(1180,362,16,8),(1200,355,16,8),(1158,371,14,7),(1176,376,18,7),(1205,371,18,8),(1131,378,11,5),(1143,386,12,6),(1156,393,14,7),(1260,370,18,10),(1280,366,12,10),(1150,406,18,10),(1170,401,20,11),(1190,396,20,11),(1205,411,22,13),(1180,416,22,11),(1146,426,16,7),(1166,428,18,7),(1216,391,16,10),(1262,401,16,10),(1278,396,14,10),(1252,421,16,10),(1278,421,14,12)]
PADF=[(1180,450,26,13),(1206,460,24,12),(1165,466,14,9),(1226,466,18,11),(1256,446,22,14),(1277,456,14,13),(1250,476,26,12),(1142,480,16,7),(1151,491,20,10),(1181,493,26,12),(1216,496,28,12),(1256,491,28,14),(1135,512,12,6),(1161,520,22,9),(1191,523,24,11),(1226,526,26,12),(1263,521,24,14),(1096,546,10,7),(1124,531,20,6),(1191,556,20,11),(1184,573,22,9),(1276,571,18,11),(1200,606,24,9),(1241,621,18,10),(1266,613,18,11)]
def pines():
    """black pine as it stands at the edge of the picture: trunk, limbs to both sides, flat clouds at the places read from the photograph"""
    import pine as PN; from veg import Skel,timber,UP; from scipy.spatial import cKDTree
    from veg import rods
    def tree(seed,stem,pads,y0,dy,r0,dens,bright,candles,low,extra=.45):
        R=RNG(seed); s=Skel(); Tr=np.array([on(u,v,1,y0) for u,v in stem]); from scipy.interpolate import PchipInterpolator as I; t=np.linspace(0,1,70); Tr=I(np.linspace(0,1,len(Tr)),Tr)(t); foot=Tr[0].copy(); Tr=Tr-foot; tr=s.path(np.r_[[[0,0,-.3]],Tr])[1:]; Pads=[]
        for u,v,a,b,dep in [(u,v,a,b,R.normal(0,dy)) for u,v,a,b in pads]+[(u+R.normal(0,a*.4),v+R.normal(0,3),a*.9,b*.9,R.uniform(.8,2.0)) for u,v,a,b in pads if R.random()<extra]:
            c=on(u,v,1,y0+dep)-foot; k_=(y0+dep+27.3)/FPX; aa,bb=a*k_*1.12,b*k_*1.1; 
            if c[2]>Tr[-1,2]-.15: k=tr[-1]; o=Tr[-1]
            else: h=np.hypot(c[0],c[1]); z=np.clip(c[2]-.10-.10*h,low,Tr[-1,2]); j=int(np.argmin(np.abs(Tr[:,2]-z))); k=tr[j]; o=Tr[j]
            q=np.linspace(0,1,12)[:,None]; w=np.cumsum(R.normal(0,1,(12,3)),0); w=w-q*w[-1]; L=np.linalg.norm(c-o); Q=o+(c-o)*q+UP*(-.10*L*np.sin(np.pi*q))+w*.022*L**.5; s.path(Q[1:],k); Pads.append((c,aa,bb))
        At=[]
        for c,a,b in Pads:
            n=int(np.pi*a*a*dens)+14; r=a*np.sqrt(R.random(n)); f=R.uniform(0,6.28,n); q_=R.normal(0,1,3); At.append(c+np.c_[r*np.cos(f),r*np.sin(f)*.8,b*((1-(r/a)**2)*R.uniform(-.75,1.15,n)+.55*np.sin(r/a*3.2*np.cos(f-q_[0])+q_[1])+.25*R.normal(0,1,n))])
        At=np.concatenate(At); n0=s.grow(R,At,.055,.55,.058,up=.06,keepdir=.45,wob=.18,iters=90,low=low*.8); s.finish(r0,.0032,smooth=1); m=Mesh(); c0=next(c for c in s.ch if c[0]==0); PN.trunk(m,s.P[c0],s.R[c0],R,1.,tint=(.42,.38,.37)); s.ch=[c for c in s.ch if c[0]!=0]; timber(m,s,'bark_kusu',R,'matsu',tint=(.42,.38,.36),moss=.2,q=1.,nmax=60,thick=.02,cut=0.)
        term=np.array([i for i in range(n0,len(s.P)) if s.main[i]<0 or (s.R[i]<.0062 and R.random()<.45)]); O=s.P[term]; D=unit(s.dir[term]*.7+UP*.85+R.normal(0,.34,(len(term),3))); PC=np.array([p[0] for p in Pads]); PA=np.array([p[1] for p in Pads]); j=np.argmin(np.linalg.norm((O[:,None]-PC[None])*A(1,1,1.5),axis=2)/PA,1); out=unit((O-PC[j])/PA[j][:,None]*A(1,1,.5)+UP*.75); dpt=np.clip((O-PC[j])[:,2]/.2,-.6,1); v=R.normal(0,.12,len(O)); tn=np.exp(R.normal(0,.16,len(O)))*(.62+.40*dpt)*bright; tint=np.c_[tn*(1.60+1.3*np.maximum(v,0)),tn*(.88+.35*v),tn*(.60-.4*v)]
        num=40; PN.tufts(m,R,O,D,num,R.uniform(.085,.120,len(O))[np.repeat(np.arange(len(O)),num)],.0052,tint,out,False)
        k_=np.where(R.random(len(O))<.35)[0]; tw=unit(s.dir[term][k_]*.5+R.normal(0,.6,(len(k_),3))+UP*.15); L_=R.uniform(.10,.26,len(k_)); rods(m,[(np.array([p,p+d*l*.55+UP*.01,p+d*l]),np.array([.0052,.0042,.0026])) for p,d,l in zip(O[k_],tw,L_)],'bark_kusu',4,tint=(.75,.68,.62))
        if candles:
            i=np.where((R.random(len(O))<candles)&(dpt>.0))[0]; 
            for p,d in zip(O[i],D[i]): l=R.uniform(.04,.13); dd=unit(d*.3+UP); tube(m,[p,p+dd*l*.6,p+dd*l],[.0085,.0095,.004],'bamboo',5,tint=(2.5,1.45,.75))
        print('tufts',len(O)); part_at('pine_front_%d'%seed,m,place(foot))
    tree(3,[(1246,655),(1241,560),(1235,470),(1233,410),(1232,340),(1229,300),(1227,262),(1226,246)],PADS,-8.9,.45,.22,430,.95,.035,1.2)
    tree(4,[(1252,640),(1246,590),(1238,540),(1228,500),(1215,470),(1205,455)],[(u,v,a*1.08,b*1.05) for u,v,a,b in PADF],-9.9,.35,.10,420,1.85,.30,.3,.15)
def basin():
    """the near end of the basin house: gable with its thick copper edge, white and red boards, rafters, purlins, painted noses; the rest is out of the picture"""
    from halls.wood import bar,bow,masu,tone,cap,hijiki,arm_shape,stand
    from halls.fittings import letters_gilt
    m=Mesh(); XG,YR=-7.6,-11.39; RD='q_shu'; from scipy.interpolate import PchipInterpolator as I
    F_=I([0,.13,.5,1.02,1.58,2.21,2.9,3.54,4.0],[3.36,3.28,2.74,2.31,2.03,1.81,1.70,1.70,1.74]); K_=I([0,.34,.83,1.28,2.17,2.64,3.3,3.9],[3.30,2.85,2.27,1.95,1.60,1.45,1.36,1.38]); prof=lambda y:np.where(y<YR,F_(np.clip(YR-y,0,4.)),K_(np.clip(y-YR,0,3.9)))
    Zr=lambda x,y:prof(y)+np.where(y<YR,np.clip((YR-y)/1.1,0,1),0)*(-.36*(1-np.exp(-np.maximum(XG-.45-x,0)/1.0))+.11*np.exp(-((XG-.42-x)/.22)**2))+.02      # rows sink towards the middle of the house and roll over at the verge
    R=RNG(33)
    for s,D in ((-1,3.95),(1,3.85)):      # copper sheets in rows, lapped; a dark line under every lap
        nr=40; yy_=np.linspace(.08,D,600); al=np.r_[0,np.cumsum(np.hypot(np.diff(yy_),np.diff(Zr(np.full(600,XG-1.2),YR+s*yy_))))]; ds=np.interp(np.linspace(al[-1],0,nr+1),al,yy_)
        for i in range(nr):
            c=[XG+.0]; 
            while c[-1]>-16: c.append(c[-1]-R.uniform(.9,1.1) if len(c)>1 else XG-.30-.45*(i%2))
            for b_,a_ in zip(c[:-1],c[1:]):
                x=np.linspace(a_+.002,b_-.002,7); v=A(0,0,.5,1); P=np.zeros((5,7,3)); 
                for j,t in enumerate(v): y=YR+s*(ds[i]+(ds[i+1]-ds[i])*t)+.0015*np.sin(x*1.9+i*.9)+.0012*np.sin(x*5.3+i*2.1); P[j+1]=np.stack([x,y,Zr(x,y)+.010*(1-t)+.002],-1)
                P[0]=P[1]-A(0,0,.016); P[1]=P[1]-A(0,0,.004); tn=R.uniform(.93,1.06); hu=R.uniform(-1,1); q=Mesh(); skin(q,P if s<0 else P[:,::-1],'q_copper',tint=np.repeat(np.array([.10,.10,.74,.74,.72])*tn,7)[:,None]*A(1+.06*hu,1,.95-.12*hu),size=(.2,.5)); m.join(q)
    # edge: bands that follow the curve. inset from the gable plane, top and bottom measured square to the curve
    yy=np.r_[np.linspace(YR-3.95,YR-.02,70),np.linspace(YR+.02,YR+3.85,70)]; zz=prof(yy); d=np.gradient(zz)/np.gradient(yy); nl=np.hypot(1,d); ny,nz=d/nl,-1/nl; ic=70
    def band(x,t0,t1,th,mat,tint=(1,1,1),size=(.3,.5)):
        for a,b in ((0,70),(70,140)):
            lo=np.stack([np.full(b-a,x),yy[a:b]+ny[a:b]*t1,zz[a:b]+nz[a:b]*t1],-1); hi=np.stack([np.full(b-a,x),yy[a:b]+ny[a:b]*t0,zz[a:b]+nz[a:b]*t0],-1)
            for P in (lo,hi): P[:,1]=np.minimum(P[:,1],YR) if a==0 else np.maximum(P[:,1],YR)
            skin(m,np.stack([lo,hi]),mat,tint=tint,size=size); in_=lo.copy(); in_[:,0]-=th; skin(m,np.stack([in_,lo]),mat,tint=tuple(.8*q for q in tint),size=size)
    for x,t0,t1,c_ in ((XG,-.01,.020,(1.9,1.95,1.75)),(XG-.014,.020,.036,(.30,.36,.38)),(XG-.006,.036,.086,(1.25,1.35,1.35)),(XG-.020,.086,.102,(.25,.31,.33)),(XG-.014,.102,.150,(.95,1.06,1.08)),(XG-.030,.150,.166,(.22,.28,.30)),(XG-.024,.166,.215,(.62,.72,.76))): band(x,t0,t1,.30,'q_patina',c_)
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
        M=frame((-9.36,py+.10,.50),(1,0,0),(0,0,1),(0,-1,0)); plate(m,nose,.20,'q_gold',.012,2,M,tint=(.85,.70,.40)); plate(m,nose.buffer(-.035),.212,'sumi',.004,1,M,tint=(1.5,2.6,5.)); 
        for x,y,r in ((.12,.28,.07),(.26,.24,.06),(.10,.10,.06)): t=np.linspace(0,2.4*np.pi,24); k=r*(1-.8*t/t[-1]); tube(m,[(M@A(x+a*math.cos(b),y+a*math.sin(b),.216,1))[:3] for a,b in zip(k,t)],.010,'green',6,tint=(1.6,1.9,2.2))
    # frog-leg strut with painted scrolls between the beams
    M=frame((-9.52+.10,-11.55,.89),(0,1,0),(0,0,1),(1,0,0)); g=Polygon([(-.72,0),(-.55,.02),(-.42,.30),(-.20,.46),(.20,.46),(.42,.30),(.55,.02),(.72,0),(.72,-.02),(-.72,-.02)]); plate(m,g,.10,RD,.01,2,M@move(0,0,-.05)); gi=Polygon([(-.40,.02),(-.30,.27),(-.14,.38),(.14,.38),(.30,.27),(.40,.02)]); plate(m,gi.buffer(.018),.008,'plaster',.001,1,M@move(0,0,.051)); plate(m,gi,.012,'sumi',.001,1,M@move(0,0,.051),tint=(1.2,2.4,7.))
    for x,y,r,c,tt in ((0,.27,.075,'cloth_red',(1.5,5.,5.)),(-.17,.20,.075,'green',(1.5,1.9,2.4)),(.17,.20,.075,'green',(1.5,1.9,2.4)),(-.26,.08,.06,'sumi',(4,9,26)),(.26,.08,.06,'sumi',(4,9,26)),(-.08,.09,.065,'green',(2.,2.6,3.2)),(.08,.09,.065,'sumi',(4,9,26))): t=np.linspace(0,2.6*np.pi,26); k=r*(1-.85*t/t[-1]); tube(m,[(M@A(x+a*math.cos(b),y+a*math.sin(b),.066,1))[:3] for a,b in zip(k,t)],np.linspace(.016,.008,26),c,6,tint=tt)
    # pendant: pale pink with gilt rim
    o=Polygon([(-.16,.52),(.16,.52),(.14,.30),(.09,.17),(.17,.12),(.23,.02),(.21,-.10),(.13,-.15),(.10,-.24),(.03,-.22),(0,-.30),(-.03,-.22),(-.10,-.24),(-.13,-.15),(-.21,-.10),(-.23,.02),(-.17,.12),(-.09,.17),(-.14,.30)]).buffer(.018).buffer(-.018).difference(unary_union([affinity.scale(Point(sx_*.10,-.03).buffer(.034),.8,1.3) for sx_ in (-1,1)]+[Point(0,.10).buffer(.030)])); gp=on(112.5,483,0,-7.64); M=frame(gp,(0,1.02,0),(0,0,.80),(1,0,0)); plate(m,o,.045,'cloth_white',.010,3,M,tint=(1.02,.44,.37)); plate(m,o.buffer(.012).difference(o.buffer(-.008)),.032,'q_gold',.004,1,M,tint=GOLD); plate(m,Polygon([(.085*math.cos(a_),.33+.105*math.sin(a_)) for a_ in np.arange(6)*math.pi/3]),.035,'sumi',.008,2,M@move(0,0,.045),tint=(1.1,1.,1.1))
    # ridge: three layers, end block with a ring and a folded gable
    for z0,z1,w,c in ((3.34,3.46,.52,(.34,.40,.42)),(3.46,3.51,.60,(1.7,1.75,1.5)),(3.51,3.68,.50,(.32,.40,.42)),(3.68,3.76,.62,(1.5,1.6,1.4))): bar(m,(-16,YR,z0),(-8.06,YR,z0),w,z1-z0,'q_patina',b=.012,tint=c)
    e=Polygon([(-.31,-.02),(.31,-.02),(.27,.42),(.14,.49),(-.14,.49),(-.27,.42)]); M=frame((-8.20,YR,3.36),(0,1,0),(0,0,1),(1,0,0)); plate(m,e,.44,'q_patina',.02,2,M,tint=(.75,.85,.82)); 
    for s in (-1,1): bar(m,(M@A(0,.44,.44,1))[:3],(M@A(s*.30,.06,.44,1))[:3],.05,.045,'q_patina',up=(1,0,0),tint=(1.2,1.25,1.2)); bar(m,(M@A(0,.33,.44,1))[:3],(M@A(s*.22,.05,.44,1))[:3],.03,.035,'q_patina',up=(1,0,0),tint=(.5,.6,.6))
    for M2 in (M@move(0,.10,.44),frame((-8.0,YR-.345,3.60),(1,0,0),(0,0,1),(0,-1,0))): lathe(m,[(.085,0),(.085,.025),(.060,.025),(.055,.006),(.02,.008),(0,.01)],'q_patina',M=M2,n=24,tint=(1.5,1.6,1.5))
    for i in range(-3,4): z_=3.875-.030*abs(i)**1.35; lathe(m,[(0,0),(.021,0),(.024,.004),(.024,.50),(.021,.504),(.014,.504),(0,.500)],'q_patina',M=frame((-8.22,YR+.082*i,z_),(0,1,0),(0,0,1),(1,0,0)),n=12,tint=(.85,.95,.92))      # small rolls side by side on the end block
    # rope with paper, hung along the long beam
    t=np.linspace(0,1,9)
    for i,y in enumerate(np.linspace(-13.2,-9.6,13)): tube(m,np.c_[np.full(9,-9.36),y+.01*np.sin(t*4+i),.90-t*(.95 if i<12 else .75)],.0055,'rope',5,tint=(1.5,1.2,.9))
    for k,(a,b) in enumerate(((.0,.06),(.05,-.02),(-.05,-.08))): plate(m,affinity.rotate(rect(-.07,-.055,.07,.055),25*k-20),.006,'paper',0,1,frame((-9.30,-9.78+a,.80+b),(.2,.98,0),(0,0,1),(.98,-.2,0)),tint=(1.1,1.1,1.15))
    rbox(m,(-13.,-10.9,-2.22),(-9.98,-10.2,-1.86),'q_step',.02,.08,(.003,.002,.001),tint=(.85,.84,.82),size=(.6,.6),seed=5); rbox(m,(-12.6,-12.6,-2.2),(-10.4,-10.95,-1.35),'q_smooth',.03,.1,(.004,.002,.001),tint=(.6,.6,.6),size=(1.,1.),seed=6)
    def sheen(b,P,t): z=(np.hypot(P[:,0]+9.52,P[:,1]+9.45)<.24)&(P[:,2]<.5); k=np.exp(-((P[:,2]-.12)/.50)**2)*np.clip(.55+.45*np.sin((P[:,0]+9.52)*8-.1),0,1); return np.where(z[:,None],t*A(1.12,1.15,1.35)*(1+k[:,None]*A(.12,2.9,13.)),t)
    recolor(m,sheen); MX=-11.35; h=Mesh()
    for b_,B in m.arrays().items():      # nothing beyond the middle; the other half is its mirror
        k_=B['pos'][:,0][B['tri']].max(1)>MX+1e-4; T=B['tri'][k_]; u=np.unique(T); re_=np.zeros(len(B['pos']),int); re_[u]=np.arange(len(u))
        for j,n in enumerate(m.names):
            z_=B['mat'][u][:,0]==j
            if z_.any(): t_=z_[re_[T[:,0]]]; r2=np.cumsum(z_)-1; h.add(b_,np.maximum(B['pos'][u][z_],(MX-.0,-99,-99)),r2[re_[T[t_]]],B['uv'][u][z_],n,nrm=B['nrm'][u][z_],tint=B['tint'][u][z_],glow=B['glow'][u][z_],size=B['size'][u][z_])
    q=Mesh(); q.join(h); F=np.diag([-1,1,1,1.]); F[0,3]=2*MX; q.join(h,F)
    import temizuya as TZ; o=Mesh(); TZ.basin(o); q.join(o,move(MX,YR,Z0+.02)); return q
part_=lambda f,*a,**k:(lambda q:(f(q,*a,**k),q)[1])(Mesh())
def camphor():
    """evergreen crowns behind the corridor in their new leaves: one yellow-green, one still olive and rust"""
    for src,out,c in (('plants/kusu_a_near','kusu_new_a_near',(1.9,1.18,.42)),('plants/kusu_c_near','kusu_new_b_near',(1.35,.78,.40))):
        m=Mesh.load(GEO+'/%s.npz'%src); q=Mesh(); w=Wave(950,.6,2.5)
        for b,B in m.arrays().items():
            k=B['pos'][:,2][B['tri']].max(1)>7.; T=B['tri'][k]; u=np.unique(T); re=np.zeros(len(B['pos']),int); re[u]=np.arange(len(u)); P=B['pos'][u].astype(float); ti=B['tint'][u].astype(float)
            if b=='leaf': ti=ti*A(*c)*(1+.55*w(P))[:,None]*np.stack([1+.28*w(P*.7+5),np.ones(len(P)),1-.2*w(P*.7+5)],-1)
            for j,n in enumerate(m.names):
                z=B['mat'][u][:,0]==j
                if z.any(): t=z[re[T[:,0]]]; r2=np.cumsum(z)-1; q.add(b,P[z],r2[re[T[t]]],B['uv'][u][z],n,nrm=B['nrm'][u][z],tint=ti[z],size=B['size'][u][z])
        save('plants/'+out,q)
if __name__=='__main__':
    want=sys.argv[1:]
    for n,f in dict(front_steps=stairs,front_sides=cheeks,pedestal_gate_l=lambda:pedestal(-1),pedestal_gate_r=lambda:pedestal(1),front_kerbs=kerbs,front_walls=terraces,front_beds=beds,front_lane=paving,front_setts=setts,front_feet=feet,front_wires=wires,hedge_front=hedges,azalea_front=azaleas,pine_front=pines,temizuya=basin,camphor=camphor).items():
        if want and n not in want: continue
        m=f(); m is not None and keep('props/'+n if 'pedestal' in n else n,m)
        for g,q,M in PARTS: keep(g,q,at=np.asarray(M)[:3].round(5).ravel().tolist())
        PARTS.clear()
