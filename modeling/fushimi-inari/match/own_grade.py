"""The plain camera with a colour matrix of its own (what a camera maker calls a picture style): exposure, white balance, 3x3 matrix that keeps grey grey, one film curve with its own shoulder, fitted to the photograph with the same composition"""
import numpy as np; from grade import enc,dec,small,LW,gaussian_filter; from scipy.optimize import minimize
N0=np.array([0,0,0, 1.25,.0,1.0, 0,0,0,0,0,0, 0.]); SC=np.array([.5,.15,.15,.2,.01,.06,.12,.06,.12,.12,.06,.12,.004])
def curve(x,c,t,w):
    """contrast c about .18, toe t, w = value a very bright light comes to"""
    x=np.maximum(x,0); k=.18**c*(w/.18-1); y=w*x**c/(x**c+k); return np.clip((y-t)/(1-t),0,1)
HK=0.
def film(a,p):
    e,r,b,c,t,w=p[:6]; m=p[6:12]; M=np.array([[1-m[0]-m[1],m[0],m[1]],[m[2],1-m[2]-m[3],m[3]],[m[4],m[5],1-m[4]-m[5]]]); a=(a*2.**e*np.array([2.**r,1.,2.**b]))@M.T; f_=.035*np.maximum(a.max(-1,keepdims=True),0); a=.5*(a+np.sqrt(a*a+f_*f_)); y=curve(np.maximum(a,0)+p[12],c,t,w)
    if HK: m_=np.maximum(a.max(-1,keepdims=True),1e-6); y=y*(1-HK)+HK*curve(m_+p[12],c,t,w)*np.maximum(a,0)/m_      # a strong light keeps part of its hue instead of running to yellow
    return y
def fit(a,ph,n=96,start=None,lam=.02,wq=1.3,reg=(),wr=.35):
    """least squares on the small blurred pictures and on the spread of every channel"""
    from scipy.optimize import least_squares
    A_=small(a,n); Q=dec(small(ph,n)); h=min(A_.shape[0],Q.shape[0]); A_,Q=A_[:h],Q[:h]; qe=enc(Q); e0=np.log2(np.median(Q@LW)/np.median(A_@LW)); qs=np.linspace(.01,.99,50); qq=np.quantile(qe.reshape(-1,3),qs,axis=0); N=qe.size
    org=lambda y:np.stack([y[...,0]-y[...,1],y[...,1]-y[...,2]],-1).reshape(-1,2); qo=np.quantile(org(qe),qs,axis=0)
    Ra=np.array([x[0] for x in reg]).reshape(-1,3); Rp=np.array([x[1] for x in reg]).reshape(-1,3); Rw=np.array([x[2] for x in reg]).reshape(-1,1)
    def res(u): p=N0+u*SC; p[0]+=e0; y=enc(film(A_,p)); return np.r_[(wr*Rw*(enc(film(Ra,p))-Rp)).ravel()/np.sqrt(3*max(len(Ra),1)),(y-qe).ravel()/np.sqrt(N),wq*(np.quantile(y.reshape(-1,3),qs,axis=0)-qq).ravel()/np.sqrt(150),wq*(np.quantile(org(y),qs,axis=0)-qo).ravel()/np.sqrt(100),lam*u]
    lo=(np.r_[-4,-.5,-.5,.7,-.01,.95,-.4,-.3,-.4,-.4,-.3,-.4,0.]-N0)/SC; hi=(np.r_[4,.5,.5,2.2,.10,1.6,.3,.3,.4,.4,.3,.4,.02]-N0)/SC; best=None
    for s0 in (np.zeros(13),np.r_[0,0,0,1,1,1,-1,0,-1,0,0,-1,.2],np.r_[0,0,0,-1,0,1,1,0,1,0,0,1,.2]):
        r=least_squares(res,np.clip(s0,lo+1e-6,hi-1e-6),bounds=(lo,hi),loss='soft_l1',f_scale=.05,max_nfev=200); best=r if best is None or r.cost<best.cost else best
    p=N0+best.x*SC; p[0]+=e0; print('fit %.5f'%best.cost,np.round(p,3).tolist()); return p
def camera(a,p,bloom=.02,blur=.55,sharp=.5,rs=1.1,noise=.006,cn=.5,vig=0.,ca=0.,seed=1,bsize=40.,clip=.12,ev=0.,clar=0.,csize=28.,sat=1.,neut=0.,hk=0.):
    """the lens and the sensor: a little spill of light, slight blur, sharpening in the camera, noise that grows in the shadows"""
    global HK; HK=hk
    h,w=a.shape[:2]; k=max(w,h)/1280; a=a*2.**ev; f=lambda x,s:np.stack([gaussian_filter(x[...,i],s) for i in range(x.shape[2])],-1)
    if bloom: b=np.minimum(a,np.quantile(a,.999)*4); a=a*(1-bloom)+bloom*(.6*f(b,5*k)+.4*f(b,bsize*k))
    if vig: Y,X=np.mgrid[0:h,0:w]; r2=((X/w-.5)**2*(w/max(w,h))**2+((Y/h-.5)*h/max(w,h))**2)/.36; a=a*(1/(1+vig*r2)**2)[...,None]
    if ca:      # red and blue a hair larger and smaller than green
        from scipy.ndimage import affine_transform as at_
        for i,s in ((0,1+ca),(2,1-ca)): a[...,i]=at_(a[...,i],[1/s,1/s],offset=[h/2*(1-1/s),w/2*(1-1/s)],order=1,mode='nearest')
    y=enc(film(a,p))
    if clar: l=y@LW; d=l-gaussian_filter(l,csize*k); m_=4*l*(1-l); y=y*np.clip(1+clar*(d*m_)/np.maximum(l,.06),.5,1.6)[...,None]
    if neut: l=(y@LW)[...,None]; c_=y-l; m_=np.clip((np.abs(c_).max(-1,keepdims=True)-.03)/.20,0,1); y=l+c_*(1-neut*(1-m_*m_*(3-2*m_)))      # a faint cast on grey things is taken back, strong colours stay
    if sat!=1.: l=(y@LW)[...,None]; y=l+(y-l)*sat
    if blur: y=f(y,blur*k)
    if sharp: l=y@LW; d=l-gaussian_filter(l,rs*k); y=y+(np.clip(d,-clip,clip)*sharp)[...,None]
    if noise: r=np.random.default_rng(seed); g=gaussian_filter(r.normal(0,1,(h,w)),.45*k); g/=g.std(); c=np.stack([gaussian_filter(r.normal(0,1,(h,w)),1.3*k) for _ in range(3)],-1); c/=c.std(); y=y+noise*(g[...,None]*(1.25-y.mean(2,keepdims=True))+cn*c*(1.3-y.mean(2,keepdims=True)))
    return np.clip(y,0,1)
