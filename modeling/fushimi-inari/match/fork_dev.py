"""Develops the picture `q_fork` with the plain camera of grade.py, without Blender: fork_dev.py <folder> [blur= sharp= noise= ...] -> q_fork.jpg, q_fork_pair.jpg"""
import sys,os,struct,zlib,json,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from grade import *
def exr(f,layer=None):
    """scan line EXR as Blender writes it (half or float, ZIP or none), one or several parts; layer = the part or channel group wanted"""
    b=open(f,'rb').read(); i=8; multi=bool(b[5]&0x10); P=[]
    def s():
        nonlocal i; j=b.index(0,i); r=b[i:j].decode('latin1'); i=j+1; return r
    while True:
        at={}
        while b[i]: n=s(); t=s(); l=struct.unpack_from('<i',b,i)[0]; i+=4; at[n]=b[i:i+l]; i+=l
        i+=1; P.append(at)
        if not multi or b[i]==0: break
    i+=multi; T=[]
    for at in P:
        x0,y0,x1,y1=struct.unpack('<4i',at['dataWindow']); h=y1-y0+1; L={0:1,2:1,3:16}[at['compression'][0]]; n=(h+L-1)//L; T.append(struct.unpack_from('<%dQ'%n,b,i)); i+=8*n
    for at,off in zip(P,T):
        x0,y0,x1,y1=struct.unpack('<4i',at['dataWindow']); w,h=x1-x0+1,y1-y0+1; c=at['channels']; j=0; ch=[]
        while c[j]: k=c.index(0,j); ch.append((c[j:k].decode(),struct.unpack_from('<i',c,k+1)[0])); j=k+17
        if layer is not None and not any(layer in q for q,_ in ch): continue
        comp=at['compression'][0]; lines={0:1,2:1,3:16}[comp]; sz=[2 if t==1 else 4 for _,t in ch]; row=sum(sz)*w; out=np.zeros((h,w,3),'f4')
        for o in off:
            o+=4*multi; y,l=struct.unpack_from('<ii',b,o); d=b[o+8:o+8+l]; m=min(lines,h-(y-y0))
            if comp and l<row*m: a=np.frombuffer(zlib.decompress(d),'u1').astype('i4'); a[1:]-=128; a=(np.cumsum(a)&255).astype('u1'); q=np.empty_like(a); k=(len(a)+1)//2; q[0::2]=a[:k]; q[1::2]=a[k:]; d=q.tobytes()
            p=0
            for r in range(m):
                for (nm,t),z in zip(ch,sz):
                    v=np.frombuffer(d,'<f2' if t==1 else '<f4',w,p); p+=z*w; k=(0 if nm.split('.')[-1] in 'ZV' else 'RGB'.find(nm.split('.')[-1])) if layer is None or layer in nm else -1
                    if k>=0: out[y-y0+r,:,k]=v
        return out.astype('f8')
    raise ValueError('no such layer: %s'%layer)
def lift(a,k,r=.045):
    """what the photographer did to the shadows: dark regions opened by k stops per stop, edges kept (guided by the light itself)"""
    from scipy.ndimage import uniform_filter as uf
    l=np.log2(np.maximum(a@LW,1e-6)); n=int(a.shape[1]*r)|1; m=uf(l,n); v=uf(l*l,n)-m*m; g=v/(v+.35); b=uf(g,n)*l+uf(m*(1-g),n); ref=np.quantile(b,.80); return a*2.**(k*(ref-b))[...,None]
HAZE=[.42,.50]      # strength far away, brightness
def mixed(f,g=.6):
    """the filter against noise also rubs out leaves and the grain of stone: a part g of the unfiltered picture comes back, without its stray sparks"""
    from scipy.ndimage import median_filter
    z=np.load(f); a=z['a'].astype('f8')
    if 'raw' not in z.files or not g: return a
    r=z['raw'].astype('f8'); l=r@LW; m=median_filter(l,5); hot=(l>1.7*m+.06*np.median(l))&(l>1.5*(a@LW)); r=np.where(hot[...,None],a,r); from scipy.ndimage import gaussian_filter as gf
    q=np.stack([gf(a[...,i],6*a.shape[1]/1280) for i in range(3)],-1); leaf=np.clip((q[...,1]/np.maximum(q[...,0],1e-4)-.93)/.12,0,1)*np.clip((q[...,1]/np.maximum(q[...,2],1e-4)-1.22)/.20,0,1); G=(g*gf(leaf,3))[...,None]; a=a*(1-G)+r*G
    if 'mist' in z.files:      # damp morning air: what stands further back in the wood loses contrast and colour
        d=24.+50.*np.clip(z['mist'].astype('f8'),0,1); m=np.clip((d-36.)/30.,0,1)**1.1; y=np.arange(a.shape[0])[:,None]/a.shape[0]; m=m*np.clip((.135-y)/.02,0,1)*HAZE[0]; a=a*(1-m[...,None])+m[...,None]*float(z['seen'])*HAZE[1]*np.array([.93,1.,.95])
    return a      # only in leaves: paint and stone are smooth
def clarity(y,k,s):
    """middle-sized contrast, as such a photograph has been given in its developing"""
    from scipy.ndimage import gaussian_filter as gf
    l=y@LW; h=l-gf(l,s); return np.clip(y+(np.clip(h,-.25,.25)*k*(1-np.abs(2*l-1)**3))[...,None],0,1)
AREAS=dict(tie_l=(200,176,540,194),tie_r=(770,178,1100,188),row_l=(185,300,300,420),far_l=(400,300,500,360),row_r=(740,330,820,430),far_r=(870,320,940,370),post_l=(133,300,160,480),post_r=(1126,300,1155,500),way_l=(350,520,480,640),way_r=(830,520,960,640),slab=(440,760,640,810),front=(250,800,1000,850),col_l=(30,200,105,600),col_r=(1180,200,1250,600),wood=(300,10,1100,60),black=(145,560,162,640))
def by_region(a,p,ph):
    """last step of the fit: exposure, balance, contrast and colour so that the means of large surfaces agree (composition is the same, so they can be compared one by one)"""
    k=a.shape[1]/1280; cut=lambda i:[i[int(y0*k):int(y1*k),int(x0*k):int(x1*k)].reshape(-1,3) for x0,y0,x1,y1 in AREAS.values()]; A_=[q[::max(1,len(q)//1500)] for q in cut(a)]; T=np.array([q.mean(0) for q in cut(ph)]); w=np.array([.5 if n in('wood','far_r','far_l') else 1. for n in AREAS])[:,None]; S=np.array([.3,.2,.2,.15,.01,.12,.03,.002])
    M=lambda u:np.array([enc(film(q,p+u*S)).mean(0) for q in A_])
    def f(u):
        v=p+u*S
        if v[3]<.9 or not -.01<=v[4]<.1 or not 0<=v[6]<.2 or v[7]<0: return 9.
        return float((np.sqrt((M(u)-T)**2+4e-4)*w).mean()+.0012*(u**2).sum())
    r=minimize(f,np.zeros(8),method='Nelder-Mead',options=dict(maxiter=900,adaptive=True)); print('by region: mean error %.4f -> %.4f'%(np.abs(M(np.zeros(8))-T).mean(),np.abs(M(r.x)-T).mean()),np.round(p+r.x*S,3).tolist()); print({n:((m-t)*255).round().astype(int).tolist() for n,m,t in zip(AREAS,M(r.x),T)}); return p+r.x*S
if __name__=='__main__':
    f=sys.argv[1]; k={x.split('=')[0]:float(x.split('=')[1]) for x in sys.argv[2:] if '=' in x}; a=mixed(f+'/q_fork.npz',k.pop('grain',.42)) if os.path.exists(f+'/q_fork.npz') else exr(f+'/q_fork.exr'); h,w=a.shape[:2]; ph=photo(os.path.join(H,'../../work/fushimi-inari/refs/torii/07_double_path.jpg'),(w,h)); cl=k.pop('clarity',.45); k={**dict(blur=.3,sharp=1.0,noise=.006),**k};      # fine detail measured against the photograph
    best=None
    for q in ([k.pop('lift')] if 'lift' in k else (0.,.15,.3,.45,.6)):      # how far the shadows were opened is part of the fit
        b=lift(a,q) if q else a; p=fit(b,ph,n=128); d_=np.abs(small(enc(film(b,p)),128)-small(ph,128)).mean(); print('  lift %.2f difference %.4f'%(q,d_)); best=(d_,q,p) if best is None or d_<best[0] else best
    d_,q,p=best; p=by_region(lift(a,q) if q else a,np.array(p),ph) if k.pop('region',1) else np.array(p); y=clarity(camera(lift(a,q) if q else a,p,**k),cl,9*w/1280); write(y,f+'/q_fork.jpg'); json.dump(dict(lift=q,film=p.tolist(),clarity=cl),open(f+'/q_fork.json','w')); pair=np.ones((h,w*2+8,3)); pair[:,:w]=ph; pair[:,w+8:]=y; write(pair,f+'/q_fork_pair.jpg',92); print('lift %.2f, difference of the small pictures %.4f'%(q,np.abs(small(y)-small(ph)).mean()))
