"""The bronze stand of the gate foxes as cast: table on rolled feet, slab with a running ribbon, box with fluted panels. Line work is drawn flat (1 mm a pixel), then pressed into a distance field, so every edge has the soft look of a casting. z=0 = top of the granite."""
from sdf import *
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter,map_coordinates,distance_transform_edt as EDT
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
BOX=(.2090,.4544,.3130,.4944); SLAB=(.3080,.5838,.2050,.3134); SS=2      # half width, half length, lower and upper edge
class Map:
    """a drawing on an upright face: u from the middle to the right, z up"""
    def __init__(s,w,z0,z1): s.w,s.z0,s.z1=w,z0,z1; s.nx,s.nz=int(2*w*1000*SS),int((z1-z0)*1000*SS); s.h=np.zeros((s.nz,s.nx),'f4'); s.u=(np.arange(s.nx)+.5)/SS/1000-w; s.z=(np.arange(s.nz)+.5)/SS/1000+z0
    def px(s,p): p=np.asarray(p,float); return [((u+s.w)*1000*SS,(z-s.z0)*1000*SS) for u,z in p]
    def dist(s,lines,closed=False):
        im=Image.new('1',(s.nx,s.nz)); d=ImageDraw.Draw(im)
        for l in lines: q=s.px(l); d.line(q+(q[:1] if closed else []),fill=1,width=1)
        return EDT(~np.array(im))/SS/1000
    def fill(s,poly): im=Image.new('1',(s.nx,s.nz)); ImageDraw.Draw(im).polygon(s.px(poly),fill=1); a=np.array(im); return (EDT(~a)-EDT(a))/SS/1000
    def at(s,u,z,blur=0): return map_coordinates(s.h,[(z-s.z0)*1000*SS-.5,(u+s.w)*1000*SS-.5],order=1,mode='constant',cval=0.)
smooth=lambda p,n=60:curve(np.c_[np.asarray(p,float),np.zeros(len(p))],n)[:,:2]
def mirror(p,x0=0.): return [(2*x0-a,b) for a,b in p][::-1]
def notch(u0,u1,z0,z1,c):
    """frame with corners bitten out"""
    P=[]
    for (x,z),a in zip(((u0,z0),(u1,z0),(u1,z1),(u0,z1)),((90,0),(180,90),(270,180),(360,270))): P+=[(x+c*np.cos(t),z+c*np.sin(t)) for t in np.radians(np.linspace(*a,7))]
    return P
def panel(m,u0,u1,z0,z1,n):
    """sunk panel with flutes in a doubled frame"""
    o=notch(u0,u1,z0,z1,.020); f=m.fill(o); i=m.fill(notch(u0+.0095,u1-.0095,z0+.0085,z1-.0085,.017)); U,Z=np.meshgrid(m.u,m.z); m.h+=.0026*np.exp(-((f+.003)/.0026)**2)-.0020*np.exp(-((f+.0068)/.0014)**2)-.0016*np.exp(-((f-.0022)/.0018)**2)
    a,b=u0+.026,u1-.026; w=(b-a)/n; k=np.clip((U-a)/w,0,n-1e-6); c=(np.floor(k)+.5)*w+a; e=np.abs(U-c)/(w/2); zt,zb=z1-.0145,z0+.0125; r=w*.44; end=np.maximum(Z-(zt-r*e**2*.9),(zb+r*e**2*.5)-Z); fl=np.sqrt(np.clip(1-(e/.93)**2,0,1))*sst(.0015,-.0045,end)*(U>a-.001)*(U<b+.001); m.h+=np.where(i<0,-.0085*sst(0,-.004,i)+.0098*fl,0)
def ribbon(m,line,w,h0): d=m.dist([line]); m.h=np.maximum(m.h,-.0055+h0*sst(w,w*.45,d)*1.)-.0016*np.exp(-((d-w-.0012)/.0014)**2)
def maps():
    M={}; b=Map(BOX[0],BOX[2],BOX[3]); panel(b,-.149,.149,.357,.467,10); M['bf']=b; b=Map(BOX[1],BOX[2],BOX[3]); panel(b,-.412,-.020,.357,.467,13); panel(b,.020,.412,.357,.467,13); M['bs']=b
    W=[(-.262,.274),(-.245,.267),(-.224,.253),(-.202,.249),(-.181,.255),(-.159,.266),(-.142,.263),(-.122,.252),(-.103,.262),(-.08,.281),(-.058,.283),(-.036,.272),(-.010,.248),(.008,.245)]
    def slab(half,reps):
        m=Map(half,SLAB[2],SLAB[3]); f=m.fill(notch(-half+.030,half-.030,.2335,.2965,.018)); m.h+=-.0055*sst(0.,-.0035,f)-.0012*np.exp(-((f-.003)/.002)**2); base=m.h.copy()
        for c,s in reps: w=[(c+u*s,z) for u,z in W]; ribbon(m,smooth(w),.0088,.0066); ribbon(m,smooth(mirror(w,c)),.0088,.0066)
        for c,s in reps:
            for g in (-1,1): t=np.linspace(0,4.6,30); ribbon(m,np.c_[c+g*(.137*s+.0075*np.cos(t+.6)*(1-t/9)),.2765+.0075*np.sin(t+.6)*(1-t/9)],.0034,.0055)
            U,Z=np.meshgrid(m.u,m.z); r=np.hypot(U-c,Z-.2440); a=np.arctan2(U-c,Z-.2440); fan=(r<.050*(1-.30*np.abs(a/.62)**2))&(np.abs(a)<.62); m.h=np.where(fan,np.maximum(m.h,-.0002+.0014*np.abs(np.sin(a*12))),m.h)
        m.h=gaussian_filter(m.h,1.1*SS); return m
    M['sf']=slab(SLAB[0],[(.012,1.)]); M['ss']=slab(SLAB[1],[(-.278,1.),(.278,1.)])
    SP=[(-.172,.083),(-.181,.084),(-.187,.092),(-.186,.104),(-.176,.113),(-.163,.114),(-.149,.108),(-.141,.092),(-.145,.072),(-.162,.055),(-.187,.050),(-.208,.060),(-.220,.079),(-.222,.103),(-.216,.127),(-.199,.142),(-.174,.148),(-.140,.148)]; PL=[(-.244,.205),(-.254,.180),(-.272,.151),(-.282,.114),(-.281,.075),(-.273,.048),(-.253,.034),(-.216,.026),(-.180,.018)]
    def table(half,arch,rim,dx):
        m=Map(half,0.,.210); q=[]; sp=smooth(SP,140); pl=smooth(PL,80); sh=lambda p:np.c_[p[:,0]+dx,p[:,1]]; mi=lambda p:np.c_[-p[:,0],p[:,1]]; q=[sh(sp),sh(pl),mi(sh(sp)),mi(sh(pl)),smooth(rim,120)]; d=m.dist(q); U,Z=np.meshgrid(m.u,m.z); m.h+=.0030*np.exp(-(d/.0026)**2)-.0034*np.exp(-((d-.0070)/.0036)**2)
        for g in (-1,1): r=np.hypot(U-g*(-.168+dx),Z-.090); m.h+=.0210*np.sqrt(np.clip(1-(r/.086)**2,0,1))+.0060*np.sqrt(np.clip(1-(r/.034)**2,0,1))
        m.h=gaussian_filter(m.h,1.0*SS); m.line=d; m.arch=m.fill(smooth(arch,160)); return m
    A0=[(-.137,-.02),(-.127,.022),(-.107,.063),(-.103,.095),(-.094,.116),(-.072,.131),(-.037,.140),(0.,.1425)]; R0=[(-.103,.122),(-.094,.136),(-.074,.146),(-.054,.153),(-.041,.1585),(-.015,.158),(0.,.1635)]
    A1=[(-.400,-.02),(-.392,.022),(-.372,.063),(-.368,.095),(-.357,.116),(-.325,.131),(-.27,.139),(-.18,.1365),(-.09,.141),(0.,.1425)]; R1=[(-.368,.122),(-.355,.137),(-.325,.147),(-.29,.1575),(-.235,.155),(-.18,.1615),(-.10,.1575),(0.,.1635)]
    full=lambda p:p[:-1]+mirror(p); M['tf']=table(.40,full(A0),full(R0),0.); M['ts']=table(.68,full(A1),full(R1),-.268); return M
_M={}
def field(p):
    if not _M: _M.update(maps())
    M=_M; x,y,z=p.T; ax,ay=np.abs(x),np.abs(y)
    def rect(hx,hy,r): a,b=ax-hx+r,ay-hy+r; return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r
    def press(d,f,s,hx,hy,z0,z1,near=.03):
        """add the drawings of the front and side faces, only near those faces"""
        k=sst(-.004,.012,(ay-hy)-(ax-hx)); uf=np.where(y<0,x,-x); us=np.where(x<0,y,-y)*-1; h=f.at(uf,z)*k+s.at(us,z)*(1-k); return d-h*(np.abs(d)<near)*((z>z0)&(z<z1))
    hx,hy,z0,z1=BOX; b=np.maximum(rect(hx,hy,.006),np.maximum(z-z1,z0-.03-z)); b=smax(rect(hx,hy,.006),z-z1,.006); b=np.maximum(press(b,M['bf'],M['bs'],hx,hy,z0,z1),z0-.03-z)
    hx,hy,z0,z1=SLAB; off=-.020*sst(.245,.205,z)**2*3.2-.004*sst(.3075,.3135,z); s=rect(hx+off,hy+off,.010); s=smax(s,z-z1,.008); s=smax(s,z0-z,.012); s=press(s,M['sf'],M['ss'],hx,hy,.228,z1)
    zz=np.clip(z,0,.21); pr=.030*np.sin(np.pi*np.clip((.215-zz)/.215,0,1)*.72)+.016*sst(.10,.0,zz)-.012*sst(.185,.212,zz); hx,hy=.300+pr,.572+pr; t=rect(hx,hy,.072)*.93; t=smax(t,z-.2085,.012); t=press(t,M['tf'],M['ts'],hx,hy,0.,.21); xf,ys=np.where(y<0,x,-x),y
    def arch(m,u): return map_coordinates(m.arch.astype('f4'),[np.clip(z,.0005,.209)*1000*SS-.5,(u+m.w)*1000*SS-.5],order=1,mode='nearest')
    op=np.minimum(arch(M['tf'],x),arch(M['ts'],y)); t=smax(t,-op,.010); inner=np.maximum(rect(.300-.055,.572-.055,.03),z-.160); t=smax(t,-inner,.006); t=smax(t,-z,.006); d=smin(smin(t,s,.004),b,.0035); return d+.0007*vn(p,71,.06)+.0004*vn(p,72,.02)
def lines(p):
    """nearness to the raised lines: pale verdigris gathers there"""
    M=_M; x,y,z=p.T; ax,ay=np.abs(x),np.abs(y); front=(ay-.572)>(ax-.300); L0=lambda m,u:map_coordinates(m.line.astype('f4'),[np.clip(z,.0005,.209)*1000*SS-.5,(u+m.w)*1000*SS-.5],order=1,mode='nearest'); d=np.where(front,L0(M['tf'],np.where(y<0,x,-x)),L0(M['ts'],np.where(x<0,-y,y))); return np.where(z<.205,np.exp(-(d/.0030)**2),0.)
def vine(p):
    """how far a point of the slab's edge stands out of the sunk ground: 0 = ground, 1 = vine or frame"""
    M=_M; x,y,z=p.T; hx,hy=SLAB[0],SLAB[1]; fr=(np.abs(y)-hy)>(np.abs(x)-hx); h=np.where(fr,M['sf'].at(np.where(y<0,x,-x),z),M['ss'].at(-np.where(x<0,y,-y),z)); return np.where((z>.228)&(z<.302),sst(-.0042,-.0012,h),1.)
def build(cell=.0035,target=260000):
    """the left end of the casting is not as wide as the right one: table and slab are longer towards +x"""
    v,t,n=mesh(field,(-.44,-.71,-.008),(.44,.71,.506),cell,target); x,z=v[:,0],v[:,2]; k=(z<.3140).astype(float); w=sst(.24,.205,z); v[:,0]=x+k*.052*(sst(.24,.30,x)*(1-w)+sst(.03,.30,x)*w)+(1-k)*.008*sst(.0,.2,x); return v,t,n
if __name__=='__main__':
    import sys; sys.path[:0]=sys.argv[1:2]; import time; t0=time.time(); v,t,n=build(float(sys.argv[2])); print(len(t),round(time.time()-t0)); import fov,clay
    a=np.r_[v]; c=np.full((len(v),3),.3)*A(.85,1,1)+.25*lines(v)[:,None]; CR=(480,880,1280,1420); img,Z,_=fov.view(v,t,n,c.astype('f4'),light=(150,66),crop=CR,sc=1.); fov.sheet('stand.png',img,Z,CR,1.3)
