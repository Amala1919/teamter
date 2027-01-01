"""The stone terrace on both sides of the gate stairs: two walls with planted beds on the left, one wall above a garden on the right, slanting side stones with posts, the wide side stairs on the far left -> geo/approach/terrace_*, stairs_left"""
from common import *; from common import _wave; from street import bollard
G=STAIRS['gate']; U0=-13.5; U1=U0+G['n']*G['tread']; V0=4.25; W=.50      # foot and head of the stairs, half width, width of the side stones
SL=(G['z1']-G['z0'])/(G['n']*G['tread']); rim=lambda u:G['z0']+.17+(np.asarray(u,float)-U0)*SL+.13-BASE      # upper face of the side stone over the noses of the steps
LOW,UPP,RIGHT_=-9.2,-7.9,-7.3      # faces of the walls (u)
B=lambda z:z-BASE
def soilnoise(seed,X,Y): w=_wave(RNG(seed),1,7,(.5,3.)); return w(X.reshape(1,-1),Y.reshape(1,-1)).reshape(X.shape)
WT=lambda a,b,c:(lambda X,Y:np.stack([np.clip(a+.25*soilnoise(5,X,Y),0,1),np.clip(b+.25*soilnoise(6,X,Y),0,1),np.clip(c+.35*soilnoise(7,X,Y),0,1)],-1))
def cheek(m,s,seed):
    """s=-1 left, 1 right (x = s*...): slanting stones, post at the foot, masonry below"""
    R=RNG(seed); a=math.atan(SL); L=(U1-U0)/math.cos(a); xs=[0.]
    while xs[-1]<L-.02: x=xs[-1]+R.uniform(1.2,1.75); xs.append(L if L-x<.7 else x)
    x0,x1=sorted((s*(V0-.022),s*(V0+W))); M=frame((0,U0,float(rim(U0))),(1,0,0),(0,math.cos(a),math.sin(a)),(0,-math.sin(a),math.cos(a))); q=Mesh(); Q=np.array([[(x0,p),(x1,p),(x1,e),(x0,e)] for p,e in zip(xs[:-1],xs[1:])]); slabs(q,Q,np.zeros((len(Q),4)),'granite_old',joint=.007,round_=.014,deep=.34,bump=.0018,step=.0015,tilt=.001,seed=seed,tint=(1.15,1.38),moss=(.5,2.2),hue=.012); m.join(q,M)
    k=.285; h=.64; m.join(bollard(h,k,seed+1,.016,[(.995,h-.092),(.97,h-.080),(.80,h-.060),(.5,h-.030),(.2,h-.006),(.02,h)],-.3,.92,.006),move(s*(V0+W/2),U0-k+.02,G['z0']-BASE-.02))
    slab=Mesh(); slabs(slab,np.array([[(-.36,-.36),(.36,-.36),(.36,.36),(-.36,.36)]]),np.zeros((1,4)),'granite_old',round_=.012,deep=.16,seed=seed+2,tint=(.9,1.),moss=(.6,2.)); m.join(slab,move(s*(V0+W/2+.02),U0-.27,G['z0']-BASE+.045))
    o=s*(V0+W-.035); top=lambda x:rim(U0+np.asarray(x,float) if s>0 else U1-np.asarray(x,float))-.28      # outer face of the masonry under the side stones
    M=wallframe((o,U0 if s>0 else U1,0.),(0,1) if s>0 else (0,-1)); ashlar(m,M,U1-U0,2.6,seed+3,top=top,course=(.26,.36),length=(.5,1.1),tint=(.78,1.0))
def left():
    m=Mesh(); xa,xb=-14.55,-(V0+W)      # x = -v
    M=wallframe((xa,LOW,B(37.16)),(1,0)); ashlar(m,M,xb-xa,1.32,11,tint=(.72,1.0)); coping(m,move(0,0,1.32)@M,xb-xa,12,x0=-.05)
    M=wallframe((xa,UPP,B(38.40)),(1,0)); ashlar(m,M,xb-xa,1.16,21,tint=(.82,1.10)); coping(m,move(0,0,1.16)@M,xb-xa,22,x0=-.05)
    M=wallframe((xa,UPP,B(37.3)),(0,-1)); ashlar(m,M,UPP-LOW,1.18,31,tint=(.72,1.)); coping(m,move(0,0,1.18)@M,UPP-LOW-.33,32,x0=0.,w=.34)      # the end towards the side stairs
    M=wallframe((xa,-3.2,B(38.0)),(0,-1)); ashlar(m,M,4.7,1.56,33,tint=(.78,1.05)); coping(m,move(0,0,1.56)@M,4.7-.33,34,x0=0.,w=.34)
    bed=lambda z:(lambda X,Y:B(z)+.05*np.clip(soilnoise(3,X,Y),-1,1)+.02)
    drape(m,bed(38.50),np.arange(xa+.2,xb+.05,.16),np.linspace(LOW+.30,UPP+.02,9),'mix:litter+soil+moss',WT(.35,.45,.5)); drape(m,bed(39.58),np.arange(xa+.2,xb+.05,.16),np.linspace(UPP+.30,-6.86,8),'mix:litter+soil+moss',WT(.35,.45,.5))
    kerb(m,xa+.1,xb,-6.98,-6.62,B(39.865),41); cheek(m,-1,51)
    land=lambda X,Y:ground(np.stack([O[0]+E_[0]*Y-N_[0]*X,O[1]+E_[1]*Y-N_[1]*X],-1).reshape(-1,2)).reshape(X.shape)-BASE      # planted strip between the stairs and the basin house
    drape(m,lambda X,Y:np.maximum(land(X,Y)+.09,B(37.58))+.03*np.clip(soilnoise(3,X,Y),-1,1),np.arange(-7.12,xb+.05,.14),np.linspace(-12.05,LOW+.02,20),'mix:litter+soil+moss',WT(.25,.3,.85)); kerb(m,-7.25,xb,-12.3,-12.02,B(37.66),43,deep=.4)
    q=Mesh(); slabs(q,np.array([[(-7.36,a),(-7.10,a),(-7.10,b),(-7.36,b)] for a,b in ((-12.3,-11.2),(-11.2,-10.1),(-10.1,LOW))]),np.full((3,4),B(37.66)),'granite_old',joint=.008,round_=.014,deep=.4,bump=.002,seed=44,tint=(.95,1.15),moss=(.7,2.6)); m.join(q); return m
def kerb(m,x0,x1,y0,y1,z,seed,length=(.9,1.5),deep=.25,**k):
    """row of level stones along x"""
    R=RNG(seed); xs=[x0]
    while xs[-1]<x1-.02: x=xs[-1]+R.uniform(*length); xs.append(x1 if x1-x<length[0]*.6 else x)
    Q=np.array([[(a,y0),(b,y0),(b,y1),(a,y1)] for a,b in zip(xs[:-1],xs[1:])]); q=Mesh(); Z=np.zeros((len(Q),4)) if not callable(z) else np.array([[z(a),z(b),z(b),z(a)] for a,b in zip(xs[:-1],xs[1:])])-z(x0); slabs(q,Q,Z,'granite_old',joint=.008,round_=.014,deep=deep,bump=.002,step=.0025,tilt=.002,seed=seed,**dict(dict(tint=(.98,1.2),moss=(.7,2.6)),**k)); m.join(q,move(0,0,z(x0) if callable(z) else z))
KG=-13.43      # back of the kerb in front of the garden
def garden(X,Y):
    """ground of the garden on the right: rises from the kerb to the wall, always a little above the soil of the land mesh"""
    t=np.clip((Y-KG)/(RIGHT_-KG),0,1); f=B(37.66)+.86*t**1.05; q=ground(np.stack([O[0]+E_[0]*Y-N_[0]*X,O[1]+E_[1]*Y-N_[1]*X],-1).reshape(-1,2)).reshape(X.shape)-BASE+.10; return np.maximum(f,np.where(Y>KG+.35,q,f))+.05*np.clip(soilnoise(9,X,Y),-1,1)+.03*np.sin(X*.9)
def right():
    m=Mesh(); xa,xb=V0+W,16.35
    M=wallframe((xa,RIGHT_,B(38.15)),(1,0)); rubble(m,M,xb-xa,.72,.34,61,tint=(.55,.85)); ashlar(m,move(0,0,.72)@M,xb-xa,.72,62,tint=(.80,1.08),course=(.30,.40),length=(.6,1.2)); coping(m,move(0,0,1.44)@M,xb-xa,63,t=.13)
    M=wallframe((xb,RIGHT_,B(38.0)),(0,1)); ashlar(m,M,3.6,1.59,64,tint=(.78,1.05)); coping(m,move(0,0,1.59)@M,3.6,65,x0=.33,w=.34,t=.13)
    drape(m,lambda X,Y:B(39.58)+.05*np.clip(soilnoise(3,X,Y),-1,1)+.02,np.arange(xa-.05,xb-.15,.16),np.linspace(RIGHT_+.30,-6.86,5),'mix:litter+soil+moss',WT(.35,.45,.5)); kerb(m,xa,xb-.1,-6.98,-6.62,B(39.865),66)
    x=np.arange(xa-.05,14.6,.14); y=np.linspace(KG-.03,RIGHT_+.03,48); drape(m,garden,x,y,'mix:litter+soil+moss',WT(.28,.35,.75)); kerb(m,xa+.06,14.65,KG-.32,KG,lambda x:max(B(37.70),gz(KG-.1,-x)-BASE+.10,gz(KG+.3,-x)-BASE+.07),67,deep=.48); kerb(m,xa+.06,14.95,KG-.78,KG-.33,lambda x:max(B(37.43),gz(KG-.55,-x)-BASE+.05,gz(KG-.3,-x)-BASE+.02),68,deep=.25,length=(1.1,1.8))
    q=Mesh(); slabs(q,np.array([[(14.60,y0),(14.92,y0),(14.92,y1),(14.60,y1)] for y0,y1 in ((KG,-11.9),(-11.9,-10.1),(-10.1,-8.8),(-8.8,-7.3))]),np.array([[a,a,b,b] for a,b in ((.41,.58),(.58,.72),(.68,.90),(.90,1.18))]),'granite_old',joint=.008,round_=.014,deep=.5,bump=.002,seed=69,tint=(.95,1.15),moss=(.7,2.6)); m.join(q); cheek(m,1,71); return m
def kerb_line():
    """border between the setts of the approach and the paving beside it: 3.6 m of long granite stones, along x"""
    m=Mesh(); kerb(m,-1.8,1.8,-.075,.075,.13,90,length=(.8,1.1),deep=.30); return m
def stairs_left():
    """wide, gentle steps beside the basin house: 14 steps over 10.7 m, side stones, two hand rails"""
    m=Mesh(); u0,u1,n=-14.2,-3.5,14; z0,z1=B(37.36),B(39.47); t=(u1-u0)/n; x0,x1=-27.0,-15.5; stairs(m,((x0,u0),(x1,u0)),n,t,z0,z1,length=(1.1,1.9),seed=7); a=math.atan2(z1-z0,u1-u0)
    for s,x in ((1,x1),(-1,x0-.46)):
        R=RNG(80+s); L=(u1-u0)/math.cos(a); xs=[0.]
        while xs[-1]<L-.02: x_=xs[-1]+R.uniform(1.2,1.8); xs.append(L if L-x_<.7 else x_)
        Q=np.array([[(x+.004,p),(x+.45,p),(x+.45,e),(x+.004,e)] for p,e in zip(xs[:-1],xs[1:])]); q=Mesh(); slabs(q,Q,np.zeros((len(Q),4)),'granite_old',joint=.007,round_=.014,deep=.42,bump=.002,step=.002,seed=81+s,tint=(1.0,1.22),moss=(.6,2.4)); m.join(q,frame((0,u0,z0+.28),(1,0,0),(0,math.cos(a),math.sin(a)),(0,-math.sin(a),math.cos(a))))
    for x in (-16.0,-21.2):      # steel hand rails, brown
        nx=7; P=[(x,u0+(i+.35)*(u1-u0)/nx,z0+(i+.35)*(z1-z0)/nx) for i in range(nx)]
        for q in P: tube(m,[(x,q[1],q[2]),(x,q[1],q[2]+.93)],.017,'sumi_old',n=14,tint=(7.,4.4,3.2)); lathe(m,[(.04,0),(.04,.006),(.02,.01)],'iron',at=(x,q[1],q[2]+.14),n=14)
        p0,p1=P[0],P[-1]; d=A(0,p1[1]-p0[1],p1[2]-p0[2]); d/=np.linalg.norm(d); a0,a1=A(*p0)+(0,0,.93),A(*p1)+(0,0,.93); tube(m,[a0-d*.38-(0,0,.16),a0-d*.36-(0,0,.07),a0-d*.28,a0-d*.18]+[a0+(a1-a0)*k for k in np.linspace(0,1,8)]+[a1+d*.2,a1+d*.3-(0,0,.08),a1+d*.32-(0,0,.17)],.021,'sumi_old',n=16,tint=(7.,4.4,3.2))
    return m
if __name__=='__main__':
    for n,f in (('terrace_left',left),('terrace_right',right),('stairs_left',stairs_left),('kerb_line',kerb_line)):
        if len(sys.argv)<2 or n in sys.argv[1:]: SPOTS.clear(); m=f(); done(n,m); json.dump(SPOTS,open(GEO+'/approach/%s_spots.json'%n,'w'))
