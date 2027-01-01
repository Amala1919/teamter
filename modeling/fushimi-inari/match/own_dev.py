"""Develops the three pictures: own_dev.py <shot> <file.exr or .npy> <out.jpg>. Numbers of every picture (camera, film, noise) in match/own_grade.json; long side 1280"""
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../render']; import numpy as np; from PIL import Image; import own_grade as G
def shrink(a,size):
    """smaller in linear light; what is far too bright is held back first so that no dark rim appears beside it"""
    a=np.minimum(a,np.quantile(a,.995)*6).astype('f4'); return np.clip(np.stack([np.asarray(Image.fromarray(a[...,i]).resize(size,Image.HAMMING)) for i in range(3)],-1),0,None).astype(float)
def load(f):
    if f.endswith('.npy'): return np.load(f)
    import dev; return dev.load(f)
def picture(n,a,**o):
    q=json.load(open(H+'/own_grade.json'))[n]; h,w=a.shape[:2]; k=1280/max(h,w); a=shrink(a,(round(w*k),round(h*k))) if k<1 else a.astype(float); return G.camera(a,np.array(q['p']),**dict(q.get('k',{}),**o))
if __name__=='__main__':
    n,f,out=sys.argv[1:4]; y=picture(n,load(f)); Image.fromarray((y*255+.5).astype('u1')).save(out,quality=90,subsampling=2,optimize=True); print(out,y.shape)
