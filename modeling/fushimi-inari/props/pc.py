"""Shared tools of the props: wandering noise, uneven stones, surfaces through a mapping, letters cut into stone, printed sheet."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *
import shapely
from shapely.geometry import Polygon,box,MultiPolygon
from shapely.ops import unary_union
from PIL import Image,ImageDraw,ImageFont
import kit as _kit
_plate=_kit.plate
def plate(m,g,t,mat,bev=.004,seg=2,**k):
    """kit.plate that does not give up on tangled outlines"""
    for i,(b,pr) in enumerate(((bev,0),(bev,2e-4),(bev*.5,3e-4),(bev*.3,5e-4),(0,5e-4))):
        q=Mesh(); h=g if not pr else shapely.set_precision(g.buffer(-pr/2).buffer(pr/2),pr)
        try: _plate(q,h,t,mat,b,seg,**k); m.join(q); return
        except shapely.errors.GEOSException: pass
    print('plate left out',mat)
FD=next((p for p in (WORK+'/font',HERE+'/../work/rolling-houses/font') if os.path.exists(p+'/YujiBoku-Regular.ttf'))); BOKU,SYUKU=FD+'/YujiBoku-Regular.ttf',FD+'/YujiSyuku-Regular.ttf'
def wave(p,seed,L,n=9,grad=False):
    """smooth noise of about unit size with wave length L: a sum of sines in random directions"""
    r=np.random.default_rng(seed); k=unit(r.normal(0,1,(n,3)))*(2*np.pi/L*r.uniform(.6,1.5,n))[:,None]; f=r.uniform(0,6.283,n); a=np.asarray(p,float)@k.T+f; s=np.sqrt(2/n)
    return (np.sin(a).sum(-1)*s,(np.cos(a)[...,None]*k).sum(-2)*s) if grad else np.sin(a).sum(-1)*s
def jac(F,p,h=2e-4):
    """value and cofactor matrix (for normals) of a mapping F of points"""
    p=np.asarray(p,float); J=np.stack([(F(p+h*e)-F(p-h*e))/(2*h) for e in np.eye(3)],-1); a,b,c=J[...,0],J[...,1],J[...,2]; return F(p),np.stack([np.cross(b,c),np.cross(c,a),np.cross(a,b)],-1)
def bend(m,F,h=2e-4):
    """a new Mesh whose points went through F (orientation must be kept)"""
    o=Mesh()
    for b,B in m.arrays().items():
        q,C=jac(F,B['pos'].astype(float),h); n=unit(np.einsum('nij,nj->ni',C,B['nrm'].astype(float)))
        for i,k in enumerate(m.names):
            t=B['tri'][B['mat'][B['tri'][:,0],0]==i]
            if len(t)==0: continue
            u,inv=np.unique(t,return_inverse=True); o.add(b,q[u],inv.reshape(-1,3),B['uv'][u],k,nrm=n[u],tint=B['tint'][u],glow=B['glow'][u],size=B['size'][u])
    return o
def surf(m,F,us,vs,mat,uv0=(0,0),w=0.,**k):
    """patch (u, v, w) through F; u to the right, v up, w outside"""
    U,V=np.meshgrid(us,vs); p=np.stack([U,V,np.full_like(U,w)],-1).reshape(-1,3); q,C=jac(F,p); m.add('solid',q,grid_tri(len(vs),len(us)),p[:,:2]+uv0,mat,nrm=unit(C[...,2]),**{a:(b(q) if callable(b) else b) for a,b in k.items()})
def stone(m,lo,hi,mat,r=.008,amp=.0015,L=.22,seed=0,step=.09,F=None,skip='',M=None,chip=.35,seg=2,uvr=True,**k):
    """a worked stone: edges rounded (r wanders by `chip`), faces not quite flat (amp). F: mapping of points, e.g. battered sides. skip: faces left out (x X y Y z Z)"""
    lo,hi=np.asarray(lo,float),np.asarray(hi,float); c=(lo+hi)/2; h=(hi-lo)/2; r=min(r,h.min()*.6); R=np.random.default_rng(seed+77); off=R.uniform(0,2,2) if uvr else np.zeros(2); ex=r*np.tan(np.linspace(np.pi/4,0,seg+1))
    def ax(a): n=max(1,int(np.ceil(2*(h[a]-r)/step))); return np.r_[-(h[a]-r)-ex[:-1],np.linspace(-(h[a]-r),h[a]-r,n+1),(h[a]-r)+ex[:-1][::-1]]
    for f,(a,s,i,j) in dict(x=(0,-1,1,2),X=(0,1,1,2),y=(1,-1,0,2),Y=(1,1,0,2),z=(2,-1,0,1),Z=(2,1,0,1)).items():
        if f in skip: continue
        A_,B_=np.meshgrid(ax(i),ax(j)); p=np.zeros((A_.size,3)); p[:,i]=A_.ravel(); p[:,j]=B_.ravel(); p[:,a]=s*h[a]; q=np.clip(p,-(h-r),h-r); d=p-q; d[:,a]=s*r; n=unit(d); edge=(np.abs(d)>1e-9).sum(1)>1
        P=q+n*r+c; rr=1+chip*wave(P,seed+5,.13); P=q+c+n*r*np.where(edge,1.,1.)[:,None]; w,g=wave(P,seed,L,grad=True); w2,g2=wave(P,seed+9,L*.23,grad=True); D=amp*(w+.35*w2)-np.where(edge,r*.5*np.clip(1.6*chip*wave(P,seed+5,.11),0,1),0); G=amp*(g+.35*g2); P=P+n*D[:,None]; n=unit(n-(G-n*(G*n).sum(1,keepdims=True)))
        u=dict(x=-p[:,1]+c[1]*0,X=p[:,1],y=p[:,0],Y=-p[:,0],z=-p[:,0],Z=p[:,0])[f]; v=p[:,2] if a!=2 else p[:,1]; T=grid_tri(len(ax(j)),len(ax(i)))
        if F is not None: P,C=jac(F,P); n=unit(np.einsum('nij,nj->ni',C,n))
        if M is not None: P=P@M[:3,:3].T+M[:3,3]; n=n@M[:3,:3].T
        fl=(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])*n[T[:,0]]).sum()<0; kk={a_:(b_(P) if callable(b_) else b_) for a_,b_ in k.items()}
        m.add('solid',P,T[:,::-1] if fl else T,np.c_[u,v]+off,mat,nrm=n,**kk)
def outline(n,ap=1.,r=.03,a0=None,seg=4):
    """regular n-sided outline with rounded corners, a flat side towards -y; points and outward normals"""
    h=np.pi/n; R=(ap-r)/np.cos(h); P=[];N=[]
    for k in range(n):
        c=-np.pi/2+h+2*h*k
        for a in np.linspace(c-h,c+h,seg+1): P.append((R*np.cos(c)+r*np.cos(a),R*np.sin(c)+r*np.sin(a))); N.append((np.cos(a),np.sin(a)))
    return np.array(P+P[:1]),np.array(N+N[:1])
def loft(m,O,prof,mat,crease=42.,M=None,**k):
    """outline O (points, normals) of unit size carried up a profile [(size, z), ...], outside to the right"""
    p,nr=O; f=np.asarray(prof,float); a,b=smooth_line(f,crease); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]*f[:,0].max(); v=np.r_[0,np.cumsum(np.linalg.norm(np.diff(f,axis=0),axis=1))]; h=(p*nr).sum(1,keepdims=True); q=Mesh()
    for i in range(len(f)-1):
        P=np.stack([np.c_[p*f[j,0],np.full(len(p),f[j,1])] for j in (i,i+1)]); N=np.stack([np.c_[-nr*e[0],-h*e[1]] for e in (a[i],b[i])]); q.add('solid',P.reshape(-1,3),grid_tri(2,len(p)),np.stack([np.stack([u,u]),np.repeat([[v[i]],[v[i+1]]],len(p),1)],-1).reshape(-1,2),mat,nrm=unit(N).reshape(-1,3),**k)
    m.join(q,M)
# ---- letters
_gl={}
def glyph(c,font=BOKU,px=220,rough=1.):
    """outline of one letter in a unit square (0..1, y up), cut by hand: edges wander a little"""
    k=(c,font,px,rough)
    if k in _gl: return _gl[k]
    from skimage.measure import find_contours; from scipy.ndimage import gaussian_filter,map_coordinates
    f=ImageFont.truetype(font,int(px*.92)); im=Image.new('L',(px,px)); d=ImageDraw.Draw(im); b=d.textbbox((0,0),c,font=f); d.text(((px-b[0]-b[2])/2,(px-b[1]-b[3])/2),c,font=f,fill=255); a=np.pad(np.asarray(im,float)/255,4)
    if rough: r=np.random.default_rng(ord(c)); n=lambda s:(lambda q:q/q.std())(gaussian_filter(r.normal(0,1,a.shape),s)); Y,X=np.mgrid[0:a.shape[0],0:a.shape[1]].astype(float); a=map_coordinates(a,[Y+n(7)*1.1*rough,X+n(7)*1.1*rough],order=1)
    a=gaussian_filter(a,1.1); g=Polygon()
    for q in find_contours(a,.5):
        if len(q)>8: p=Polygon(np.c_[q[:,1]-4,px-(q[:,0]-4)]/px).buffer(0); g=g.symmetric_difference(p) if p.area>2e-4 else g
    g=g.simplify(.0025).buffer(0); _gl[k]=g; return g
def text(s,w,pitch=1.,font=BOKU,small=.68,gap=.4,rough=1.,top=0.):
    """letters one under the other, from y=top downwards, middle at x=0; w = width of a letter in metres; {..} small; | gap. Returns (shape, height)"""
    G=[]; y=top; sm=False
    for c in s:
        if c=='{': sm=True
        elif c=='}': sm=False
        elif c=='|': y-=w*gap
        else: q=w*(small if sm else 1.); G.append(shapely.affinity.affine_transform(glyph(c,font,rough=rough),[q,0,0,q,-q/2,y-q])); y-=q*pitch
    return unary_union(G),top-y
def row(s,w,pitch=1.1,**k):
    """letters beside each other, middle at (0,0)"""
    n=len(s); return unary_union([shapely.affinity.affine_transform(glyph(c,**k),[w,0,0,w,(i-(n-1)/2)*w*pitch-w/2,-w/2]) for i,c in enumerate(s)])
def carve(m,G,rect,mat,F=None,depth=.004,slope=1.1,levels=4,fill=None,fill_tint=(.5,.47,.44),uv0=(0,0),strips=None,tint=(1,1,1),size=(1,1),fsize=(1.6,1.6)):
    """a face (rect = x0,y0,x1,y1 in metres) with letters cut into it. F maps (x, y, out) to space. strips: width of upright strips on round things"""
    F=F or (lambda p:np.stack([p[...,0],-p[...,2],p[...,1]],-1)); R=box(*rect); G=G.intersection(R.buffer(-1e-4)); out=R.difference(G); dw=depth/slope/levels
    parts=[out] if not strips else [out.intersection(box(x,rect[1],x+strips,rect[3])) for x in np.arange(rect[0],rect[2]-1e-9,strips)]
    t=[q for p in parts for q in tris(p)]
    if t: p=np.array(t).reshape(-1,2); q,C=jac(F,np.c_[p,np.zeros(len(p))]); m.add('solid',q,np.arange(len(p)).reshape(-1,3),p+uv0,mat,nrm=unit(C[...,2]),tint=tint,size=size(q) if callable(size) else size)
    a=G
    for i in range(levels+1):
        if a.is_empty: break
        b=a.buffer(-dw,join_style='mitre').simplify(dw*.12) if i<levels else Polygon(); b=b.intersection(a.buffer(-dw*.5)) if not b.is_empty else b; ring=a.difference(b) if not b.is_empty else a; t=tris(ring)
        if t:
            p=np.array(t).reshape(-1,2); z=np.full(len(p),-i*dw*slope)
            if not b.is_empty: z-=dw*slope*(shapely.distance(shapely.points(p),b)<1e-7)
            m.add('solid',F(np.c_[p,z]),np.arange(len(p)).reshape(-1,3),p+uv0,fill or mat,tint=fill_tint,size=fsize)
        a=b
def cyl(r,cx=0.,cy=0.,taper=0.,H=1.,wob=.0008,seed=0,a0=0.):
    """mapping for a round column: x = way round (0 = front, towards -y), y = height, z = out"""
    def F(p): R0=r*(1-taper*p[...,1]/H); a=p[...,0]/r+a0; R1=R0+p[...,2]; q=np.stack([cx+R1*np.sin(a),cy-R1*np.cos(a),p[...,1]],-1); e=np.stack([np.sin(a),-np.cos(a),0*a],-1); return q+e*(wob*wave(np.stack([np.sin(a)*r,np.cos(a)*r,p[...,1]],-1),seed,.35))[...,None]
    return F
# ---- printed sheet
def sheet_items(): return json.load(open(TEX+'/signs.json')).get('props',{}).get('items',{})
def decal(m,F,w,h,item,nu=2,nv=2,x=0.,y=0.,out=.0008,**k):
    """a piece of the sheet `props` laid on a surface through F; x, y = middle"""
    a,b,c,d=sheet_items()[item]['uv']; U,V=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv)); p=np.stack([x+(U-.5)*w,y+(V-.5)*h,np.full_like(U,out)],-1).reshape(-1,3); q,C=jac(F,p); m.add('sign',q,grid_tri(nv,nu),np.c_[(a+(c-a)*U).ravel(),(b+(d-b)*V).ravel()],'props',nrm=unit(C[...,2]),**k)
flat=lambda ox=0,oy=0,oz=0:(lambda p:np.stack([ox+p[...,0],oy-p[...,2],oz+p[...,1]],-1))

SIDE=dict(y=lambda h,c:(lambda p:np.stack([c[0]+p[...,0],c[1]-h[1]-p[...,2],p[...,1]],-1)),Y=lambda h,c:(lambda p:np.stack([c[0]-p[...,0],c[1]+h[1]+p[...,2],p[...,1]],-1)),X=lambda h,c:(lambda p:np.stack([c[0]+h[0]+p[...,2],c[1]+p[...,0],p[...,1]],-1)),x=lambda h,c:(lambda p:np.stack([c[0]-h[0]-p[...,2],c[1]-p[...,0],p[...,1]],-1)))
def letterstone(m,lo,hi,mat,faces,r=.01,F=None,step=.1,seed=3,tint=(1,1,1),size=(1,1),carvekw={},**k):
    """a stone with letters cut into upright faces. faces={'y': shape, ...}: shape in metres, x from the middle of the face, y = height"""
    lo,hi=A(*lo),A(*hi); h,c=(hi-lo)/2,(hi+lo)/2; ids=dict(x=(0,-1),X=(0,1),y=(1,-1),Y=(1,1)); bare=Mesh(); stone(bare,lo,hi,mat,amp=0,chip=0,seed=seed,step=step,r=r,**k); B=bare.arrays()['solid']; p=B['pos'].astype(float); t=B['tri']; on=np.zeros(len(t),bool)
    for f in faces: i,s=ids[f]; on|=(np.abs(p[t][...,i]-(c[i]+s*h[i]))<1e-5).all(1)
    t=t[~on]; n=B['nrm'].astype(float); P=p
    if F is not None: P,C=jac(F,p); n=unit(np.einsum('nij,nj->ni',C,n))
    m.add('solid',P,t,B['uv'],mat,nrm=n,tint=tint,size=size(P) if callable(size) else size)
    for f,G in faces.items():
        i,s=ids[f]; w=h[1-i]; G0=SIDE[f](h,c); carve(m,G,(-w+r,lo[2]+r,w-r,hi[2]-r),mat,F=(lambda q,G0=G0:F(G0(q))) if F else G0,uv0=(.37*i+.2,.1*s+.5),tint=tint,size=size,**carvekw)
# ---- hand-over
def done(name,m,**facts):
    """tidy up, check, save: slivers whose corner normals look the other way get a flat normal of their own"""
    for b,B in m.b.items():
        P,N,T=[np.concatenate(B[k]) for k in ('pos','nrm','tri')]; p=P.astype(float); f=np.cross(p[T[:,1]]-p[T[:,0]],p[T[:,2]]-p[T[:,0]]); l=np.linalg.norm(f,axis=1); nn=N[T].astype(float); nn/=np.maximum(np.linalg.norm(nn,axis=2,keepdims=True),1e-9); bad=np.flatnonzero(((f*nn.mean(1)).sum(1)<0)&(l>1e-13))
        if len(bad)==0: continue
        i=T[bad].ravel(); o=len(P); T=T.copy(); T[bad]=o+np.arange(len(i)).reshape(-1,3); fn=np.repeat(f[bad]/l[bad,None],3,0)
        for k in B:
            if k in ('tri','n'): continue
            a=np.concatenate(B[k]); B[k]=[a,fn.astype(a.dtype) if k=='nrm' else a[i]]
        B['tri']=[T]; B['n']=[o,len(i)]; print('  tidied',b,len(bad))
    check(m,name); save('props/'+name,m,**facts)
