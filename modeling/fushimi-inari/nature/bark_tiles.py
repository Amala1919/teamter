"""Bark one can see from ten metres: pictures that repeat, drawn from plates, strips, furrows, lichen, moss and scars (no photograph) -> tex/bark_<shii|kashi|kusu|sugi|hinoki>_{a.jpg,n,r,h.png} and the entries in materials.json. v runs up the trunk.
bark_tiles.py <folder> [names]          draws into a folder;   bark_tiles.py install <folder> [names]   puts them into tex/"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/..']; import numpy as np; from scipy.ndimage import gaussian_filter
N=2048; st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
TILE=dict(shii=(1.3,1.3),kashi=(1.3,1.3),kusu=(1.3,1.3),sugi=(1.2,1.8),hinoki=(1.2,1.8)); HMM=dict(shii=12.,kashi=4.5,kusu=15.,sugi=9.,hinoki=8.)
MEAN=dict(shii=(.165,.148,.116),kashi=(.172,.170,.136),kusu=(.135,.113,.085),sugi=(.140,.092,.064),hinoki=(.160,.108,.078))      # dry bark in daylight, linear
class T_:
    def __init__(s,name,seed): s.rs=np.random.default_rng(seed); s.w,s.h=TILE[name]; s.X,s.Y=np.meshgrid((np.arange(N)+.5)/N,(np.arange(N)+.5)/N)
    def n(s,mx,my=None):
        """smooth noise, spot size in millimetres across and up, mean 0, spread 1"""
        my=my or mx; q=gaussian_filter(s.rs.normal(0,1,(N,N)).astype('f4'),(my/1000/s.h*N,mx/1000/s.w*N),mode='wrap'); return (q-q.mean())/q.std()
    def cells(s,wx,wy,bend=.35,jit=.85):
        """plates about wx by wy millimetres: millimetres to the nearest joint, a number for each plate, place inside it (-1..1 across)"""
        nx,ny=max(3,round(s.w*1000/wx)),max(2,round(s.h*1000/wy)); U=s.X*nx+bend*s.n(wx*1.1,wy*.35)+.25*bend*s.n(wx*.35,wy*.12); V=s.Y*ny+bend*.6*s.n(wx,wy*.4); I,J=np.floor(U).astype(int),np.floor(V).astype(int); ox=.5+(s.rs.random((ny,nx))-.5)*jit; oy=.5+(s.rs.random((ny,nx))-.5)*jit; id_=s.rs.random((ny,nx)); F1=np.full((N,N),9.,'f4'); F2=F1.copy(); K=np.zeros((N,N),'f4'); D=np.zeros((N,N),'f4')
        for a in (-2,-1,0,1,2):
            for b in (-1,0,1):
                i,j=(I+a)%nx,(J+b)%ny; dx=(I+a+ox[j,i]-U).astype('f4'); dy=(J+b+oy[j,i]-V).astype('f4'); d=np.sqrt(dx*dx+dy*dy*.8); k=d<F1; F2=np.where(k,F1,np.minimum(F2,d)); K=np.where(k,id_[j,i],K); D=np.where(k,-dx,D); F1=np.where(k,d,F1)
        e=F2-F1; gx=(np.roll(e,-1,1)-np.roll(e,1,1))/(2000*s.w/N); gy=(np.roll(e,-1,0)-np.roll(e,1,0))/(2000*s.h/N); return np.clip(e/np.maximum(np.hypot(gx,gy),.12/wx),0,wx*.6),K,D
def lichen(t,share,size,rim=.12):
    """pale crusts with a lobed rim, 0..1"""
    q=t.n(size)+.45*t.n(size*.35)+.25*t.n(size*.12); a=np.quantile(q,1-share); return st(a-rim*.3,a+rim,q)*(.78+.22*st(-1,1,t.n(3.)))
def scars(t,num,rx,ry):
    """places where a branch has been: eye-shaped swelling with a dark mouth"""
    h=np.zeros((N,N),'f4'); m=h.copy()
    for _ in range(num):
        cx,cy=t.rs.random(2); k=t.rs.uniform(.6,1.3); dx=((t.X-cx+.5)%1-.5)*t.w*1000/(rx*k); dy=((t.Y-cy+.5)%1-.5)*t.h*1000/(ry*k); d=np.hypot(dx,dy*(1+.5*np.abs(dx))); h+=np.exp(-((d-1)/.42)**2)*.8; m=np.maximum(m,st(.75,.35,d))
    return h,m
def draw(name,out):
    from PIL import Image; import json; t=T_(name,dict(shii=61,kashi=62,kusu=63,sugi=64,hinoki=65)[name]); fib=t.n(1.1,16); grit=t.n(1.0,1.6); A=np.array; one=np.ones((N,N,1),'f4')
    if name=='shii':      # upright plates with furrows that join and part, grey-brown; lichen
        e,k,_=t.cells(44,210,.45); e2,k2,_=t.cells(17,60,.4); gap=5.5+2.6*t.n(60,160); f=1-(1-st(1.,np.maximum(gap,2.)+3.,e))*np.clip(.60+.34*t.n(32,85)+.18*t.n(9,20),.10,1.); h=.68*f+.20*f*st(0,1.6,e2)+.05*fib*f+.03*grit; tone=np.exp(.24*(k*2-1)*1.2+.12*(k2*2-1)+.10*fib); c=one*A([1.,.90,.70])*(tone*(.20+.95*f*(.55+.45*st(0,1.6,e2))))[...,None]; l=lichen(t,.16,26)*st(.25,.6,h); c=c*(1-l[...,None])+l[...,None]*A([1.55,1.62,1.30])*np.exp(.1*grit)[...,None]; mo=st(.7,1.7,t.n(90,130)+.5*t.n(9))*(1-.75*f)*.85; c=c*(1-mo[...,None])+mo[...,None]*A([.26,.35,.09])*np.exp(.35*t.n(3.))[...,None]; r=.93-.05*l
    elif name=='kashi':      # smooth and grey-green, rows of pores, wrinkles across, large pale crusts, scars
        wr=t.n(38,4.); e,k,_=t.cells(75,420,.6); f=st(.0,2.2,e+1.6*t.n(20,60)); por=np.zeros((N,N),'f4')
        for _ in range(900): cx,cy=t.rs.random(2); a=t.rs.uniform(3.5,11); dx=((t.X-cx+.5)%1-.5)*1300/a if False else None; x0,y0=int(cx*N),int(cy*N); a_=int(a/1300*N)+1; xs=(np.arange(x0-a_,x0+a_+1))%N; ys=(np.arange(y0-3,y0+4))%N; g_=np.exp(-(np.arange(-a_,a_+1)/a_*1.3)**2)[None]*np.exp(-(np.arange(-3,4)/1.5)**2)[:,None]; por[np.ix_(ys,xs)]=np.maximum(por[np.ix_(ys,xs)],g_)
        hs,mo_=scars(t,7,30,18); h=.52+.10*wr+.09*t.n(30,120)+.22*f-.22+.18*por+.5*hs-.45*mo_+.02*grit; tone=np.exp(.16*t.n(55,170)+.08*wr+.05*fib); c=one*A([1.,1.02,.78])*(tone*(.45+.55*f))[...,None]; c=c*(1+.75*por[...,None]*A([1.1,.85,.6])); l=lichen(t,.24,46,.2); l2=lichen(t,.07,14); c=c*(1-l[...,None])+l[...,None]*A([1.60,1.72,1.42])*np.exp(.10*grit+.10*t.n(9))[...,None]; c=c*(1-l2[...,None])+l2[...,None]*A([1.1,1.28,.75]); c=c*(1-.8*mo_[...,None]); d=st(.9,1.9,t.n(28,220)); c=c*(1-.45*d[...,None]); r=.90-.04*l
    elif name=='kusu':      # short deep furrows, small brown-grey plates
        e,k,_=t.cells(30,92,.42); e2,k2,_=t.cells(13,34,.4); gap=4.2+1.6*t.n(40,90); f=1-(1-st(1.,np.maximum(gap,1.8)+2.4,e))*np.clip(.66+.30*t.n(26,60)+.16*t.n(8,16),.12,1.); h=.78*f+.14*f*st(0,1.3,e2)+.04*fib*f+.03*grit; tone=np.exp(.30*(k*2-1)+.14*(k2*2-1)+.08*fib); c=one*A([1.,.85,.64])*(tone*(.14+1.02*f*(.6+.4*st(0,1.3,e2))))[...,None]; l=lichen(t,.08,22)*st(.4,.7,h); c=c*(1-l[...,None])+l[...,None]*A([1.5,1.58,1.25]); mo=st(.8,1.8,t.n(120,170)+.5*t.n(9))*(1-f*.75)*.85; c=c*(1-mo[...,None])+mo[...,None]*A([.24,.32,.08])*np.exp(.35*t.n(3.))[...,None]; r=.95-.05*l
    else:      # cedar, cypress: long fibrous strips, one edge lifted, red-brown inside and grey where weathered
        big=name=='hinoki'; e,k,d=t.cells(52 if big else 31,620 if big else 760,.55,.95); e2,k2,d2=t.cells(17 if big else 12,300,.5,.95); gap=(2.6 if big else 1.9)+1.*t.n(30,300); f=st(.2,np.maximum(gap,.8)+1.2,e); lift=np.clip(.5+d*.9,0,1); h=.50*f+.30*f*lift+.14*st(0,1.2,e2)*f+.06*t.n(1.4,60)*f+.02*grit; fib2=t.n(1.3,70); tone=np.exp(.26*(k*2-1)+.18*(k2*2-1)+.20*fib2); g_=st(-.7,.9,(k2*2-1)*.9+.8*t.n(70,300)); red=A([1.28,.72,.45]) if not big else A([1.32,.74,.50]); grey=A([.95,.86,.74]) if not big else A([1.05,.95,.82]); c=(red*(1-g_[...,None])+grey*g_[...,None])*(tone*(.18+.95*f*(.55+.45*lift)))[...,None]; new=st(1.35,1.9,t.n(26 if big else 18,210)); c=c*(1-new[...,None])+new[...,None]*A([1.45,.66,.36])*np.exp(.2*fib2)[...,None]; mo=st(.9,2.1,t.n(70,220)+.6*t.n(8,20))*(.35+.5*(1-f)); c=c*(1-mo[...,None])+mo[...,None]*A([.30,.38,.12])*np.exp(.35*t.n(3.))[...,None]; l=mo*0; r=.94-.02*f
    c=c.astype('f4'); c=c/c.reshape(-1,3).mean(0)*A(MEAN[name]); c=np.where(c>.55,.55+.25*np.tanh((c-.55)/.25),np.maximum(c,.004)); lo,hi=np.quantile(h,(.002,.998)); h=np.clip((h-lo)/(hi-lo),0,1); hz=gaussian_filter(h,.8,mode='wrap')*HMM[name]/1000; nx=-(np.roll(hz,-1,1)-np.roll(hz,1,1))/(2*t.w/N); ny=-(np.roll(hz,1,0)-np.roll(hz,-1,0))/(2*t.h/N); L=lambda v:1.8*np.tanh(v/1.8); nx,ny=L(nx),L(ny); l_=np.sqrt(nx*nx+ny*ny+1); enc=np.where(c<.0031308,12.92*c,1.055*np.maximum(c,1e-9)**(1/2.4)-.055); I=lambda a:Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')); p=out+'/bark_'+name
    I(enc).save(p+'_a.jpg',quality=93,subsampling=0); I(np.stack([nx/l_,ny/l_,1/l_],-1)*.5+.5).save(p+'_n.png'); I(h).save(p+'_h.png'); I(r+.05*(1-h)).save(p+'_r.png'); b='bark_'+name; e=dict(tile=list(TILE[name]),a=b+'_a.jpg',n=b+'_n.png',r=b+'_r.png',h=b+'_h.png',porous=.85,moss=.8,dirt=.12,micro=.2,macro=1.,vary=1.,note='v = up the trunk',height_mm=HMM[name],color=[round(float(x),3) for x in c.reshape(-1,3).mean(0)]); f_=out+'/bark.json'; q=json.load(open(f_)) if os.path.exists(f_) else {}; q[b]=e; json.dump(q,open(f_,'w'),indent=1); print(name,e['color'],'dark/bright %.3f %.3f'%tuple(np.quantile(c[...,1],(.05,.95))))
def install(out,names):
    import shutil,json; from kit import TEX; q=json.load(open(out+'/bark.json'))
    for n in names:
        b='bark_'+n
        for e in ('a.jpg','n.png','r.png','h.png'): shutil.copy(out+'/%s_%s'%(b,e),TEX+'/_%s_%s'%(b,e)); os.replace(TEX+'/_%s_%s'%(b,e),TEX+'/%s_%s'%(b,e))
        f=TEX+'/materials.json'; m=json.load(open(f)); m[b]=q[b]; json.dump(m,open(f+'.t','w'),indent=1); os.replace(f+'.t',f)
    print('in tex/:',names)
if __name__=='__main__':
    if sys.argv[1]=='install': install(sys.argv[2],sys.argv[3:] or list(TILE))
    else: sys.path.insert(0,H+'/../render'); from seat import seat; seat(1.3,'bark pictures'); [draw(n,sys.argv[1]) for n in sys.argv[2:] or TILE]
