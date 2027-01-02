"""Toolkit for seamless surfaces. Lengths in metres, heights in mm, colours linear. Everything wraps round. Row 0 = top of the picture (v = 1)."""
import os,sys,json,zlib,numpy as np
from scipy import ndimage as nd,fft as sf
from PIL import Image,ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__)); WORK=os.environ.get('FI_WORK') or os.path.abspath(HERE+'/../../work/fushimi-inari'); OUT=WORK+'/tex'; os.makedirs(OUT,exist_ok=True); f4=np.float32
A=lambda *v:np.array(v,f4)
def srgb(x): x=np.clip(x,0,1); return np.where(x<=.0031308,x*12.92,1.055*np.power(np.maximum(x,1e-9),1/2.4)-.055)
def lin(x): x=np.asarray(x,float); return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def H(*h): r=np.array([lin(np.array([int(q[i:i+2],16) for i in (1,3,5)])/255.) for q in h],f4); return r[0] if len(h)==1 else r
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return (t*t*(3-2*t)).astype(f4)
def mix(a,b,t):
    a,b=np.asarray(a,f4),np.asarray(b,f4)
    if np.ndim(t)==2 and (a.ndim in (1,3) or b.ndim in (1,3)): t=t[...,None]
    return a*(1-t)+b*t
def rgb(c,k): return c*k[...,None] if np.ndim(k) else c*k
def over(a,b,m): return 1-(1-a)*(1-b) if m=='screen' else a*b
class T:
    """one tile, R pixels square, w x h metres"""
    def __init__(s,w,h=None,R=2048,seed=1):
        s.w,s.h,s.R,s.seed=w,h or w,R,seed; s.rng=np.random.default_rng(seed); s.px,s.py=s.w/R,s.h/R; c=(np.arange(R)+.5)/R; s.U,s.V=np.meshgrid(c.astype(f4),(1-c).astype(f4)); s.X,s.Y=s.U*s.w,s.V*s.h; s.kx=(np.arange(R//2+1)/s.w).astype(f4); s.ky=(np.fft.fftfreq(R)*R/s.h).astype(f4)
    def _noise(s,amp,kmax):
        """random phases under a spectrum; only the waves below kmax (per metre, along x and y) are drawn"""
        R=s.R; nx=min(int(kmax[0]*s.w)+2,R//2+1); ny=min(int(kmax[1]*s.h)+2,R//2); iy=np.r_[0:ny,R-ny:R]; F=np.zeros((R,R//2+1),np.complex64); a=amp(s.kx[None,:nx],s.ky[iy][:,None]).astype(f4); z=s.rng.standard_normal((2,len(iy),nx),dtype=f4); F[iy,:nx]=a*(z[0]+1j*z[1]); F[0,0]=0; n=sf.irfft2(F,(R,R)); return n/n.std()
    def noise(s,big,small=0.,beta=1.,ax=1.,ay=1.):
        """features from `big` down to `small` metres, mean 0, std 1. beta 0 = all sizes alike, 1 = clouds, 2 = very soft; ax, ay > 1 stretch along x, y"""
        big=max(big,small*6)
        def amp(x,y): k=np.hypot(x*ax,y*ay); a=np.where(k>0,(np.maximum(k,1e-6)*big)**(-1-beta),0)*(1-np.exp(-np.minimum(k*big,9)**4)); return a*np.exp(-(k*small)**2*1.5) if small else a
        q=2.2/small if small else 1e9; return s._noise(amp,(q/ax,q/ay))
    def band(s,size,width=.5,ax=1.,ay=1.):
        """noise of one feature size (metres)"""
        k0=.5/size; q=k0*np.exp(width*3.2); return s._noise(lambda x,y:np.exp(-((np.log(np.maximum(np.hypot(x*ax,y*ay),1e-6)/k0))/width)**2/2)/np.maximum(np.hypot(x*ax,y*ay),1e-6),(q/ax,q/ay))
    def crumb(s,big,ay=1.,ax=1.,small=.0012):
        """stain noise: clouds that crumble into flecks, no soft blobs. mean 0, std about 1"""
        return (.72*s.noise(big,big/12,.9,ax,ay)+.48*s.noise(big/5,small*3,.45,ax,1+(ay-1)*.7)+.42*s.noise(max(big/22,small*6),small,.15,ax,1+(ay-1)*.5)).astype(f4)
    def blur(s,a,m,my=None): return nd.gaussian_filter(a,((my or m)/s.py,m/s.px)+(0,)*(a.ndim-2),mode='wrap',truncate=3.)
    def fblur(s,a,m,my=None):
        """wide blur by waves, for big radii"""
        F=sf.rfft2(a); F*=np.exp(-2*np.pi**2*((s.kx[None]*m)**2+(s.ky[:,None]*(my or m))**2)); return sf.irfft2(F,a.shape).astype(f4)
    def slope(s,a): return (np.roll(a,-1,1)-np.roll(a,1,1))/(2*s.px),(np.roll(a,1,0)-np.roll(a,-1,0))/(2*s.py)
    def level(s,n,c=0.):
        """distance in metres to the line where n crosses c: lines of an even, real width"""
        gx,gy=s.slope(n); return np.abs(n-c)/np.maximum(np.hypot(gx,gy),1e-6)
    def cells(s,size,jitter=.5,asp=1.,warp=None,k=2,local=False):
        """cells about `size` wide and size*asp high. Returns F1, F2 (m, measured across), number of the cell, count, and with local=True the place inside the cell (m)"""
        nx,ny=max(int(round(s.w/size)),1),max(int(round(s.h/(size*asp))),1); cx,cy=s.w/nx,s.h/ny; J=s.rng.uniform(-jitter,jitter,(ny,nx,2)).astype(f4); R=s.R; F1=np.empty((R,R),f4); F2=np.empty((R,R),f4); I=np.empty((R,R),np.int32); L=np.empty((R,R,2),f4) if local else None; ka=cx/cy
        for r0 in range(0,R,256):
            q=slice(r0,r0+256); x,y=s.X[q]/cx,s.Y[q]/cy
            if warp is not None: x=x+warp[0][q]/cx; y=y+warp[1][q]/cy
            ix,iy=np.floor(x).astype(np.int32),np.floor(y).astype(np.int32); fx,fy=x-ix,y-iy; d1=np.full(x.shape,1e9,f4); d2=d1.copy(); im=np.zeros(x.shape,np.int32); lx=ly=None
            if local: lx,ly=np.zeros(x.shape,f4),np.zeros(x.shape,f4)
            for oy in (-1,0,1):
                for ox in (-1,0,1):
                    jx,jy=(ix+ox)%nx,(iy+oy)%ny; p=J[jy,jx]; dx=(fx-ox-.5-p[...,0])*cx; dy=(fy-oy-.5-p[...,1])*cy; d=dx*dx+(dy*ka)**2; m=d<d1; d2=np.where(m,d1,np.minimum(d2,d)); d1=np.where(m,d,d1); im=np.where(m,jy*nx+jx,im)
                    if local: lx,ly=np.where(m,dx,lx),np.where(m,dy,ly)
            F1[q]=np.sqrt(d1); F2[q]=np.sqrt(d2); I[q]=im
            if local: L[q]=np.stack([lx,ly],-1)
        return (F1,F2,I,nx*ny,L) if local else (F1,F2,I,nx*ny)
    def per(s,I,n,lo=0.,hi=1.,kind='u'): return (s.rng.uniform(lo,hi,n) if kind=='u' else s.rng.normal(lo,hi,n)).astype(f4)[I]
    def warp(s,a,dx,dy,order=1):
        r,c=np.meshgrid(np.arange(s.R,dtype=f4),np.arange(s.R,dtype=f4),indexing='ij'); co=[r-dy/s.py,c+dx/s.px]; return nd.map_coordinates(a,co,order=order,mode='grid-wrap') if a.ndim==2 else np.stack([nd.map_coordinates(a[...,i],co,order=order,mode='grid-wrap') for i in range(a.shape[2])],-1)
    def bands(s,hs,shift=0.,wob=None):
        """courses across the picture: heights hs (scaled to fit). Returns number, place from the lower edge (m), height (m)"""
        hs=np.asarray(hs,float); hs=hs*s.h/hs.sum(); c=np.r_[0,np.cumsum(hs)]; y=(s.Y+shift+(wob if wob is not None else 0))%s.h; i=np.clip(np.searchsorted(c,y,'right')-1,0,len(hs)-1); return i,(y-c[i]).astype(f4),hs[i].astype(f4)
    def draw(s,fn,up=1):
        """vector drawing that wraps: fn(draw, ox, oy, sx, sy), pixels = ox + x*sx, oy - y*sy. Returns 0..1"""
        q=s.R*up; im=Image.new('L',(q,q)); d=ImageDraw.Draw(im)
        for ox in (-q,0,q):
            for oy in (0,q,2*q): fn(d,ox,oy,q/s.w,q/s.h)
        return np.asarray(im if up==1 else im.resize((s.R,s.R),Image.BOX),f4)/255
    def lines(s,n,length,width,wander=.35,step=.01,dir=None,spread=.15,branch=0.,up=2,taper=False):
        """n wandering lines (fibres, roots, scratches), lengths and widths in metres"""
        L=[]; r=s.rng
        def walk(x,y,a,l,w):
            p=[(x,y)]; a0=a
            while l>0:
                a+=r.normal(0,wander); a+=.15*(a0-a); x+=np.cos(a)*step; y+=np.sin(a)*step; l-=step; p.append((x,y))
                if branch and r.random()<branch: walk(x,y,a+r.choice([-1,1])*r.uniform(.6,1.3),l*.6,w*.7)
            L.append((p,w,int(r.uniform(130,255))))
        for _ in range(n): walk(r.uniform(0,s.w),r.uniform(0,s.h),r.uniform(0,2*np.pi) if dir is None else dir+r.normal(0,spread),length*r.uniform(.5,1.4),width*r.uniform(.6,1.3))
        def fn(d,ox,oy,sx,sy):
            for p,w,g in L:
                if taper:      # thin and pale towards both ends
                    m=len(p)-1
                    for i in range(m): z=np.sqrt(np.sin(np.pi*(i+.5)/m)); d.line([(ox+p[i][0]*sx,oy-p[i][1]*sy),(ox+p[i+1][0]*sx,oy-p[i+1][1]*sy)],fill=int(g*z),width=max(int(round(w*z*(sx+sy)/2)),1))
                    continue
                d.line([(ox+x*sx,oy-y*sy) for x,y in p],fill=g,width=max(int(round(w*(sx+sy)/2)),1),joint='curve')
        return s.draw(fn,up)
    def spots(s,n,r0,r1,power=1.,squash=.25,mask=None,prof=lambda d:np.sqrt(np.maximum(1-d*d,0))):
        """n single spots with a round profile (1 in the middle), small ones more often. Returns height 0..1 and a random number per spot"""
        r=s.rng; out=np.zeros((s.R,s.R),f4); val=np.zeros((s.R,s.R),f4); R=s.R
        for _ in range(n):
            x,y=r.uniform(0,s.w),r.uniform(0,s.h); q=r0*(r1/r0)**(r.random()**power); e=r.uniform(1-squash,1); a=r.uniform(0,np.pi); cx,cy=int(x/s.px),int((1-y/s.h)*R)%R
            if mask is not None and r.random()>mask[cy,cx%R]: continue
            nx,ny=int(q*1.25/s.px)+2,int(q*1.25/s.py)+2; X,Y=np.meshgrid(np.arange(-nx,nx+1)*s.px,np.arange(-ny,ny+1)*s.py); u=(X*np.cos(a)+Y*np.sin(a))/q; v=(-X*np.sin(a)+Y*np.cos(a))/(q*e); th=np.arctan2(v,u); d=np.hypot(u,v)*(1+.07*np.sin(3*th+r.uniform(0,6))+.05*np.sin(5*th+r.uniform(0,6))); g=prof(d).astype(f4)*r.uniform(.5,1); I=np.ix_((cy+np.arange(-ny,ny+1))%R,(cx+np.arange(-nx,nx+1))%R); m=g>out[I]; out[I]=np.where(m,g,out[I]); val[I]=np.where(m,r.random(),val[I])
        return out,val
    def low(s,h,m): return np.maximum(s.blur(h,m)-h,0)      # how deep below its surroundings (mm)
def normal(t,h):
    """tangent normal of a height in mm, OpenGL; steps never steeper than 65 degrees"""
    gx,gy=t.slope(h/1000); q=1/np.sqrt(1+(gx*gx+gy*gy)/4.8); gx,gy=gx*q,gy*q; gx,gy=gx-gx.mean(),gy-gy.mean(); l=1/np.sqrt(gx*gx+gy*gy+1); return np.stack([-gx*l,-gy*l,l],-1)
_r=np.random.default_rng(7)
def u8(x,dither=True): x=np.clip(x,0,1)*255; return (x+(_r.random(x.shape,dtype=f4) if dither else .5)).clip(0,255).astype(np.uint8)
def put_json(name,q):
    f=OUT+'/materials.json'; d=json.load(open(f)) if os.path.exists(f) else {}; d[name]=q; open(f+'.tmp','w').write('{\n'+',\n'.join('%s: %s'%(json.dumps(k),json.dumps(d[k])) for k in sorted(d))+'\n}\n'); os.replace(f+'.tmp',f)
def save(name,t,d,**q):
    """writes the four pictures and the entry of materials.json. d = dict(col, h (mm), rough[, hn = height for the normal alone])"""
    global _r; _r=np.random.default_rng(zlib.crc32(name.encode()))      # the dither of a picture must not depend on which surfaces were made before it
    R=t.R; f=lambda x:np.broadcast_to(np.asarray(x,f4),(R,R)); col=np.broadcast_to(np.asarray(d['col'],f4),(R,R,3))
    if d.get('even'): b=t.fblur(col@A(.2126,.7152,.0722),d.get('reach',.16)); col=col*(b.mean()/np.maximum(b,.15*b.mean()))[...,None]**d['even']      # no bright or dark spot that the eye finds again in the next tile
    h=f(d['h']); n=normal(t,f(d.get('hn',h))); r=np.clip(f(d['rough']),.04,1); lo,hi=np.quantile(h[::4,::4],[.001,.999]); hi=max(hi,lo+1e-4)
    def put(k,x,e,**o): f=OUT+'/%s_%s'%(name,k); Image.fromarray(x).save(f+'.tmp.'+e,**o); os.replace(f+'.tmp.'+e,f+'.'+e)      # swapped in whole: others may be reading
    put('a',u8(srgb(col).astype(f4)),'jpg',quality=95,subsampling=0); put('n',u8(n*.5+.5),'png',compress_level=3); put('r',u8(r),'png',compress_level=3); put('h',u8((h-lo)/(hi-lo)),'png',compress_level=3)
    Y=col@A(.2126,.7152,.0722); k=max(R//8,1); Yb=t.fblur(Y,t.w/8,t.h/8); st=dict(mean=[round(float(x),3) for x in col.reshape(-1,3).mean(0)],Y=round(float(Y.mean()),3),Y_sd=round(float(Y.std()),3),low_sd=round(float(Yb.std()/Y.mean()),3),rough=[round(float(x),2) for x in np.quantile(r[::4,::4],[.02,.5,.98])],slope=round(float(np.degrees(np.arccos(np.clip(n[::2,::2,2],-1,1))).mean()),1),height_mm=round(float(hi-lo),2))
    q=dict(tile=[t.w,t.h],a=name+'_a.jpg',n=name+'_n.png',r=name+'_r.png',h=name+'_h.png',**q); q['height_mm']=st['height_mm']; q['color']=st['mean']; put_json(name,q); print(name,R,[t.w,t.h],st,flush=True); return st
L={}
def layer(name,w,h=None,R=2048,**q):
    def deco(fn): L[name]=(fn,w,h or w,R,q); return fn
    return deco
BAKED=('litter','humus','soil','moss')      # baked by nature/ground_tiles.py from real leaves, stones and earth; the painted versions in s_ground.py must never overwrite them
def make(name,R=None):
    if name in BAKED: print(name,'is baked by nature/ground_tiles.py: left alone'); return None
    fn,w,h,R0,q=L[name]; t=T(w,h,R or R0,zlib.crc32(name.encode())%9973); return save(name,t,fn(t),**q)
