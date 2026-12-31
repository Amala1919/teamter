"""the city beyond the city model, out to 3 km, for street ends and views from above: made up, light boxes -> ../work/ginza-circuit/ground/far_ring*.npz"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from core import *
W=OUT+'/../ground/'; TR=np.array([[0,1,2],[0,2,3]]); put=lambda m,mat,P,n,uv,**k: m.add('solid',P,TR,uv,mat,nrm=n,**k)
R=np.random.default_rng(77); BX=(-812.,-690.,808.,1052.)
g=Mesh(); z=1.2; r=5200.
for a,b,c,d in ((-r,-r,BX[0]+90,r),(BX[2]-90,-r,r,r),(BX[0]+90,-r,BX[2]-90,BX[1]+90),(BX[0]+90,BX[3]-90,BX[2]-90,r)):
    P=np.array([[a,b,z],[c,b,z],[c,d,z],[a,d,z]]); put(g,'asphalt',P,(0,0,1.),P[:,:2],tint=(.55,.57,.62))
g.save(W+'far_ring_0.npz')
K=['far_office','far_strip','far_grid','far_glass','far_tile','far_back']; q=[]; M=[Mesh() for _ in range(8)]
def kind(x,y):
    """how built-up a place is: palace woods in the west, bay in the south-east"""
    d=np.hypot(x,y); a=np.degrees(np.arctan2(y-150,x))%360
    if 118<a<178 and d<1900 and x<-820: return 0.      # woods and moats
    if 285<a<345 and d>1750: return .04                 # water
    return 1. if d<1700 else .7
n=0; t=43.; e=np.radians(-31.)      # streets run the way they do in Ginza
for i in range(-75,76):
    for j in range(-75,76):
        x0,y0=(i+R.uniform(-.1,.1))*t,(j+R.uniform(-.1,.1))*t; x=x0*np.cos(e)-y0*np.sin(e); y=x0*np.sin(e)+y0*np.cos(e); d=np.hypot(x,y-150)
        if BX[0]-20<x<BX[2]+20 and BX[1]-20<y<BX[3]+20 or d>3100 or R.random()>kind(x,y)*(.86 if d<1800 else .5) or (i%5==0 and d>900): continue
        big=R.random()<.10*(1.3-d/3000); h=R.uniform(70,175) if big else np.clip(R.lognormal(3.25,.4),10,62); w,l=(R.uniform(26,42),R.uniform(26,42)) if big else (R.uniform(14,t-7),R.uniform(14,t-7)); m=M[int(np.degrees(np.arctan2(y-150,x))%360//45)]; k=K[3 if big and R.random()<.55 else int(R.choice([0,1,2,4,5],p=[.34,.24,.2,.14,.08]))]; c,s=np.cos(e),np.sin(e); ti=np.clip(R.uniform(.55,1.25)*np.array([1,R.uniform(.95,1.02),R.uniform(.88,1.05)]),0,2)
        h=round(h/3.6)*3.6+1.; q=np.array([[-w/2,-l/2],[w/2,-l/2],[w/2,l/2],[-w/2,l/2]]); q=np.c_[q[:,0]*c-q[:,1]*s+x,q[:,0]*s+q[:,1]*c+y]; u=R.integers(0,4)*3.2
        for f in range(4):
            a,b=q[f],q[(f+1)%4]; L=round(np.hypot(*(b-a))/3.2)*3.2; nn=np.array([(b-a)[1],-(b-a)[0],0])/np.hypot(*(b-a)); P=np.array([[*a,z],[*b,z],[*b,z+h],[*a,z+h]]); put(m,k,P,nn,np.array([[u,0],[u+L,0],[u+L,h],[u,h]]),tint=ti); u+=L
        P=np.c_[q,np.full(4,z+h)]; put(m,'roof',P,(0,0,1.),q,tint=(.6,.62,.66)); n+=1
        if h>95:      # red lamps on tall roofs
            for a in q[::2]: b=a+(np.array([x,y])-a)*.05; o=.55; P=np.array([[b[0]-o,b[1]-o],[b[0]+o,b[1]-o],[b[0]+o,b[1]+o],[b[0]-o,b[1]+o]]); [put(m,'plaster',np.array([[*P[f],z+h],[*P[(f+1)%4],z+h],[*P[(f+1)%4],z+h+1.4],[*P[f],z+h+1.4]]),np.array([P[(f+1)%4][1]-P[f][1],P[f][0]-P[(f+1)%4][0],0])/(2*o),np.zeros((4,2)),tint=(1.,.06,.03),glow=14.) for f in range(4)]
for i,m in enumerate(M): m.save(W+'far_ring_%d.npz'%(i+1))
print(n,'buildings',sum(sum(m.count().values()) for m in M),'triangles')
