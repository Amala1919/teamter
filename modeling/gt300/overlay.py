"""overlay.py : draws the model's edges over each view of the drawing, at the drawing's own scale, and measures the match"""
import numpy as np, sys
from PIL import Image
from scipy import ndimage as nd
from view import load
from paths import V as OV, DRAWING
from ras import raster
IM=Image.open(DRAWING).convert('RGB'); K=3
BOX={'side':(62,418,832,684),'front':(890,166,1276,400),'rear':(890,450,1276,684),'top':(62,64,832,406)}
MAP={'side':lambda t:(454+t[...,1]/5.28,671-t[...,2]/5.55),'front':lambda t:(1083+t[...,0]/5.372,395-t[...,2]/5.156),'rear':lambda t:(1083-t[...,0]/5.376,671-t[...,2]/5.53),'top':lambda t:(454+t[...,1]/5.28,236+t[...,0]/5.915)}
DEP={'side':lambda t:t[...,0],'front':lambda t:-t[...,1],'rear':lambda t:t[...,1],'top':lambda t:t[...,2]}
def one(k,T,I,C):
    x0,y0,x1,y1=BOX[k]; w,h=(x1-x0)*K,(y1-y0)*K
    def P(t): u,v=MAP[k](t); return np.stack([(u-x0)*K,(v-y0)*K],-1)
    im,ti,_=raster(T,I,w,h,P,DEP[k]); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
    e=np.zeros((h,w),bool); e[:,1:]|=im[:,1:]!=im[:,:-1]; e[1:]|=im[1:]!=im[:-1]
    # creases inside one part
    nn=np.where((ti>=0)[...,None],n[ti],0)
    for ax in (0,1):
        d=(nn*np.roll(nn,1,ax)).sum(-1); m=(d<.8)&(ti>=0)&(np.roll(ti,1,ax)>=0); e|=m
    col=np.full((h,w,3),255.); m=ti>=0; col[m]=C[ti[m]]*(.55+.45*np.abs(n[ti[m]]@np.array([.3,-.45,.84])))[:,None]; return im,e,col
if __name__=='__main__':
    T,I,C=load(); vs=sys.argv[1].split(',') if len(sys.argv)>1 else list(BOX)
    for k in vs:
        im,e,col=one(k,T,I,C); x0,y0,x1,y1=BOX[k]; h,w=im.shape; g=np.asarray(IM.crop(BOX[k]).resize((w,h),Image.LANCZOS)).astype(float)
        E=nd.binary_dilation(e); o=255-(255-g)*.8; o[E]=o[E]*.15+np.array([235,0,200])*.85; Image.fromarray(o.clip(0,255).astype(np.uint8)).save(OV+'ov_%s.png'%k)
        s=col.copy(); s[E]*=.3; Image.fromarray(np.concatenate([g,s],0).clip(0,255).astype(np.uint8)).save(OV+'cmp_%s.png'%k)
        # silhouette match: the drawing's car is what paper cannot be reached into from the border (ground line, dashed guides and antenna taken off)
        gy={'side':670,'front':394,'rear':670}.get(k); lum=g.mean(-1); lum[g.max(-1)-g.min(-1)>45]=0
        if gy: lum[int((gy-y0-1.2)*K):]=255
        paper=lum>(238 if k=='top' else 226); lab,_=nd.label(paper); edge=np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]); d=~np.isin(lab,edge[edge>0]); r=int(1.6*K); st=np.hypot(*np.mgrid[-r:r+1,-r:r+1])<=r
        d=nd.binary_opening(d,st); lab,_=nd.label(d); L=np.bincount(lab.ravel()); L[0]=0; d=np.isin(lab,np.where(L>.004*L.sum())[0]); m=im>0
        if gy: m=m.copy(); m[int((gy-y0-1.2)*K):]=False
        m2=nd.binary_opening(m,st); iou=(d&m2).sum()/(d|m2).sum(); Image.fromarray(np.stack([255*d,255*m2,0*d],-1).astype(np.uint8)).save(OV+'sil_%s.png'%k)
        eo=m2^nd.binary_erosion(m2); do=d^nd.binary_erosion(d); dt=nd.distance_transform_edt(~do)[eo]/K
        line=g.mean(-1)<75; line&=nd.binary_dilation(m,iterations=8); q=nd.distance_transform_edt(~e)[line]/K
        print('%-5s outline overlap %.3f, outline gap median %.1f, mean %.1f mm, 90%% within %.0f mm; dark drawn pixels within 8/16 mm of a model edge: %.2f %.2f'%(k,iou,np.median(dt)*5.4,dt.mean()*5.4,np.percentile(dt,90)*5.4,(q*5.4<8).mean(),(q*5.4<16).mean()))
