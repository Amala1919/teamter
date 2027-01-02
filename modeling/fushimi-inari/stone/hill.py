"""Floor of the way from the stairs behind the main hall to the inner square. hill_way(): wear on the stones that paths.py has laid; square(): slabs round the inner hall and the slab way in front of it, in the axes of the hall (refs/arch/okusha01: two rows along the front, a way as wide as the front posts, one warm light grey granite, the stones differ only in lightness). Called by paths.py"""
from slabs import *; from plan import *; import joints,shapely
def top(xy):
    """height of the stones of the hill way: a good two centimetres out of the earth (so that no earth lies on their edges), level with the steps where stairs begin and end, and level with the paving of the fork at its end"""
    import fork_stone as F; xy=np.asarray(xy,float).reshape(-1,2); g=ground(xy); s=HILL.sd(xy)[0]; ends=[HILL.sd([(x,y)])[0][0] for x,y in ((72.40,33.2),(83.93,33.3),(87.99,33.3),(92.19,33.4),(102.58,22.1),(114.80,21.5))]; k=np.min([np.clip(np.abs(s-e)/.9,0,1) for e in ends],0); z=g+.004+.020*k*k*(3-2*k); w=np.clip((s-(HILL.len-9.))/5.2,0,1); w=w*w*(3-2*w); f=np.linalg.inv(F.W)[:2]; p=np.c_[xy,np.zeros(len(xy)),np.ones(len(xy))]@f.T; return z*(1-w)+w*(float(F.W[2,3])+F.zz(p[:,0],p[:,1]))
LAY=dict(mat='slab_hill',tint=(.76,1.16),hue=.018)
def filling(name,P,nx,ny,low=-.019,amp=.005,seed=0):
    """earth in the joints: one uneven sheet a good centimetre below the stones. P(a,b) = place on the ground for a, b in 0..1"""
    from scipy.ndimage import gaussian_filter as gf; R=np.random.default_rng(seed); a,b=np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,ny)); q=P(a.ravel(),b.ravel()); n=gf(R.normal(0,1,(ny,nx)),1.2); n/=n.std(); z=(q[:,2] if q.shape[1]>2 else top(q))+low+amp*n.ravel().clip(-1.6,1.1); p=np.c_[q[:,:2],z].reshape(ny,nx,3); m=Mesh.load(GEO+'/stone/%s.npz'%name); t=grid_tri(ny,nx); v=p.reshape(-1,3); f=np.cross(v[t[0,1]]-v[t[0,0]],v[t[0,2]]-v[t[0,0]])[2]<0; k=np.exp(.16*n.ravel())[:,None]*np.array([.80,.74,.66]); m.add('solid',v,t[:,::-1] if f else t,v[:,:2],'soil',nrm=(0,0,1),tint=k); save('stone/'+name,m)
def along(line,s0,s1,half): return lambda a,b:line.at(s0+(s1-s0)*b,(2*a-1)*half)[0]
def hill_way(spans=()):
    for i,(n,s0,s1,h) in enumerate(spans): filling(n,along(HILL,s0,s1,h-.015),max(int(h*2/.22),6),max(int((s1-s0)/.22),4),seed=80+i)
    for n,l,h,s in (('hill0',HILL,2.5,71),('hill01',HILL,3.2,72),('hill1',HILL,2.3,73),('hill2',HILL,.82,74)): joints.worn(n,l,0.,seed=s,half=h,warm=(.78,.735,.655))
def covers():
    """small drain covers in the pebble ground (okusha01, naihaiden04): a pale frame, flush, and a dark grate of bars"""
    m=Mesh(); R=np.random.default_rng(150)
    for x,y,a,w,d in ((252.6,-79.3,.10,.62,.46),(262.3,-62.9,.11,.62,.46),(270.6,-80.4,-.05,.95,.36)):
        z=float(ground([(x,y)])[0])+.007; M=place((x,y,z),a+R.normal(0,.03)); q=Mesh(); f=.055
        for p,s in (((-w/2,-d/2),(w/2,-d/2+f)),((-w/2,d/2-f),(w/2,d/2)),((-w/2,-d/2+f),(-w/2+f,d/2-f)),((w/2-f,-d/2+f),(w/2,d/2-f))): block(q,(*p,-.12),(*s,0.),'concrete_old',.004,tint=(1.15,1.12,1.05))
        block(q,(-w/2+f,-d/2+f,-.12),(w/2-f,d/2-f,-.050),'sumi',.001,tint=(.35,.33,.30)); n=int((w-2*f)/.030); [block(q,(u-.0055,-d/2+f,-.032),(u+.0055,d/2-f,-.004),'iron',.0015,tint=(.62,.50,.42)) for u in np.linspace(-w/2+f+.014,w/2-f-.014,n)]; m.join(q,M)
    heal(m); check(m,'covers'); save('stone/square_covers',m)
def square():
    M=at('okusha'); up=.030; R=np.random.default_rng(140); W2=lambda q:(np.c_[np.asarray(q,float),np.zeros(len(q)),np.ones(len(q))]@M.T)[:,:2]; z=float(M[2,3])+up; tun=[l_ for l_ in (LEFT,RIGHT)]; Q=[]
    def free(q):      # the two ways out of the tunnels keep their own stones
        p=np.concatenate([q,q.mean(0)[None],.5*(q+np.roll(q,-1,0))]); return all((np.abs(l_.sd(p)[1])>.60).all() or (l_.sd(p)[0]>l_.len-.03).any() for l_ in tun)
    def field(x0,x1,y0,y1,w,ln,along):      # running bond in a rectangle of the hall's axes
        e=np.arange(round((y1-y0 if along=='x' else x1-x0)/w)+1); e=(y0 if along=='x' else x0)+e/e[-1]*(y1-y0 if along=='x' else x1-x0); a0,a1=(x0,x1) if along=='x' else (y0,y1)
        for i,(c,d) in enumerate(zip(e[:-1],e[1:])):
            s=a0-R.uniform(.1,.9)*ln
            while s<a1-.01:
                t=s+ln*R.uniform(.72,1.30); t=a1 if a1-t<ln*.35 else t; u,v=max(s,a0),min(t,a1); s=t
                if v-u>.10: q=W2([(u,c),(v,c),(v,d),(u,d)] if along=='x' else [(c,u),(d,u),(d,v),(c,v)]); Q.append(q) if free(q) else None
    AP=(-5.2,5.2,-4.45,4.3); field(*AP,.55,1.05,'x'); wy=-11.35; field(-3.0,-2.72,wy,AP[2],.28,1.3,'y'); field(2.72,3.0,wy,AP[2],.28,1.3,'y'); field(-2.72,2.72,wy,AP[2],.68,1.25,'y'); field(-5.52,-4.28,-6.50,AP[2],.62,.9,'y')
    Q=np.array(Q); m=Mesh(); f=Q[:,1]-Q[:,0]; g=Q[:,3]-Q[:,0]; Q=np.where((f[:,0]*g[:,1]-f[:,1]*g[:,0]>0)[:,None,None],Q,Q[:,::-1]); slabs(m,Q,np.maximum(z,ground(Q.reshape(-1,2))+up*.6).reshape(-1,4),'slab_court',joint=.009,round_=.006,bump=.0011,step=.0016,tilt=.0012,seed=141,tint=(.86,1.12),moss=(.05,1.2),corner=.005,inner=2,deep=.16)
    B=m.b['solid']; k=len(Q); T=np.asarray(B['tint'][0]).reshape(k,-1,3); KIND=np.array([(1.02,1.,.955)])*np.array([1.04,.96,.86,1.0,1.12])[:,None]; T=T*KIND[R.choice(5,k,p=(.34,.18,.20,.20,.08))][:,None]; B['tint'][0]=T.reshape(-1,3).astype('f4'); heal(m); check(m,'square'); save('stone/end',m); [filling('end',lambda a_,b_,X=X,Y=Y:np.c_[W2(np.c_[X[0]+(X[1]-X[0])*a_,Y[0]+(Y[1]-Y[0])*b_]),np.full(len(a_),z)],nx,ny,low=-.011,amp=.005,seed=88+i) for i,(X,Y,nx,ny) in enumerate((((-5.19,5.19),(-4.44,4.29),40,34),((-2.99,2.99),(-11.34,-4.45),24,28),((-5.51,-4.29),(-6.49,-4.45),6,10)))]; a=W2([(0,-12.),(0,4.4)]); joints.worn('end',Line([tuple(a[0]),tuple(a[1])]),0.,seed=145,half=3.0,warm=(.95,.94,.90)); print('stones of the inner square',k); covers()
