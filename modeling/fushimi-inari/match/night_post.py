"""The thick posts of photograph 18 (flash, close): every stroke of the big letters is a trough of its own with two slopes and slanted ends, as the chisel leaves it; paint, hair crack, border of a later coat -> tex/n18_<post>_(a|n|r).png.
Camera and posts: cam18 below (fitted to the edges of the posts). Outlines of the strokes: Make Me a Hanzi / Arphic (licence beside the data in data/strokes). All texts invented."""
import sys,os,json,re,math; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+'/..',H+'/../torii']
from fi import *; from PIL import Image,ImageDraw; from scipy.ndimage import gaussian_filter,distance_transform_edt as edt,zoom,map_coordinates
W,HH=1280,1707; V=json.load(open(H+'/night18.json'))['v']; TAPER=.030; R0=.135; PX=.0002; TOP=dict(p1=(.60,-.36,.0002),p1u=(1.72,.60,.0004),p2=(.86,-.42,.00025),p3=(1.20,-.42,.0003)); SAME=dict(p1u='p1')      # height of the sheets above the camera, below it, metres per point
def cam():
    F,pi,ro=V[0]*1000,V[1],V[2]; cp,sp=np.cos(pi),np.sin(pi); f=np.array([0,cp,sp]); r=np.array([1.,0,0]); u=np.cross(r,f); c,s=np.cos(ro),np.sin(ro); return F,f,r*c+u*s,u*c-r*s
POST=dict(p1=(V[3],V[4],V[5],V[6]),p2=(.165,V[4]+.42,.010,-.003),p3=(.357,V[4]+.84,.020,-.007))      # axis x, y at the height of the camera, leans
def hit(px,post,r=R0):
    """pixel -> (angle round the post, 0 = towards the camera, + = right; height above the camera)"""
    F,f,rr,u=cam(); d=f*F+rr*(px[0]-W/2)-u*(px[1]-HH/2); d/=np.linalg.norm(d); x,y,lx,ly=POST[post]; lo,hi=.05,np.hypot(x,y)
    g=lambda t:np.hypot(d[0]*t-x-lx*d[2]*t,d[1]*t-y-ly*d[2]*t)-r*(1-TAPER*d[2]*t); t=np.linspace(.05,np.hypot(x,y)+.3,4000); v=np.array([g(q) for q in t]); k=np.flatnonzero((v[:-1]>0)&(v[1:]<=0)); k=k[0] if len(k) else int(np.argmin(v)); q=d*t[k]; z=q[2]; return math.atan2(q[0]-x-lx*z,-(q[1]-y-ly*z)),z
def poly(p,n=10):
    t=re.findall(r'[MLQCZ]|-?\d+\.?\d*',p); i=0; P=[]; cur=None
    while i<len(t):
        c=t[i]; i+=1
        g=lambda k:np.array([float(x) for x in t[i:i+2*k]]).reshape(-1,2)
        if c in 'ML': cur=g(1)[0]; i+=2; P.append(cur)
        elif c=='Q': q=g(2); i+=4; u=np.linspace(0,1,n)[1:,None]; P+=list((1-u)**2*cur+2*u*(1-u)*q[0]+u*u*q[1]); cur=q[1]
        elif c=='C': q=g(3); i+=6; u=np.linspace(0,1,n)[1:,None]; P+=list((1-u)**3*cur+3*u*(1-u)**2*q[0]+3*u*u*(1-u)*q[1]+u**3*q[2]); cur=q[2]
    return np.array(P)
def strokes(c):
    J=json.load(open(DATA+'/strokes/%s.json'%c)); S=[poly(s)*(1,-1)+(0,900) for s in J['strokes']]
    if c=='所':      # written the Japanese way: a level stroke on top
        t=poly(json.load(open(DATA+'/strokes/一.json'))['strokes'][0])*(1,-1)+(0,900); a,b=t.min(0),t.max(0); S[0]=(t-a)/(b-a)*(330,64)+(95,150)
    return S
def chisel(P,grow,r,blunt):
    """outline of one brush stroke as a chisel follows it: fuller than the brush, the ends cut to a point, the long sides gently unsteady"""
    from shapely.geometry import Polygon; from shapely import affinity; a=np.asarray(P); wd,ht=np.ptp(a,axis=0); grow=grow+(7. if wd>2.4*ht else 2. if ht>2.4*wd else 0.); g=Polygon(P).buffer(0); g=max(g.geoms,key=lambda q:q.area) if hasattr(g,'geoms') else g; g=g.simplify(blunt*.85).buffer(grow,join_style=2,mitre_limit=4.5); g=affinity.rotate(g,r.normal(0,.6),origin='centroid'); q=np.array(g.segmentize(12.).exterior.coords)[:-1]; c=np.roll(q,-1,0)-q; b=np.roll(c,1,0); turn=np.abs(np.arctan2(b[:,0]*c[:,1]-b[:,1]*c[:,0],(b*c).sum(1))); keep=turn>.17      # the chisel goes in short straight cuts: most corners between them stay
    w=np.where(keep,0.,1.)[:,None]
    for _ in range(2): q=q+w*.5*((np.roll(q,1,0)+np.roll(q,-1,0))/2-q)
    t=np.arange(len(q)); q=q+np.c_[np.sin(t*.21+r.uniform(0,6)),np.sin(t*.17+r.uniform(0,6))]*r.uniform(.3,1.3); return q
ANG={}
def letter(Z,K,c,u0,z0,wd,ht,origin,r,grow=17.,blunt=9.,deep=.78,turn_=0.,shear=0.):
    """cuts one sign into the height field Z (metres, negative = cut); K = number of the last stroke on each point. Centre u0 (along the round), z0, size wd x ht in metres"""
    S=strokes(c); A_=np.concatenate(S); lo,hi=A_.min(0),A_.max(0); mid=(lo+hi)/2; sc=np.array([wd,ht])/(hi-lo); n_=max(1,len(S)); gr=grow*min(1.,(13./n_)**.45) if n_>10 else grow
    for i,P in enumerate(S):
        Q=chisel(P,gr,r,blunt); q=(Q-mid)*sc; q=q+r.normal(0,.0005,2); q=np.c_[q[:,0]*math.cos(turn_)+q[:,1]*math.sin(turn_),-q[:,0]*math.sin(turn_)+q[:,1]*math.cos(turn_)]; q[:,0]+=-shear*q[:,1]
        X=(u0+q[:,0]-origin[0])/PX; Y=(origin[1]-(z0-q[:,1]))/PX; x0,x1,y0,y1=int(X.min())-12,int(X.max())+13,int(Y.min())-12,int(Y.max())+13; x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,Z.shape[1]),min(y1,Z.shape[0])
        if x1-x0<5 or y1-y0<5: continue
        k=2; im=Image.new('L',((x1-x0)*k,(y1-y0)*k)); ImageDraw.Draw(im).polygon([((a-x0)*k,(b-y0)*k) for a,b in zip(X,Y)],fill=255); m=np.asarray(im)>127; d=edt(m)*PX/k; d=d.reshape(y1-y0,k,x1-x0,k).mean((1,3)); h,w=d.shape; lop=r.normal(0,.10)
        st=deep*np.exp(np.clip(r.normal(-.12,.34),-.9,.45)); gyy,gxx=np.gradient(gaussian_filter(d,2.)); an=r.uniform(0,2*np.pi); side_=1+r.uniform(.05,.42)*np.tanh((gxx*np.cos(an)+gyy*np.sin(an))/PX*1.2); wa=noise(r,d.shape,.010,.010); st=st*side_*np.clip(1+.24*wa,.45,1.5); lim_=float(r.uniform(.0075,.0110)); z=-lim_*np.tanh(d*st/lim_); old=Z[y0:y1,x0:x1]; new=z<old-1e-6; Z[y0:y1,x0:x1]=np.minimum(old,z); K[y0:y1,x0:x1]=np.where(new&(d>0),i+1,K[y0:y1,x0:x1]); A4=ANG.setdefault('a',np.zeros(Z.shape,'f4')); cv=np.cov((q-q.mean(0)).T); ev,evv=np.linalg.eigh(cv); A4[y0:y1,x0:x1]=np.where(new&(d>0),math.atan2(evv[1,1],evv[0,1]),A4[y0:y1,x0:x1])
def noise(R,shape,sx,sy):
    """soft noise of unit spread; sx, sy in metres"""
    f=max(1,int(min(sx,sy)/PX/3)); a=R.normal(0,1,(shape[0]//f+3,shape[1]//f+3)).astype('f4'); a=gaussian_filter(a,(sy/PX/f,sx/PX/f),mode='reflect'); a=zoom(a,f,order=1)[:shape[0],:shape[1]].astype('f4'); return a/np.float32(a.std())
F4=lambda x:np.array(x,'f4')
def finish(name,Z,K,origin,seed,age=0.,lap=None,crack=None,base=(.70,.122,.014),chips=(),patchy=1.):
    R=np.random.default_rng(seed); sh=Z.shape; N=lambda a,b=None:noise(R,sh,a,b or a); cut=Z<-1e-5; d_in=(edt(cut)*PX).astype('f4'); d_out=(edt(~cut)*PX).astype('f4'); yy=(origin[1]-np.arange(sh[0])*PX).astype('f4')
    # the wood was planed round and painted five times: runs of the brush up and down, orange peel, dust under the last coat
    grain=N(.0009,.10); brush=N(.0035,.16); peel=N(.0035,.006); hz=5e-6*grain+6e-6*N(.0013,.08)+0.8e-5*N(.0013,.0016)+1.1e-5*N(.0024,.0031)+1.0e-5*N(.0043,.0056)
    def along(sig,step,n_,sd_):
        """marks of the brush: noise drawn out along the stroke at each place"""
        q=np.random.default_rng(sd_).normal(0,1,sh).astype('f4'); q=gaussian_filter(q,sig/PX); o=np.zeros(len(iy),'f4')
        for k_ in range(-n_,n_+1): o+=map_coordinates(q,[iy+k_*step/PX*ty,ix+k_*step/PX*tx],order=1,mode='nearest').astype('f4')
        v_=np.zeros(sh,'f4'); v_[iy,ix]=o/o.std(); return v_
    gy,gx=np.gradient(gaussian_filter(Z,.0004/PX)); ss=.0016/PX; J1,J2,J3=gaussian_filter(gx*gx,ss),gaussian_filter(gx*gy,ss),gaussian_filter(gy*gy,ss); iy,ix=np.nonzero(cut); ph_=.5*np.arctan2(2*J2[iy,ix],J1[iy,ix]-J3[iy,ix])+np.pi/2; tx,ty=np.cos(ph_).astype('f4'),np.sin(ph_).astype('f4'); del J1,J2,J3,ph_; iy,ix=iy.astype('f4'),ix.astype('f4').copy()
    iy,ix=iy.astype('i4'),ix.astype('i4'); streak=along(.00011,.00040,8,seed+500); streak2=along(.00032,.00080,7,seed+501); th=None
    full=np.clip(.10+.40*N(.0125)+.20*N(.0040)+.10*N(.0018),0,1); floor_=-(.0012+.0058*(1-full)**1.15); pool=np.maximum(Z,floor_); w_=np.clip((floor_-Z)/.0006,0,1)*cut; Zl=Z*(1-w_)+(pool+.35*(Z-floor_)*(1-full))*w_; Zl=np.where(cut,gaussian_filter(Zl,.00018/PX),Z)      # the lacquer has run together at the bottom, deep in one place and thin in the next: the ridge line comes and goes
    wr=N(.0011,.0009); wrinkle=-np.abs(wr)*np.clip(N(.011)-.15,0,1.3); dustb=((N(.00035)+.55*N(.012))>3.9)*F4(1.)
    lacq=streak*.9e-5+streak2*.9e-5*np.clip(.6+.5*N(.02),0,1.5)+N(.0016,.0019)*2.8e-5+N(.0007,.0008)*.9e-5+wrinkle*5.0e-5+N(.0045,.005)*1.6e-5+gaussian_filter(dustb.astype('f4'),1.)*3.0e-5
    z=np.where(cut,Zl,Z); z=gaussian_filter(z,.00020/PX); zz=z+np.where(cut,lacq*(1. if name=='p1' else 2.2),hz)
    lip=np.exp(-(d_out/.0011)**2)*~cut*2.4e-5*np.clip(.6+.7*N(.006),0,1.6); zz=zz+lip      # paint and lacquer make a soft lip round every cut
    c=np.empty(sh+(3,),'f4'); c[:]=base; v=1+.006*brush+.016*grain+.012*N(.0016,.09)+.016*N(.05,.07)*patchy+.012*N(.018,.03)*patchy; c*=v[...,None]; h_=.012*N(.06,.10)*patchy+.012*N(.003,.07); c[...,1]*=1+h_; c[...,2]*=1+1.5*h_
    if lap:      # where a later coat ends: brushed out upwards, every bristle stops somewhere else
        z0,un,fa=lap; e=(z0+un*(1.1*noise(R,(1,sh[1]),.045,PX)[0]+.35*noise(R,(1,sh[1]),.010,PX)[0])).astype('f4'); br=N(.0006,.012)*.0011+N(.0020,.014)*.0011; t=np.clip((e[None]-yy[:,None]+br)/.0105+.5,0,1); t=t*t*(3-2*t); c*=1+(F4(fa)-1)*(t*(.92+.08*np.clip(N(.02,.03),-1,1)))[...,None]
    ro=np.full(sh,.40,'f4')
    du=(N(.00045)+.5*N(.02)>3.75)*~cut; du=gaussian_filter(du.astype('f4'),.7); c=c*(1-.32*du[...,None])+F4([.62,.36,.22])*.32*du[...,None]; rub=np.clip(N(.016,.022)-.9,0,1.2)*~cut; c*=(1-.05*rub)[...,None]; ro=ro+.12*rub
    if crack:      # one drying crack that follows the grain, opening and closing; the paint beside it has lifted and is chipped in a few places
        for u0,wd,zs,ch in crack:
            nz_=lambda a,b:noise(R,(sh[0],1),PX,a)[:,0]*b; q=u0+nz_(.06,.0011)+nz_(.008,.0004)+nz_(.0015,.00012); w=wd*np.clip(.55+nz_(.022,.75)+nz_(.005,.45)+nz_(.0012,.25),0.,3.2)*np.clip((yy-zs[0])/.03,0,1)*np.clip((zs[1]-yy)/.03,0,1); X=(origin[0]+np.arange(sh[1])*PX).astype('f4'); q=q.astype('f4'); w=w.astype('f4'); D=np.abs(X[None]-q[:,None]); t=np.clip((w[:,None]-D)/PX/1.5+.5,0,1)*(w[:,None]>PX*.25); tl=t*~cut; c=c*(1-tl[...,None]*.8)+F4([.60,.20,.055])*tl[...,None]*.8; core=np.clip((w[:,None]*.30-D)/PX+.5,0,1)*(w[:,None]>PX*1.1)*~cut; c=c*(1-core[...,None]*.7)+F4([.10,.03,.012])*core[...,None]*.7; zz-=t*.00020; zz+=np.exp(-(D/.0016)**2)*3e-5*(w[:,None]>0); flake=np.clip((.00055+.0007*np.clip(nz_(.004,1.),0,2)[:,None]-D)*(nz_(.0045,1.)[:,None]>1.35)/PX/2,0,1)*~cut; c=c*(1-flake[...,None]*.8)+F4([.68,.33,.12])*flake[...,None]*.8; zz-=flake*.00012; crk_in=t*cut
            for zc,hh,ww in ch: s=(np.abs(yy[:,None]-zc)/hh)**2+((X[None]-q[:,None]-ww*.3+.0005*N(.004))/ww)**2+.38*N(.0025); t=np.clip((.75-s)*3,0,1)*~cut; c=c*(1-t[...,None])+F4([.70,.36,.15])*(1+.12*N(.0008,.006))[...,None]*t[...,None]; zz-=t*.00022; ro=ro*(1-t)+.7*t
    for uc,zc,wu,hz_,a_ in chips:      # knocks and scratches
        X=(origin[0]+np.arange(sh[1])*PX-uc)[None]; Y=(yy-zc)[:,None]; A_,B_=X*math.cos(a_)+Y*math.sin(a_),-X*math.sin(a_)+Y*math.cos(a_); s=(A_/wu)**2+(B_/hz_)**2; near=s<9; t=np.zeros(sh,'f4'); t[near]=np.clip((.9-(s+.45*N(.0016))[near])*3,0,1); t=t*~cut; c=c*(1-t[...,None])+F4([.72,.36,.14])*t[...,None]; zz-=t*.00015; ro=ro*(1-t)+.65*t
    if lap:      # years of bags and sleeves: fine scratches, specks of dust and paint, more of them low down
        R2=np.random.default_rng(seed+900); H_,W_=sh; U,V_=int(.15*W_),int(.85*W_)
        NEAR=np.exp(-d_out/.0032)+(.55*np.exp(-np.abs((origin[0]+np.arange(W_)*PX)[None]-crack[0][0])/.0045) if crack else 0.)+.05      # dirt and flecks sit where brush and wind left them: at the lips of the cuts and along the crack
        for _ in range(5200):
            y=int(H_*(1-R2.beta(1.1,1.7))); x=int(R2.integers(U,V_))
            if R2.random()>NEAR[y,x]: continue
            q=max(1,int(R2.uniform(.00008,.00030)/PX*(2.0 if R2.random()<.06 else 1)+.5)); w_=np.s_[max(y-q,0):y+q,max(x-q,0):x+q]; a_=R2.uniform(.12,.55); k_=F4([.80,.40,.17]) if R2.random()<.6 else F4([.30,.06,.015]); m_=(~cut[w_])[...,None]*a_; c[w_]=c[w_]*(1-m_)+k_*m_
        for _ in range(70):
            y=H_*(1-R2.beta(1.1,1.6)); x=R2.uniform(U,V_); an=R2.normal(np.pi/2,.55); l_=R2.uniform(.003,.026)/PX; n_=int(l_*1.6); t_=np.linspace(0,1,n_); bend=R2.normal(0,.05)*l_; yy_=(y+np.sin(an)*l_*t_).astype(int); xx_=(x+np.cos(an)*l_*t_+bend*t_*(1-t_)*4).astype(int); ok=(yy_>=0)&(yy_<H_)&(xx_>=0)&(xx_<W_); yy_,xx_=yy_[ok],xx_[ok]; a_=(R2.uniform(.08,.42)*np.sin(np.pi*t_[ok])*np.clip(.6+.6*gaussian_filter(R2.normal(0,1,len(yy_)),6)*4,0,1))[:,None]*(~cut[yy_,xx_])[:,None]; c[yy_,xx_]=c[yy_,xx_]*(1-a_)+F4([.80,.38,.15])*a_
    if age:      # an older post: paint gone chalky, flaked along the grain, grey wood
        f=.9*N(.0014,.030)+.8*N(.0009,.010)+.8*N(.03,.10); t=np.clip((f-(3.3-1.5*age))*3.5,0,1)*~cut; c=c*(1-t[...,None])+F4([.20,.185,.16])*(1+.18*grain)[...,None]*t[...,None]; zz-=t*.00025; ro=ro*(1-t)+.8*t; w=np.clip(.5+.5*N(.012,.12),0,1)*.35*age; c=c*(1-w[...,None])+F4([.70,.25,.11])*w[...,None]
    # lacquer: black with a brown breath, rubbed thin on the rims and where the two slopes meet
    gy,gx=np.gradient(gaussian_filter(Z,2.),PX); lap_=gaussian_filter(np.gradient(gx,PX,axis=1)+np.gradient(gy,PX,axis=0),1.); valley=np.clip((lap_-950)/600,0,1)*cut; thin=np.clip(.16+.60*N(.007,.011)+.38*N(.0013),0,1); blk=F4([.0036,.0031,.0030])*(1+.5*np.clip(N(.01),-1,2))[...,None]*(1+1.2*age)
    rim=np.exp(-(d_in/.00045)**2)*cut*np.clip(.15+.55*N(.007,.007)+.35*N(.0013),0,1)*(.6+.6*age); col=blk*(1-.62*(valley*thin*(1-.8*full))[...,None])+F4([.19,.135,.095])*.62*(valley*thin*(1-.8*full))[...,None]; col=col*(1-.7*rim[...,None])+F4([.25,.085,.03])*.7*rim[...,None]; spot=np.clip((N(.0011)+.5*N(.01)-(4.1-1.3*age))*3,0,1)*cut; col=col*(1-spot[...,None])+F4([.34,.17,.08])*spot[...,None]
    film=np.clip(.35+.5*N(.010)+.10*streak2,0,1.2)*.0034; col=col+film[...,None]*F4([1.,.93,.86]); col=col*(1-.8*dustb[...,None]*cut[...,None])+F4([.16,.12,.09])*.8*(dustb*cut)[...,None]
    if crack: col=col*(1-.55*crk_in[...,None])+F4([.20,.085,.035])*.55*crk_in[...,None]
    gl=np.where(cut,np.maximum(np.clip(.42+.55*N(.0085)+.36*N(.0028)+.20*N(.0011)-.5*dustb,0,1)**1.5,np.exp(-(d_in/.00055)**2)*np.clip(.45+.65*N(.0052)+.3*N(.0014),0,1)),np.clip(.86+.10*N(.012,.02)+.07*N(.0012,.02),.45,1)).astype('f4')      # where the top coat still shines
    edge=gaussian_filter(cut.astype('f4'),.8)[...,None]; c=c*(1-edge)+col.astype('f4')*edge; del col; ro=np.where(cut,np.clip(.52+.10*N(.0045)+.04*streak+.15*age+.3*spot+.3*dustb,.15,.85),ro)
    zz=zz.astype('f4'); ro=ro.astype('f4'); deep_=Z.min(); blk=film=rim=spot=valley=thin=lap_=streak=streak2=full=wrinkle=wr=lacq=hz=grain=brush=peel=d_in=d_out=gx=gy=edge=pool=Zl=th=None
    gy,gx=np.gradient(gaussian_filter(zz,.7),PX); n=np.dstack([-gx,gy,np.ones_like(gx)]).astype('f4'); n/=np.linalg.norm(n,axis=2,keepdims=True); u=lambda x:(np.clip(x,0,1)*255+.5).astype('u1'); c=np.clip(c,0,1); s=np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
    png16(TEX+'/n18_%s_n.png'%name,n*.5+.5)
    Image.fromarray(u(s)).save(TEX+'/n18_%s_a.png'%name,compress_level=3); Image.fromarray(np.dstack([u(ro),u(cut*1.),u(gl)])).save(TEX+'/n18_%s_r.png'%name,compress_level=3); print(name,sh,'deepest %.1f mm'%(-Z.min()*1000),flush=True)
# boxes of the signs in the photograph (x0,x1,y0,y1) and what stands there in ours
P1=[('社',715,900,-45,142,0),('柊',698,922,214,492,0),('製',694,930,556,800,0),('材',680,940,842,1108,0),('所',664,914,1158,1440,0),
    ('役',463,556,-52,42,1),('社',466,554,56,150,1),('長',455,552,163,250,1),('北',402,600,306,520,0),('川',398,622,566,800,0),('幸',384,608,868,1078,0),('男',380,604,1138,1392,0)]
def blank(n): global PX; ANG.clear(); a,b,PX=TOP[n]; sh=(int((a-b)/PX),int(2*R0*math.radians(97)/PX)); return (-R0*math.radians(97),a),np.zeros(sh,'f4'),np.zeros(sh,'u1')
def p1():
    org,Z,K=blank('p1'); r=np.random.default_rng(1818)
    for c,x0,x1,y0,y1,sm in P1:
        xm,ym=(x0+x1)/2,(y0+y1)/2; l,t=hit((x0,ym),'p1'),hit((xm,y0),'p1'); q,b=hit((x1,ym),'p1'),hit((xm,y1),'p1'); m=hit((xm,ym),'p1'); rr=R0*(1-TAPER*m[1]); letter(Z,K,c,(l[0]+q[0])/2*R0,(t[1]+b[1])/2,(q[0]-l[0])*rr*r.uniform(.96,1.02),(t[1]-b[1])*r.uniform(.96,1.01),org,r,grow=(15. if sm else 19.),blunt=(7. if sm else 8.),turn_=r.normal(.015,.02),shear=r.normal(.02,.02))
    r_=np.random.default_rng(1817)      # above the upper edge of the photograph both columns go on to their beginning
    for c,zz in (('会',.449),('式',.557)): letter(Z,K,c,.0530+r_.normal(0,.001),zz,.084,.078,org,r_,grow=19.,blunt=8.,turn_=r_.normal(.01,.02),shear=r_.normal(.02,.02))
    for c,zz in (('締',.4005),('取',.441),('表',.4815),('代',.522)): letter(Z,K,c,-.0560+r_.normal(0,.0006),zz,.037,.036,org,r_,grow=15.,blunt=7.,turn_=r_.normal(.01,.02))
    cr=hit((553,700),'p1')[0]*R0; z=lambda y:hit((553,y),'p1')[1]; lapz=hit((640,1375),'p1')[1]; pt=lambda x,y:(hit((x,y),'p1')[0]*R0,hit((x,y),'p1')[1])
    finish('p1',Z,K,org,1801,0.,(lapz,.0045,(.93,.84,.79)),[(cr,.00016,(z(1160),.60),[(z(556),.0052,.0009),(z(925),.0045,.0006),(z(150),.003,.0006),(z(1010),.002,.0005)])],chips=[(*pt(857,1602),.0004,.0035,.12),(*pt(985,1318),.0012,.0012,0.),(*pt(905,1302),.0006,.0011,.3),(*pt(706,1332),.0006,.0006,0.),(*pt(430,1236),.0005,.0007,.5)])
def p1u():
    """the same post above the part that photograph 18 shows: the beginning of both columns, coarser"""
    org,Z,K=blank('p1u'); r=np.random.default_rng(1828); letter(Z,K,'株',.0535,.667,.086,.080,org,r,grow=19.,blunt=8.,turn_=.012,shear=.02)
    finish('p1u',Z,K,org,1808)
def png16(f,a):
    """16 bits for each of three colours: relief without steps"""
    import zlib,struct; h,w=a.shape[:2]; q=(np.clip(a,0,1)*65535+.5).astype('>u2'); d=q.view('u1').reshape(h,-1); e=d.copy(); e[:,6:]=d[:,6:]-d[:,:-6]; raw=np.empty((h,d.shape[1]+1),'u1'); raw[:,0]=1; raw[:,1:]=e; c=lambda t,b:struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)); open(f,'wb').write(b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',w,h,16,2,0,0,0))+c(b'IDAT',zlib.compress(raw.tobytes(),4))+c(b'IEND',b''))
def materials():
    """the painted faces as surfaces of the shared list (render/mats.py carved())"""
    from night_own import entries; w=2*R0*math.radians(97); entries('materials.json',{'n18_'+k:dict(tile=[w,a-b],a='n18_%s_a.png'%k,n='n18_%s_n.png'%k,r='n18_%s_r.png'%k,carved=dict(coat=.72*(.35 if k=='p3' else 1.),ink=.80,ink_rough=.060,ink_base=.03),note='one thick post of photograph 18, front half; u round the post, v upwards') for k,(a,b,_) in TOP.items()})
def p2():
    """its right-hand column of large signs looks out from behind the first post"""
    org,Z,K=blank('p2'); r=np.random.default_rng(1819); a0=math.radians(14); zz=.80
    for c,h in zip('株式会社中井石材店',(.062,.060,.060,.062,.066,.064,.066,.068,.070)): letter(Z,K,c,(a0-.055)*R0,zz-h/2,.064,h*.9,org,r,grow=17.); zz-=h*(1.9 if c=='社' else 1.42)
    finish('p2',Z,K,org,1802,.0,base=(.66,.135,.018))
def p3():
    """one column: a small address, then the firm; the paint has seen ten summers"""
    import letters as L; org,Z,K=blank('p3'); r=np.random.default_rng(1820); T=[('京',-112,-66),('都',-58,-16),('市',-8,35),('南',40,77),('区',82,117),('花',124,165),('筏',170,207),('三',212,234),('丁',240,268),('目',273,306),('二',314,330),('ノ',338,360),('五',368,398),('ノ',408,428),('一',440,450),('八',460,488),('〇',496,530),('六',540,580),('ホ',640,700),('シ',720,775),('ミ',795,850),('株',1008,1092),('式',1104,1182),('会',1198,1278),('社',1292,1368)]
    for c,y0,y1 in T:
        xc=np.interp((y0+y1)/2,[0,500,1000,1365],[1100,1105,1115,1122]); m=hit((xc,(y0+y1)/2),'p3'); t,b=hit((xc,y0),'p3')[1],hit((xc,y1),'p3')[1]; h=t-b; w=.036 if y0<600 else .050
        g=L.glyph(c,600,.9); a=L.hand(g,r,.03); a=np.asarray(a,'f4')/255; ys,xs=np.nonzero(a>.5); a=a[ys.min():ys.max()+1,xs.min():xs.max()+1]; hw=(w*(.75 if c in 'ノ〇目' else 1.),h); k=(hw[1]/PX/a.shape[0],hw[0]/PX/a.shape[1]); s=zoom(a,k,order=1); d=(edt(s>.5)-edt(s<=.5)).astype('f4')*PX+(.0010 if y0<600 else .0017); x=int((m[0]*R0-org[0])/PX-s.shape[1]/2); y=int((org[1]-t)/PX); d=np.pad(d,6,constant_values=-1); x-=6; y-=6; y0_=max(y,0); d=d[y0_-y:]; Z[y0_:y0_+d.shape[0],x:x+d.shape[1]]=np.minimum(Z[y0_:y0_+d.shape[0],x:x+d.shape[1]],-.0035*np.tanh(np.maximum(d,0)*.8/.0035)[:Z.shape[0]-y0_])
    finish('p3',Z,K,org,1803,.50,base=(.60,.118,.022),patchy=1.6)
if __name__=='__main__':
    sys.path.insert(0,H+'/../render'); from seat import seat; seat(3.7,'night posts'); import resource; resource.setrlimit(resource.RLIMIT_DATA,(3_900_000_000,)*2)      # big sheets wait in the queue like a render and stop by themselves rather than take more than they asked for
    [globals()[x]() for x in (sys.argv[1:] or ('p1','p1u','p2','p3','materials'))]; print('peak %.2f GB'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6))
