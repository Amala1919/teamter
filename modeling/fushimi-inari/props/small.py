"""The small things of the grounds: fences, notice board, water basin, offering box, straw rope, plaques, little torii, flag, broom, bench. python3 small.py [names]"""
from sdf import *
from pedestal import damp
from shapely.geometry import Point,LineString
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def post(m,x,y,z0,z1,a,mat,cap=None,foot=None,**k):
    """square post with a slightly pointed top"""
    h=a/2; q=Mesh(); F=lambda p:np.stack([p[...,0]+x,p[...,1]+y,p[...,2]+np.where(p[...,2]>z1-.03,(1-np.clip(np.maximum(np.abs(p[...,0]),np.abs(p[...,1]))/h,0,1))*a*.16,0)],-1); stone(m,(-h,-h,z0),(h,h,z1),mat,r=.004,amp=.0006,step=a/4 if z1-z0<.2 else .12,F=F if cap is None else (lambda p:p+A(x,y,0)),uvr=True,**k)
    if cap: c=cap; stone(m,(-h-.006,-h-.006,z1-.085),(h+.006,h+.006,z1+.006),c,r=.005,amp=.0006,step=a/4,chip=.1,F=lambda p:np.stack([p[...,0]+x,p[...,1]+y,p[...,2]+np.where(p[...,2]>z1-.02,(1-np.clip(np.maximum(np.abs(p[...,0]),np.abs(p[...,1]))/(h+.006),0,1))*a*.20,0)],-1))
    if foot: stone(m,(-h-.006,-h-.006,z0),(h+.006,h+.006,foot),'sumi',r=.005,amp=.0008,step=.05,F=lambda p:p+A(x,y,0),size=(1,1.6))
def fence_red(part='rail',q=1.):
    """1.8 m: one post at the left end and two rails; fence_red_post closes the row"""
    m=Mesh(); O='shu_mid'; R=np.random.default_rng(3); post(m,-.9 if part=='rail' else 0.,0,-.15,.98,.092,O,cap='sumi',foot=.14,seed=4,tint=(1,.97,.95))
    if part=='rail':
        for i,z in enumerate((.36,.74)): stone(m,(-.945,-.021,z),(.855,.021,z+.078),O,r=.004,amp=.0008,step=.12,seed=10+i,size=(.9,1.4)); [plate(m,Polygon([(0,0),(.055,0),(.050,.006),(0,.017)]),.030,O,bev=.0015,M=move(-.9+s*.0465,.015,z+.0785)@np.diag([s,1.,1,1])@turn('x',90)) for s in (-1,1)]
    return m
def fence_picket():
    """close palings with black heads, 1.8 m"""
    m=Mesh(); O='shu_new'; R=np.random.default_rng(5)
    for i in range(16): x=-.9+(i+.5)*1.8/16; h=.86+R.normal(0,.004); stone(m,(-.027,-.016,.05),(.027,.016,h),O,r=.003,amp=.0005,step=.2,seed=20+i,F=lambda p,x=x:p+A(x,0,0),tint=(1,R.uniform(.92,1.05),1)); stone(m,(-.029,-.018,h-.075),(.029,.018,h+.004),'sumi',r=.004,amp=.0004,step=.1,seed=40+i,F=lambda p,x=x:p+A(x,0,0),chip=.1)
    for z in (.16,.62): stone(m,(-.9,.0165,z),(.9,.055,z+.065),O,r=.004,amp=.0008,step=.12,seed=60)
    for x in (-.86,.86): post(m,x,.085,-.15,.80,.06,O,seed=70)
    return m
NAMES=[['{京都}|雲井惣右衛門','{大阪}|朝霧志乃','{伏見}|松ヶ枝屋','{東京}|橘吉兵衛','{神戸}|月見講中'],['{奈良}|鹿野千代','{堺}|鳴海治三郎','{金沢}|千羽染物','{名古屋}|星合一家','{伏見}|露草講中'],['{岡山}|葦原つね','{広島}|潮見清吉','{京都}|霜鳥善助','{大津}|水無瀬うめ','{福井}|越前谷商店']]
def tamagaki(v=0,fill=None):
    """stone fence, 1.8 m: five posts with the givers' names, two rails passing through, a sill"""
    m=Mesh(); mat='granite_old'; sz=damp(.1,1.1,.7,2.3); R=np.random.default_rng(v)
    for s in (0,1): stone(m,(-.9+s*.9+.002*s,-.15,-.15),(s*.9-.002*(1-s),.15,.19),mat,r=.012,amp=.003,seed=v*9+s,size=sz)
    for z in (.50,.93):
        for s in (0,1): stone(m,(-.9+s*.9+.001,-.042,z),(s*.9-.001,.042,z+.13),mat,r=.008,amp=.0018,seed=v*9+4+s+int(z*10),size=(1.4,1.2))
    for i in range(5):
        x=-.72+i*.36; h=1.22+R.normal(0,.006); a=.088+R.normal(0,.0015); dx,dy,ya=R.normal(0,.002),R.normal(0,.003),R.normal(0,.006); g,_=text(NAMES[v%3][i],.098,top=h-.10,pitch=1.05); t=R.uniform(.9,1.1)
        def F(p,x=x,h=h,a=a): k=np.clip(np.maximum(np.abs(p[...,0]),np.abs(p[...,1]))/a,0,1); return np.stack([p[...,0]+x+dx-p[...,1]*ya,p[...,1]+dy+p[...,0]*ya,p[...,2]+np.where(p[...,2]>h-.03,(1-k)*.030,0)+.0008*wave(p+A(x,0,0),v+3,.3)],-1)
        letterstone(m,(-a,-a,.1905),(a,a,h-.02),mat,dict(y=g),r=.007,F=F,step=.0225,seed=v*9+20+i,tint=(t,t,t*.98),size=sz,carvekw=dict(depth=.004,fill_tint=(.16,.15,.15) if i%2==0 else (.42,.40,.38)))
    return m
def board():
    """notice board: two posts, a planked sign with black letters, a small gabled roof of boards with a copper ridge"""
    m=Mesh(); W_='wood_dark'; z0,z1=.95,1.66
    for s in (-1,1): stone(m,(s*.56-.040,-.040,-.20),(s*.56+.040,.040,1.86),W_,r=.005,amp=.0008,step=.2,seed=s+4,size=(1.2,1.5)); stone(m,(s*.56-.09,-.09,-.10),(s*.56+.09,.09,.045),'granite_old',r=.02,amp=.004,seed=s+8,size=(2,1))
    for i in range(4): a=z0+(z1-z0)*i/4; stone(m,(-.518,-.012,a+.0008),(.518,.010,a+(z1-z0)/4-.0008),'wood_hinoki',r=.0015,amp=.0007,chip=0,seed=30+i,step=.2,tint=(.86,.80,.70))
    for z,h in ((z0-.045,.045),(z1,.045)): block(m,(-.522,-.022,z),(.522,.022,z+h),W_,bev=.003)
    decal(m,flat(0,-.0128,(z0+z1)/2),.90,.675*.98,'notice',out=.0006)
    for s in (-1,1):
        al=math.radians(24); M=move(0,0,1.985)@(np.eye(4) if s>0 else turn('z',180))@turn('x',math.degrees(al)) ; n=7
        for i in range(n): x=-.77+i*1.54/n; stone(m,(x+.001,-.33,-.018+.004*(i%2)),(x+1.54/n-.001+.012,.012,.002+.004*(i%2)),'wood_old',r=.002,amp=.001,chip=0,step=.15,seed=50+i+s*9,M=M,size=(2.0,1))
        for z_ in (-.28,-.12): block(m,(-.74,z_-.014,-.046),(.74,z_+.014,-.019),W_,bev=.002,M=M)
    stone(m,(-.79,-.045,1.975),(.79,.045,2.012),'copper_brown',r=.008,amp=.001,step=.1,seed=77,F=lambda p:np.stack([p[...,0],p[...,1],p[...,2]-np.abs(p[...,1])*.45],-1))
    for s in (-1,1): plate(m,Polygon([(-.28,0),(.28,0),(0,.125)]),.022,W_,bev=.002,M=frame((s*.56+.011,0,1.845),A(0,1,0),A(0,0,1),A(1,0,0)))
    return m
def bamboo(m,pts,r,seed=0,n=24,node=.24,tint=(1,1,1),mat='bamboo',ends=True,M=None):
    """a stalk: rings at the nodes, thinner upwards"""
    p=np.asarray(pts,float); q=curve(p,max(3,len(p)*6)) if len(p)>2 else p; L_=np.r_[0,np.cumsum(L(np.diff(q,axis=0)))]; R=np.random.default_rng(seed); nd=np.arange(R.uniform(.05,node*.8),L_[-1]-.01,node); s=np.unique(np.r_[np.linspace(0,L_[-1],max(4,int(L_[-1]/.08))),*[z+A(-.006,-.0035,-.0022,-.0008,.001,.0035,.010) for z in nd]]).clip(0,L_[-1]); P=np.stack([np.interp(s,L_,q[:,i]) for i in range(3)],-1); rr=r*(1-.10*s/L_[-1]); j=np.zeros(len(s))
    for z in nd: d=s-z; j+=.085*np.exp(-((d+.0035)/.0016)**2)-.07*np.exp(-((d+.0005)/.0010)**2)+.055*np.exp(-((d-.003)/.0035)**2)
    tube(m,P,rr*(1+j),mat,n=n,ends=ends,tint=tint,M=M)
def basin():
    """water basin of one stone, a bamboo spout, a rack with ladles"""
    m=Mesh(); a,b,H=.72,.36,.66; x0,y0=a-.10,b-.095
    def f(p): q=p+np.stack([vn(p,i+3,.30) for i in range(3)],-1)*.004; d=rbox(q,(-a,-b,-.2),(a,b,H),.028); d=smax(d,-rbox(q,(-x0,-y0,H-.30),(x0,y0,H+.3),.05),.018); d=groove(d,np.abs(q[:,2]-.10),.006,.006); return d+.0022*vn(p,9,.05)+.0010*vn(p,10,.018)+.003*np.clip(vn(p,11,.09)-1.1,0,1)
    v,t,n=mesh(f,(-a-.02,-b-.02,-.06),(a+.02,b+.02,H+.03),.007,70000); hol=np.clip(1.1-np.clip(run(f,v+n*.03)/.03,0,1.2),0,1); boxuv(m,v,t,n,'granite_old',tint=(1.02-.55*hol)[:,None]*np.ones(3),size=np.c_[np.clip(.5+1.9*np.clip(1-v[:,2]/.5,0,1)+.8*hol+.9*np.clip(n[:,2],0,1),0,3),np.full(len(v),1.1)])
    wz=H-.045; u=np.linspace(-x0-.02,x0+.02,120); w=np.linspace(-y0-.02,y0+.02,64); X,Y=np.meshgrid(u,w); c=(.34,.02); r=np.hypot(X-c[0],Y-c[1]); Z=wz+.0022*np.cos(r*2*np.pi/.045)*np.exp(-r/.16)*np.clip(r/.02,0,1)+.0004*wave(np.stack([X,Y,0*X],-1).reshape(-1,3),4,.10).reshape(X.shape); skin(m,np.stack([X,Y,Z],-1),'sumi',size=(0,0),tint=(.55,.75,.70))
    bamboo(m,[(.34,.52,-.2),(.34,.515,1.02)],.030,1,tint=(1,.95,.7)); bamboo(m,[(.34,.56,.985),(.34,.02+.045,.90)],.019,2,n=20,tint=(1,.95,.72)); lathe(m,[(0,0),(.0145,0),(.0150,.02)],'sumi',M=frame((.34,.065,.9005),A(1,0,0),unit(A(0,-.15,1)),unit(A(0,-.985,-.15))),n=16); tube(m,[(.34,.515,.94),(.34,.515,.975)],.034,'rope',n=20); tube(m,[(.34,.515,1.018),(.34,.515,1.0195)],.026,'bamboo',tint=(.5,.4,.3),n=20)
    zz=np.linspace(0,1,18); st=np.c_[np.full(18,.34)+.0015*np.sin(zz*14),.062-.032*np.sqrt(zz),.893-(.893-wz)*zz]; tube(m,st,.0036*(1-.35*zz)+.0007*np.sin(zz*30),'paper',n=10,tint=(.80,.88,.92),ends=False)
    for y in (-.20,.16): bamboo(m,[(-.66,y,H+.012),(.10,y+.004,H+.012)],.0115,int(y*100)+40,n=16,tint=(1.1,1.0,.6))
    for i in range(5): ladle(m,move(-.54+i*.135,-.212,H+.0575)@turn('z',90+(i*37%11-5)*.9))
    return m
def ladle(m,M):
    """bamboo cup with a long handle, lying on its mouth's side"""
    q=Mesh(); r,h=.034,.058; B='bamboo'; t=(1.5,1.15,.55); lathe(q,[(0,0),(r*.92,0),(r,.003),(r,h-.0015),(r-.0008,h),(r-.0035,h),(r-.0042,h-.0015),(r-.0042,.006),(0,.006)],B,n=32,tint=t); tube(q,[(-r+.012,0,h*.62),(r+.16,0,h*.60),(r+.33,0,h*.56)],.0052,B,n=12,tint=t); lathe(q,[(r+.0002,.012),(r+.0010,.013),(r+.0010,.018),(r+.0002,.019)],B,n=32,tint=(.8,.6,.3)); m.join(q,M@turn('y',4.6)@turn('x',82)@move(0,0,-.03))
def offering():
    """offering box: 95 cm wide, slats over a funnel, iron corners, gilt letters"""
    m=Mesh(); W_='wood_dark'; a,b,H=.475,.28,.62; k=dict(r=.003,amp=.0006,chip=.15,step=.15)
    for s in (-1,1):
        for e in (-1,1): stone(m,(s*a-.032*(s>0),e*b-.032*(e>0),0),(s*a+.032*(s<0),e*b+.032*(e<0),H),W_,seed=s+e*3+9,size=(.8,1.6),**k)
    for s in (-1,1):
        for z,h in ((.05,.070),(H-.085,.070)): ya,yb=sorted((s*b-s*.004,s*b-s*.030)); stone(m,(-a+.032,ya,z),(a-.032,yb,z+h),W_,seed=3+s,**k); xa,xb=sorted((s*a-s*.004,s*a-s*.030)); stone(m,(xa,-b+.032,z),(xb,b-.032,z+h),W_,seed=6+s,**k)
        for i in range(3): z=.120+i*(H-.205)/3; h=(H-.205)/3; ya,yb=sorted((s*b-s*.012,s*b-s*.026)); stone(m,(-a+.030,ya,z+.0005),(a-.030,yb,z+h-.0005),W_,seed=12+i+s,tint=(1.15,1.12,1.05),**k); xa,xb=sorted((s*a-s*.012,s*a-s*.026)); stone(m,(xa,-b+.030,z+.0005),(xb,b-.030,z+h-.0005),W_,seed=18+i+s,tint=(1.15,1.12,1.05),**k)
    block(m,(-a+.03,-b+.03,.05),(a-.03,b-.03,.07),W_,bev=.001); n=9
    for i in range(n): y=-b+.030+(i+.5)*(2*b-.06)/n; M=move(0,y,H-.030)@turn('x',45*(1 if i%2 else 1)); block(m,(-a+.006,-.020,-.020),(a-.006,.020,.020),W_,bev=.003,M=M)
    for s in (-1,1): ya,yb=sorted((s*b+s*.002,s*b-s*.034)); stone(m,(-a-.006,ya,H-.012),(a+.006,yb,H+.022),W_,seed=40+s,**k); xa,xb=sorted((s*a+s*.006,s*a-s*.034)); stone(m,(xa,-b+.034,H-.012),(xb,b-.034,H+.0215),W_,seed=43+s,**k)
    for s in (-1,1):
        for z,h in ((.0,.05),(H-.075,.06)): block(m,(min(s*(a+.0015),s*(a-.055)),-b-.0015,z),(max(s*(a+.0015),s*(a-.055)),-b+.004,z+h),'iron',bev=.0007,seg=1); [lathe(m,[(.006,0),(.0045,.003),(0,.0042)],'iron',M=move(s*(a-.018-.022*j),-b-.0015,z+h/2)@turn('x',90),n=12) for j in (0,1)]
    for x,i in ((.16,'honou_gold'),(-.16,'saisen')): decal(m,flat(x,-b+.012,.325),.17,.34,i,out=.0009)
    return m
def strand(m,C,r,lobes,seed,mat='rope',tint=(1,1,1),n=30):
    """one strand: thick yarn with ridges of straw winding round it"""
    p=C; d=unit(np.gradient(p,axis=0)); a=np.zeros_like(d); a[0]=unit(np.cross(d[0],A(.3,.2,.9)))
    for i in range(1,len(d)): a[i]=unit(a[i-1]-d[i]*(a[i-1]@d[i]))
    b=np.cross(d,a); L_=np.r_[0,np.cumsum(L(np.diff(p,axis=0)))]; t=np.linspace(0,2*np.pi,n*3+1); rr=np.broadcast_to(r,len(p)); K=(1+.060*np.abs(np.cos(t[None]*lobes/2+L_[:,None]/rr.max()*.55+seed))-.03+.02*np.sin(t[None]*5+L_[:,None]/rr.max()*.4)); P=p[:,None]+(a[:,None]*np.cos(t)[None,:,None]+b[:,None]*np.sin(t)[None,:,None])*(rr[:,None]*K)[...,None]; N=unit(np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0))); N[:,0]=N[:,-1]=unit(N[:,0]+N[:,-1]); m.add('solid',P.reshape(-1,3),grid_tri(len(p),len(t)),np.stack([np.broadcast_to(t*rr.max(),P.shape[:2]),np.broadcast_to(L_[:,None],P.shape[:2])],-1).reshape(-1,2),mat,nrm=N.reshape(-1,3),tint=tint)
def shide(m,M,w=.052,h=.082,n=4,seed=0):
    """paper cut and folded to a flash of lightning"""
    R=np.random.default_rng(seed); q=Mesh(); x=0.; z=0.; y=0.
    for i in range(n):
        al=(R.uniform(9,16)+5*i*.4)*(1 if i%2 else -1); T=move(x,y,z)@turn('x',al)@turn('y',R.normal(0,1.5)); u=np.linspace(0,1,7); v=np.linspace(0,1,7); U_,V_=np.meshgrid(u,v); sl=.020; P=np.stack([(U_-.5)*w*1.0,.003*np.sin(U_*np.pi)*R.uniform(-1,1)+.002*np.sin(V_*3+i),-V_*h+sl*(U_-.5)*0],-1); P=P@T[:3,:3].T+T[:3,3]; 
        for s in (1,-1): N=unit(np.cross(np.gradient(P,axis=1),-np.gradient(P,axis=0)))*s; Q=P+N*.0003; t_=grid_tri(7,7); fl=(np.cross(Q[0,1]-Q[0,0],Q[1,0]-Q[0,0])@N[0,0])<0; q.add('solid',Q.reshape(-1,3),t_[:,::-1] if fl else t_,np.stack([U_*w+i*.07,V_*h],-1).reshape(-1,2),'paper',nrm=N.reshape(-1,3),tint=(1.08,1.08,1.1))
        e=P[-1]; x+=w*.62*(1 if seed%2 else -1)*1.; z=e[:,2].mean()+h*.30; y=e[:,1].mean()
    m.join(q,M)
def shimenawa(W=1.4,r=.030,sag=.07,tufts=3,papers=4,seed=1):
    """straw rope of three strands between two points (x = +-W/2, z = 0 at the ends), straw tassels and paper flashes. Hangs below z = 0"""
    m=Mesh(); R=np.random.default_rng(seed); n=int(W/.006); x=np.linspace(-W/2,W/2,n); C=np.c_[x,0*x,-sag*(1-(2*x/W)**2)]; th=r*(.42+.58*np.cos(np.pi*x/W)**.7); th=np.where(np.isfinite(th),th,r*.42); d=unit(np.gradient(C,axis=0)); up=unit(np.cross(d,A(0,1,0))); sd=np.cross(d,up); ph=np.cumsum(np.r_[0,L(np.diff(C,axis=0))]/(th*6.2))*2*np.pi
    for k in range(3): a=ph+k*2*np.pi/3; off=(up*np.cos(a)[:,None]+sd*np.sin(a)[:,None])*(th*.53)[:,None]; strand(m,C+off,th*.56,18,k+seed,tint=(1.12,1.05,.86))
    for i in range(int(W*70)):      # loose ends of straw
        j=R.integers(4,n-4); a=R.uniform(0,2*np.pi); w=up[j]*np.cos(a)+sd[j]*np.sin(a); b=C[j]+w*th[j]*.98; l=R.uniform(.02,.06); e=d[j]*R.choice((-1,1)); tube(m,curve([b-e*.01,b+w*.006+e*l*.5,b+w*R.uniform(.008,.022)+e*l+A(0,0,-.006)],5),.0009,'rope',n=5,tint=(1.3,1.2,.9))
    for s in (0,-1):
        for i in range(26): a=R.uniform(0,2*np.pi); rr=th[s]*np.sqrt(R.uniform(0,1)); w=up[s]*np.cos(a)+sd[s]*np.sin(a); e=d[s]*(1 if s else -1); b=C[s]+w*rr; tube(m,curve([b-e*.01,b+e*.05+w*rr*.4,b+e*R.uniform(.08,.13)+w*rr*1.1+A(0,0,-.012)],6),.0011,'rope',n=5,tint=(1.25,1.15,.9))
    at=lambda u:np.array([np.interp(u*W/2,x,C[:,i]) for i in range(3)])
    for i,u in enumerate(np.linspace(-.62,.62,tufts)):
        b=at(u); rt=float(np.interp(u*W/2,x,th)); ln=r*6.5+.05
        for j in range(46): a=j*2.4; q=np.sqrt((j+.5)/46); w=A(np.cos(a),np.sin(a),0)*q; tube(m,curve([b+A(w[0]*.007,w[1]*.007,-rt*.5),b+A(w[0]*.010,w[1]*.010,-rt-.02),b+A(w[0]*.024,w[1]*.022,-rt-ln*.6),b+A(w[0]*.034+R.normal(0,.003),w[1]*.03,-rt-ln*R.uniform(.92,1.06))],8),.0013,'rope',n=5,tint=(1.25,1.15,.88))
        tube(m,[b+A(0,0,-rt-.012),b+A(0,0,-rt-.026)],.0125,'rope',n=14,tint=(.9,.8,.6))
    for i,u in enumerate(np.linspace(-.78,.78,papers)): b=at(u); rt=float(np.interp(u*W/2,x,th)); s_=1.+.6*(W>2); shide(m,move(*(b+A(0,-rt*.2,-rt*.75)))@turn('z',R.normal(0,8)),w=.060*s_,h=.090*s_,seed=i+seed*2)
    return m
EMA=Polygon([(0,-.0715),(.014,-.0655),(.030,-.049),(.046,-.026),(.057,.000),(.0605,.020),(.0585,.045),(.0530,.0700),(.0490,.0715),(.040,.056),(.027,.0395),(.014,.0345),(0,.0335),(-.014,.0345),(-.027,.0395),(-.040,.056),(-.0490,.0715),(-.0530,.0700),(-.0585,.045),(-.0605,.020),(-.057,.000),(-.046,-.026),(-.030,-.049),(-.014,-.0655)])
def ema(m,i,M):
    """white plaque in the shape of a fox's face; the visitor drew the face"""
    q=Mesh(); plate(q,EMA.buffer(.004).buffer(-.004),.0065,'plaster',bev=.0008,seg=1,M=turn('x',90),tint=(1.10,1.08,1.04)); decal(q,lambda p:np.stack([p[...,0],-.0065-p[...,2],p[...,1]],-1),.150,.150,'face_%d'%(i%30),out=.0005); c=(.78,.10,.08) if i%3 else (1.,.95,.85); t=np.linspace(0,1,9); tube(q,np.c_[.007*np.sin(t*np.pi*2)*1.,-.003+0*t,.030+.045*np.sin(t*np.pi)],.0011,'cloth_white',n=6,tint=c,ends=False); m.join(q,M)
def ema_rack():
    """rack with three rails under a small roof; about fifty plaques, two and three deep"""
    m=Mesh(); R=np.random.default_rng(12); W_='wood_dark'
    for s in (-1,1): stone(m,(s*.80-.035,-.035,-.15),(s*.80+.035,.035,1.72),W_,r=.004,amp=.0006,step=.2,seed=s+3,size=(1,1.3)); stone(m,(s*.80-.045,-.24,-.15),(s*.80+.045,.24,.07),W_,r=.005,amp=.001,seed=s+6,size=(1.5,1.3))
    k=0
    for z in (1.50,1.20,.90):
        stone(m,(-.765,-.014,z-.03),(.765,.014,z+.03),W_,r=.003,amp=.0005,step=.2,seed=int(z*10)); xs=np.linspace(-.70,.70,11)
        for x in xs:
            tube(m,curve([(x,-.012,z+.006),(x,-.040,z+.004),(x,-.055,z-.002),(x,-.060,z+.009)],8),.0016,'iron',n=8)
            for d in range(R.choice((1,1,2,2,3))): k+=1; ema(m,k*7+d*3,move(x+R.normal(0,.007),-.0205-.009*d,z-.072-R.uniform(0,.004)*d)@turn('y',R.normal(0,5.0))@turn('x',-R.uniform(1.0,5.0))@turn('z',R.normal(0,4)))
    stone(m,(-.765,-.010,.60),(.765,.010,.68),W_,r=.003,amp=.0005,step=.2,seed=77)
    for s in (-1,1):
        M=move(0,0,1.86)@(np.eye(4) if s>0 else turn('z',180))@turn('x',26)
        for i in range(8): x=-.98+i*1.96/8; stone(m,(x+.001,-.27,-.016+.003*(i%2)),(x+1.96/8+.010,.010,.0+.003*(i%2)),'wood_old',r=.002,amp=.0009,chip=0,step=.15,seed=50+i+s*9,M=M,size=(1.8,1))
        for s2 in (-1,1): block(m,(s2*.80-.016,-.25,-.048),(s2*.80+.016,.0,-.0165),W_,bev=.002,M=M)
    stone(m,(-1.0,-.035,1.852),(1.0,.035,1.885),W_,r=.008,amp=.001,step=.1,seed=78,F=lambda p:np.stack([p[...,0],p[...,1],p[...,2]-np.abs(p[...,1])*.45],-1)); return m
def mini(h,seed=0,wish=True):
    """a small offered torii, h high"""
    import importlib.util; 
    if 'mod' not in _mt_: sp=importlib.util.spec_from_file_location('toriimod',HERE+'/torii/torii.py'); md=importlib.util.module_from_spec(sp); sp.loader.exec_module(md); _mt_['mod']=md
    h0=h; f_=6.; h=h*f_; r=h*.043; H=h*.83; R=np.random.default_rng(seed); t=R.uniform(.92,1.06); m=_mt_['mod'].torii(r=r,W=h*.74,H=H,lean=.018,sleeve=h*.20,ring=0,nuki=h*.17,paint=('shu_new','shu_mid')[seed%2],top='sumi',rise=h*.018,over=h*.19,seed=seed,q=.35,front=False,tint=(1,t,1),moss=.5); o=Mesh(); o.join(m,move(0,0,0,1/f_)); [B['uv'].__setitem__(i,u_/f_) for B in o.b.values() for i,u_ in enumerate(B['uv'])]; h=h0; r=h*.043; H=h*.83
    for B in o.b.values():
        for p_ in B['pos']: p_[:,2]=np.maximum(p_[:,2],.0006)
    if wish:
        for s,it in ((-1,'wish_%d'%(seed%8)),(1,'wish_%d'%((seed*3+1)%8))):
            if s>0 and seed%3: continue
            w=r*1.5; F=lambda p,s=s:np.stack([s*(h*.37-.018*H*.55)+(r*.97+p[...,2])*np.sin(p[...,0]/r),-(r*.97+p[...,2])*np.cos(p[...,0]/r),p[...,1]],-1); decal(o,F,w,w*4,it,nu=7,nv=2,y=h*.44,out=.0005)
    return o
_mt_={}
def torii_rack():
    """three steps of boards with little offered torii standing and leaning on them"""
    m=Mesh(); R=np.random.default_rng(21); W_='wood_old'; S_=[(0.,.30),(.24,.56),(.48,.82)]
    for y,z in S_: stone(m,(-.75,y-.10,z-.028),(.75,y+.11,z),W_,r=.003,amp=.001,step=.15,seed=int(z*100),size=(1.6,1.2))
    for s in (-.70,0,.70):
        for y,z in S_: stone(m,(s-.022,y-.06,-.05 if 1 else 0),(s+.022,y-.016,z-.0285),W_,r=.003,amp=.0006,step=.2,seed=int(z*100+s*10),size=(1.6,1)) ; 
        stone(m,(s-.020,-.055,.10),(s+.020,.47,.145),W_,r=.003,amp=.0006,step=.2,seed=5)
    k=0
    for (y,z),hs in zip(S_,((.17,.22,.15,.19,.24,.17,.15),(.30,.26,.34,.28,.30),(.41,.36,.41,.33))):
        xs=np.linspace(-.64,.64,len(hs))+R.normal(0,.012,len(hs))
        for x,h in zip(xs,hs): k+=1; m.join(mini(h*R.uniform(.96,1.04),k),move(x,y+R.normal(0,.012),z)@turn('z',R.normal(0,7)))
    for i in range(5): h=(.17,.22,.17,.30,.22)[i]; m.join(mini(h,30+i),move(-.56+i*.27+R.normal(0,.03),y-.055-.24*(i%2),z-.26*(i%2)+.001)@turn('z',R.normal(0,10)))
    return m
def nobori(seed=0,wind=1.):
    """red flag 奉納 稲荷大神 on a bamboo pole, 2.75 m high, soft folds"""
    m=Mesh(); z0=.72; H=1.80; W_=.45; bamboo(m,[(0,0,-.25),(.004,0,1.3),(0,.004,2.75)],.0155,seed,n=24,tint=(1.0,.95,.62)); zt=z0+H; bamboo(m,[(-.030,0,zt+.030),(W_+.07,0,zt+.036)],.0075,seed+1,n=14,node=.16,tint=(1.05,.95,.6)); stone(m,(-.022,.020,-.25),(.022,.060,.55),'wood_old',r=.003,amp=.0008,seed=3,size=(2,1)); [tube(m,np.array([(.027*np.sin(t),.020-.045*np.cos(t)+.0,z+.006*t/6.28) for t in np.linspace(0,2*np.pi,20)]),.0022,'rope',n=8,ends=False) for z in (.18,.187,.42,.427)]
    R=np.random.default_rng(seed); nu,nv=46,150; u=np.linspace(0,1,nu); v=np.linspace(0,1,nv); U_,V_=np.meshgrid(u,v); ph=R.uniform(0,6,4); lo=1-V_; fr=np.clip(U_*1.3,0,1)
    Y=-wind*(.055*np.sin(U_*5.2-V_*2.4+ph[0])*fr*(.35+.65*lo)+.022*np.sin(U_*11+V_*4.5+ph[1])*fr*(.3+.7*lo)+.010*np.sin(V_*17+U_*3+ph[2])*fr+.10*fr**1.6*lo**1.2); sl=np.gradient(Y,axis=1)/(W_/(nu-1)); X=.030+np.cumsum(np.r_['1',np.zeros((nv,1)),np.sqrt(np.clip(1-sl[:,1:]**2,.1,1))*(W_/(nu-1))],1); Z=z0+V_*H-.045*fr**1.5*np.sin(np.pi*np.clip(1-V_,0,1)*.5)*lo-.012*fr*np.sin(V_*9+ph[3]); P=np.stack([X,Y,Z],-1); a,b,c,d=sheet_items()['flag']['uv']
    N=unit(np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0))); uv=np.stack([a+(c-a)*U_,b+(d-b)*V_],-1).reshape(-1,2); T=grid_tri(nv,nu); m.add('sign',(P+N*.0006).reshape(-1,3),T,uv,'props',nrm=N.reshape(-1,3)); m.add('sign',(P-N*.0006).reshape(-1,3),T[:,::-1],uv,'props',nrm=-N.reshape(-1,3),tint=(.82,.8,.8))
    for z in np.linspace(z0+.04,zt-.04,9): i=int((z-z0)/H*(nv-1)); q=P[i,0]; t=np.linspace(0,2*np.pi,17); pr=np.array([(.0165*np.cos(x)+.000,.0165*np.sin(x)) for x in t]); G=np.stack([np.c_[pr,np.full(17,z+h)] for h in (-.014,.014)]); skin(m,G,'cloth_white',smooth=True); block(m,(.0155,-.0009,z-.014),(float(q[0])+.012,.0009,z+.014),'cloth_white',bev=.0003,seg=1)
    for x in np.linspace(.07,W_-.02,4): t=np.linspace(0,2*np.pi,15); G=np.stack([np.c_[np.full(15,x+h),.0090*np.sin(t),zt+.033+.0090*np.cos(t)] for h in (-.014,.014)]); skin(m,G,'cloth_white',flip=False); block(m,(x-.014,-.0008,zt-.006),(x+.014,.0008,zt+.026),'cloth_white',bev=.0003,seg=1)
    return m
def broom():
    """bamboo broom and a tin dustpan leaning against something that stands at y = 0 (they stand in front of it)"""
    m=Mesh(); R=np.random.default_rng(9); q=Mesh(); bamboo(q,[(0,0,.48),(.002,0,1.0),(0,0,1.62)],.0135,5,n=20,node=.19,tint=(1.1,.95,.55))
    for i in range(170):
        a=i*2.4; r0=.017*np.sqrt((i+.5)/170)+.006; w=A(np.cos(a),np.sin(a)*.8,0); l=R.uniform(.0,.10); e=w*R.uniform(.05,.115)+A(R.normal(0,.01),R.normal(0,.01),l*.6); P=curve([w*r0+A(0,0,.72+R.uniform(0,.04)),w*r0*1.1+A(0,0,.58),w*r0*1.9+A(0,0,.36)+R.normal(0,.006,3),e*.7+A(0,0,.15),e+A(0,0,.0)],9); tube(q,P,np.linspace(.0021,.0008,9),'wood_dark',n=5,tint=(1.7,1.5,1.2))
        if i%2: j=5; b=P[j]; tube(q,[b,b+unit(P[j]-P[j-2]+R.normal(0,.03,3))*.07],[.0010,.0005],'wood_dark',n=4,tint=(1.6,1.4,1.1),ends=False)
    for z in (.50,.56,.62,.69): [tube(q,np.array([((.0255)*np.cos(t),(.0235)*np.sin(t),z+h*.0028+t*.0004) for t in np.linspace(0,2*np.pi,25)]),.0014,'iron',n=6,ends=False) for h in range(4)]
    m.join(q,move(-.12,-.34,.0)@turn('x',-11.5)@turn('y',2.5)@turn('z',20))
    d=Mesh(); k=dict(mat='copper_brown',tint=(.55,.75,.95)); w=.15; L_=.26
    plate(d,box(-w,0,w,L_),.0016,bev=.0004,seg=1,M=move(0,0,0),**k)
    for s in (-1,1): plate(d,Polygon([(0,0),(L_,0),(L_,.085),(.03,.008),(0,.004)]),.0016,bev=.0004,seg=1,M=frame((s*w-.0008,0,.0016),A(0,1,0),A(0,0,1),A(1,0,0)),**k)
    plate(d,box(-w,0,w,.086),.0016,bev=.0004,seg=1,M=move(0,L_+.0008,.0016)@turn('x',90),**k); bamboo(d,[(0,L_-.01,.07),(0,L_+.20,.115),(0,L_+.48,.165)],.010,7,n=14,tint=(1.1,.9,.5)); m.join(d,move(.22,-.20,.012)@turn('x',78)@turn('z',4)@move(0,0,.0)); return m
def bench():
    """plain bench of three planks"""
    m=Mesh(); W_='wood_old'; H=.42
    for i in range(3): y=-.19+i*.13; stone(m,(-.80,y+.002,H-.036+.001*(i%2)),(.80,y+.126,H+.001*(i%2)),W_,r=.005,amp=.0012,step=.12,seed=i,size=(.6,1.6))
    for s in (-1,1):
        x=s*.60; [stone(m,(x-.030,y-.030,-.02),(x+.030,y+.030,H-.0915),W_,r=.004,amp=.0008,seed=10+s+int(y*10),size=(1.6,1.4)) for y in (-.13,.13)]; stone(m,(x-.032,-.185,H-.091),(x+.032,.185,H-.037),W_,r=.004,amp=.0008,seed=20+s); stone(m,(x-.018,-.10,.12),(x+.018,.10,.17),W_,r=.003,amp=.0006,seed=24+s)
    stone(m,(-.60,-.016,.125),(.60,.016,.165),W_,r=.003,amp=.0008,step=.15,seed=30); return m
JOBS=dict(fence_red=lambda:fence_red(),fence_red_post=lambda:fence_red('post'),fence_picket=fence_picket,tamagaki_0=lambda:tamagaki(0),tamagaki_1=lambda:tamagaki(1),tamagaki_2=lambda:tamagaki(2),notice_board=board,temizu=basin,offering_box=offering,shimenawa_14=lambda:shimenawa(1.4,.030,.07,3,4,1),shimenawa_30=lambda:shimenawa(3.0,.056,.15,5,6,2),ema_rack=ema_rack,torii_small_rack=torii_rack,nobori=nobori,nobori_b=lambda:nobori(5,.6),broom_dustpan=broom,bench=bench,**{'torii_small_%d'%i:(lambda i=i:mini((.17,.22,.30,.41)[i],i+2)) for i in range(4)})
if __name__=='__main__':
    for n,f in JOBS.items():
        if len(sys.argv)<2 or any(n.startswith(a) for a in sys.argv[1:]): done(n,f())
