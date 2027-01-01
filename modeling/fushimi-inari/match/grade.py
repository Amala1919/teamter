"""A plain camera instead of a look: white balance, one film curve per channel, colour, sharpness, noise, JPEG. The few numbers are fitted so that the small blurred picture comes nearest to the photograph with the same composition.
grade.py <exr> <photo> <out.jpg> [fit]  -> out.jpg and side-by-side out_pair.jpg"""
import sys,os,json,numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter,zoom; from scipy.optimize import minimize
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','render'))
LW=np.array([.2126,.7152,.0722])
def enc(x): x=np.clip(x,0,1); return np.where(x<.0031308,x*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055)
def dec(x): return np.where(x<.04045,x/12.92,((x+.055)/1.055)**2.4)
def curve(x,c,t):
    """film curve: contrast c, toe t; .18 stays .18, white is never quite reached"""
    x=np.maximum(x,0); k=.18*(1/.18-1)**(1/c)*1.; y=x**c/(x**c+(.18**c)*(1/.18-1)); return np.clip((y-t)/(1-t),0,1)
def film(a,p):
    """p = exposure, red, blue (stops), contrast, toe, colour, cross (green into red), haze"""
    e,r,b,c,t,s,x,h=p; a=a*2.**e*np.array([2.**r,1.,2.**b]); l=(a@LW)[...,None]; a=l+(a-l)*(1+0*s); a=np.stack([a[...,0]*(1-x)+a[...,1]*x,a[...,1]*(1-x)+a[...,0]*x*.6+a[...,2]*x*.4,a[...,2]*(1-x)+a[...,1]*x],-1); y=curve(a+h,c,t); l=(y@LW)[...,None]; return np.maximum(l+(y-l)*s,0)
P0=np.array([0.,0.,0.,1.25,.01,1.,.03,0.]); SC=np.array([1.,.3,.3,.2,.02,.15,.04,.003])
def small(a,n=96): h,w=a.shape[:2]; k=w/n; q=np.stack([gaussian_filter(a[...,i],k*.6) for i in range(a.shape[2])],-1); return np.stack([zoom(q[...,i],(round(h/k)/h,n/w),order=1) for i in range(a.shape[2])],-1)
def fit(a,ph,keep=None,n=96):
    """a linear picture, ph photograph 0..1 (sRGB)"""
    A_=small(a,n); Q=dec(small(ph,n)); h=min(A_.shape[0],Q.shape[0]); A_,Q=A_[:h],Q[:h]; qe=enc(Q); e0=np.log2(np.median(Q@LW)/np.median(A_@LW)); best=None
    qs=np.linspace(.01,.99,60)
    def cost(u):
        p=P0+u*SC; p[0]+=e0; 
        if p[3]<.6 or p[5]<.3 or not -.01<=p[4]<.2 or not 0<=p[6]<.25 or p[7]<0: return 1e3
        y=enc(film(A_,p)); d=y-qe; sp=np.abs(d).mean(); qd=np.abs(np.quantile(y.reshape(-1,3),qs,axis=0)-np.quantile(qe.reshape(-1,3),qs,axis=0)).mean(); return sp+1.5*qd+.002*(u**2).sum()
    for u0 in (np.zeros(8),np.array([.5,0,0,1,0,0,1,0.])): r=minimize(cost,u0,method='Nelder-Mead',options=dict(maxiter=2500,maxfev=2500,xatol=1e-3,fatol=1e-6,adaptive=True)); best=r if best is None or r.fun<best.fun else best
    p=P0+best.x*SC; p[0]+=e0; print('fit %.4f'%best.fun,np.round(p,3).tolist()); return p
def camera(a,p,bloom=.02,blur=.55,sharp=.5,noise=.006,vig=0.,star=0.,seed=1):
    """the lens and the sensor: a little spill, slight blur, sharpening in the camera, noise"""
    h,w=a.shape[:2]; k=w/1280
    if bloom: b=np.minimum(a,np.quantile(a,.999)*4); a=a*(1-bloom)+bloom*(.6*np.stack([gaussian_filter(b[...,i],5*k) for i in range(3)],-1)+.4*np.stack([gaussian_filter(b[...,i],40*k) for i in range(3)],-1))
    if vig: Y,X=np.mgrid[0:h,0:w]; r2=((X/w-.5)**2+((Y/h-.5)*h/w)**2)/.25/(1+(h/w)**2); a=a*(1/(1+vig*r2)**2)[...,None]
    if star:      # rays round a lamp: the blades of the iris
        l=a@LW; m=np.where(l>np.quantile(l,.9992),1.,0.)[...,None]*a; acc=np.zeros_like(a); cy,cx=[int(v) for v in np.array(np.unravel_index(np.argmax(gaussian_filter(m.sum(2),3*k)),l.shape))]; Y,X=np.mgrid[0:h,0:w]; r=np.hypot(X-cx,Y-cy)+1; t=np.arctan2(Y-cy,X-cx); ray=sum(np.exp(-np.minimum(np.abs((t-b+np.pi/2)%np.pi-np.pi/2)*r/(1.1*k),40.)**1.3)*c for b,c in zip(np.arange(9)*np.pi/9+.12,(1,.7,.9,.6,1,.8,.6,.9,.7))); E=m.sum((0,1)); a=a+star*E*(ray/(r/k)**1.3*np.exp(-r/(70*k)))[...,None]/(60*k)
    y=enc(film(a,p)); 
    if blur: y=np.stack([gaussian_filter(y[...,i],blur*k) for i in range(3)],-1)
    if sharp: l=y@LW; d=l-gaussian_filter(l,1.1*k); y=y+(np.clip(d,-.12,.12)*sharp)[...,None]
    if noise: r=np.random.default_rng(seed); g=gaussian_filter(r.normal(0,1,(h,w)),.45*k); g/=g.std(); c=np.stack([gaussian_filter(r.normal(0,1,(h,w)),1.3*k) for _ in range(3)],-1); c/=c.std(); y=y+noise*(g[...,None]*(1.2-y.mean(2,keepdims=True))+.5*c)
    return np.clip(y,0,1)
def load(f): 
    import dev; return dev.load(f)
def photo(f,size=None): im=Image.open(f).convert('RGB'); im=im.resize(size,Image.LANCZOS) if size and im.size!=tuple(size) else im; return np.asarray(im,float)/255
def write(y,f,q=90): Image.fromarray((y*255+.5).astype('u1')).save(f,quality=q,subsampling=2)
if __name__=='__main__':
    a=load(sys.argv[1]); h,w=a.shape[:2]; ph=photo(sys.argv[2]); H,W=ph.shape[:2]; ph=photo(sys.argv[2],(w,round(H*w/W)))[:h]; p=fit(a[:len(ph)],ph); k={x.split('=')[0]:float(x.split('=')[1]) for x in sys.argv[4:] if '=' in x}; y=camera(a,p,**k); write(y,sys.argv[3]); json.dump(p.tolist(),open(sys.argv[3][:-4]+'.json','w')); pair=np.ones((h,w*2+8,3)); pair[:len(ph),:w]=ph; pair[:,w+8:]=y; write(pair,sys.argv[3][:-4]+'_pair.jpg',92); d=np.abs(small(y[:len(ph)])-small(ph)).mean(); print('difference of the small pictures %.4f'%d)
