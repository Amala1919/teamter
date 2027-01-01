"""The sky behind the fox, painted by rule: a summer blue that pales towards the left and the horizon, two heaps of cumulus, a veil. Written as light (the camera curve of kitsune.py turned back) -> tex/qf_sky.exr. python3 kitsune_sky.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from fi import *; import kitsune as K; from scipy.ndimage import gaussian_filter,map_coordinates
W,H=K.W,K.H; R=np.random.default_rng(20100815); X,Y=np.meshgrid(np.arange(W)+.5,np.arange(H)+.5)
def fbm(s0,oct=6,gain=.55,seed=0):
    r=np.random.default_rng(seed); o=np.zeros((H,W)); a=1.
    for i in range(oct): s=max(s0/2**i,.8); n=gaussian_filter(r.normal(0,1,(H//2+40,W//2+40)),s/2,mode='wrap'); n/=n.std(); o+=a*map_coordinates(n,[Y/2+10,X/2+10],order=1); a*=gain
    return o/np.sqrt(sum(gain**(2*i) for i in range(oct)))
def warp(a,d,s,seed): u,v=fbm(s,4,.5,seed)*d,fbm(s,4,.5,seed+1)*d; return map_coordinates(a,[np.clip(Y-.5+v,0,H-1),np.clip(X-.5+u,0,W-1)],order=1,mode='nearest')
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def heap(C,seed,rough=.30,s0=46):
    """heap cloud from overlapping balls (x, y, radius): returns cover and light"""
    d=np.full((H,W),-9.); nz=np.zeros((H,W)); hi=np.full((H,W),-1.)
    for cx,cy,r in C: q=1-np.hypot(X-cx,(Y-cy)*1.05)/r; e=np.sqrt(np.clip(1-((X-cx)**2+(Y-cy)**2)/r**2,0,1)); l=((X-cx)*.35-(Y-cy)*.8)/r*.55+e*.5; hi=np.where(q>d,l,hi); d=np.maximum(d,q)
    n=fbm(s0,6,.62,seed); b=np.abs(fbm(s0*.7,5,.6,seed+5)); d=warp(d,9,30,seed+9)+rough*(.55*n-.45*b+.18); return sst(-.05,.22,d),gaussian_filter(hi,10)+.20*n
pts=np.array([(275,85,99,138,191),(1175,125,98,136,188),(700,60,98,137,190),(325,550,122,164,214),(150,650,133,173,220),(265,790,143,182,225),(560,800,136,176,218),(1210,700,111,153,202),(1215,985,128,168,209),(1180,420,103,144,194),(40,300,108,149,201),(30,1100,172,202,233),(600,1050,152,189,226)],float)
def blue():
    x,y=pts[:,0]/W,pts[:,1]/H; B=lambda x,y:np.stack([np.ones_like(x),y,y*y,x*y,x*y*y,x],-1); c=np.linalg.lstsq(np.r_[B(x,y),np.eye(6)*A(0,.01,.03,.03,.05,.05)],np.r_[pts[:,2:],np.zeros((6,3))],rcond=None)[0]; return B(X/W,Y/H)@c/255
def paint():
    c=blue(); c=c*(1+.004*fbm(220,3,.5,77))[...,None]
    def lay(c,a,col): return c*(1-a[...,None])+np.asarray(col)*a[...,None]
    n1=fbm(70,6,.55,11); n2=warp(fbm(38,6,.58,12),22,90,13)      # veils: soft, drawn out to the right and down
    u=(X-370)*.93+(Y-880)*.36; v=-(X-370)*.36+(Y-880)*.93; band=np.exp(-((v-10)/(30+.11*np.clip(u,0,400)))**2)*sst(-60,140,u)*sst(560,260,u); c=lay(c,np.clip(band*(.50+.20*n2+.10*n1),0,.72),(.84,.895,.955))
    for cx,cy,sx,sy,k,s in ((140,850,75,28,.34,21),(30,930,90,50,.36,22),(40,1040,110,42,.55,23),(250,985,120,26,.16,24),(560,1075,120,60,.30,25)): c=lay(c,np.clip(np.exp(-((X-cx)/sx)**2-((Y-cy)/sy)**2)*(k+.16*fbm(30,5,.6,s)),0,.7),(.85,.90,.955))
    for C,seed in (([(-25,705,62),(22,712,42),(44,716,24),(-10,770,70),(38,775,38),(58,784,20),(10,820,46),(-20,845,40),(25,690,24)],31),([(440,1120,50),(480,1108,52),(520,1100,50),(560,1092,52),(600,1086,50),(640,1090,60),(500,1150,70),(590,1140,80),(470,1075,20),(548,1056,24),(590,1050,26)],32)):
        a,l=heap(C,seed); g=np.clip(.55+.45*l,0,1)[...,None]; c=lay(c,a*.97,A(.765,.825,.905)*(1-g)+A(.935,.945,.965)*g)
    return np.clip(c,0,1)
if __name__=='__main__':
    c=paint(); from PIL import Image; Image.fromarray((c*255+.5).astype('u1')).save(TEX+'/qf_sky_look.png'); L_=K.undo(c); np.save(TEX+'/qf_sky.npy',L_.astype('f4'))
    sys.path.insert(0,HERE+'/render'); from seat import seat; seat(.8,'fox sky'); import bpy; im=bpy.data.images.new('s',W,H,float_buffer=True,alpha=False); im.pixels.foreach_set(np.concatenate([L_,np.ones((H,W,1))],2)[::-1].astype('f4').ravel()); im.filepath_raw=TEX+'/qf_sky.exr'; im.file_format='OPEN_EXR'; im.save(); print('sky',L_.min().round(3),L_.max().round(3))
