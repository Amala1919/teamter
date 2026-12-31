"""Light of the morning over the whole model, worked out from the heights alone (no renderer, some seconds) -> light/field.png + field.json, light/field.npz
Cells of 5 m, row 0 = north. One world-space picture serves terrain, road, trees and props:
 r = metres above the ground up to which the MOUNTAINS take the sun away, g = the same for mountains and TREES together (soft: leaves let a part through), both ((v/255)^2*160 m)
 b = share of the sky seen from the ground (v/255), a = height of the trees ((v/255)^2*40 m)"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import paths; from core import *; from PIL import Image; from scipy.ndimage import shift,gaussian_filter,maximum_filter,zoom
LT=OUT+'/../light'; os.makedirs(LT,exist_ok=True); sky=json.load(open(OUT+'/../tex/sky.json'))['sun']; D=np.array(sky['dir']); az=D[:2]/np.hypot(*D[:2]); tan=D[2]/np.hypot(*D[:2])
G=np.load(OUT+'/ground.npz'); x0,y0,st=float(G['x0']),float(G['y0']),float(G['step']); z=G['z'].astype('f4'); H,W=z.shape; F=np.load(OUT+'/forest.npz')
# ---- trees as a height picture
top=np.array([10.5,10.5,16,14,13.5,18,19,12,1.6]); dens=np.array([.8,.75,.8,.8,.6,.5,.95,.2,.5]); p=F['pos']; k=F['kind']; h=top[k]*F['scale']; r=np.clip(h*.27,.8,5.); can=np.zeros_like(z); cov=np.zeros_like(z); ix=(p[:,0]-x0)/st; iy=(p[:,1]-y0)/st
for dy in range(-2,3):
    for dx in range(-2,3):
        i=(ix.round()+dx).astype(int); j=(iy.round()+dy).astype(int); q=np.hypot((i-ix)*st,(j-iy)*st)/r; m=(q<1)&(i>=0)&(j>=0)&(i<W)&(j<H); v=(h*(1-.45*q*q))[m]; np.maximum.at(can,(j[m],i[m]),v); np.maximum.at(cov,(j[m],i[m]),dens[k][m])
road=G['kind']>0; can[road]*=.3; cov[road]*=.45      # crowns reach over the road only high up and thinly
def march(S):
    """height of the shadow over every place: the highest of all points towards the sun, each lowered by its distance"""
    A=S.copy(); t=st
    while t<2600: B=shift(A,(-az[1]*t/st,-az[0]*t/st),order=1,mode='nearest')-t*tan; A=np.maximum(A,B); t*=2
    return A
mount=march(z)-z; leaf=march(z+can*.93)-z
# ---- share of the sky
S=z+can*.75*np.minimum(cov+.25,1); s2=S[::2,::2]; z2=gaussian_filter(z,1)[::2,::2]+1.2; see=np.zeros_like(z2); n=16; c=5.
for a in np.arange(n)*2*np.pi/n+.1:
    best=np.zeros_like(z2)
    for t in (5.,9.,15.,26.,45.,80.,140.,250.,450.,800.,1400.): best=np.maximum(best,(shift(gaussian_filter(s2,t/60.),(-np.sin(a)*t/c,-np.cos(a)*t/c),order=1,mode='nearest')-z2)/t)
    see+=1/(1+best**2)/n
roof=gaussian_filter(np.where(road,0,cov*np.clip(can/6,0,1)),1.1)[::2,::2]; see=see*np.exp(-1.15*roof)
half=lambda A:gaussian_filter(A,.8)[::2,::2]; R_,G_,A_=half(np.maximum(mount,0)),half(np.maximum(leaf,0)),half(can); e=lambda A,m:(np.sqrt(np.clip(A/m,0,1))*255+.5).astype('u1')
im=np.dstack([e(R_,160),e(G_,160),(np.clip(see,0,1)*255+.5).astype('u1'),e(A_,40)])[::-1]; Image.fromarray(im,'RGBA').save(LT+'/field.png'); np.savez_compressed(LT+'/field.npz',mount=R_.astype('f4'),leaf=G_.astype('f4'),sky=see.astype('f4'),trees=A_.astype('f4'))
json.dump(dict(file='field.png',x0=x0,y0=y0,cell=5.,w=im.shape[1],h=im.shape[0],height_max=160.,tree_max=40.,sun=sky['dir'],note='row 0 = north; centre of the south-west cell = x0,y0'),open(LT+'/field.json','w'),indent=1)
C=Course(); q=lambda A,d=0:A[np.clip(((C.c[:,1]-y0)/5).round().astype(int),0,A.shape[0]-1),np.clip(((C.c[:,0]-x0)/5).round().astype(int),0,A.shape[1]-1)]; o=C.tunnel<.5
print('road: in the shade of mountains %.0f %%, of trees %.0f %%, in the sun %.0f %%; sky seen on average %.2f (%.2f to %.2f)'%(100*(q(R_)[o]>1).mean(),100*((q(R_)[o]<=1)&(q(G_)[o]>1)).mean(),100*(q(G_)[o]<=1).mean(),q(see)[o].mean(),*np.percentile(q(see)[o],[5,95]))); print(im.shape,os.path.getsize(LT+'/field.png')//1000,'kB')
