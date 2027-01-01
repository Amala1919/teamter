"""Granite pedestals: gate type (2.45 m wide, 2.1 m high) and path type (1.2 m high). Battered courses below, steps above, letters 奉献 cut into the top stone."""
from pc import *
def damp(z0,z1,lo=.5,hi=2.2,edge=None):
    """moss and wear by height: more near the ground"""
    return lambda P:np.stack([lo+(hi-lo)*np.clip(1-(P[:,2]-z0)/(z1-z0),0,1)**1.6+.35*wave(P,3,.5),1.+.5*wave(P,4,.7)],-1).clip(0,3)
def course(m,hx,hy,z0,z1,nx,ny,seed,mat='granite_old',F=None,r=.008,amp=.0016,size=(1,1),gap=.0035,dep=.28,front=None,base=(1,1,1)):
    """ring of stones: nx along the front and back, ny along the sides (between them); hx, hy = half outside size. front: letters for the front stone"""
    R=np.random.default_rng(seed)
    def cuts(n,a,b): e=np.linspace(a,b,n+1); e[1:-1]+=R.uniform(-.16,.16,n-1)*(b-a)/n; return e
    for s in (-1,1):
        e=cuts(nx,-hx,hx); y=(-hy,-hy+dep) if s<0 else (hy-dep,hy)
        for i in range(nx):
            t=R.uniform(.9,1.08); tt=(t,t*R.uniform(.985,1.01),t*R.uniform(.96,1.01)); off=R.uniform(-.0018,.0018)
            stone(m,(e[i]+gap*(i>0),y[0]+off*(s<0),z0+gap*.5),(e[i+1]-gap*(i<nx-1),y[1]+off*(s>0),z1-gap*.5),mat,r=r,amp=amp,seed=seed*50+i+(s>0)*20,F=F,size=size,tint=np.multiply(tt,base),skip='Y' if s<0 else 'y') if not(front and s<0) else None
        e=cuts(ny,-hy+dep,hy-dep); x=(-hx,-hx+dep) if s<0 else (hx-dep,hx)
        for i in range(ny):
            t=R.uniform(.9,1.08); tt=(t,t*R.uniform(.985,1.01),t*R.uniform(.96,1.01)); off=R.uniform(-.0018,.0018)
            stone(m,(x[0]+off*(s<0),e[i]+gap,z0+gap*.5),(x[1]+off*(s>0),e[i+1]-gap,z1-gap*.5),mat,r=r,amp=amp,seed=seed*50+i+(s>0)*20+8,F=F,size=size,tint=np.multiply(tt,base),skip='X' if s<0 else 'x')
    block(m,(-hx+.03,-hy+.03,z0),(hx-.03,hy-.03,z1-.006),'granite_old',bev=.003,tint=(.35,.33,.3)) if F is None else None
def gate(words='奉献'):
    """2.45 m wide at the foot, 1.44 m on top, 2.10 m high: four leaning courses, three steps"""
    m=Mesh(); sz=damp(0,1.5,.25,1.3); mat='granite_smooth'; tt=(1.70,1.90,2.20); bat=lambda p:np.stack([p[...,0]*(1-.085*p[...,2]/1.18),p[...,1]*(1-.085*p[...,2]/1.18),p[...,2]],-1); m.join(bend(blockmesh((-1.16,-1.16,-.15),(1.16,1.16,1.18)),bat)); z=[-.15,.28,.58,.88,1.18]
    for i in range(4): course(m,1.215,1.215,z[i],z[i+1],[4,3,4,3][i],[2,3,2,3][i],10+i,mat,F=bat,size=sz,base=tt,r=.007)
    course(m,1.175,1.175,1.18,1.50,3,2,21,mat,size=sz,base=tt,r=.011); course(m,.95,.95,1.50,1.80,2,1,22,mat,size=sz,base=tt,r=.011); course(m,.725,.725,1.80,2.10,1,1,23,mat,size=sz,base=tt,r=.012,front=1)
    lettered(m,.725,.725,1.80,2.10,words,.19,.74,mat,.0017,tint=tt); return m
def blockmesh(lo,hi): q=Mesh(); block(q,lo,hi,'granite_old',bev=.003,tint=(.35,.33,.3)); return q
def lettered(m,hx,hy,z0,z1,words,w,spread,mat,g,r=.012,depth=.006,tint=(1,1,1)):
    """front slab of the top step with letters"""
    G=unary_union([shapely.affinity.affine_transform(glyph(c),[w,0,0,w,x-w/2,(z0+z1)/2-w/2]) for c,x in zip(words,np.linspace(-spread/2,spread/2,len(words)))])
    letterstone(m,(-hx,-hy,z0+g),(hx,-hy+.2,z1-g),mat,dict(y=G),r=r,tint=tint,carvekw=dict(depth=depth,fsize=(1,1.5)))
def path(words='奉納'):
    m=Mesh(); sz=damp(0,1.1,.6,2.6); tt=(1,1,1); mat='granite_old'
    bat=lambda p:np.stack([p[...,0]*(1-.10*p[...,2]/.62),p[...,1]*(1-.10*p[...,2]/.62),p[...,2]],-1); m.join(bend(blockmesh((-.56,-.49,-.10),(.56,.49,.62)),bat))
    for i,(a,b,nx,ny) in enumerate(((-.10,.21,2,1),(.21,.42,3,2),(.42,.62,2,1))): course(m,.60,.53,a,b,nx,ny,40+i,mat,F=bat,size=sz,base=tt,r=.008,dep=.2)
    course(m,.585,.515,.62,.82,2,1,51,mat,size=sz,base=tt,r=.011,dep=.2); course(m,.51,.44,.82,1.01,1,1,52,mat,size=sz,base=tt,r=.011,dep=.2); course(m,.435,.365,1.01,1.20,1,1,53,mat,size=sz,base=tt,r=.012,dep=.2,front=1); lettered(m,.435,.365,1.01,1.20,words,.135,.44,mat,.0017,depth=.0045); stone(m,(-.63,-.56,-.9),(.63,.56,-.102),'granite_rough',r=.03,amp=.018,L=.5,seed=91,step=.10,skip='Z',size=(2.5,1)); return m
def fox():
    """the path pedestal with the carved stand on it, as at the fork: top at 1.53 m"""
    from foxes import stand; m=path(); q=Mesh(); stand(q,.33,.27,.41,'granite_old',(1,.99,.96)); m.join(q,move(0,0,1.198)@turn('z',90)); return m
if __name__=='__main__':
    for n,f,t in (('pedestal_gate',gate,2.1),('pedestal_path',path,1.2),('pedestal_fox',fox,1.53)): done(n,f(),top=t)
