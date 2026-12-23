import numpy as np, sys
import master as M
from master import *
from PIL import Image
from paths import V as OV
def pic(mode):
    setmode(mode); ys=np.linspace(430,1850,150) if mode=='rear' else np.linspace(-1960,-700,150)
    s=on_side(ys[None],np.linspace(790,250,70)[:,None]); xs=np.linspace(0,930,90); t=on_top(xs[:,None],ys[None])
    o=[]
    for P in (s,t):
        n=normal(P); L=np.array([.35,-.4,.85]); L/=np.linalg.norm(L); sh=.35+.65*np.clip(n@L,0,1); z=np.sin(26*(n@np.array([.5,.3,.8])))>0
        a=np.where(np.isnan(P[...,0]),1,sh); b=np.where(np.isnan(P[...,0]),1,np.where(z,.85,.35)); o.append(np.concatenate([a,b],1))
    return np.concatenate(o,0)
if __name__=='__main__':
    m=sys.argv[1]; R=[]
    T=M.TR if m=='rear' else M.TF
    for sg,reg in eval(sys.argv[2]):
        M.SG=np.array(sg,float); M._w.clear(); setmode(m)
        r=body0(*T.T,m); M._w[m]=np.linalg.solve(M._K(T,T)+reg*np.eye(len(T)),r); res=f(*T.T); print(sg,reg,'resid',np.round(res).astype(int)); R.append(pic(m))
    Image.fromarray((np.concatenate(R,0)*255).clip(0,255).astype(np.uint8)).resize((1200,160*4*len(R))).save(OV+'iso.png')
