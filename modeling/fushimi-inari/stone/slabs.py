"""Stone slabs with worn edges, laid along a line or in a field; pebbles; steps. All of them real pieces with joints between them."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *
def _wave(R,k,n=5,f=(1.2,5.)):
    """n random waves for k stones: a function (k, x, y in metres) -> relative height"""
    a=R.uniform(0,2*np.pi,(k,n)); w=R.uniform(*f,(k,n)); p=R.uniform(0,2*np.pi,(k,n)); c=R.normal(0,1,(k,n))/np.sqrt(n)*(f[0]/w)
    return lambda x,y:sum(c[:,i,None]*np.sin((x*np.cos(a[:,i,None])+y*np.sin(a[:,i,None]))*w[:,i,None]*2*np.pi+p[:,i,None]) for i in range(n))
def slabs(m,Q,Z,mat='granite_pave',joint=.007,round_=.010,deep=.07,bump=.0016,tilt=.0022,step=.0022,seed=0,tint=(.90,1.08),moss=(.25,2.2),hue=.02,dish=0.,inner=3,corner=.012):
    """k four-cornered stones. Q (k,4,2): corners counter-clockwise; Z (k,4): height of each corner. Edges are rounded and a little chipped, faces undulate, every stone sits a little different"""
    Q=np.asarray(Q,float); Z=np.asarray(Z,float); k=len(Q); R=np.random.default_rng(seed); t=np.r_[0,0,.0,np.linspace(0,1,inner+2)[1:-1],1,1,1]; n=len(t)      # columns: foot, side top, rim, inner.., rim, side top, foot
    L=np.stack([(np.linalg.norm(Q[:,1]-Q[:,0],axis=1)+np.linalg.norm(Q[:,2]-Q[:,3],axis=1))/2,(np.linalg.norm(Q[:,3]-Q[:,0],axis=1)+np.linalg.norm(Q[:,2]-Q[:,1],axis=1))/2],1); j=joint/2+R.uniform(-.0015,.002,(k,4)); rr=round_*R.uniform(.6,1.5,(k,1))
    def axis(l,a,b): # real positions along one side: joint + rounding
        g=np.tile(t,(k,1)); g[:,0]=g[:,1]=a/l; g[:,2]=(a+rr[:,0])/l; g[:,-1]=g[:,-2]=1-b/l; g[:,-3]=1-(b+rr[:,0])/l
        for i in range(3,n-3): g[:,i]=g[:,2]+(g[:,-3]-g[:,2])*t[i]
        return g
    U=axis(L[:,0],j[:,0],j[:,1]); V=axis(L[:,1],j[:,2],j[:,3]); u=np.repeat(U[:,None,:],n,1).reshape(k,-1); v=np.repeat(V[:,:,None],n,2).reshape(k,-1); I,J=np.meshgrid(np.arange(n),np.arange(n)); I,J=I.ravel(),J.ravel()
    w=np.stack([(1-u)*(1-v),u*(1-v),u*v,(1-u)*v],-1); x=w@1. if False else None; P=np.einsum('kpc,kcd->kpd',w,Q); z=np.einsum('kpc,kc->kp',w,Z); mx,my=u*L[:,:1],v*L[:,1:]; wave=_wave(R,k); chip=_wave(R,k,6,(6.,26.))
    low=np.minimum(np.minimum(I,n-1-I),np.minimum(J,n-1-J)); edge=(low==1); foot=(low==0); z=z+wave(mx,my)*bump*2+chip(mx,my)*bump*.5+R.normal(0,step,(k,1))+R.normal(0,tilt,(k,1))*(mx-L[:,:1]/2)+R.normal(0,tilt,(k,1))*(my-L[:,1:]/2)-dish*np.sin(np.pi*u)*np.sin(np.pi*v)
    cr=((I<=1)|(I>=n-2))&((J<=1)|(J>=n-2)); sgn=np.stack([np.where(I<=1,1,-1),np.where(J<=1,1,-1)],-1)*cr[:,None]; e1=unit(Q[:,1]-Q[:,0]); e2=unit(Q[:,3]-Q[:,0]); c=corner*R.uniform(.5,1.6,(k,1)); P=P+(e1[:,None]*sgn[None,:,:1]+e2[:,None]*sgn[None,:,1:])*c[:,None]*.5      # corners are knocked off
    z=np.where(edge,z-rr*.85-np.abs(chip(mx*1.7,my*1.7))*rr*.35,z); z=np.where(foot,z-deep,z); G=np.concatenate([P,z[...,None]],-1).reshape(k,n,n,3); du=np.gradient(G,axis=2); dv=np.gradient(G,axis=1); N=np.cross(du,dv); N=unit(N)
    side=np.where(I==0,0,np.where(I==n-1,1,np.where(J==0,2,np.where(J==n-1,3,-1)))); T=grid_tri(n,n); q=(I<=0)&(J<=0)|(I>=n-1)&(J<=0)|(I<=0)&(J>=n-1)|(I>=n-1)&(J>=n-1); T=np.concatenate([T+i*n*n for i in range(k)]); off=R.uniform(0,9,(k,1,2)); uv=np.stack([mx,my+np.where(foot,-deep*np.where(J==0,1,np.where(J==n-1,-1,0)),0)],-1)+off; uv[...,0]+=np.where(foot,deep*np.where(I==0,-1,np.where(I==n-1,1,0)),0)
    tt=R.uniform(*tint,(k,1,1))*np.ones((k,n*n,3))*(1+R.normal(0,hue,(k,1,3))); mo=np.where(low<=1,moss[1],np.where(low==2,moss[1]*.6,moss[0]))*R.uniform(.5,1.4,(k,1)); m.add('solid',G.reshape(-1,3),T,uv.reshape(-1,2),mat,nrm=N.reshape(-1,3),tint=tt.reshape(-1,3),size=np.stack([mo,np.ones_like(mo)],-1).reshape(-1,2))
def strip(m,line,s0,s1,cols,z,rows=(.38,.5),seed=0,**k):
    """rows of stones across a walked line. cols: edges d from right to left, or a function(row number, generator) -> edges; z(xy) height"""
    R=np.random.default_rng(seed); Q=[];s=s0;i=0
    while s<s1-.05:
        e=min(s+R.uniform(*rows),s1); e=s1 if s1-e<rows[0]*.6 else e; c=cols(i,R) if callable(cols) else cols
        for a,b in zip(c[:-1],c[1:]): Q.append([line.at(s,a)[0][0],line.at(s,b)[0][0],line.at(e,b)[0][0],line.at(e,a)[0][0]])
        s=e;i+=1
    Q=np.array(Q); f=(Q[:,1]-Q[:,0]); g=(Q[:,3]-Q[:,0]); Q=np.where((f[:,0]*g[:,1]-f[:,1]*g[:,0]>0)[:,None,None],Q,Q[:,::-1]); slabs(m,Q,z(Q.reshape(-1,2)).reshape(-1,4),seed=seed,**k); return len(Q)
def edging(m,line,s0,s1,d0,d1,z,length=(.5,.8),seed=0,**k):
    """one row of long stones along the line between d0 and d1"""
    R=np.random.default_rng(seed); Q=[];s=s0
    while s<s1-.05: e=min(s+R.uniform(*length),s1); e=s1 if s1-e<length[0]*.5 else e; Q.append([line.at(s,d0)[0][0],line.at(s,d1)[0][0],line.at(e,d1)[0][0],line.at(e,d0)[0][0]]); s=e
    Q=np.array(Q); f=(Q[:,1]-Q[:,0]); g=(Q[:,3]-Q[:,0]); Q=np.where((f[:,0]*g[:,1]-f[:,1]*g[:,0]>0)[:,None,None],Q,Q[:,::-1]); slabs(m,Q,z(Q.reshape(-1,2)).reshape(-1,4),seed=seed+1,**k)
def pebbles(size=.6,r=(.011,.026),seed=0,flat=.55,mat='pebble',q=1.,cover=1.25):
    """a square bed of river pebbles, origin in the middle of its surface"""
    m=Mesh(); R=np.random.default_rng(seed); nu,nv=(10,7) if q>.6 else (6,4); k=int(size*size*cover/(np.pi*np.mean(r)**2)); rr=R.uniform(*r,k)*np.exp(R.normal(0,.18,k)); o=np.argsort(-rr); rr=rr[o]; P=np.zeros((k,3)); H=np.zeros((64,64)); g=np.linspace(-size/2,size/2,64); GX,GY=np.meshgrid(g,g)
    for i in range(k):      # drop them one by one on what already lies there
        c=R.uniform(-size/2,size/2,(6,2)); best=None
        for x,y in c:
            w=(GX-x)**2+(GY-y)**2<(rr[i]*.8)**2; h=H[w].mean() if w.any() else 0.
            if best is None or h<best[0]: best=(h,x,y)
        h,x,y=best; P[i]=(x,y,h*.72+rr[i]*flat*.5); w=(GX-x)**2+(GY-y)**2<(rr[i]*.9)**2; H[w]=np.maximum(H[w],P[i,2]+rr[i]*flat*.7)
    P[:,2]-=np.quantile(P[:,2],.62); u=np.linspace(0,2*np.pi,nu+1); v=np.linspace(-np.pi/2,np.pi/2,nv); CU=np.stack([np.outer(np.cos(v),np.cos(u)),np.outer(np.cos(v),np.sin(u)),np.outer(np.sin(v),np.ones(nu+1))],-1); nn=len(u)*nv
    sh=np.stack([R.uniform(.85,1.35,k),R.uniform(.75,1.05,k),flat*R.uniform(.7,1.3,k)],1)*rr[:,None]; ang=R.uniform(0,2*np.pi,k); tl=R.normal(0,.28,(k,2)); V=CU.reshape(-1,3)[None]; lump=1+.07*np.sin(V[...,0]*2.1+ang[:,None]*3)+.06*np.sin(V[...,1]*2.7+ang[:,None]*5); X=V*lump[...,None]*sh[:,None]; N=unit(V/sh[:,None])
    def rot(A_): c,s=np.cos(ang)[:,None],np.sin(ang)[:,None]; x,y,z=A_[...,0]*c-A_[...,1]*s,A_[...,0]*s+A_[...,1]*c,A_[...,2]; z2=z+x*tl[:,:1]+y*tl[:,1:]; return np.stack([x-z*tl[:,:1],y-z*tl[:,1:],z2],-1)
    X=rot(X)+P[:,None]; N=unit(rot(N)); T=np.concatenate([grid_tri(nv,nu+1)+i*nn for i in range(k)]); uv=np.stack([X[...,0],X[...,1]],-1)+R.uniform(0,5,(k,1,2)); tone=np.clip(R.normal(1.,.28,(k,1,1)),.45,1.9)*(1+R.normal(0,.035,(k,1,3))); m.add('solid',X.reshape(-1,3),T,uv.reshape(-1,2),mat,nrm=N.reshape(-1,3),tint=(tone*np.ones((k,nn,3))).reshape(-1,3),size=(.5,1)); return m
def broken(m,o,r,g,W,D,z,seed):
    """broken stones of a hand's size set in mortar: a strip W long (along r) and D deep (along g)"""
    import shapely; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/site'); from floor import cut; R=np.random.default_rng(seed); nx=max(int(W/.19),1); P=np.array([(x,y) for j,y in enumerate((D*.28,D*.80)) for x in (np.arange(nx+1)+(.5 if j else 0))*W/nx])+R.normal(0,.030,(2*(nx+1),2)); box=shapely.box(0,0,W,D); w=lambda q:np.asarray(o)[None]+q[:,:1]*r+q[:,1:]*g
    a=w(np.array([(0,0),(W,0),(W,D),(0,D)],float)); m.add('solid',np.c_[a,np.full(4,z-.007)],[(0,1,2),(0,2,3)],a,'q7_mortar',nrm=(0,0,1),tint=(1.3,1.2,1.05))
    for c in shapely.voronoi_polygons(shapely.MultiPoint(P)).geoms:
        c=c.intersection(box).buffer(-R.uniform(.006,.012),join_style='mitre')
        if c.is_empty or c.geom_type!='Polygon' or c.area<.002: continue
        q=np.array(c.exterior.coords)[:-1]; q=q if c.exterior.is_ccw else q[::-1]; q=w(q); ar=.5*np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]); v=np.exp(R.normal(-.05,.24)); cut([shapely.Polygon(q if ar>0 else q[::-1])],'granite_old',m,lambda X:np.full(len(X),z+R.normal(0,.0015)),seed=int(R.integers(1e6)),tint=(v,v*1.01),deep=.03)
def heal(m):
    """turns the few small corner faces round that fold over where a corner has been knocked off"""
    sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/halls'); import wood; wood.heal(m); return m
def stairs(m,foot,n,tread,z0,z1,mat='granite_old',length=(.9,1.6),nose=.012,seed=0,cheek=0.,inlay=0.,**k):
    """stone steps: every tread of several blocks with a rounded, worn nose; cheek = width of the sloping kerb stones on both sides (torii/17: long uneven blocks, a hand above the noses); inlay = depth of the nose stones when the rest of the tread is set with broken stones in mortar (torii/21)"""
    p,q=np.array(foot[0],float),np.array(foot[1],float); W=np.linalg.norm(q-p); r=unit(q-p); g=A(-r[1],r[0]); h=(z1-z0)/n; R=np.random.default_rng(seed)
    for i in range(n):
        x=0.; cuts=[0.]
        while cuts[-1]<W: cuts.append(cuts[-1]+R.uniform(*length))
        cuts=np.array(cuts[:-1]); cuts=np.r_[cuts[:1],cuts[1:]+R.uniform(-.3,.3)*(len(cuts)>2),W] if len(cuts)>1 else np.array([0,W]); cuts=np.unique(cuts.clip(0,W)); Q=[[p+r*a+g*(i*tread-nose),p+r*b+g*(i*tread-nose),p+r*b+g*(i*tread-nose+inlay if inlay else (i+1)*tread+.03),p+r*a+g*(i*tread-nose+inlay if inlay else (i+1)*tread+.03)] for a,b in zip(cuts[:-1],cuts[1:]) if b-a>.05]; zz=z0+h*(i+1);
        if inlay: broken(m,p+g*(i*tread-nose+inlay),r,g,W,tread+nose-inlay+.03,zz-.004,seed*50+i)
        slabs(m,Q,np.tile([zz-.004,zz-.004,zz+.002,zz+.002],(len(Q),1)),mat,joint=.006,round_=.016,deep=h+.03,bump=.0025,step=.0015,tilt=.0015,seed=seed*100+i,moss=(.5,2.6),inner=4,**k)
    if cheek:
        from plan import ground; zt=lambda t:z0+h*(1+np.clip(t,-.02,n*tread)/tread)+.085; L=n*tread
        for sd,(a,b) in enumerate(((-cheek,-.004),(W+.004,W+cheek))):
            t=-.34; Q=[]; Z=[]
            while t<L+.10:
                e=min(t+R.uniform(1.05,1.75),L+.16); e=L+.16 if L+.16-e<.5 else e; u,v=a+R.normal(0,.012)*(a<0),b+R.normal(0,.012)*(a>0); Q.append([p+r*u+g*t,p+r*v+g*t,p+r*v+g*e,p+r*u+g*e]); c=R.normal(0,.010); Z.append([zt(t)+c,zt(t)+c+R.normal(0,.006),zt(e)+c,zt(e)+c+R.normal(0,.006)]); t=e
            q=np.array(Q); lo=ground(q[:,(0,3) if sd==0 else (1,2)].reshape(-1,2)+(-1 if sd==0 else 1)*r*.25); dp=float(np.clip((np.array(Z)[:,(0,3)].ravel()-lo).max()+.18,.42,1.7)); slabs(m,q,np.array(Z),mat,joint=.010,round_=.022,deep=dp,bump=.0045,step=.002,tilt=.002,seed=seed*100+71+sd,moss=(.9,3.2),inner=4,corner=.03,tint=(.70,1.06))
