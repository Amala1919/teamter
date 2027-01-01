"""The sky behind the fox, painted by rule: a summer blue that pales towards the left and the horizon, two heaps of cumulus, a veil. Written as light (the camera curve of kitsune.py turned back) -> tex/qf_sky.npy. python3 kitsune_sky.py"""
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
    n=fbm(s0,6,.62,seed); b=np.abs(fbm(s0*.7,5,.6,seed+5)); d=warp(d,9,30,seed+9)+rough*(.55*n-.45*b+.18); return gaussian_filter(sst(-.16,.50,d)**1.2,3.),gaussian_filter(hi,10)+.20*n
pts=np.array([(275,85,99,138,191),(1175,125,98,136,188),(700,60,98,137,190),(325,550,122,164,214),(150,650,133,173,220),(265,790,143,182,225),(560,800,136,176,218),(1210,700,111,153,202),(1215,985,128,168,209),(1180,420,103,144,194),(40,300,108,149,201),(30,1100,172,202,233),(600,1050,152,189,226)],float)
def blue():
    x,y=pts[:,0]/W,pts[:,1]/H; B=lambda x,y:np.stack([np.ones_like(x),y,y*y,x*y,x*y*y,x],-1); c=np.linalg.lstsq(np.r_[B(x,y),np.eye(6)*A(0,.01,.03,.03,.05,.05)],np.r_[pts[:,2:],np.zeros((6,3))],rcond=None)[0]; return B(X/W,Y/H)@c/255
def paint():
    c=blue(); c=c*(1+.004*fbm(220,3,.5,77))[...,None]
    def lay(c,a,col): return c*(1-a[...,None])+np.asarray(col)*a[...,None]
    def patch(P,soft,grow,seed,rough=.5):
        """cover of a cloud drawn as an outline (pixels), its edge soft and frayed"""
        from PIL import Image,ImageDraw; from scipy.ndimage import distance_transform_edt as E; im=Image.new('1',(W//2,H//2)); ImageDraw.Draw(im).polygon([(a/2,b/2) for a,b in P],fill=1); a=np.array(im); d=(E(a)-E(~a))*2.; d=map_coordinates(d,[np.clip(Y/2,0,H//2-1),np.clip(X/2,0,W//2-1)],order=1); d=warp(d,soft*.55,soft*2.2,seed); return sst(-soft,soft,d+grow+soft*rough*fbm(soft*1.6,5,.6,seed+3))
    v1=warp(fbm(44,6,.58,12),26,90,13); hz=np.clip((Y-820)/260,0,1)*np.clip((760-X)/500,0,1)
    c=lay(c,gaussian_filter(patch([(300,842),(420,852),(500,874),(575,902),(650,934),(760,968),(760,1046),(640,1040),(570,1018),(500,984),(430,962),(330,948),(250,915)],30,-2,61,.25)*np.interp(X,[250,420,560,700],[.20,.45,.60,.64])*(1+.16*v1),5),(.84,.89,.95))      # long streak that comes from behind the fox
    c=lay(c,gaussian_filter(patch([(78,828),(140,824),(195,850),(214,884),(160,893),(100,862)],22,-2,63)*.46*(1+.25*v1),4),(.84,.89,.95))
    c=lay(c,gaussian_filter(patch([(-60,880),(40,878),(70,925),(30,970),(-60,975)],30,0,65)*.24+patch([(-60,985),(90,975),(185,1012),(150,1050),(-60,1075)],30,0,66)*.34+hz*.10*(1+v1),6),(.84,.89,.95))
    for P,soft,seed,top in (([(-60,660),(0,668),(26,690),(46,700),(66,726),(72,752),(76,790),(62,822),(40,838),(6,858),(-60,866)],15,71,690),([(430,1090),(452,1060),(486,1052),(520,1052),(548,1044),(590,1036),(640,1030),(640,1210),(470,1210),(440,1140)],15,72,1050)):
        a=patch(P,soft,1,seed,.66); q=fbm(26,6,.62,seed+5); g=np.clip(.74-.0023*(Y-top)+.34*q-.16*np.abs(fbm(13,5,.6,seed+6)),0,1)[...,None]; c=lay(c,gaussian_filter(a*(.90+.10*np.clip(1+.8*q,0,1)),1.5)*.97,A(.775,.835,.915)*(1-g)+A(.915,.932,.960)*g)
    return np.clip(c,0,1)
if __name__=='__main__':
    c=paint(); from PIL import Image; Image.fromarray((c*255+.5).astype('u1')).save(TEX+'/qf_sky_look.png'); L_=K.undo(c); np.save(TEX+'/qf_sky.npy',L_.astype('f4'))
    print('sky',L_.min().round(3),L_.max().round(3))
