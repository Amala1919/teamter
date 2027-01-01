"""The thick posts of photograph 18 (flash, close): every stroke of the big letters is a trough of its own with two slopes and slanted ends, as the chisel leaves it; paint, hair crack, border of a later coat -> tex/n18_<post>_(a|n|r).png.
Camera and posts: cam18 below (fitted to the edges of the posts). Outlines of the strokes: Make Me a Hanzi / Arphic (licence beside the data in data/strokes). All texts invented."""
import sys,os,json,re,math; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+'/..',H+'/../torii']
from fi import *; from PIL import Image,ImageDraw; from scipy.ndimage import gaussian_filter,distance_transform_edt as edt,zoom,map_coordinates
W,HH=1280,1707; V=json.load(open(H+'/night18.json'))['v']; TAPER=.030; R0=.135; PX=.0002; TOP=dict(p1=(.60,-.36,.0002),p2=(.86,-.42,.00025),p3=(1.20,-.62,.0003))      # height of the sheets above the camera, below it, metres per point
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
    from shapely.geometry import Polygon; from shapely import affinity; a=np.asarray(P); wd,ht=np.ptp(a,axis=0); grow=grow+(7. if wd>2.4*ht else 2. if ht>2.4*wd else 0.); g=Polygon(P).buffer(0); g=max(g.geoms,key=lambda q:q.area) if hasattr(g,'geoms') else g; g=g.simplify(blunt*.45).buffer(grow,join_style=2,mitre_limit=4.5); g=affinity.rotate(g,r.normal(0,.6),origin='centroid'); q=np.array(g.segmentize(12.).exterior.coords)[:-1]; c=np.roll(q,-1,0)-q; b=np.roll(c,1,0); turn=np.abs(np.arctan2(b[:,0]*c[:,1]-b[:,1]*c[:,0],(b*c).sum(1))); keep=turn>.30      # real corners stay, everything else is smoothed
    w=np.where(keep,0.,1.)[:,None]
    for _ in range(3): q=q+w*.5*((np.roll(q,1,0)+np.roll(q,-1,0))/2-q)
    t=np.arange(len(q)); q=q+np.c_[np.sin(t*.21+r.uniform(0,6)),np.sin(t*.17+r.uniform(0,6))]*r.uniform(.6,2.2); return q
def letter(Z,K,c,u0,z0,wd,ht,origin,r,grow=17.,blunt=9.,deep=.78,turn_=0.,shear=0.):
    """cuts one sign into the height field Z (metres, negative = cut); K = number of the last stroke on each point. Centre u0 (along the round), z0, size wd x ht in metres"""
    S=strokes(c); A_=np.concatenate(S); lo,hi=A_.min(0),A_.max(0); mid=(lo+hi)/2; sc=np.array([wd,ht])/(hi-lo); n_=max(1,len(S)); gr=grow*min(1.,(13./n_)**.45) if n_>10 else grow
    for i,P in enumerate(S):
        Q=chisel(P,gr,r,blunt); q=(Q-mid)*sc; q=q+r.normal(0,.0005,2); q=np.c_[q[:,0]*math.cos(turn_)+q[:,1]*math.sin(turn_),-q[:,0]*math.sin(turn_)+q[:,1]*math.cos(turn_)]; q[:,0]+=-shear*q[:,1]
        X=(u0+q[:,0]-origin[0])/PX; Y=(origin[1]-(z0-q[:,1]))/PX; x0,x1,y0,y1=int(X.min())-12,int(X.max())+13,int(Y.min())-12,int(Y.max())+13; x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,Z.shape[1]),min(y1,Z.shape[0])
        if x1-x0<5 or y1-y0<5: continue
        k=2; im=Image.new('L',((x1-x0)*k,(y1-y0)*k)); ImageDraw.Draw(im).polygon([((a-x0)*k,(b-y0)*k) for a,b in zip(X,Y)],fill=255); m=np.asarray(im)>127; d=edt(m)*PX/k; d=d.reshape(y1-y0,k,x1-x0,k).mean((1,3)); h,w=d.shape; lop=r.normal(0,.10)
        st=deep*np.exp(r.normal(0,.10)); z=-.0052*np.tanh(d*st/.0052); old=Z[y0:y1,x0:x1]; new=z<old-1e-6; Z[y0:y1,x0:x1]=np.minimum(old,z); K[y0:y1,x0:x1]=np.where(new&(d>0),i+1,K[y0:y1,x0:x1])
def noise(R,shape,sx,sy):
    """soft noise of unit spread; sx, sy in metres"""
    f=max(1,int(min(sx,sy)/PX/3)); a=R.normal(0,1,(shape[0]//f+3,shape[1]//f+3)).astype('f4'); a=gaussian_filter(a,(sy/PX/f,sx/PX/f),mode='reflect'); a=zoom(a,f,order=1)[:shape[0],:shape[1]]; return a/a.std()
def finish(name,Z,K,origin,seed,age=0.,lap=None,crack=None,base=(.70,.122,.014),chips=(),patchy=1.):
    R=np.random.default_rng(seed); sh=Z.shape; N=lambda a,b=None:noise(R,sh,a,b or a); cut=Z<-1e-5; d_in=edt(cut)*PX; d_out=edt(~cut)*PX; yy=origin[1]-np.arange(sh[0])*PX
    # the wood was planed round and painted five times: runs of the brush up and down, orange peel, dust under the last coat
    grain=N(.0009,.10); brush=N(.0035,.16); peel=N(.0035,.006); hz=(6e-6*grain+1.8e-5*brush+2.2e-5*peel+N(.0040,.012)*5.0e-5+N(.0022,.005)*1.1e-5+N(.011,.030)*1.2e-4)
    lacq=N(.0050,.0065)*8.0e-5+N(.0019,.0026)*4.2e-5+N(.0010,.0013)*1.5e-5+N(.0005,.003)*5.0e-6      # the lacquer stands in the cuts, full and uneven
    z=gaussian_filter(Z,.00050/PX); ridge=np.where(cut,1,0); zz=z+np.where(cut,lacq,hz)
    lip=np.exp(-(d_out/.0011)**2)*~cut*3.5e-5; zz=zz+lip      # paint and lacquer make a soft lip round every cut
    c=np.empty(sh+(3,),'f4'); c[:]=base; v=1+.020*brush+.016*grain+.045*N(.05,.12)*patchy+.02*N(.018,.03)*patchy; c*=v[...,None]; h_=.05*N(.06,.15)*patchy+.02*N(.006,.05); c[...,1]*=1+h_; c[...,2]*=1+1.5*h_
    if lap:      # where a later coat ends: (height, unrest, factor)
        z0,un,fa=lap; e=z0+un*(.6*noise(R,(1,sh[1]),.05,PX)[0]+.35*noise(R,(1,sh[1]),.008,PX)[0]+.10*noise(R,(1,sh[1]),.0012,PX)[0]); t=np.clip((e[None]-yy[:,None])/.0012+.5,0,1); c*=1+(np.array(fa)-1)*(t*np.clip(.55+.55*noise(R,(1,sh[1]),.022,PX),0,1.1))[...,None]; zz+=-2.2e-5*t
    ro=np.clip(.38+.030*N(.02,.05)+.015*brush,.3,.6)
    if crack:      # one drying crack that follows the grain, opening and closing; the paint beside it has lifted and is chipped in a few places
        for u0,wd,zs,ch in crack:
            q=u0+.0011*noise(R,(sh[0],1),PX,.06)[:,0]+.0004*noise(R,(sh[0],1),PX,.008)[:,0]; w=wd*np.clip(.55+.6*noise(R,(sh[0],1),PX,.018)[:,0]+.25*noise(R,(sh[0],1),PX,.003)[:,0],0,2.2)*np.clip((yy-zs[0])/.03,0,1)*np.clip((zs[1]-yy)/.03,0,1); X=origin[0]+np.arange(sh[1])*PX; D=np.abs(X[None]-q[:,None]); t=np.clip((w[:,None]-D)/PX/1.5+.5,0,1)*(w[:,None]>PX*.3)*~cut; c=c*(1-t[...,None]*.75)+np.array([.68,.25,.07])*t[...,None]*.75; zz-=t*.00016; zz+=np.exp(-(D/.0016)**2)*3e-5*(w[:,None]>0)
            for zc,hh,ww in ch: s=(np.abs(yy[:,None]-zc)/hh)**2+((X[None]-q[:,None]-ww*.3+.0005*N(.004))/ww)**2+.38*N(.0025); t=np.clip((.75-s)*3,0,1)*~cut; c=c*(1-t[...,None])+np.array([.70,.36,.15])*(1+.12*N(.0008,.006))[...,None]*t[...,None]; zz-=t*.00022; ro=ro*(1-t)+.7*t
    for uc,zc,wu,hz_,a_ in chips:      # knocks and scratches
        X=(origin[0]+np.arange(sh[1])*PX-uc)[None]; Y=(yy-zc)[:,None]; A_,B_=X*math.cos(a_)+Y*math.sin(a_),-X*math.sin(a_)+Y*math.cos(a_); s=(A_/wu)**2+(B_/hz_)**2; near=s<9; t=np.zeros(sh,'f4'); t[near]=np.clip((.9-(s+.45*N(.0016))[near])*3,0,1); t=t*~cut; c=c*(1-t[...,None])+np.array([.72,.36,.14])*t[...,None]; zz-=t*.00015; ro=ro*(1-t)+.65*t
    if age:      # an older post: paint gone chalky, flaked along the grain, grey wood
        f=N(.0035,.045)+.7*N(.0015,.012)+.8*N(.03,.10); t=np.clip((f-(3.3-1.5*age))*3.5,0,1)*~cut; c=c*(1-t[...,None])+np.array([.34,.31,.28])*(1+.18*grain)[...,None]*t[...,None]; zz-=t*.00025; ro=ro*(1-t)+.8*t; w=np.clip(.5+.5*N(.012,.12),0,1)*.35*age; c=c*(1-w[...,None])+np.array([.70,.25,.11])*w[...,None]
    # lacquer: black with a brown breath, rubbed thin on the rims and where the two slopes meet
    gy,gx=np.gradient(gaussian_filter(Z,2.),PX); lap_=gaussian_filter(np.gradient(gx,PX,axis=1)+np.gradient(gy,PX,axis=0),1.); valley=np.clip((lap_-420)/600,0,1)*cut; thin=np.clip(.35+.55*N(.006,.012)+.3*N(.0012),0,1); blk=np.array([.0075,.0068,.0068])*(1+.5*np.clip(N(.01),-1,2))[...,None]*(1+1.2*age)
    rim=np.exp(-(d_in/.00045)**2)*cut*np.clip(.15+.55*N(.007,.007)+.35*N(.0013),0,1)*(.6+.6*age); col=blk*(1-.42*(valley*thin)[...,None])+np.array([.085,.060,.042])*.42*(valley*thin)[...,None]; col=col*(1-.7*rim[...,None])+np.array([.25,.085,.03])*.7*rim[...,None]; spot=np.clip((N(.0011)+.5*N(.01)-(3.5-.9*age))*3,0,1)*cut; col=col*(1-spot[...,None])+np.array([.34,.17,.08])*spot[...,None]
    edge=gaussian_filter(cut.astype('f4'),.8)[...,None]; c=c*(1-edge)+col*edge; ro=np.where(cut,np.clip(.33+.07*N(.004)+.06*N(.0008)+.15*age+.3*spot,.15,.7),ro)
    gy,gx=np.gradient(gaussian_filter(zz,.7),PX); n=np.dstack([-gx,gy,np.ones_like(gx)]); n/=np.linalg.norm(n,axis=2,keepdims=True); u=lambda x:(np.clip(x,0,1)*255+.5).astype('u1'); c=np.clip(c,0,1); s=np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
    Image.fromarray(u(s)).save(TEX+'/n18_%s_a.png'%name,compress_level=3); Image.fromarray(u(n*.5+.5)).save(TEX+'/n18_%s_n.png'%name,compress_level=3); Image.fromarray(np.dstack([u(ro),u(cut*1.),u(ro*0)])).save(TEX+'/n18_%s_r.png'%name,compress_level=3); print(name,sh,'deepest %.1f mm'%(-Z.min()*1000),flush=True)
# boxes of the signs in the photograph (x0,x1,y0,y1) and what stands there in ours
P1=[('社',715,900,-45,142,0),('柊',698,922,214,492,0),('製',694,930,556,800,0),('材',680,940,842,1108,0),('所',664,914,1158,1440,0),
    ('役',463,556,-52,42,1),('社',466,554,56,150,1),('長',455,552,163,250,1),('雨',412,600,306,520,0),('森',392,622,566,800,0),('正',384,608,868,1078,0),('夫',374,604,1138,1392,0)]
def blank(n): global PX; a,b,PX=TOP[n]; sh=(int((a-b)/PX),int(2*R0*math.radians(97)/PX)); return (-R0*math.radians(97),a),np.zeros(sh,'f4'),np.zeros(sh,'u1')
def p1():
    org,Z,K=blank('p1'); r=np.random.default_rng(1818)
    for c,x0,x1,y0,y1,sm in P1:
        xm,ym=(x0+x1)/2,(y0+y1)/2; l,t=hit((x0,ym),'p1'),hit((xm,y0),'p1'); q,b=hit((x1,ym),'p1'),hit((xm,y1),'p1'); m=hit((xm,ym),'p1'); rr=R0*(1-TAPER*m[1]); letter(Z,K,c,(l[0]+q[0])/2*R0,(t[1]+b[1])/2,(q[0]-l[0])*rr*r.uniform(.96,1.02),(t[1]-b[1])*r.uniform(.96,1.01),org,r,grow=(15. if sm else 18. if c in '正夫' else 19.),blunt=(7. if sm else 8.),turn_=r.normal(.015,.02),shear=r.normal(.02,.02))
    cr=hit((553,700),'p1')[0]*R0; z=lambda y:hit((553,y),'p1')[1]; lapz=hit((640,1375),'p1')[1]; pt=lambda x,y:(hit((x,y),'p1')[0]*R0,hit((x,y),'p1')[1])
    finish('p1',Z,K,org,1801,0.,(lapz,.0045,(.94,.86,.80)),[(cr,.00016,(z(1160),.60),[(z(556),.0052,.0009),(z(925),.0045,.0006),(z(150),.003,.0006),(z(1010),.002,.0005)])],chips=[(*pt(857,1602),.0004,.0035,.12),(*pt(985,1318),.0012,.0012,0.),(*pt(905,1302),.0006,.0011,.3),(*pt(706,1332),.0006,.0006,0.),(*pt(430,1236),.0005,.0007,.5)])
def p2():
    """its right-hand column of large signs looks out from behind the first post"""
    org,Z,K=blank('p2'); r=np.random.default_rng(1819); a0=math.radians(14); zz=.80
    for c,h in zip('株式会社山田石材店',(.062,.060,.060,.062,.066,.064,.066,.068,.070)): letter(Z,K,c,(a0+.01)*R0,zz-h/2,.064,h*.9,org,r,grow=17.); zz-=h*(1.9 if c=='社' else 1.42)
    finish('p2',Z,K,org,1802,.0,base=(.66,.112,.013))
def p3():
    """one column: a small address, then the firm; the paint has seen ten summers"""
    import letters as L; org,Z,K=blank('p3'); r=np.random.default_rng(1820); T=[('市',-8,35),('南',40,77),('区',82,117),('花',124,165),('筏',170,207),('三',212,234),('丁',240,268),('目',273,306),('二',314,330),('ノ',338,360),('五',368,398),('ノ',408,428),('一',440,450),('八',460,488),('〇',496,530),('六',540,580),('ホ',640,700),('シ',720,775),('ミ',795,850),('株',1008,1092),('式',1104,1182),('会',1198,1278),('社',1292,1368)]
    for c,y0,y1 in T:
        xc=np.interp((y0+y1)/2,[0,500,1000,1365],[1100,1105,1115,1122]); m=hit((xc,(y0+y1)/2),'p3'); t,b=hit((xc,y0),'p3')[1],hit((xc,y1),'p3')[1]; h=t-b; w=.036 if y0<600 else .050
        g=L.glyph(c,600,.9); a=L.hand(g,r,.03); a=np.asarray(a,'f4')/255; ys,xs=np.nonzero(a>.5); a=a[ys.min():ys.max()+1,xs.min():xs.max()+1]; hw=(w*(.75 if c in 'ノ〇目' else 1.),h); k=(hw[1]/PX/a.shape[0],hw[0]/PX/a.shape[1]); s=zoom(a,k,order=1); d=(edt(s>.5)-edt(s<=.5)).astype('f4')*PX+(.0010 if y0<600 else .0017); x=int((m[0]*R0-org[0])/PX-s.shape[1]/2); y=int((org[1]-t)/PX); d=np.pad(d,6,constant_values=-1); x-=6; y-=6; y0_=max(y,0); d=d[y0_-y:]; Z[y0_:y0_+d.shape[0],x:x+d.shape[1]]=np.minimum(Z[y0_:y0_+d.shape[0],x:x+d.shape[1]],-.0035*np.tanh(np.maximum(d,0)*.8/.0035)[:Z.shape[0]-y0_])
    finish('p3',Z,K,org,1803,.50,base=(.60,.118,.022),patchy=1.6)
if __name__=='__main__':
    free=int(next(l for l in open('/proc/meminfo') if l.startswith('MemAvailable')).split()[1])/1e6
    if free<7.: sys.path.insert(0,H+'/../render'); from seat import seat; seat(3.2,'night posts')      # big sheets (3 GB): with little memory left they wait in the queue like a render
    [globals()[x]() for x in (sys.argv[1:] or ('p1','p2','p3'))]
