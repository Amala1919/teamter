"""Pictures for single leaves: ribs, side veins, blotches and dry edges on the true outline, no light in them -> tex/leaf_v_<material>.png
blade leaves: u across (0.5 = rib, 0 and 1 = widest edge), v from foot to tip; maple: rib star at (0.5, 0.24). The mean colour stays that of leaves.json"""
from veg import *; from PIL import Image; from scipy.ndimage import gaussian_filter
def fog(rs,h,w,s): g=gaussian_filter(rs.normal(0,1,(h,w)),s,mode='wrap'); return g/g.std()
def blade_pic(rs,c,dead,h=512,w=256):
    v,u=np.mgrid[0:h,0:w]; u=(u+.5)/w*2-1; v=1-(v+.5)/h; a=np.abs(u); n=11; M=np.ones((h,w)); rib=np.exp(-(a/(.045*(1-.6*v)+.008))**2)*np.clip(1.15-v,0,1); ph=(v-.30*a**1.25)*n+fog(rs,h,w,24)*.05+(u>0)*.35; side=np.exp(-((np.mod(ph,1)-.5)/.085)**2)*np.clip(1-a*.75,0,1); net=np.clip(fog(rs,h,w,1.6),-2,2)
    C=np.ones((h,w,3))*np.array(c); big,mid=fog(rs,h,w,42),fog(rs,h,w,11)
    if dead: M=1+.13*big+.10*mid+.035*net; M*=1-.34*np.clip((a-.55)/.4+.35*mid,0,1); M*=1-.45*np.clip((fog(rs,h,w,5)-2.2)*3,0,1); C=C*M[...,None]; C=C*(1+(.50*rib+.16*side)[...,None]*A(1.,.9,.7)); C=C*(1+.10*big[...,None]*A(.5,-.2,-.6))
    else: M=1+.09*big+.05*mid+.02*net; C=C*M[...,None]; C=C*(1-.10*side[...,None])+np.array(c)*(rib*.9)[...,None]*A(1.5,1.1,1.2); C=C*(1+.12*np.clip(big-.6,0,2)[...,None]*A(1.,.4,-.3)); C=C*(1-.35*((fog(rs,h,w,3)>2.9))[...,None])
    return C
def maple_pic(rs,c,heart,tip,h=512,w=512):
    """heart = factor of the colour at the foot of the ribs, tip = factor at the ends"""
    v,u=np.mgrid[0:h,0:w]; x=((u+.5)/w-.5)*2; y=(1-(v+.5)/h)/.6-.40; r=np.hypot(x,y); t=np.arctan2(x,y); an=np.radians([0,37,76,118]); rib=np.zeros((h,w)); side=np.zeros((h,w)); big,mid=fog(rs,h,w,40),fog(rs,h,w,10)
    for a in np.r_[-an[:0:-1],an]:
        d=np.angle(np.exp(1j*(t-a))); q=r*np.sin(np.clip(d,-1.5,1.5)); l=r*np.cos(d); ok=(np.abs(d)<.34)|(r<.12); rib=np.maximum(rib,np.exp(-(q/(.011*(1.15-np.clip(l,0,1))+.003))**2)*(l>0)*ok); s=np.exp(-((np.mod((l-.9*np.abs(q))*13,1)-.5)/.10)**2)*(np.abs(d)<.33)*(l>.12); side=np.maximum(side,s)
    f=np.clip(r/.95+.10*big+.05*mid,0,1)[...,None]; G=np.array(heart)*(1-f)**1.3+np.array(tip)*(1-(1-f)**1.3); C=np.array(c)*G*(1+.07*big+.05*mid+.02*fog(rs,h,w,1.5))[...,None]; C=C*(1+.07*side[...,None])*(1+rib[...,None]*A(.25,.55,.5)); C=C*(1-.50*np.clip((fog(rs,h,w,4.)-2.7)*3,0,1)[...,None]); return C
HEART=dict(momiji_red=((1.12,3.6,1.8),(.95,.75,.9)),momiji_orange=((1.05,1.9,1.5),(.95,.72,.7)),momiji_gold=((.86,1.08,1.1),(1.04,.86,.8)),momiji_green=((.80,.98,1.),(1.5,.92,.8)),momiji_wine=((1.3,1.8,1.3),(.85,.8,.9)))
LIVE=('kusu','shii','kashi','under','ivy','ever_new'); DEAD=('kusu_old','ever_old','lit_brown','lit_red','lit_grey','lit_dark')
if __name__=='__main__':
    q=leaves_json(); add={}
    for i,k in enumerate((*HEART,*LIVE,*DEAD,'kashi_b','kashi_w','shii_b','shii_w','hisa','tsubaki','shiro')):
        rs=RNG(50+i); c=q[k]['color']; C=maple_pic(rs,c,*HEART[k]) if k in HEART else blade_pic(rs,c,k in DEAD); f='leaf_v_%s.png'%k; im=Image.fromarray((SRGB(np.clip(C,0,1))*255+.5).astype('u1')); im.save(TEX+'/'+f); add[k]=dict(q[k],file=f,px=list(im.size),alpha=False); print(f,np.round(C.mean((0,1))/np.array(c),2))
    leaves_json(add)
