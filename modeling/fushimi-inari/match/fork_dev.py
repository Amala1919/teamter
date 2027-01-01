"""Develops the picture `q_fork` with the plain camera of grade.py, without Blender: fork_dev.py <folder> [blur= sharp= noise= ...] -> q_fork.jpg, q_fork_pair.jpg"""
import sys,os,struct,zlib,json,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from grade import *
def exr(f):
    """scan line EXR as Blender writes it (half or float, ZIP or none)"""
    b=open(f,'rb').read(); i=8; at={}
    def s():
        nonlocal i; j=b.index(0,i); r=b[i:j].decode(); i=j+1; return r
    while b[i]: n=s(); t=s(); l=struct.unpack_from('<i',b,i)[0]; i+=4; at[n]=(t,b[i:i+l]); i+=l
    i+=1; x0,y0,x1,y1=struct.unpack('<4i',at['dataWindow'][1]); w,h=x1-x0+1,y1-y0+1; c=at['channels'][1]; j=0; ch=[]
    while c[j]: k=c.index(0,j); ch.append((c[j:k].decode(),struct.unpack_from('<i',c,k+1)[0])); j=k+17
    comp=at['compression'][1][0]; lines={0:1,2:1,3:16}[comp]; n=(h+lines-1)//lines; off=struct.unpack_from('<%dQ'%n,b,i); sz=[2 if t==1 else 4 for _,t in ch]; row=sum(sz)*w; out=np.zeros((h,w,3),'f4')
    for o in off:
        y,l=struct.unpack_from('<ii',b,o); d=b[o+8:o+8+l]; m=min(lines,h-(y-y0))
        if comp and l<row*m: a=np.frombuffer(zlib.decompress(d),'u1').astype('i4'); a[1:]-=128; a=(np.cumsum(a)&255).astype('u1'); q=np.empty_like(a); k=(len(a)+1)//2; q[0::2]=a[:k]; q[1::2]=a[k:]; d=q.tobytes()
        p=0
        for r in range(m):
            for (nm,t),z in zip(ch,sz):
                v=np.frombuffer(d,'<f2' if t==1 else '<f4',w,p); p+=z*w; k='RGB'.find(nm.split('.')[-1])
                if k>=0: out[y-y0+r,:,k]=v
    return out.astype('f8')
def lift(a,k,r=.045):
    """what the photographer did to the shadows: dark regions opened by k stops per stop, edges kept (guided by the light itself)"""
    from scipy.ndimage import uniform_filter as uf
    l=np.log2(np.maximum(a@LW,1e-6)); n=int(a.shape[1]*r)|1; m=uf(l,n); v=uf(l*l,n)-m*m; g=v/(v+.35); b=uf(g,n)*l+uf(m*(1-g),n); ref=np.quantile(b,.80); return a*2.**(k*(ref-b))[...,None]
def clarity(y,k,s):
    """middle-sized contrast, as such a photograph has been given in its developing"""
    from scipy.ndimage import gaussian_filter as gf
    l=y@LW; h=l-gf(l,s); return np.clip(y+(np.clip(h,-.25,.25)*k*(1-np.abs(2*l-1)**3))[...,None],0,1)
if __name__=='__main__':
    f=sys.argv[1]; k={x.split('=')[0]:float(x.split('=')[1]) for x in sys.argv[2:] if '=' in x}; a=np.load(f+'/q_fork.npz')['a'].astype('f8') if os.path.exists(f+'/q_fork.npz') else exr(f+'/q_fork.exr'); h,w=a.shape[:2]; ph=photo(os.path.join(H,'../../work/fushimi-inari/refs/torii/07_double_path.jpg'),(w,h)); cl=k.pop('clarity',.35); best=None
    for q in ([k.pop('lift')] if 'lift' in k else (0.,.15,.3,.45,.6)):      # how far the shadows were opened is part of the fit
        b=lift(a,q) if q else a; p=fit(b,ph,n=128); d_=np.abs(small(enc(film(b,p)),128)-small(ph,128)).mean(); print('  lift %.2f difference %.4f'%(q,d_)); best=(d_,q,p) if best is None or d_<best[0] else best
    d_,q,p=best; y=clarity(camera(lift(a,q) if q else a,p,**k),cl,9*w/1280); write(y,f+'/q_fork.jpg'); json.dump(dict(lift=q,film=p.tolist(),clarity=cl),open(f+'/q_fork.json','w')); pair=np.ones((h,w*2+8,3)); pair[:,:w]=ph; pair[:,w+8:]=y; write(pair,f+'/q_fork_pair.jpg',92); print('lift %.2f, difference of the small pictures %.4f'%(q,np.abs(small(y)-small(ph)).mean()))
