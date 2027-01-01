"""The set of photograph 07: both mouths of the tunnels, built where the photograph shows every edge (p07.py, p07_posts.py, p07_rows.py). Frame: camera over the origin, x right, y into the picture, z up.
fork_set.py [names]  -> geo/match/fk_*.npz, out/fk_things.json"""
import sys,os; H_=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H_,H_+'/..',H_+'/../stone',H_+'/../props',H_+'/../torii',H_+'/../site']
from kit import *; import p07,p07_posts,p07_rows; from p07 import Cam,Way,parts; from p07_posts import tangent; from p07_rows import Torii,yb
import slabs as SL, pc; from shapely.geometry import Polygon,LineString,Point,box; from shapely.ops import unary_union,split; import shapely
V=np.array(json.load(open(H_+'/fork.json'))['v']); ROWS=json.load(open(H_+'/fork_rows.json')); CAM,zz,L_,R_,U_=parts(V)
def longer(Y,knots,kap,slo,S,K,G):
    """the same way, going on further with the bends K and slopes G up to the distances S"""
    i=p07.nl if Y is L_ else p07.nr; kn=np.r_[knots,S]; W=Way((float(np.interp(0,Y.S,Y.X)),float(np.interp(0,Y.S,Y.Y)),float(np.interp(0,Y.S,Y.Z))),float(np.interp(0,Y.S,Y.h)),np.r_[kap,K],np.r_[slo,G],kn); return W
_i=13; LW=longer(L_,p07.KL,V[_i:_i+p07.nl],V[_i+p07.nl:_i+2*p07.nl],[16,20,26,34],[-.040,-.050,-.03,0.],[.08,.08,.08,.08]); _i+=2*p07.nl; RW=longer(R_,p07.KR,V[_i:_i+p07.nr],V[_i+p07.nr:_i+2*p07.nr],[35.,38,44],[.10,.10,.05],[.05,.03,.03])
def near(Y,x,y):
    """nearest place on a way: s, distance to the left, height of the way there"""
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float)); k=slice(None,None,4); S=Y.S[k]; d=(x[...,None]-Y.X[k])**2+(y[...,None]-Y.Y[k])**2; d=np.where(S<0,1e9,d); i=d.argmin(-1); h=Y.h[k][i]; dx,dy=x-Y.X[k][i],y-Y.Y[k][i]; return S[i],-(dx*np.cos(h)+dy*np.sin(h)),Y.Z[k][i]
def G(x,y,side=True):
    """height of the finished ground"""
    sl,dl,zl=near(LW,x,y); sr,dr,zr=near(RW,x,y); b=sd_(np.clip(.5+(np.abs(dl)-np.abs(dr))/2.2,0,1)); z=zl*(1-b)+zr*b; f=sd_(np.clip((np.minimum(sl,sr)-.02)/.6,0,1)); f=np.where((sl<.1)|(sr<.1),sd_(np.clip((np.where(b<.5,sl,sr))/.5,0,1)),1.); z=zz(x,y)*(1-f)+z*f
    if side: o=np.maximum(np.where(b<.5,dl,-dr)-1.35,0); z=z+.10*o*f+.012*o
    return z
sd_=lambda t:t*t*(3-2*t)
GQ=lambda q:G(q[:,0],q[:,1],False)
class Lay:
    """a Way in the manner of fi.Line: at(s,d) -> points, directions"""
    def __init__(s,Y): s.Y=Y; s.len=Y.S[-1]
    def at(s,S,D=0.): S=np.atleast_1d(np.asarray(S,float)); D=np.broadcast_to(np.asarray(D,float),S.shape); P=s.Y.at(S,0.); h=np.interp(S,s.Y.S,s.Y.h); return np.stack([P[:,0]-D*np.cos(h),P[:,1]-D*np.sin(h)],-1),np.stack([-np.sin(h),np.cos(h)],-1)
LL,RL=Lay(LW),Lay(RW); THINGS=[]; thing=lambda g,M=np.eye(4),**k:THINGS.append(dict(geo=g,m=np.asarray(M,float)[:3].round(5).ravel().tolist(),**k))
def out(name,m,**k): check(m,name); save('match/fk_'+name,m,**k); thing('match/fk_'+name)
on=lambda x,y,z=None:CAM.on(x,y,z if z is not None else (lambda a,b:float(zz(a,b))))
# ---------------------------------------------------------------- torii
RD=.062; HN,HS,HR=.118,.088,.056      # heights of tie beam, lintel, roof board
def torii7(w,lean,hn,r=.0715,sl=(.5,.5),post=('shu_mid','shu_mid'),beam='shu_beam',tint=((1,1,1),(1,1,1),(1,1,1)),seed=0,front=False,hs=None,over=(.37,.40,.53),wedge=(0,0,0,0),n=40,rs=None,honou=0,cap=(1,1,1)):
    """one torii in its own frame: middle between the feet, people come from -y; posts at +-w, leaning in by `lean`; hn = underside of the tie beam, hs = underside of the lintel; sl = black feet left, right; wedge = which wedges are driven (left outer, left inner, right inner, right outer)"""
    m=Mesh(); R=np.random.default_rng(seed); hs=hs or hn+.315; px=lambda z:w-lean*z; rz=lambda z:r*(1.02-.055*z/2.1); rs=rs or (1,1); t=np.linspace(0,2*np.pi,n+1)
    for i,s in enumerate((-1,1)):
        k=rs[i]; a0=R.uniform(0,6.28); fl=.0012*np.sin(8*t+a0)+.0007*np.sin(3*t+a0); fl[-1]=fl[0]      # planed by hand: faint flats
        def ring(z,g=0.): return np.stack([s*px(z)+(rz(z)*k+fl+g)*np.cos(t-np.pi/2),(rz(z)*k+fl+g)*np.sin(t-np.pi/2),np.full(n+1,z)],-1)
        zs=np.r_[sl[i]-.02,np.linspace(sl[i]+.05,hs+.03,9)]; P=np.stack([ring(z) for z in zs]); own_=post[i][:7]=='q7_post'; u0,v0=(0.,0.) if own_ else (R.uniform(0,1.2),R.uniform(0,2.4)); kr=.42/(2*np.pi) if own_ else r
        skin(m,P,post[i],uv=np.stack([np.broadcast_to(t*kr+u0,(len(zs),n+1)),np.broadcast_to(zs[:,None]+v0,(len(zs),n+1))],-1),tint=tint[i],size=(.3,1.)); line=.0016*np.sin(t*2+a0)+.0010*np.sin(t*5+2*a0)+.0006*np.sin(t*13+a0); line[-1]=line[0]
        zf=np.r_[-.30,-.04,.03,.12,.25,sl[i]]; F=np.stack([ring(z,.0011) for z in zf]); F[-1,:,2]+=line; E=ring(sl[i],0.); E[:,2]+=line; F=np.concatenate([F,E[None]]); skin(m,F,'sumi_foot',uv=np.stack([np.broadcast_to(t*r+u0,(len(zf)+1,n+1)),np.broadcast_to(np.r_[zf,zf[-1]][:,None],(len(zf)+1,n+1))],-1),size=(.5,1))
    xn=px(hn); xt=px(hs); bt=tint[2]; v=R.uniform(0,2.4)
    def beam_(x0,x1,y,z0,z1,mat,u0=0.,tn=bt,b=.0035,bow=None,slant=0.,ks=41,size=(1,1)):
        """squared timber along x with rounded edges; uv: u round the section from its underside, v along; bow(x) lifts it, slant = how far the ends lean out at the top"""
        h=z1-z0; f=np.array([(-y+b,0),(y-b,0),(y,b),(y,h-b),(y-b,h),(-y+b,h),(-y,h-b),(-y,b)]); g=np.r_[f,f[:1]]; a_,b_=smooth_line(g,50); a_,b_=-a_,-b_; c=np.r_[0,np.cumsum(np.linalg.norm(np.diff(g,axis=0),axis=1))]; x=np.linspace(x0,x1,ks); up=bow(x) if bow else 0*x; xe=(x-(x0+x1)/2)/((x1-x0)/2)
        for i in range(8):
            P=np.stack([np.stack([x+slant*np.sign(xe)*np.abs(xe)**14*g[j,1],np.full(ks,-g[j,0]),z0+up+g[j,1]*(1+(thick(x) if mat=='sumi_old' or mat=='q7_cap' else 0))],-1) for j in (i,i+1)]); N=np.stack([np.tile((0,-q[0],q[1]),(ks,1)) for q in (a_[i],b_[i])]); T=grid_tri(2,ks); W=P.reshape(-1,3); fl=np.cross(W[T[0,1]]-W[T[0,0]],W[T[0,2]]-W[T[0,0]])@N[0,0]<0; m.add('solid',W,T[:,::-1] if fl else T,np.stack([np.broadcast_to([[c[i]+u0],[c[i+1]+u0]],(2,ks)),np.broadcast_to(x+v,(2,ks))],-1).reshape(-1,2),mat,nrm=N.reshape(-1,3),tint=tn,size=size)
        for e,X in ((-1,x0),(1,x1)):
            k=0 if e<0 else -1
            for q in tris(Polygon(f)): P=np.c_[X+e*slant*q[:,1],-q[:,0],z0+(up[k] if np.ndim(up) else 0)+q[:,1]*(1+(thick(np.array([X]))[0] if mat in('sumi_old','q7_cap') else 0))]; no=unit(A(e,0,-slant)); fl=np.cross(P[1]-P[0],P[2]-P[0])@no<0; m.add('solid',P[::-1] if fl else P,[(0,1,2)],(q[::-1] if fl else q)[:,::-1]+(u0,v),mat,nrm=no,tint=tuple(np.array(tn)*.96),size=size)
    thick=lambda x:.75*np.clip((np.abs(x)-xt-.12)/.40,0,1.2)**1.3
    lift=lambda x:.030*np.clip((np.abs(x)-xt+.10)/.60,0,1.2)**1.8
    ub=(-.046,.033) if beam[:2]=='q7' else (0.,.028); v=0. if front else v; beam_(-xn-over[0],xn+over[0],.025,hn,hn+HN,beam,ub[0],size=(.6,1)); beam_(-.055,.055,.021,hn+HN+.0004,hs+.006,post[0],.3,ks=3) if False else block(m,(-.055,-.021,hn+HN),(.055,.021,hs+.006),post[0],bev=.004,tint=bt)
    beam_(-xt-over[1],xt+over[1],.045,hs,hs+HS,beam,ub[1],bow=lambda x:lift(x)*.45,slant=.20,size=(1,1)); beam_(-xt-over[2],xt+over[2],RD,hs+HS+.0015,hs+HS+HR,'sumi_old',0.,(.50,.50,.52),.006,lambda x:lift(x),.55,ks=61,size=(1.4,1))
    for q,(s,e) in enumerate(((-1,-1),(-1,1),(1,-1),(1,1))):      # wedges: thin end in, thick end out
        if wedge[q]: x0=s*xn+e*rz(hn)*.97; a=.105*wedge[q]; g=Polygon([(x0,0),(x0+e*a,0),(x0+e*a*1.03,.047),(x0,.022)]); plate(m,g if g.exterior.is_ccw else Polygon(list(g.exterior.coords)[::-1]),.036,post[0],bev=.002,M=move(0,.018,hn+HN+.0005)@turn('x',90),tint=bt)
    if front:
        for s,c in ((1,'ho'),(-1,'no')):
            j=honou%4; y0=.5 if c=='ho' else 0.; g=.132; zc=hn+.062; nn=13; half=g/2/r; th=np.linspace(-half,half,nn); zq=np.linspace(zc-g/2,zc+g/2,7); P=[];N=[]
            for z in zq: an=-np.pi/2+th; no=np.c_[np.cos(an),np.sin(an),0*an]; P.append(no*(rz(z)*rs[(s+1)//2]+.0022)+A(s*px(z),0,z)); N.append(no)
            U,W=np.meshgrid(np.linspace(j/4,(j+1)/4,nn),np.linspace(y0,y0+.5,7)); m.add('sign',np.concatenate(P),grid_tri(7,nn),np.c_[U.ravel(),W.ravel()],'honou',nrm=np.concatenate(N))
    return m
def MT(K):
    """4x4 place of a Torii (p07_rows) frame"""
    X,Z=K.pt(1,0)-K.o,K.pt(0,1)-K.o; return frame(K.o,X,np.cross(Z,X),Z)
def sleeve(K,side,w,r,row):
    """how high the black foot reaches so that its edge lies where the photograph shows it; None where it cannot be seen"""
    X,Yb=yb(row); z=np.linspace(.36,.70,69); px=np.array([tangent(CAM,K.post(side,t),r,-side) for t in z]); y=np.interp(px[:,0],X,Yb,left=np.nan,right=np.nan); d=px[:,1]-y
    if np.isnan(d).any() or d[0]<0 or d[-1]>0: return None
    return float(np.interp(0,-d,z))
BEAMS=dict(L=[(2.132,'q7_beam_2'),(2.140,'q7_beam_r'),(2.200,'q7_beam_r'),(2.235,'q7_beam_r'),(2.173,'q7_beam_r'),(2.156,'q7_beam_r'),(2.17,'q7_beam_o')],R=[(2.182,'q7_beam_o'),(2.181,'q7_beam_o'),(2.198,'q7_beam_o'),(2.202,'q7_beam_2'),(2.192,'q7_beam_o'),(2.193,'q7_beam_r'),(2.196,'q7_beam_o')])      # height of the lintels (read between the front beams) and their surface
TONE=dict(orange=(1.,1.,1.),deep=(.97,.90,.85),pink=(.98,1.20,1.55),pale=(1.02,1.10,1.15),olive=(.80,1.02,.95))
def rows():
    R=np.random.default_rng(77); n=0; CH=[('shu_new','orange'),('shu_mid','orange'),('shu_mid','deep'),('shu_new','pale'),('shu_old','orange'),('shu_mid','pale'),('shu_old','deep'),('shu_new','orange')]
    for key,Y,rl,rr,send in (('L',LW,'A','B',30.),('R',RW,'C','D',43.)):
        q=ROWS[key]; f=q['front']; K=Torii(Y,f[0],f[1],f[2],f[3],w=f[4],lean=f[5]); paint=dict(L=(('q7_post_la','q7_post_lb'),'q7_beam_l',((1,1,1),)*3),R=(('q7_post_ra','q7_post_rb'),'q7_beam_r',((1,1,1),)*3))[key]
        have=lambda a:a if os.path.exists(TEX+'/%s_a.jpg'%a) else ('shu_mid' if 'post' in a else 'shu_beam'); z1=[]
        for side,(x,y) in zip((-1,1),dict(L=((150,529.3),(592,510)),R=((703,504.3),(1141,535)))[key]): z=np.linspace(.3,.7,81); p=np.array([CAM.see(K.post(side,t)-A(0,f[6],0))[0] for t in z]); z1.append(float(np.interp(-y,-p[:,1],z)))
        m=torii7(f[4],f[5],f[7],r=f[6],sl=z1,post=tuple(have(a) for a in paint[0]),beam=have(paint[1]),tint=paint[2],seed=5 if key=='L' else 9,front=True,hs=f[8],wedge=(0,0,0,0) if key=='L' else (0,1,1,0),n=72,honou=0 if key=='L' else 2); print(key,'front feet',np.round(z1,3)); check(m,'front'+key); save('match/fk_front'+key,m); thing('match/fk_front'+key,MT(K)); S=[]
        Q=[(t[0],t[1],t[2],t[3],h) for t,h in zip(q['q'],q['h'])]; m0=Q[-1][1]; s=Q[-1][0]; last=None
        thick={(k,i) for k,i in (('L',4),('R',8))}
        while s<send: s+=R.choice([R.uniform(.165,.235),R.uniform(.235,.30)],p=(.9,.1)); Q.append((s,m0*max(0,1-(s-Q[len(q['q'])-1][0])/4)+R.normal(0,.010),R.normal(0,.02),R.normal(f[3]*.6,.012),1.82+R.normal(0,.022)))
        for i,(s,mm,yaw,roll,hn) in enumerate(Q):
            K=Torii(Y,s,mm,yaw,roll,w=q['w'] if i<len(q['q']) else q['w']+(.90-q['w'])*min(1,(s-Q[len(q['q'])-1][0])/3)); rs=(1.27 if (key,i)==('L',4) else 1.,1.27 if (key,i)==('R',8) else 1.) if i<14 else ((1.24,1.24) if R.random()<.06 else (1,1)); a,b=(sleeve(K,sd,K.w,.0715*rs[j],(rl,rr)[j]) for j,sd in enumerate((-1,1))); g=.51+R.normal(0,.018); c=CH[int(R.integers(len(CH)))]; c=CH[(CH.index(c)+1)%8] if c==last else c; last=c; be='shu_beam' if R.random()<.72 else c[0]; bt=TONE['pink'] if R.random()<.18 else TONE[c[1]]
            be=str(R.choice(['q7_beam_r','shu_beam','q7_beam_o','q7_beam_2'],p=(.34,.32,.24,.10))); bt=TONE[c[1]] if be!='q7_beam_2' else (1,1,1); hs=hn+(.318 if key=='L' else .345)+R.normal(0,.008); fx=BEAMS[key]
            if i<len(fx): hs,be=fx[i]; bt=(1,1,1)
            far=s>14; m=torii7(K.w,K.lean,hn,sl=(a or b or g,b or a or g),post=(c[0],c[0]),beam=be,tint=(TONE[c[1]],TONE[c[1]],bt),seed=100*(key=='R')+i,hs=hs,rs=rs,wedge=tuple(int(v) for v in R.random(4)<.45),n=40 if i<14 else 24 if not far else 14,cap=(1,1,1)); S.append((m,MT(K))); n+=1
        for a in range(0,len(S),12):
            m=Mesh(); [m.join(p,M) for p,M in S[a:a+12]]; check(m,'%s%d'%(key,a)); save('match/fk_row%s%d'%(key,a//12),m); thing('match/fk_row%s%d'%(key,a//12))
    print('torii',n)
# ---------------------------------------------------------------- stone: columns, paving, drain
NAME='夕月山五郎左衛門'
def columns():
    for key,sd,txt in (('a',1,((-.060,'大正|八年|六月吉日|'+NAME),(.048,'{壬戌二月　建之}'))),('b',-1,((.0,'{十二代目}|'+NAME),))):
        x,y,r,le,Rr,t=ROWS['stone_'+key]; m=Mesh(); N=96; st=2*np.pi*r/N; zg=float(zz(x,y)); a0=dict(a=.0,b=0.)[key]; mat=have('q7_column_'+key,'granite_old')
        face=math.atan2(-y,-x)      # towards the camera
        def F(p): r_=r*(1-.028*p[...,1])+.0011*pc.wave(np.stack([p[...,0]*1.,p[...,1]*.6,0*p[...,0]],-1),3+ord(key),.34); a=face+p[...,0]/r; c=np.stack([x+sd*le*p[...,1],np.full(p.shape[:-1],y),zg+p[...,1]],-1); return c+np.stack([(r_+p[...,2])*np.cos(a),(r_+p[...,2])*np.sin(a),0*a],-1)
        zq=np.linspace(.1,3.1,400); hz=lambda y:float(np.interp(-y,-CAM.see(F(np.c_[0*zq,zq,0*zq]))[0][:,1],zq)); cols=[]
        for (x0,word,size,y0,y1) in COLT[key]:      # place round the column, text, size, from and to which row of the photograph
            n_=len(word.replace('{','').replace('}','')); H_=hz(y0)-hz(y1); g,hh=pc.text(word,size,top=hz(y0),pitch=H_/n_/size,font=pc.SYUKU,rough=1.6); g=g.buffer(size*.042); cols.append(shapely.affinity.translate(g,x0,0))
        g=unary_union(cols); k=30; lo,hi=.25,3.05
        pc.carve(m,g,(-k*st,lo,k*st,hi),mat,F=F,strips=st,depth=.0125,slope=1.05,levels=5,size=(.5,1.),fill=have('q7_collar','granite_old'),fill_tint=(.62,.60,.52)); xs=np.arange(k,N-k+1)*st; pc.surf(m,F,xs,np.linspace(lo,hi,22),mat,size=(.5,1.)); xa=np.arange(-k,N-k+1)*st; pc.surf(m,F,xa,np.linspace(-.15,lo,8),mat,size=(.7,1.)); pc.surf(m,F,xa,np.linspace(hi,3.3,4),mat)
        R=np.random.default_rng(ord(key)); tt=np.linspace(0,2*np.pi,97); pr=pc_curve([(Rr*1.01,-.2),(Rr*1.01,.012),(Rr*1.0,.045),(Rr*.965,.078),(Rr*.89,t*.93),(Rr*.78,t),(r*1.04,t*1.02),(r*.97,t*.96)]); ph=R.uniform(0,6,4); kk=1+.010*np.sin(2*tt+ph[0])+.006*np.sin(5*tt+ph[1]); kk[-1]=kk[0]
        P=np.stack([np.stack([x+a*(kk if a>r*1.1 else 1)*np.cos(tt),y+a*(kk if a>r*1.1 else 1)*np.sin(tt),zg+z+.003*np.sin(3*tt+ph[2])*(z>.03)],-1) for a,z in pr]); P[:,-1]=P[:,0]; skin(m,P,'q7_collar' if os.path.exists(TEX+'/q7_collar_a.jpg') else 'granite_old',uv=np.stack([np.broadcast_to(tt*Rr*.85,(len(pr),97)),np.repeat(np.r_[0,np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))][:,None],97,1)],-1),size=(.8,1.)); out('column_'+key,m)
    # what is above the picture still takes light away: tie beam and lintel of the stone torii
    m=Mesh(); xa,ya=ROWS['stone_a'][:2]; xb,yb_=ROWS['stone_b'][:2]; d=unit(A(xb-xa,yb_-ya,0.)); M=frame(A((xa+xb)/2,(ya+yb_)/2,0.),d,np.cross((0,0,1),d),(0,0,1)); block(m,(-2.3,-.09,2.72),(2.3,.09,2.96),'granite_old',.01,M=M); block(m,(-2.8,-.20,3.35),(2.8,.20,3.85),'granite_old',.01,M=M); out('lintel',m)
COLT=dict(a=[(-.008,NAME,.104,122,494),(-.010,'六月吉日',.074,8,112),(.060,'壬戌年建',.066,-14,124)],b=[(.030,NAME,.112,128,492),(.030,'十二代目',.066,24,124),(.104,'施主一同',.064,10,118)])
def pc_curve(p,n=18):
    from scipy.interpolate import PchipInterpolator as Pc
    p=np.asarray(p,float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; u=np.linspace(0,t[-1],n); return np.c_[Pc(t,p[:,0])(u),Pc(t,p[:,1])(u)]
px_=lambda pts:np.array([on(*p)[:2] for p in pts])
# lines of the floor in the photograph, left to right
KF=[(60,737),(207,729),(430,711.7),(725,690),(855,704),(1010,723.5),(1057,731),(1240,752)]      # front edge of the kerb before the drain
GB,GF=[(60,700),(115,698),(217,693),(430,678),(600,668.5),(726,662)],[(60,719),(115,717),(430,696),(725,678.5)]      # grating: far and near edge, left part
GB2,GF2=[(726,662),(855,675),(1050,695),(1163,710),(1240,719)],[(725,678.5),(855,691),(1050,713),(1163,727),(1240,737)]
KB=[(60,689),(117,686),(245,675),(293,674),(497,660),(541,658),(725,650),(747,651),(785,655),(990,674),(1040,680),(1163,693),(1240,702)]      # far edge of the kerb behind it
def line_at(P,x): P=np.asarray(P,float); return np.interp(x,P[:,0],P[:,1])
def poly(pts): return Polygon(px_(pts)).buffer(0)
def stones(polys,mat,name,joint=.008,deep=.10,rnd=.007,seed=0,tint=(.93,1.07),bump=.0014,step=.0016,tone=None,mortar=.0026,mtint=(1,1,1)):
    """slabs of any outline: edges rounded, faces undulating, each a little different in height and colour"""
    from scipy.spatial import Delaunay
    m=Mesh(); R=np.random.default_rng(seed)
    for i,g in enumerate(polys):
        g=g.buffer(-joint/2-rnd,join_style='mitre')
        for g in getattr(g,'geoms',[g]):
            if g.area<1e-4: continue
            g=g.buffer(rnd*.7).simplify(.0008); dz=R.normal(0,step); tl=R.normal(0,.0016,2); c=np.array(g.centroid.coords[0]); ph=R.uniform(0,9,2) if mat!='q7_front' else np.array([2.2,-1.5]); f=lambda p:zz(p[:,0],p[:,1])+dz+(p-c)@tl+bump*(pc.wave(np.c_[p,0*p[:,0]],seed+i,.33)*.8+.5*pc.wave(np.c_[p,0*p[:,0]],seed+i+40,.09)); ring=np.array(g.exterior.segmentize(.035).coords)[:-1]; ring=ring if g.exterior.is_ccw else ring[::-1]; x0,y0,x1,y1=g.bounds; X,Y=np.meshgrid(np.arange(x0,x1,.045),np.arange(y0,y1,.045)); I=np.c_[X.ravel(),Y.ravel()]; I=I[shapely.contains_xy(g.buffer(-.018),I[:,0],I[:,1])]; P=np.r_[ring,I]; T=Delaunay(P,qhull_options='QJ').simplices; ct=P[T].mean(1); T=T[shapely.contains_xy(g,ct[:,0],ct[:,1])]; a=P[T]; cr=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,1,1]-a[:,0,1])*(a[:,2,0]-a[:,0,0]); T=T[np.abs(cr)>1e-8]; cr=cr[np.abs(cr)>1e-8]; T[cr<0]=T[cr<0][:,::-1]; tn=tuple(R.uniform(*tint)*(1+R.normal(0,.008,3))*(np.array(tone[i]) if tone else 1)); e=1e-3; z=f(P); N=unit(np.c_[-(f(P+(e,0))-z)/e,-(f(P+(0,e))-z)/e,np.ones(len(P))]); n=len(ring); d=unit(np.roll(ring,-1,0)-np.roll(ring,1,0)); no=np.c_[d[:,1],-d[:,0]]; N[:n]=unit(N[:n]+np.c_[no*.45,0*no[:,0]]); m.add('solid',np.c_[P,z],T,P+ph,mat,nrm=N,tint=tn,size=(.3,1))
            chip=1+.5*pc.wave(np.c_[ring,0*ring[:,0]],seed+i+80,.05); L=[(0,0,.45)]+[(rnd*np.sin(q)*chip,-rnd*(1-np.cos(q))*chip,np.sin(q)) for q in (.7,1.45)]+[(rnd*chip*1.02,-deep,1.)]; rows_=[np.c_[ring+no*np.reshape(o,(-1,1) if np.ndim(o) else ()),z[:n]+h] for o,h,_ in L]; nr=[unit(np.c_[no*q,np.full(n,math.sqrt(max(1-q*q,0)))]) for *_,q in L]; rr=np.stack([np.r_[q,q[:1]] for q in rows_]); nn=np.stack([np.r_[q,q[:1]] for q in nr]); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[ring,ring[:1]],axis=0),axis=1))]; T=grid_tri(len(L),n+1); m.add('solid',rr.reshape(-1,3),T[:,::-1],np.stack([np.broadcast_to(u,(len(L),n+1)),np.broadcast_to(np.array([0,.005,.010,.010+deep])[:,None],(len(L),n+1))],-1).reshape(-1,2)+ph,mat,nrm=nn.reshape(-1,3),tint=tuple(np.array(tn)*.96),size=(.9,1))
    if mortar:      # the joints are filled, flush and sandy
        J=unary_union([g.buffer(.006) for g in polys]).difference(unary_union([g.buffer(-joint/2-rnd*.9,join_style='mitre') for g in polys]))
        for g in getattr(J,'geoms',[J]):
            if g.geom_type=='Polygon' and g.area>1e-6:
                for T in tris(g.segmentize(.08)): m.add('solid',np.c_[T,zz(T[:,0],T[:,1])-mortar],[(0,1,2)],T,'q7_mortar',nrm=(0,0,1),tint=mtint)
    pc_heal(m); out(name,m)
def pc_heal(m):
    sys.path.insert(0,H_+'/../halls'); import wood; wood.heal(m)
have=lambda a,b:a if os.path.exists(TEX+'/%s_a.jpg'%a) else b
def paving():
    near_=[(-700,1500),(2000,1500)]; L0=lambda x:(line_at(KF,x)); J1=[(250,725.9),(248,740),(208,853),(150,1020)]; Le=[(207,729),(153,853),(70,1040)]; J9=[(1010,723.5),(1040,787),(1072,853),(1165,1040)]; Re=[(1057,731),(1127,853),(1235,1040)]
    r1=[(237,789),(404,773.5),(538,757.5),(664,752),(783,738.5),(855,731.5),(1016,733)]; r2=[(206,860),(425,843),(550,832),(668,820.5),(698,817.5),(842,805.5),(1041,789)]; r3=[(155,1005),(425,985),(700,955),(900,930),(1120,945)]
    y1,y2,y3=(lambda x:line_at(r1,x)),(lambda x:line_at(r2,x)),(lambda x:line_at(r3,x)); cut=lambda P,f0,f1:[p for p in P]
    def quad(a,b,ft,fb,n=7):      # between two slanting lines a, b and two long rows
        x=lambda P,y:np.interp(y,[q[1] for q in P],[q[0] for q in P])
        def corner(P,f):
            y=np.mean([q[1] for q in P])
            for _ in range(30): y=f(x(P,y))
            return float(x(P,y)),float(y)
        tl,tr,bl,br=corner(a,ft),corner(b,ft),corner(a,fb),corner(b,fb); top=[(u,ft(u)) for u in np.linspace(tl[0],tr[0],n)]; bot=[(u,fb(u)) for u in np.linspace(br[0],bl[0],n)]; return poly(top+bot)
    ln=lambda *p:list(p); J4=ln((520,690),(538,757)); J6=ln((742,690),(783,738.5),(800,760)); J3=ln((407,765),(393,850)); J5=ln((660,745),(700,818)); J8=ln((842,805),(857,827),(905,910),(925,945)); J8b=ln((550,832),(556,870),(566,985))
    P=[poly(Le[:1]+[(u,L0(u)) for u in (222,236,250)]+J1[1:]+Le[::-1][:2])]; P+=[quad(J1,J4,L0,y1),quad(J4,J6,L0,y1),quad(J6,J9,L0,y1),quad(J1,J3,y1,y2),quad(J3,J5,y1,y2),quad(J5,J9,y1,y2),quad(J1,J8b,y2,y3),quad(J8b,J8,y2,y3),quad(J8,J9,y2,y3)]
    P+=[poly([(1010,723.5),(1035,727.5),(1057,731)]+Re[1:]+J9[::-1][:3])]; stones(P,have('q7_front','granite_pave'),'front',seed=3,joint=.008,tint=(.97,1.03),rnd=.004)
    # kerbs: the strip before and behind the grating
    def strip(far,nearl,xs,mat,name,seed): stones([poly([(u,line_at(far,u)) for u in np.linspace(a,b,5)]+[(u,line_at(nearl,u)) for u in np.linspace(b,a,5)]) for a,b in zip(xs[:-1],xs[1:])],mat,name,joint=.006,seed=seed,rnd=.005,mortar=.004,mtint=(.75,.72,.70))
    gf=GF+GF2[1:]; gb=GB+GB2[1:]; strip(gf,KF,[60,262,470,725,905,1052,1240],have('q7_kerb','granite_pave'),'kerb_front',11); strip(KB,gb,[60,245,420,620,725,860,1020,1130,1240],have('q7_kerb','granite_pave'),'kerb_back',17)
    # the two ways into the tunnels: one wide stone across, long ones on both sides
    for n,Y,lay,S,first in (('left',LW,LL,31.,LC),('right',RW,RL,44.,RC)):
        m=Mesh(); mat=have('q7_way','granite_pave'); R=np.random.default_rng(len(n)); kb=lambda d:start(Y,d)
        for (d0,d1),cut_ in (((-.385,.385),first['c']),((.385,.555),first['l']),((-.555,-.385),first['r'])):
            s=[None]+list(cut_); 
            while s[-1]<S: s.append(s[-1]+(R.uniform(.28,.52) if d1-d0>.5 else R.uniform(.60,.95)))
            Q=[]
            for a,b in zip(s[:-1],s[1:]): sa0,sa1=(a,a) if a is not None else (kb(d0),kb(d1)); Q.append([lay.at(sa0,d1)[0][0],lay.at(sa1 if a is not None else sa0,d0)[0][0],lay.at(b,d0)[0][0],lay.at(b,d1)[0][0]]) if a is not None else Q.append([lay.at(kb(d1),d1)[0][0],lay.at(kb(d0),d0)[0][0],lay.at(b,d0)[0][0],lay.at(b,d1)[0][0]])
            Q=np.array(Q)
            if n=='right' and d1-d0>.5: SL.slabs(m,Q[:1],GQ(Q[:1].reshape(-1,2)).reshape(-1,4),have('q7_chisel',mat),joint=.008,round_=.008,bump=.0016,step=0,tilt=0,seed=3,tint=(1,1.01),moss=(.05,.8),hue=0,inner=5,corner=.010); Q=Q[1:]
            SL.slabs(m,Q,GQ(Q.reshape(-1,2)).reshape(-1,4),mat,joint=.008,round_=.008,bump=.0016,step=.0022,tilt=.0016,seed=int(d0*100)+60,tint=(.90,1.10),moss=(.05,.8),hue=.012,inner=5,corner=.010)
        sg=np.arange(-.05,S,.12)      # earth in the two long joints
        for d in (-.385,.385): w_=[(lambda p:np.c_[p,GQ(p)-.0072])(lay.at(sg,np.full(len(sg),d+e))[0]) for e in (-.011,.011)]; skin(m,np.stack(w_),'q7_mortar',flip=True,tint=(.50,.38,.33))
        pc_heal(m); out('way_'+n,m)
def start(Y,d):
    """where the edge d of a way meets the kerb"""
    s=np.linspace(-.6,.9,301); p,w=CAM.see(Y.at(s,d)); e=p[:,1]-line_at(KB,p[:,0]); i=np.flatnonzero((e[:-1]>0)&(e[1:]<=0)); return float(s[i[0]]) if len(i) else 0.
def s_at(Y,d,y): s=np.linspace(-.4,14,2800); p,_=CAM.see(Y.at(s,d)); return float(np.interp(-y,-p[:,1],s))
LC=dict(c=[s_at(LW,0,y) for y in (628.5,602,583,566,549,533,519,507)],l=[s_at(LW,.47,y) for y in (614,548,505)],r=[s_at(LW,-.47,y) for y in (631,600,540)])
RC=dict(c=[s_at(RW,0,y) for y in (623,575.5,556,538.5,515.5,501)],l=[s_at(RW,.47,y) for y in (563.5,533.5,500)],r=[s_at(RW,-.47,y) for y in (611,577,541.5)])
def drain():
    m=Mesh(); mat=have('q7_iron','iron')
    def piece(a0,a1,b0,b1,seed,tint):      # a0,a1 far edge, b0,b1 near edge on the ground
        L=(np.linalg.norm(a1-a0)+np.linalg.norm(b1-b0))/2; w=(np.linalg.norm(a0-b0)+np.linalg.norm(a1-b1))/2; n=max(4,int(round(L/.0235))); q=Mesh(); P=box(0,0,1,1); holes=[]; bx,by=.0055/L,.010/w; g=(1-2*by)/3
        for j in range(3):
            for i in range(n): x=(i+.5)/n; y=by+(j+.5)*g; sx,hx,hy=.0045/L,.0050/L,g*.41; holes.append(Polygon([(x-hx-sx,y-hy),(x+hx-sx,y-hy),(x+hx+sx,y+hy),(x-hx+sx,y+hy)]))
        P=box(bx,by*.4,1-bx,1-by*.4).difference(unary_union(holes)); pc.plate(q,shapely.affinity.scale(P,L,w,origin=(0,0)),.016,mat,bev=.0014,seg=1,tint=tint,size=(.2,1.2))
        def F(p): u,v=(p[...,0]/L)[...,None],(p[...,1]/w)[...,None]; X=(b0*(1-u)+b1*u)*(1-v)+(a0*(1-u)+a1*u)*v; return np.concatenate([X,(zz(X[...,0],X[...,1])-.0195+p[...,2])[...,None]],-1)
        m.join(pc.bend(q,F))
    R=np.random.default_rng(4)
    for far,nr,ends,tn in ((GB,GF,[60,140,290,420,560,726],[(1.05,1.15,1.3),(.95,1.05,1.2),(.62,.56,.55),(.55,.48,.47),(.45,.45,.50)]),(GB2,GF2,[726,923,1049,1172,1240],[(.66,.44,.38),(.58,.45,.42),(1.05,1.15,1.3),(1.05,1.15,1.3)])):
        for a,b,t in zip(ends[:-1],ends[1:],tn): f=lambda P,x:on(x,line_at(P,x))[:2]; piece(f(far,a),f(far,b),f(nr,a),f(nr,b),int(a),t)
    # the dark channel below
    for far,nr,xs in ((GB,GF,np.linspace(60,726,12)),(GB2,GF2,np.linspace(726,1240,10))): a=np.array([on(x,line_at(far,x)) for x in xs]); b=np.array([on(x,line_at(nr,x)) for x in xs]); a[:,2]-=.11; b[:,2]-=.11; skin(m,np.stack([b,a]),'soil',tint=(.25,.25,.25))
    out('drain',m)
def land():
    """soil under and beside everything"""
    m=Mesh(); R=np.random.default_rng(5); from scipy.ndimage import gaussian_filter as gf
    for (x0,x1,y0,y1,st) in ((-5,5,.9,9,.05),(-9,9,9,40,.16),(-60,60,9,90,1.2)):
        X,Y=np.meshgrid(np.arange(x0,x1+st/2,st),np.arange(y0,y1+st/2,st)); Z=G(X,Y); n=gf(R.normal(0,1,X.shape),2.); n/=n.std(); w=gf(R.normal(0,1,X.shape),9); w/=w.std(); sl,dl,_=near(LW,X,Y); sr,dr,_=near(RW,X,Y); d=np.minimum(np.where(sl>0,np.abs(dl),9),np.where(sr>0,np.abs(dr),9)); 
        Z=Z-.052+.005*n+.010*w*np.clip((d-.6)/.6,0,1)-(.25 if st>1 else 0)+(0 if st<.1 else .03)*w
        if st<.1: fr=(Y<3.9)&(np.abs(X)<1.9); Z=np.where(fr,Z-.012,Z)
        W=np.stack([np.clip(.10+.5*np.clip((d-1.0)/.8,0,1)+.12*w,0,1),np.clip(.85-.4*np.clip((d-1.0)/.8,0,1),0,1),np.clip(.05+.12*w,0,1)],-1); skin(m,np.stack([X,Y,Z],-1),'mix:litter+soil+moss',uv=np.stack([X,Y],-1),tint=W.reshape(-1,3))
    out('land',m)
def marker():
    """small square stone between the ways: 13 cm thick, turned so that two faces show"""
    import torii_stone as TS; m=TS.marker(); f=.067/.085; q=pc.bend(m,lambda p:p*A(f,f,1.)); p=on(666,640); q.names=['q7_mortar' if n=='shu_old' else n for n in q.names]; k_=q.names.index('q7_mortar'); [B['tint'].__setitem__(i,np.where(mt==k_,np.array([[.62,.17,.14]],'f4'),t*np.array([[.86,.92,.80]],'f4')).astype('f4')) for B in q.b.values() for i,(mt,t) in enumerate(zip(B['mat'],B['tint']))]; out_=Mesh(); out_.join(q,place((p[0],p[1]+.085,float(G(p[0],p[1]))-.02),math.radians(-30)+math.atan2(-p[0],p[1]))); out('marker',out_)
def board():
    """a strip of cedar with ink lettering, leaning on the front post"""
    a,b=on(164.5,674),on(160,672); w,h=.052,.355; m=Mesh(); block(m,(-w/2,-.005,0),(w/2,.005,h),'wood_hinoki',.0012,tint=(.50,.44,.36)); J=json.load(open(TEX+'/signs.json')); c=10; r=2; m.add('sign',[(-w*.40,-.0062,.015),(-w*.02,-.0062,.015),(-w*.02,-.0062,h-.06),(-w*.40,-.0062,h-.06)],[(0,1,2),(0,2,3)],[((2*c+1)/24,r/5),((2*c+2)/24,r/5),((2*c+2)/24,(r+1)/5),((2*c+1)/24,(r+1)/5)],'donor',nrm=(0,-1,0)); c=3; m.add('sign',[(w*.04,-.0062,.06),(w*.42,-.0062,.06),(w*.42,-.0062,h-.02),(w*.04,-.0062,h-.02)],[(0,1,2),(0,2,3)],[((2*c)/24,r/5),((2*c+1)/24,r/5),((2*c+1)/24,(r+1)/5),((2*c)/24,(r+1)/5)],'donor',nrm=(0,-1,0)); q=Mesh(); q.join(m,move(float(a[0]),float(a[1])-.01,float(zz(a[0],a[1]))-.012)@turn('z',math.degrees(math.atan2(a[0],-a[1]))+180+0)@turn('y',7.5)@turn('x',-9)); out('board',q)
def sapling():
    """young evergreen between the two rows: one dark stem, thin steep twigs, leathery leaves"""
    sys.path.insert(0,H_+'/../nature'); m=Mesh(); R=np.random.default_rng(21); foot=on(637,590); D=foot[1]; P=lambda x,y,d=0.: CAM.p+CAM.ray(x,y)*((D+d)/CAM.ray(x,y)[1]); stem=[P(638,596),P(636,520),P(634,440),P(631,360),P(632,300),P(628,240)]; t=np.linspace(0,1,26); st=np.stack([np.interp(t,np.linspace(0,1,6),np.array(stem)[:,i]) for i in range(3)],-1); rr=np.interp(t,[0,.3,1],[.0135,.0105,.0035]); tube(m,st,rr,'bark_kashi' if False else 'bark_shii',10,tint=(.34,.26,.24)); LV=[]
    def leaf_(o,d,l,roll):
        d=unit(d); s=unit(np.cross(d,(0,0,1))+1e-6); u=np.cross(s,d); s,u=s*math.cos(roll)+u*math.sin(roll),u*math.cos(roll)-s*math.sin(roll); LV.append((o,d,s,u,l))
    def twig(p,d,L,r,depth):
        n=max(4,int(L/.03)); q=[p]; dd=unit(np.asarray(d,float))
        for i in range(n): dd=unit(dd+R.normal(0,.10,3)+(0,0,.05)); q.append(q[-1]+dd*L/n)
        q=np.array(q); tube(m,q,np.linspace(r,r*.45,n+1),'bark_shii',6,tint=(.36,.28,.24))
        for i in range(1,n+1):
            if depth and i>1 and R.random()<.34: twig(q[i],unit(dd+R.normal(0,.55,3)+(0,0,.15)),L*R.uniform(.35,.6),r*.6,depth-1)
            if i>n*.35 or depth==0:
                for _ in range(1 if i<n else 4):
                    if R.random()<.78: a=R.uniform(0,6.28); leaf_(q[i],unit(dd*.55+A(math.cos(a),math.sin(a),R.uniform(-.45,.5))),R.uniform(.045,.085),R.normal(0,.5))
    for k in np.linspace(.26,.99,30): i=int(k*25); a=R.uniform(0,6.28); twig(st[i],(math.cos(a)*.75,math.sin(a)*.55,R.uniform(.45,1.1)),R.uniform(.16,.40)*(1.15-.5*k),.0036,1)
    us=np.array([-1,0,1.]); ys=np.linspace(0,1,7); hw=np.interp(ys,[0,.12,.35,.6,.85,1],[.02,.55,.98,1.,.55,.0]); V=[];T=[];N=[];UV=[];C=[]; o=0
    for p,d,s,u,l in LV:
        w=l*.20*R.uniform(.85,1.15); arc=R.uniform(-.1,.5); X=us[None]*hw[:,None]*w; fold=np.abs(us)[None]*hw[:,None]*w*.35; Y=ys*l; z=-arc*l*(ys**2)*.5; Q=p+d*(Y[:,None]+.006)[...,None]+s*X[...,None]+u*(fold+z[:,None])[...,None]; V.append(Q.reshape(-1,3)); tr=grid_tri(7,3); T.append(tr+o); o+=21; UV.append(np.stack([np.broadcast_to(us[None]*.5+.5,(7,3)),np.broadcast_to(ys[:,None],(7,3))],-1).reshape(-1,2)); n_=unit(np.cross(np.gradient(Q,axis=1),np.gradient(Q,axis=0))); N.append(n_.reshape(-1,3)); C.append(np.ones((21,3))*R.uniform(.55,1.25)*A(1.,1.,R.uniform(.8,1.1)))
    m.add('leaf',np.concatenate(V),np.concatenate(T),np.concatenate(UV),'ever_old',nrm=np.concatenate(N),tint=np.concatenate(C)*A(.55,.62,.72)); print('leaves',len(LV)); out('sapling',m)
def beds():
    """pebbles, black edging, dead leaves between paving and posts; leaves on the ground between the ways"""
    R=np.random.default_rng(31); global THINGS
    def lay(geo,Y,s,side,off=.805):
        h=float(np.interp(s,Y.S,Y.h)); e=float(np.interp(s+.3,Y.S,Y.Z)-np.interp(max(s-.3,0),Y.S,Y.Z))/(.6 if s>.3 else .3+s); f=A(-math.sin(h),math.cos(h),e); x=unit(f)*(1 if side>0 else -1); z=unit(A(-f[0]*e,-f[1]*e,1.)); y=np.cross(z,x); p=Y.at(s,side*off); thing('plants/'+geo,frame(p+A(0,0,-.004),x,y,z))
    plan=[(LW,1,[(0,3,('bare','bare','thin')),(3,9,('bare','open','thin')),(9,15,('thin','open'))]),(LW,-1,[(0,3.2,('full','full','mid')),(3.2,7,('mid','full'))]),(RW,1,[(0,1.2,('mid','thin')),(1.2,9,('open','thin','bare')),(9,30,('open','thin'))]),(RW,-1,[(0,2,('mid','full')),(2,12,('mid','mid','full')),(12,30,('mid','thin'))])]
    for Y,side,ps in plan:
        for a,b,ks in ps:
            last=''
            for s in np.arange(a+.18+(start(Y,side*.7) if a==0 else 0),b,.5):
                k=ks[int(R.integers(len(ks)))]; v=str(R.choice([c for c in 'abcdef' if c!=last])); last=v; lay('strip_%s_%s'%(k,v),Y,float(s),side)
    for Y,S in ((LW,14),(RW,26)):
        for s in np.arange(.5,S,1.): lay('crumbs_'+'abc'[R.choice(3,p=(.5,.35,.15))],Y,float(s),1,0.)
    def fl(k,x,y,sc=1.,dz=0.): z=float(G(x,y)); e=.15; gx,gy=float(G(x+e,y)-G(x-e,y))/(2*e),float(G(x,y+e)-G(x,y-e))/(2*e); n=unit(A(-gx,-gy,1.)); M=frame(A(x,y,z-.046+dz),*(lambda a:(a,np.cross(n,a)))(unit(A(1,0,gx))),n)@turn('z',R.uniform(0,360)); thing('plants/%s_%s'%(k,'abc'[int(R.integers(3))]),M@np.diag([sc,sc,sc,1.]))
    N=0
    for y in np.arange(3.35,16,.42):
        for x in np.arange(-7,8,.42):
            X,Y_=x+R.normal(0,.09),y+R.normal(0,.09); sl,dl,_=near(LW,X,Y_); sr,dr,_=near(RW,X,Y_); inside=(abs(dl)<1.02 and sl>.05) or (abs(dr)<1.02 and sr>.05)
            if inside or (Y_<3.6 and abs(X)>1.2 and abs(X)<1.9) or Y_<3.55: continue
            if Y_>10 and R.random()<.5: continue
            fl('floor_full' if R.random()<.75 else 'floor_mid',float(X),float(Y_),R.uniform(.85,1.1)); N+=1
    for x,y in ((-1.55,2.75),(-1.62,3.05),(-1.35,2.50),(-1.30,2.9),(1.52,2.80),(1.42,2.55),(1.60,2.45),(1.75,2.05),(-1.45,2.15)): fl('floor_thin',x,y,R.uniform(.7,.85),.0)
    print('floor',N)
def lanterns():
    for x,y,w in ((400,284,35.5),(937.5,311,14.2),(964.5,321.5,9.3)):
        d=CAM.ray(x,y); D=.345*CAM.F/w; p=CAM.p+d*(D/(d@CAM.f)); thing('props/lantern_black_off',place(p,math.atan2(-p[0],p[1])+.35),dry=1)
def forest():
    """trees where the photograph shows trunks, others filled in round about; fern and grass between the ways"""
    R=np.random.default_rng(41); P_=lambda x,D:(lambda d:(CAM.p+d*(D/d[1]))[:2])(CAM.ray(x,200))
    def tree(g,x,y,sc=1.,rot=None,lean=(0,0)): z=float(G(x,y)); thing('plants/'+g,move(float(x),float(y),z-.05)@turn('x',lean[0])@turn('y',lean[1])@turn('z',R.uniform(0,360) if rot is None else rot)@np.diag([sc,sc,sc*R.uniform(.95,1.08),1.]))
    spots=[]
    for g,x,D,sc in (('young_a_near',655,10.5,.9),('young_b_near',676,13.,1.),('young_b_near',640,16.,1.2),('under_a_near',662,8.6,.8),('under_b_near',684,9.6,.8),('young_a_mid',690,18.,1.1)): p=P_(x,D); tree(g,*p,sc)      # green behind the sapling, between the two rows
    for g,x,D,sc,le in FIXED: p=P_(x,D); tree(g,*p,sc,lean=le); spots.append(p)
    kinds=('kashi_a','kashi_b','kashi_c','shii_a','shii_b','shii_c','kusu_a','kusu_b','sugi_a','hinoki_a','young_a','young_b','kashi_a','shii_b'); n=0
    for _ in range(5000):
        r=R.uniform(9,46); a=R.uniform(-70,70); x,y=r*math.sin(math.radians(a)),r*math.cos(math.radians(a)); sl,dl,_=near(LW,x,y); sr,dr,_=near(RW,x,y)
        if abs(dl)<4.2 and sl<29.5 or abs(dr)<4.2 and sr<43 or y<5: continue
        if any(np.hypot(x-u[0],y-u[1])<(3.6 if r<26 else 3.8) for u in spots): continue
        spots.append((x,y)); k=kinds[int(R.integers(len(kinds)))]; tree(k+('_mid' if r<24 else '_far'),x,y,R.uniform(.8,1.1)); n+=1
        if n>=62: break
    for _ in range(900):      # behind the camera and to the sides: they only take light away
        r=R.uniform(11,28); a=R.uniform(75,285); x,y=r*math.sin(math.radians(a)),r*math.cos(math.radians(a))
        if abs(x)<2.9 and y<0 or any(np.hypot(x-u[0],y-u[1])<4.2 for u in spots): continue
        spots.append((x,y)); tree(kinds[int(R.integers(len(kinds)))]+'_far',x,y,R.uniform(.85,1.1)); n+=1
        if n>=82: break
    print('trees',n); u=0
    for _ in range(4000):      # green below
        x,y=R.uniform(-9,10),R.uniform(5.2,30); sl,dl,_=near(LW,x,y); sr,dr,_=near(RW,x,y); w=dl<0 and dr>0
        if abs(dl)<1.12 and sl<30 or abs(dr)<1.12 or not w and R.random()<.55: continue
        k=R.choice(['fern_a','fern_b','fern_c','fern_d','grass_a','grass_b','grass_c','weed_a','weed_b','weed_c','seedling_a','seedling_b','seedling_c','sasa_a']) if R.random()<.93 else R.choice(['under_a_near','under_b_near','under_c_near']); k=k if y<14 or not k.startswith('fern') else k+'_mid'; tree(str(k),x,y,R.uniform(.7,1.15) if 'under' not in k else R.uniform(.45,.9)); u+=1
        if u>=520: break
    print('undergrowth',u)
FIXED=[('kusu_a_near',250,12.5,.95,(0,-3)),('shii_a_near',177,15.,.95,(0,1)),('kashi_c_near',192,10.5,.55,(0,14)),('kashi_b_mid',612,25.,.9,(0,2)),('shii_b_near',742,13.5,.62,(0,-3)),('shii_c_mid',889,33.,1.2,(0,0)),('kashi_a_mid',925,25.,.6,(0,4)),('hinoki_b_mid',1057,18.,.62,(0,2)),('kashi_a_mid',480,23.,1.,(0,0)),('shii_a_near',330,19.,.9,(0,0)),('kashi_b_mid',820,40.,1.1,(0,0)),('shii_b_near',1000,31.,1.,(0,0)),('kashi_c_near',1120,22.,.9,(0,0))]
def roofs():
    """what lies on the black boards: cushions of moss on the left front roof, leaves and needles in the joint"""
    m=Mesh(); R=np.random.default_rng(51); f=ROWS['L']['front']; K=Torii(LW,f[0],f[1],f[2],f[3],w=f[4],lean=f[5]); M=MT(K); zt=f[8]+HS+HR+.0015; xt=f[4]-f[5]*f[8]; from scipy.ndimage import gaussian_filter as gf
    x=np.linspace(-xt-.48,xt+.10,420); y=np.linspace(-RD-.003,RD+.003,26); X,Y=np.meshgrid(x,y); n=gf(R.normal(0,1,X.shape),(1.6,2.6)); n/=n.std(); w=gf(R.normal(0,1,X.shape),(5,16)); w/=w.std(); env=np.interp(x,[-xt-.5,-xt+.1,-xt+.5,-xt+.9,0,.35,xt-.35,xt-.12,xt+.05,xt+.1],[.9,1.15,1.0,.55,.30,.25,.35,1.1,.9,.1]); h=.0085*env*(1+.75*n+.9*w)-.0060; edge=(np.minimum(np.linspace(0,1,26),np.linspace(1,0,26))*13)[:,None]; h=h*np.clip(edge,0,1)**.5-.004*(edge<.5); h=h.T if False else h; lift=.030*np.clip((np.abs(X)-xt+.10)/.60,0,1.2)**1.8; skin(m,np.stack([X,Y*1.03,zt+lift+h],-1),'moss',uv=np.stack([X,Y],-1),tint=(.75,.72,.55)); q=Mesh(); q.join(m,M); out('roofmoss',q)
    for i in range(70):
        u=R.choice([R.uniform(-xt-.4,-xt+1.,),R.uniform(xt-.5,xt+.1)],p=(.6,.4)); p=(M@np.array([u,R.uniform(-.055,.03),zt+.004,1.]))[:3]; thing('plants/moss_'+'abcde'[int(R.integers(5))],move(*p)@turn('z',R.uniform(0,360))@np.diag([.42,.42,.30,1.]))
LEAFS=[(219,695,13,20,'y'),(222,808,14,70,'y'),(893,677,13,160,'y'),(907,679,10,20,'y'),(1256,779,15,10,'y'),(580,772,11,5,'o'),(557,828,13,10,'o'),(1004,788,18,-15,'o'),(1000,695,7,10,'b'),(755,732,13,10,'t'),(1012,725,15,0,'t'),(317,703,18,-4,'p'),(140,700,12,20,'p'),(650,672,9,35,'y'),(675,669,9,80,'y'),(595,702,10,10,'t'),(985,640,9,80,'r'),(385,573,8,60,'o'),(430,686,9,0,'t'),(790,664,12,0,'o'),(848,704,9,0,'o'),(310,842,10,15,'b'),(715,834,9,0,'o'),(246,742,8,70,'t'),(183,697,13,10,'t'),(700,652,14,30,'t'),(630,662,11,0,'p'),(470,652,8,5,'t'),(1075,720,9,10,'t'),(1130,795,14,30,'p'),(1118,818,15,10,'t'),(1150,815,17,20,'t'),(1085,752,14,-50,'p'),(1092,764,12,60,'t'),(170,786,21,35,'p'),(166,797,10,0,'p'),(162,808,18,10,'t'),(155,838,12,15,'t'),(120,848,15,30,'o'),(95,836,10,60,'t'),(150,735,15,15,'t'),(172,745,17,20,'o'),(178,758,16,35,'t'),(188,738,13,0,'b'),(1145,838,13,-20,'o'),(1160,832,15,10,'t'),(1098,742,13,15,'t'),(1120,740,12,60,'b')]
STONE_=[(246,842,9),(263,845,8),(272,835,7),(130,809,7),(262,752,8),(140,758,6),(1128,834,10),(1125,808,9),(1163,840,8),(1158,836,6),(1246,841,11),(1235,845,7),(1107,754,8),(1142,800,6),(1180,843,6),(60,849,14),(1055,677,9),(1104,676,13),(178,750,6),(192,750,7)]
def litter():
    """the single leaves and pebbles that one sees in the photograph, at their places"""
    R=np.random.default_rng(61); m=Mesh(); col=dict(y=('dry_ochre',(2.1,2.0,.55)),o=('dry_ochre',(1.7,.95,.55)),t=('dry_tan',(1.25,1.2,1.15)),p=('dry_pale',(1.15,1.15,1.15)),b=('dry_brown',(1.1,1.1,1.1)),r=('dry_red',(1.6,.9,.9))); soil=lambda x,y:(y>728 and (x<205 or x>1062))
    for x,y,px,an,c in LEAFS:
        p=on(x,y); d=float((p-CAM.p)@CAM.f); l=px*d/CAM.F*1.15; w=l*R.uniform(.36,.50); a=math.radians(an+R.uniform(-15,15)+180*(R.random()<.5)); v=np.linspace(0,1,9); u=np.array([-1,-.5,0,.5,1.]); hw=np.interp(v,[0,.08,.25,.48,.72,.9,1],[.04,.35,.80,1.,.78,.35,.0])*w/2; cu=R.uniform(.15,.6)*R.choice([-1,1],p=(.3,.7)); ar=R.uniform(-.2,.5); X=u[None]*hw[:,None]; Y=np.broadcast_to((v[:,None]-.5)*l,X.shape); Z=cu*np.abs(u)[None]*hw[:,None]+ar*((v[:,None]-.5)**2)*l*1.2+.0008*np.sin(v[:,None]*17+u[None]*2); Z=Z-Z.min()+.0012; P=np.stack([X*math.cos(a)-Y*math.sin(a)+p[0],X*math.sin(a)+Y*math.cos(a)+p[1],Z],-1); g=zz(P[...,0],P[...,1])-(.040 if soil(x,y) else .001); P[...,2]+=g; mt,tn=col[c]; skin(m,P,mt,bucket='leaf',uv=np.stack([np.broadcast_to(u*.5+.5,X.shape),np.broadcast_to(v[:,None],X.shape)],-1),tint=tuple(np.array(tn)*R.uniform(.85,1.1)))
    for x,y,px in STONE_:
        p=on(x,y); d=float((p-CAM.p)@CAM.f); r=px*d/CAM.F*.62; n,k=9,16; th=np.linspace(-.5*np.pi,.5*np.pi,n); ph=np.linspace(0,2*np.pi,k+1); e=R.uniform(.62,.85); h=R.uniform(.42,.6); a=R.uniform(0,3.1); lump=1+.05*np.sin(3*ph+a)+.04*np.sin(2*ph+2*a); lump[-1]=lump[0]; Q=np.stack([np.cos(th)[:,None]*np.cos(ph)*lump*r,np.cos(th)[:,None]*np.sin(ph)*lump*r*e,np.sin(th)[:,None]*np.ones(k+1)*r*h],-1); c,q=math.cos(a),math.sin(a); Q=np.stack([Q[...,0]*c-Q[...,1]*q,Q[...,0]*q+Q[...,1]*c,Q[...,2]],-1)+A(p[0],p[1],float(zz(p[0],p[1]))-(.044 if soil(x,y) else .03)+r*h*.55); skin(m,Q,'pebble',tint=tuple(A(.92,1.,1.12)*R.uniform(.55,1.5)))
    pc_heal(m); out('litter',m)
def main(w):
    if 'litter' in w: litter()
    if 'forest' in w: forest()
    if 'roofs' in w: roofs()
    if 'marker' in w: marker()
    if 'board' in w: board()
    if 'sapling' in w: sapling()
    if 'beds' in w: beds()
    if 'lanterns' in w: lanterns()
    if 'rows' in w: rows()
    if 'columns' in w: columns()
    if 'paving' in w: paving()
    if 'drain' in w: drain()
    if 'land' in w: land()
ALL=['rows','columns','paving','drain','land','marker','board','sapling','beds','lanterns','forest','roofs','litter']
if __name__=='__main__':
    w=sys.argv[1:] or ALL; main(w); f=OUT+'/fk_things.json'; old=json.load(open(f)) if os.path.exists(f) else []; new={t['geo'] for t in THINGS}
    if 'rows' in w: old=[t for t in old if 'fk_row' not in t['geo']]
    bed=lambda t:t['geo'].startswith(('plants/strip','plants/crumbs','plants/floor')); mos=lambda t:t['geo'].startswith('plants/moss')
    if 'beds' in w: old=[t for t in old if not bed(t)]
    if 'roofs' in w: old=[t for t in old if not mos(t)]
    if 'forest' in w: old=[t for t in old if bed(t) or mos(t) or not t['geo'].startswith('plants/')]
    if 'lanterns' in w: old=[t for t in old if 'lantern' not in t['geo']]
    json.dump([t for t in old if t['geo'] not in new]+THINGS,open(f,'w')); print('things',len(old),'+',len(THINGS))
