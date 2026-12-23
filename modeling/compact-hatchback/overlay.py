import numpy as np, sys
from PIL import Image, ImageFilter
from scipy import ndimage as nd
from paths import V, DRAWING
IM=Image.open(DRAWING).convert('L')
O={'side':(150,45),'front':(85,320),'rear':(415,320),'top':(150,610)}; SZ={'side':(2160,1020),'front':(1280,1060),'rear':(1280,1060),'top':(2160,1200)}
def edges(k):
    a=np.asarray(Image.open(V+'%s.png'%k).convert('RGB')).astype(int)
    if k=='side': 
        w,h=SZ[k]; im=Image.open(V+'side.png').convert('RGB').transform((w,h),Image.AFFINE,(1,0,0,0.005,1,-0.005*325),Image.NEAREST); a=np.asarray(im).astype(int)
    e=np.zeros(a.shape[:2],bool)
    for ax in (0,1):
        d=np.diff(a,axis=ax); m=(d[...,0]!=0)|(np.abs(d[...,1:]).max(-1)>26)
        s=[slice(None)]*2; s[ax]=slice(0,-1); e[tuple(s)]|=m
    return e,a[...,0]>0
if __name__=='__main__':
    for k in O:
        ox,oy=O[k]; w,h=SZ[k]; w_=min(w,(801-ox)*4) ; g=np.asarray(IM.resize((w,h),Image.LANCZOS,box=(ox,oy,ox+w/4,oy+h/4)) if ox+w/4<=801 and oy+h/4<=1000 else IM.crop((ox,oy,ox+w//4,oy+h//4)).resize((w,h),Image.LANCZOS)).astype(float)
        e,sil=edges(k); o=np.stack([g,g,g],-1); o=255-(255-o)*.85; E=nd.binary_dilation(e,iterations=1); o[E]=o[E]*.25+np.array([235,20,30])*.75
        Image.fromarray(o.clip(0,255).astype(np.uint8)).save(V+'ov_%s.png'%k)
        # distance from dark drawing lines to nearest model edge
        dark=(g<110); dt=nd.distance_transform_edt(~e); v=dt[dark]; print(k,'dark line px within 3/6/10 px: %.2f %.2f %.2f'%tuple((v<=t).mean() for t in (3,6,10)))
