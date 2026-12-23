import numpy as np, trimesh, sys, re, os
from PIL import Image
import asm; from ras import raster
from paths import S as STL, V as OV
def load(only=None,skip=()):
    T=[];C=[];I=[];N=[]; c={}
    for k,(i,p,m,o) in enumerate(asm.uses()):
        if only and p not in only or p in skip: continue
        f=STL+'%s.stl'%p
        if not os.path.exists(f): continue
        if p not in c: c[p]=(trimesh.load(f).triangles,re.search(r'color "(#\w+)"',open(asm.P+p+'.part.txt').read())[1])
        t,h=c[p]; t=t*[-1,1,1] if m else t; t=t+np.array(o); T.append(t); I.append(np.full(len(t),k+1)); C.append(np.tile([int(h[a:a+2],16) for a in (1,3,5)],(len(t),1)))
        N.append(i)
    return np.concatenate(T),np.concatenate(I),np.concatenate(C)
def shot(T,I,C,az,el,name,W_=1500,H_=850,c=(0,0,520),span=4300,ss=1):
    a,e=np.radians(az),np.radians(el); d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]); r=np.cross([0,0,1.],d); r=r/np.linalg.norm(r) if np.linalg.norm(r)>1e-6 else np.array([1.,0,0]); u=np.cross(d,r); s=W_/span
    P=lambda t: np.stack([W_/2+((t-c)@r)*s,H_/2-((t-c)@u)*s],-1); im,ti,_=raster(T,I,W_,H_,P,lambda t:t@d)
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; n*=np.where((n@d)<0,-1,1)[:,None]
    L=np.array([.35,-.4,.85]); L/=np.linalg.norm(L); sh=.42+.5*np.clip(n@L,0,1)+.18*np.clip(n@d,0,1)
    o=np.full((H_,W_,3),255.); m=ti>=0; o[m]=(C[ti[m]]*sh[ti[m]][:,None]).clip(0,255); 
    e=np.zeros((H_,W_),bool); e[:,1:]|=im[:,1:]!=im[:,:-1]; e[1:]|=im[1:]!=im[:-1]; o[e]*=.35
    Image.fromarray(o.astype(np.uint8)).save(OV+'%s.png'%name)
if __name__=='__main__':
    a=sys.argv[1:]; only=a[0].split(',') if a and a[0]!='all' else None; T,I,C=load(only)
    V={'f34':(35,18),'r34':(145,20),'side':(90,0),'front':(0,0),'rear':(180,0),'top':(0,89.9),'f34r':(-35,18)}
    for v in (a[1].split(',') if len(a)>1 else ['f34']):
        kw=eval('dict(%s)'%a[2]) if len(a)>2 else {}; az,el=V[v] if v in V else map(float,v.split(':')); shot(T,I,C,az,el,'v_'+v.replace(':','_'),**kw)
