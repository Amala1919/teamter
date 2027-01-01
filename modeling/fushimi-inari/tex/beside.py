"""Develops a test picture like a camera does and lays it beside the photograph: beside.py <npy without ending> <out.jpg> [box=..] [ev=auto] [agx=0] [zoom=1]"""
import sys,os,numpy as np; from PIL import Image
srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055); lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def curve(x,n=1.25,w=1.06,mid=.18):
    """what a camera does with light: soft toe, straight middle, shoulder; one curve for every channel"""
    k=mid**n*(w/mid-1); x=np.maximum(x,0)**n; return np.minimum(w*x/(x+k),1)
def photo(box=None,name='10_lantern_fp'):
    p=Image.open(os.path.dirname(os.path.abspath(__file__))+'/../../work/fushimi-inari/refs/torii/%s.jpg'%name).convert('RGB'); return p.crop(tuple(map(int,box))) if box else p
def develop(a,box,W0=1280,floor=(520,760,690,845),ref=(102,100,110),post=(1200,600,1260,760),pref=(213,98,41),ev=None,wb=None):
    h,w=a.shape[:2]; b=box or (0,0,1280,853); s=w/(b[2]-b[0]); cut=lambda r:a[max(int((r[1]-b[1])*s),0):int((r[3]-b[1])*s),max(int((r[0]-b[0])*s),0):int((r[2]-b[0])*s)].reshape(-1,3)
    inv=lambda y:(lambda g:np.interp(y,curve(g),g))(np.geomspace(1e-5,60,4000)); 
    if wb is None: f=cut(floor).mean(0); t=inv(lin(np.array(ref)/255.)); wb=t/f; wb/=wb[1]
    a=a*wb
    if ev is None:      # as bright as the photo: middle value of everything orange
        p=lin(np.asarray(photo(box)).astype(float)/255); m=(p[...,1]<.45*p[...,0])&(p[...,1]>.08*p[...,0])&(p[...,0]>.03); q=(a[...,1]<.5*a[...,0])&(a[...,1]>.08*a[...,0])&(a[...,0]>.06*np.quantile(a[...,0],.9)); ev=inv(np.median(p[m][:,0]))/np.median(a[q][:,0])
    return srgb(curve(a*ev)),wb,ev
if __name__=='__main__':
    o=dict(x.split('=') for x in sys.argv[3:]); box=tuple(map(float,o['box'].split(','))) if 'box' in o else None; a=np.load(sys.argv[1]+'.npy').astype(float); f=sys.argv[1]+'.wb'; q=dict(zip(('wb','ev'),np.load(o['use']+'.wbev.npy',allow_pickle=True))) if 'use' in o else {}
    d,wb,ev=develop(a,box,**q); np.save(sys.argv[1]+'.wbev.npy',np.array([wb,ev],dtype=object),allow_pickle=True); print('white balance',np.round(wb,3),'gain %.3f'%ev)
    im=Image.fromarray((d.clip(0,1)*255+.5).astype('u1')); p=photo(box); z=float(o.get('zoom',1)); im=im.resize((int(p.size[0]*z),int(p.size[1]*z)),Image.LANCZOS); p=p.resize(im.size,Image.LANCZOS); v=o.get('v'); W=Image.new('RGB',(im.size[0],im.size[1]*2+6) if v else (im.size[0]*2+6,im.size[1])); W.paste(im,(0,0)); W.paste(p,(0,im.size[1]+6) if v else (im.size[0]+6,0)); W.save(sys.argv[2],quality=94)
    if not box:
        import colorsys; A=np.asarray(photo()).astype(float); B=np.asarray(im.resize((1280,853))).astype(float)
        for n,x0,y0,x1,y1 in (('post R1',1200,600,1260,760),('post R2',1110,620,1150,740),('post R3',1030,560,1070,700),('post R4',975,540,1000,680),('post L1',5,480,80,560),('post L2',100,300,135,800),('far left',545,300,560,480),('beam 1',300,5,1100,35),('beam 3',500,90,950,125),('beam 5',450,193,850,207),('floor near',520,760,690,845),('floor mid',600,600,690,650),('floor far',680,540,760,560),('foot',1030,760,1080,840)):
            r=[]
            for M in (B,A): m=np.median(M[y0:y1,x0:x1].reshape(-1,3),0); h_,s_,_=colorsys.rgb_to_hsv(*(m/255)); r.append('%3d %3d %3d hue %3.0f sat %.2f'%(*m,h_*360,s_))
            print('%-11s ours %s | photo %s'%(n,*r))
