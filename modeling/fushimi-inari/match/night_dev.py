"""Develops the two night pictures with what a plain camera and a darkroom give. A (qt_33): black and white mix, tone curve, grain. B (qt_18): pocket camera with flash.
night_dev.py <qt_33|qt_18|m_qt_33|m_qt_18> <file.npy> <out.jpg> [fit] [name=value ..]   `fit` = read the tone curve anew from the photograph (blurred, only grey against light); numbers in night_grade.json
Rule: nothing is painted in, and no step may name a place or follow an object. veil() acts on every burnt-out point, burn() is one gradient over the whole width."""
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../render']; import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as gf; import grade as GR
REF=H+'/../../work/fushimi-inari/refs/torii/'; SRC=dict(qt_33='33_night_another.jpg',qt_18='18_night_03.jpg'); G=H+'/night_grade.json'
def shrink(a,size):
    a=np.minimum(a,np.quantile(a,.9995)*4).astype('f4'); return np.clip(np.stack([np.asarray(Image.fromarray(a[...,i]).resize(size,Image.HAMMING)) for i in range(a.shape[2])],-1),0,None).astype(float)
def grain(h,w,s,r): n=gf(r.normal(0,1,(h,w)),s); return n/n.std()
def halo(a,o):
    """light that strays in the lens: a tight glow, a wide one, a veil"""
    b=np.minimum(a,o.get('cap',60.)*np.quantile(a,.95)); R=lambda s:np.stack([gf(b[...,i],s) for i in range(a.shape[2])],-1); return a*(1-o['b1']-o['b2']-o['b3'])+o['b1']*R(o.get('s1',3.))+o['b2']*R(o.get('s2',22.))+o['b3']*R(110.)
def veil(a,o):
    """light that spills in the lens: every point of the picture that is brighter than the film can hold gives a soft skirt and a wide weak haze, wherever it lies; no places are named"""
    w=a.shape[1]; k=w/1280; l=a.mean(2); wl=o['white']; over=np.minimum(a,wl*o['cap2'])*np.clip((l-wl*.8)/wl,0,1)[...,None]; return a+sum(c*np.stack([gf(over[...,i],s*k) for i in range(3)],-1) for s,c in ((4.,o['v1']),(11.,o['v2']),(28.,o['v3']),(75.,o['v4'])))
K33=dict(mix=(.60,.34,.06),b1=.05,b2=.02,b3=.002,v1=.045,v2=.045,v3=.040,v4=.010,white=.04,cap2=25.,s1=3.6,s2=18.,blur=.42,sharp=.55,noise=.0033,ns=.62,clar=0.,toe=.006,burn=0.,own_white=1)      # own_white=0: level of white as given, as in the first picture qt_33
def rising(x,q,top=3.,n=41,sig=5,st=3,sm=1.2):
    """the one rising curve that leads from light (log2) to the grey of the photograph, from both pictures blurred"""
    xs,ys=gf(x,sig)[::st,::st].ravel(),gf(q,sig)[::st,::st].ravel(); e=np.unique(np.quantile(xs,np.linspace(0,1,n))); i=np.clip(np.digitize(xs,e)-1,0,len(e)-2); J=[j for j in range(len(e)-1) if (i==j).any()]; X=np.array([np.median(xs[i==j]) for j in J]); Y=np.array([np.median(ys[i==j]) for j in J])
    for _ in range(400):
        d=np.diff(Y)
        if (d>=0).all(): break
        for j in np.flatnonzero(d<0): Y[j]=Y[j+1]=(Y[j]+Y[j+1])/2
    Y=gf(Y,sm); k=max((Y[-1]-Y[-6])/(X[-1]-X[-6]),.05); return np.r_[X[0]-4,X,X[-1]+1.,X[-1]+2.5,X[-1]+6],np.r_[max(Y[0]-.01,0),Y,min(Y[-1]+k*.8,.97),.995,1.]
def burn(a,o):
    """the foreground burnt in, as a photographer does it in the darkroom: one smooth gradient from the middle of the picture to its lower border, the same over the whole width, following no object; never more than 30 % of the light"""
    h=a.shape[0]; t=np.clip((np.arange(h)/h-.50)/.50,0,1); t=t*t*(3-2*t); return a*(1-min(o.get('burn',0.),.30)*t)[:,None,None]
def mono(a,o,X=None,Y=None,fit=None):
    a=burn(veil(halo(a,o),o),o) if X is None or not o['own_white'] else burn(veil(halo(a,o),dict(o,white=2**np.interp(.965,Y,X))),o);      # white = the light the film can just hold
    l=np.maximum(a@np.array(o['mix']),1e-9); x=np.log2(l)
    if fit is not None: X,Y=rising(x,fit)
    y=np.interp(x,X,Y); return y,X,Y
def film33(a,o,X,Y,seed=3):
    y,_,_=mono(a,o,X,Y); h,w=y.shape; k=w/1280; y=gf(y,o['blur']*k); y=y+np.clip(y-gf(y,1.2*k),-.10,.10)*o['sharp']
    if o.get('clar'): y=y+o['clar']*np.clip(y-gf(y,9*k),-.12,.12)
    y=np.clip(y-o['toe']*(1-y)**6,0,1); r=np.random.default_rng(seed); y=y+o['noise']*grain(h,w,o['ns']*k,r)*(.9+2.2*np.sqrt(np.clip(y,0,1)))*(1-np.clip(y,0,1)**3); return np.clip(y,0,1)
K18=dict(b1=.03,b2=.02,b3=.003,blur=.48,sharp=1.0,noise=.0078,ns=.50,cn=.0042,toe=.045)
def split(a,p):
    """colours pulled apart the way a small sensor does it (grey stays grey): orange loses its green and blue"""
    r,g,b=a[...,0],a[...,1],a[...,2]; q=np.clip(p['g']+p.get('g1',0.)*np.log2(np.maximum(r,1e-4)),0.,.2)*np.clip((np.log2(np.maximum(r,1e-6))+6.2)/3.6,.12,1.); return np.stack([r+p['r']*(r-g),g-q*(r-g),b-p['b']*(r-b)],-1)
def film18(a,o,p,seed=5):
    a=split(halo(a,o),p); y=np.interp(np.log2(np.maximum(a*np.array([1.,p.get('kg',1.),p.get('kb',1.)]),1e-7)),p['X'],p['Y']); h,w=y.shape[:2]; k=w/1280; y=np.stack([gf(y[...,i],o['blur']*k) for i in range(3)],-1); l=y@GR.LW; y=y+(np.clip(l-gf(l,1.5*k),-.10,.10)*o['sharp'])[...,None]; y=np.clip(y-o['toe']*(1-l[...,None])**6,0,1); r=np.random.default_rng(seed); y=y+(o['noise']*grain(h,w,o['ns']*k,r)*(.55+l))[...,None]+o['cn']*np.stack([grain(h,w,1.6*k,r) for _ in range(3)],-1)*(.4+l)[...,None]; return np.clip(y,0,1)
def fit18(a,ph,o):
    """curve from the red, then how much green the orange keeps"""
    from scipy.optimize import minimize; h=halo(a,o); m=ph[...,0]-ph[...,2]>.25; best=None
    def part(u): p=dict(r=0.,g=float(u[0]),g1=float(u[1]),b=.10,kg=1.,kb=1.); return p
    X,Y=rising(np.log2(np.maximum(h[...,0],1e-7)),ph[...,0],sig=3); S=lambda q:gf(q,3)[::4,::4]; M=gf(m.astype(float),3)[::4,::4]>.95
    def cost(u): p=part(u); q=split(h,p); y=np.interp(np.log2(np.maximum(q[...,1]*p['kg'],1e-7)),X,Y); return np.abs(S(y)-S(ph[...,1]))[M].mean()
    r=minimize(cost,[.05,-.02],method='Nelder-Mead',options=dict(maxiter=120)); p=part(r.x); print('green',r.x.round(3),'rest %.4f'%r.fun); return dict(p,X=X.round(4).tolist(),Y=Y.round(4).tolist())
if __name__=='__main__':
    key,f,out=sys.argv[1:4]; n=key[-5:]; kw={x.split('=')[0]:float(x.split('=')[1]) for x in sys.argv[4:] if '=' in x}; a=np.load(f).astype(float); J=json.load(open(G)) if os.path.exists(G) else {}; ph=np.asarray(Image.open(REF+SRC[n]).convert('RGB'),float)/255; H_,W_=ph.shape[:2]; a=shrink(a,(W_,H_)) if a.shape[1]!=W_ else a; q=J.get(key,{})
    if n=='qt_33':
        o=dict(K33,**q.get('k',{})); o.update(kw); 
        if 'fit' in sys.argv or 'X' not in q:
            _,X,Y=mono(a,o,fit=ph[...,0])
            for _ in range(3): _,X,Y=mono(a,dict(o,white=float(2**np.interp(.965,Y,X))),fit=ph[...,0])
            q=dict(X=X.round(4).tolist(),Y=Y.round(4).tolist())
        q['k']={a_:b_ for a_,b_ in o.items() if K33.get(a_)!=b_}; y=film33(a,o,np.array(q['X']),np.array(q['Y'])); im=Image.fromarray((y*255+.5).astype('u1')); im.save(out,quality=92,optimize=True); pr=np.concatenate([ph[...,0],np.ones((H_,10)),y],1)
    else:
        o=dict(K18,**q.get('k',{})); o.update(kw)
        if 'fit' in sys.argv or 'p' not in q: q=dict(p=fit18(a,ph,o))
        q['k']={a_:b_ for a_,b_ in o.items() if K18.get(a_)!=b_}; y=film18(a,o,q['p']); Image.fromarray((y*255+.5).astype('u1')).save(out,quality=88,subsampling=2,optimize=True); pr=np.concatenate([ph,np.ones((H_,10,3)),y],1)
    J[key]=q; json.dump(J,open(G,'w'),indent=0); Image.fromarray((pr*255+.5).astype('u1')).save(out[:-4]+'_pair.png'); print(out,'mean',y.mean().round(4),ph.mean().round(4))
