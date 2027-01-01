"""Takes flat pictures of shapes from straight above (or along any frame): colour without light, cover, normal, height. No renderer needed: a small depth-buffer in numpy.
photo(arrays, names, M, box, size) with M 3x4: world -> picture frame (x right, y up, z towards the eye)"""
from common import *
from PIL import Image
Image.MAX_IMAGE_PIXELS=None; MAT=js(TEX+'/materials.json'); LEAF=js(TEX+'/leaves.json'); SIGN=js(TEX+'/signs.json'); _im={}
lin=lambda c: np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c: np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
def picture(f,size=1024,mode='RGB'):
    k=(f,size,mode)
    if k not in _im: i=Image.open(TEX+'/'+f).convert(mode); i=i.resize((min(i.width,size),min(i.height,size)),Image.BOX if i.width>size*2 else Image.LANCZOS) if i.width>size else i; _im[k]=np.asarray(i).astype('f4')/255
    return _im[k]
def look(a,uv,wrap=True):
    """bilinear; v up, row 0 = top"""
    h,w=a.shape[:2]; x=uv[:,0]*w-.5; y=(1-uv[:,1])*h-.5; i=np.floor(x).astype(int); j=np.floor(y).astype(int); u=(x-i)[:,None]; v=(y-j)[:,None]; g=(lambda q,n:q%n) if wrap else (lambda q,n:np.clip(q,0,n-1)); a=a.reshape(h,w,-1); return (a[g(j,h),g(i,w)]*(1-u)+a[g(j,h),g(i+1,w)]*u)*(1-v)+(a[g(j+1,h),g(i,w)]*(1-u)+a[g(j+1,h),g(i+1,w)]*u)*v
def raster(P,T,W,H):
    """nearest triangle and weights for every pixel. P: x y in pixels (y down), z larger = nearer"""
    Z=np.full((H,W),-1e9); I=np.full((H,W),-1,int); B=np.zeros((H,W,2)); p=P[T]; x0=np.clip(np.floor(p[:,:,0].min(1)),0,W).astype(int); x1=np.clip(np.ceil(p[:,:,0].max(1)),0,W).astype(int); y0=np.clip(np.floor(p[:,:,1].min(1)),0,H).astype(int); y1=np.clip(np.ceil(p[:,:,1].max(1)),0,H).astype(int); a,b,c=p[:,0],p[:,1],p[:,2]; d=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1])
    for k in np.nonzero((x1>x0)&(y1>y0)&(np.abs(d)>1e-9))[0]:
        X=np.arange(x0[k],x1[k])+.5; Y=(np.arange(y0[k],y1[k])+.5)[:,None]; u=((X-a[k,0])*(c[k,1]-a[k,1])-(c[k,0]-a[k,0])*(Y-a[k,1]))/d[k]; v=((b[k,0]-a[k,0])*(Y-a[k,1])-(X-a[k,0])*(b[k,1]-a[k,1]))/d[k]; z=a[k,2]+(b[k,2]-a[k,2])*u+(c[k,2]-a[k,2])*v; s=(slice(y0[k],y1[k]),slice(x0[k],x1[k])); m=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)&(z>Z[s])
        if m.any(): Z[s][m]=z[m]; I[s][m]=k; B[s][m]=np.stack([u,v],-1)[m]
    return Z,I,B
def photo(m,box,size,M=None,ss=2,tex=1024):
    """m = Mesh, box = (x0,y0,x1,y1) in the picture frame, size = (w,h) -> dict(rgb linear, a, n, z, kind)"""
    W,H=size[0]*ss,size[1]*ss; V,T,N,UV,TI,KN=[],[],[],[],[],[]; o=0; R=np.eye(4)[:3] if M is None else np.asarray(M)[:3]; names=[]
    for b,a in m.arrays().items():
        q=a['pos'].astype(float)@R[:,:3].T+R[:,3]; V.append(np.c_[(q[:,0]-box[0])/(box[2]-box[0])*W,(box[3]-q[:,1])/(box[3]-box[1])*H,q[:,2]]); T.append(a['tri']+o); o+=len(q); N.append(unit(a['nrm']@R[:,:3].T)); UV.append(a['uv']); TI.append(a['tint']); KN.append(a['mat'][:,0]+1000*len(names)); names.append(b)
    V,T,N,UV,TI,KN=[np.concatenate(x) for x in (V,T,N,UV,TI,KN)]; Z,I,B=raster(V,T,W,H); w=I>=0; t=T[I[w]]; b=B[w]; f=lambda A_:A_[t[:,0]]*(1-b.sum(1))[:,None]+A_[t[:,1]]*b[:,:1]+A_[t[:,2]]*b[:,1:]; uv=f(UV); n=unit(f(N)); ti=f(TI); k=KN[t[:,0]]; col=np.zeros((len(uv),3)); al=np.ones(len(uv))
    for c in np.unique(k):
        s=k==c; bk=names[c//1000]; nm=m.names[c%1000]; q={'solid':MAT,'leaf':LEAF,'sign':SIGN}[bk].get(nm,{}); fl=q.get('a') if bk=='solid' else q.get('file')
        if fl and os.path.exists(TEX+'/'+fl):
            tl=np.array(q.get('tile',[1,1])) if bk=='solid' else np.ones(2); p=look(picture(fl,tex,'RGBA' if q.get('alpha') else 'RGB'),uv[s]/tl); col[s]=lin(p[:,:3]); 
            if q.get('alpha'): al[s]=p[:,3]
        else: col[s]=q.get('color',(.3,.3,.3))
    col=col*ti; back=n[:,2]<0; n[back]=-n[back]; out=dict(rgb=np.zeros((H,W,3)),a=np.zeros((H,W)),n=np.zeros((H,W,3)),z=np.zeros((H,W)),kind=np.full((H,W),-1)); out['rgb'][w]=col; out['a'][w]=al; out['n'][w]=n; out['z'][w]=Z[w]; out['kind'][w]=k
    def down(x,g=None): x=x.reshape(size[1],ss,size[0],ss,-1); return x.mean((1,3)) if g is None else (x*g.reshape(size[1],ss,size[0],ss,1)).sum((1,3))/np.maximum(g.reshape(size[1],ss,size[0],ss,1).sum((1,3)),1e-9)
    return dict(rgb=down(out['rgb'],out['a']),a=down(out['a'])[...,0],n=unit(down(out['n'],out['a'])+(0,0,1e-9)),z=down(out['z'],out['a'])[...,0])
def bleed(rgb,a,it=24):
    """colour runs out into the empty parts, so that no dark rim shows"""
    from scipy.ndimage import gaussian_filter,distance_transform_edt
    w=a>.35; i=distance_transform_edt(~w,return_distances=False,return_indices=True); q=rgb[tuple(i)]; s=np.stack([gaussian_filter(q[...,c],2.5) for c in range(3)],-1); return np.where(w[...,None],rgb,s)
if __name__=='__main__':
    m=Mesh.load(GEO+'/%s.npz'%sys.argv[1]); r=float(sys.argv[3]); q=photo(m,(-r,-r,r,r),(512,512)); Image.fromarray((np.hstack([srgb(q['rgb']*q['a'][...,None]),q['n']*.5+.5,np.repeat(q['a'][...,None],3,2)]).clip(0,1)*255).astype('u1')).save(sys.argv[2])
