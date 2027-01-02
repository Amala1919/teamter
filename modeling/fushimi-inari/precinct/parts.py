"""Parts of the upper precinct: walls of round river stones, stone lanterns, racks with fox tablets, tent, tables, boards, small torii, fences, earth banks. World pieces are drawn round O = (262,-72,60)"""
import sys,os; HP=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[HP+'/halls',HP+'/approach',HP+'/props',HP]; sys.path.insert(1,HP+'/site')
from wood_b import *; import wood; from plan import at,HALLS
from scipy.ndimage import gaussian_filter as gf
O=A(262.,-72.,60.); SG=json.load(open(TEX+'/signs.json'))['precinct']['items']; I4=np.eye(4); PL=[]
def rot(a): return turn('z',a)
def sgn(m,item,w,h,M=I4,t=0.,glow=0.,tint=(1,1,1)):
    """printed field w x h, its middle at the origin of M, facing -y; t = thickness of a white or wooden plate behind it"""
    u0,v0,u1,v1=SG[item]['uv']; P=[(-w/2,-t/2-.0015,-h/2),(w/2,-t/2-.0015,-h/2),(w/2,-t/2-.0015,h/2),(-w/2,-t/2-.0015,h/2)]; q=Mesh(); q.add('sign',P,[(0,1,2),(0,2,3)],[(u0,v0),(u1,v0),(u1,v1),(u0,v1)],'precinct',nrm=(0,-1,0),tint=tint,glow=glow); m.join(q,M)
def boardplate(m,item,w,h,t=.03,M=I4,mat='wood_old',tint=(.9,.75,.6),rim=.02): block(m,(-w/2-rim,-t/2,-h/2-rim),(w/2+rim,t/2,h/2+rim),mat,.004,M=M,tint=tint); sgn(m,item,w,h,M,t+.001)
def done(name,m,limit=None):
    """last look: slivers, count, file"""
    wood.heal(m); n=check(m,name); save('precinct/'+name,m); return m
def put(geo,M,**k): PL.append(dict(geo=geo,m=np.asarray(M,float)[:3].round(5).ravel().tolist(),**k))
def gz(x,y): return float(ground([(x,y)])[0])
def spot(x,y,yaw=0.,z=None,dz=0.): return place((x,y,(gz(x,y) if z is None else z)+dz),math.radians(yaw))
class Path:
    """foot of a wall seen from its face: points from left to right (world x, y), rounded corners; at(s) -> point, direction to the right, outward normal"""
    def __init__(s,pts,r=.9):
        p=np.array(pts,float); q=[p[0]]
        for a,b,c in zip(p[:-2],p[1:-1],p[2:]):
            u,v=unit(a-b),unit(c-b); t=np.linspace(0,1,9)[:,None]; A0,B0=b+u*r,b+v*r; q+=list((1-t)**2*A0+2*t*(1-t)*b+t**2*B0)
        q=np.array(q+[p[-1]]); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; s.len=l[-1]; s.l,s.q=l,q
    def at(s,t):
        t=np.asarray(t,float); e=.05; f=lambda a:np.stack([np.interp(a,s.l,s.q[:,0]),np.interp(a,s.l,s.q[:,1])],-1); d=unit(f(np.minimum(t+e,s.len))-f(np.maximum(t-e,0))); return f(t),d,np.stack([d[...,1],-d[...,0]],-1)
PAL=A((.50,.55,.47),(.62,.66,.58),(.44,.47,.45),(.70,.68,.57),(.56,.61,.60),(.74,.73,.68)) if False else np.array([(.40,.46,.38),(.50,.55,.46),(.33,.37,.34),(.60,.58,.47),(.43,.48,.46),(.66,.64,.57),(.36,.42,.33),(.47,.45,.36)])
def blotch(P,size,seed):
    """soft noise in space, about -2..2, lumps of `size` metres"""
    from scipy.ndimage import gaussian_filter,map_coordinates
    g=gaussian_filter(np.random.default_rng(seed).normal(0,1,(40,40,40)),1.1,mode='wrap'); g/=g.std(); q=(np.asarray(P).reshape(-1,3)/size*1.6)%40; return map_coordinates(g,q.T,order=1,mode='grid-wrap').reshape(np.asarray(P).shape[:-1])
def berm(m,path,base=lambda s:0*s,wide=.34,seed=0,z0=60.,batter=.10):
    """earth, leaves and moss washed against the foot of a wall, so that no stone stands on a bare plane"""
    from scipy.ndimage import gaussian_filter as G
    R=np.random.default_rng(900+seed); s=np.arange(0,path.len+.09,.09).clip(0,path.len); p,d,nn=path.at(s); n=lambda a:(lambda q:q/max(q.std(),1e-9))(G(R.normal(0,1,len(s)),a)); h=np.clip(.085+.040*n(5)+.018*n(1.4),.025,.20); w=np.clip(wide*(.72+.20*n(6)+.10*n(1.5)),.10,wide); K=np.array([-.10,.02,.10,.22,.42,.66,.86,1.]); H_=np.array([1.15,1.,.80,.52,.27,.10,.02,-.25]); b=np.asarray(base(s),float)*np.ones(len(s)); rows=[]
    for k,f in zip(K,H_):
        q=p+nn*(k*w+.015)[:,None]; zz=np.maximum(z0+b,ground(q))+h*f+.006*R.normal(0,1,len(s))*(0<k<1); zz=np.where(made(q+nn*.10),np.minimum(zz,z0+b-.25),zz) if k>.2 else zz; rows.append(np.c_[q,zz]-O)      # not over the kerb
    P=np.stack(rows); flip=unit(np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0)))[...,2].mean()<0; li=np.clip(.45+.25*n(4)[None]+.25*(1-K)[:,None],.05,1.); so=np.clip(.25+.25*n(7)[None]+.35*K[:,None],0,1); mo=np.clip(-.05+.35*n(3)[None]+.25*(1-K)[:,None],0,.8); skin(m,P,'mix:litter+soil+moss+humus',uv=np.stack([np.broadcast_to(s+O[0],P.shape[:2]),np.r_[[np.zeros(len(s))],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=2),0)]],-1),flip=bool(flip),tint=np.stack(np.broadcast_arrays(li,so,mo),-1).reshape(-1,3))
def joints(path,top,base=lambda s:0*s,per=2.2,seed=0,z0=60.,batter=.10):
    """what grows out of a wall: tufts of grass, small ferns, seedlings, cushions of moss; more of it low down and in damp stretches"""
    R=np.random.default_rng(700+seed); L=path.len; n=int(L*float(np.mean(top(np.linspace(0,L,40))-base(np.linspace(0,L,40))))*per*2)
    for s in np.arange(.2,L-.1,.34):      # leaves and crumbs that the wind leaves at the foot of a wall
        s=float(s+R.normal(0,.1)); p,d,nn=path.at(np.array([s])); b=float(np.asarray(base(np.array([s]))).ravel()[0]); o=p[0]+nn[0]*R.uniform(.04,.16); g0,g1=float(ground([o])[0]),float(ground([o+nn[0]*.15])[0]); g0,g1=max(g0,z0+b),max(g1,z0+b); k=R.choice(['plants/crumblit_a','plants/crumblit_b','plants/floor_small_a','plants/floor_small_b','plants/floor_humus_a','plants/floor_thin_a'])
        if not os.path.exists(GEO+'/%s.npz'%k) or R.random()<.25: continue
        sl=math.atan2(g1-g0-.06,.15); y=unit(A(nn[0,0]*math.cos(sl),nn[0,1]*math.cos(sl),math.sin(sl))); x=unit(A(*d[0],0.)); up=np.cross(x,y); up,x=(up,x) if up[2]>0 else (-up,-x); sc=R.uniform(.30,.52); M=np.eye(4); M[:3,0],M[:3,1],M[:3,2],M[:3,3]=x*sc,y*sc*.62,up*sc,A(*o,g0+.062); put(k,M)
    for _ in range(n):
        s=R.uniform(.1,L-.1); b,t=float(base(np.array([s]))[0] if np.ndim(base(np.array([s]))) else base(s)),float(np.asarray(top(np.array([s]))).ravel()[0]); z=b+(t-b)*R.beta(1.1,1.7); damp=.5+.5*math.sin(s*1.3+seed)+.3*math.sin(s*3.1)
        if R.random()>.25+.5*damp: continue
        p,d,nn=path.at(np.array([s])); o=A(*(p[0]-nn[0]*batter*(z-0.)),z0+z); out=A(*nn[0],0.); k=R.choice(['plants/grass_a','plants/grass_b','plants/grass_c','plants/seedling_a','plants/seedling_c','plants/fern_a','plants/fern_c','plants/cushion_a','plants/cushion_c'],p=[.22,.14,.18,.06,.06,.10,.08,.10,.06]); moss='cushion' in k; up=unit(out*(1.6 if moss else .75)+A(0,0,.35 if moss else 1.)+R.normal(0,.12,3)); x=unit(np.cross(up,A(*d[0],0.)+R.normal(0,.5,3))); y=np.cross(up,x); sc=R.uniform(.55,1.) if 'grass' in k or 'seed' in k else R.uniform(.12,.24) if 'fern' in k else R.uniform(.25,.5); M=np.eye(4); M[:3,0],M[:3,1],M[:3,2],M[:3,3]=x*sc,y*sc,up*sc,o+out*(.035 if not moss else .05); put(k,M)
def cobbles(m,path,top,base=lambda s:0*s,size=(.30,.215),seed=0,batter=.10,nr=7,na=14,green=1.,z0=60.,foot=.34):
    """wall of round river stones laid in leaning rows, deep dark joints with earth and moss. top(s), base(s) = heights above z0"""
    R=np.random.default_rng(seed); C=[]; w0,h0=size; z=-.06; j=0; smax=path.len; hi=float(np.max(top(np.linspace(0,smax,200))))
    while z<hi:
        s=R.uniform(-.2,0.); hj=h0*R.uniform(.92,1.06)
        while s<smax:
            w=w0*np.clip(R.normal(1,.27),.50,1.65); c=s+w/2; zc=z+hj/2+.020*R.normal(); 
            if .02<c<smax-.02 and base(c)-.10<zc<top(c)-hj*.30: C.append((c,zc,w*R.uniform(1.0,1.12),hj*R.uniform(1.0,1.30)*(1+.18*(w/w0-1))))
            s+=w*.95
        z+=hj*.90; j+=1
    C=np.array(C); n=len(C); a=np.linspace(0,2*np.pi,na+1); r=np.r_[0,np.sin(np.linspace(0,np.pi/2,nr)[1:]),1.0]; dz=np.r_[1,np.cos(np.linspace(0,np.pi/2,nr)[1:]),-.55]      # dome, then a collar that runs back into the joint
    ph=R.uniform(0,6.28,(n,4)); k=1+.055*np.cos(2*a+ph[:,:1])+.045*np.cos(3*a+ph[:,1:2])+.03*np.cos(5*a+ph[:,2:3]); sq=(np.abs(np.cos(a))**2.5+np.abs(np.sin(a))**2.5)**(-1/2.5); k=k*sq; tl=np.radians(R.normal(0,17,n)-7)[:,None,None]
    U=C[:,2][:,None,None]/2*r[None,:,None]*np.cos(a)[None,None]*k[:,None]; V=C[:,3][:,None,None]/2*r[None,:,None]*np.sin(a)[None,None]*k[:,None]; U,V=U*np.cos(tl)-V*np.sin(tl),U*np.sin(tl)+V*np.cos(tl)
    dep=(.080+.075*R.random(n))[:,None,None]*(C[:,2]/w0)[:,None,None]**.5; g=R.normal(0,1,(n,2)); D=dep*dz[None,:,None]*(1+.16*np.tanh(g[:,0])[:,None,None]*U/(w0/2)+.16*np.tanh(g[:,1])[:,None,None]*V/(h0/2))+.010*np.sin(U*19+ph[:,3][:,None,None])*np.cos(V*23+ph[:,0][:,None,None])*(r[None,:,None]<1)
    p,d,nn=path.at(C[:,0]); d3=np.c_[d,0*d[:,0]]; n3=np.c_[nn,0*nn[:,0]]; zc=C[:,1]; B=np.c_[p-nn*(batter*zc)[:,None],zc+z0]; X=B[:,None,None]+d3[:,None,None]*U[...,None]+A(0,0,1)*V[...,None]+n3[:,None,None]*(D+.02)[...,None]; X=X-O
    du=np.concatenate([X[:,:,1:2]-X[:,:,-2:-1],X[:,:,2:]-X[:,:,:-2],X[:,:,1:2]-X[:,:,-2:-1]],2); dv=np.gradient(X,axis=1); N=unit(np.cross(dv,du)); N[:,0]=unit(n3)[:,None]; s_=np.sign((N*n3[:,None,None]).sum(-1).mean()); N=N*s_; T=grid_tri(nr+1,na+1); T=np.concatenate([T+i*(nr+1)*(na+1) for i in range(n)]); Xf=X.reshape(-1,3); Nf=N.reshape(-1,3); f=np.cross(Xf[T[:,1]]-Xf[T[:,0]],Xf[T[:,2]]-Xf[T[:,0]]); ok=np.linalg.norm(f,axis=1)>1e-9; T,f=T[ok],f[ok]; bad=(f*Nf[T].mean(1)).sum(1)<0; T[bad]=T[bad][:,::-1]
    t=PAL[R.integers(0,len(PAL),n)]*np.exp(R.normal(0,.20,(n,1))); shade=np.interp(r,[0,.55,1.],[1.06,.95,.42])[None,:,None,None]; tn=np.broadcast_to(t[:,None,None]*shade*(1+.05*R.normal(0,1,(n,1,1,3))),X.shape).copy(); up=np.clip(V/(h0/2),-1,1); mo=(np.interp(r,[0,.7,1],[.5,1.3,3.0])[None,:,None]+1.3*np.clip(up,0,1)*r[None,:,None])*np.exp(R.normal(0,.5,(n,1,1)))*green; th=np.r_[0,np.linspace(0,np.pi/2,nr)[1:],np.pi/2+.9][None,:,None]; uv=np.stack([C[:,2][:,None,None]/2*th*np.cos(a)[None,None]+C[:,0][:,None,None]*3.1,C[:,3][:,None,None]/2*th*np.sin(a)[None,None]+C[:,1][:,None,None]*2.3],-1); mat=R.random(n)<.55      # measured along the round of the stone: no streaks at its sides
    b1,b2,b3=blotch(X,.16,seed+1),blotch(X,.045,seed+2),blotch(X,.5,seed+3); tn*=np.exp(.24*b1+.20*b2+.14*b3)[...,None]; pale=np.clip(.35*b2+.45*b1+.55*np.clip(up,-1,1)-.15,0,1)[...,None]*.55; tn=tn*(1-pale)+A(.70,.68,.60)*np.broadcast_to(shade,tn.shape)*pale; wetl=np.clip(.5*b3-.25-.3*up,0,1)[...,None]*.5; tn*=1-wetl      # dust and dried water marks above, dark damp sides below (photograph of the hut of the weighing stones)
    q=Mesh(); G=np.repeat(np.arange(n),(nr+1)*(na+1)); tg=G[T[:,0]]
    for w_,nm in ((mat,'granite_old'),(~mat,'granite_smooth')):
        tt=T[w_[tg]]; u_=np.unique(tt); re=np.full(len(Xf),-1); re[u_]=np.arange(len(u_)); q.add('solid',Xf[u_],re[tt],uv.reshape(-1,2)[u_],nm,nrm=Nf[u_],tint=tn.reshape(-1,3)[u_],size=np.c_[mo.reshape(-1)[u_],np.ones(len(u_))])
    m.join(q)
    # what one sees between the stones
    s=np.linspace(0,smax,max(3,int(smax/.25))); p,d,nn=path.at(s); rows=[]
    for v in np.linspace(0,1,9): zz=base(s)-.25+(top(s)-.03-base(s)+.25)*v; rows.append(np.c_[p-nn*(batter*zz)[:,None]+nn*(.012+.012*R.normal(0,1,len(s)))[:,None],zz+z0]-O)
    P=np.stack(rows); e=(unit(np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0)))[4,len(s)//2]@np.r_[nn[len(s)//2],0])<0; skin(m,P,'soil',flip=bool(e),tint=(.30,.33,.26),size=(2.4,1)); berm(m,path,base,foot,seed,z0) if foot else None; return n
_mg=[]
def made(q):
    """does the point lie on gravel or on the floor of a court? There the loose earth ends"""
    import shapely
    if not _mg: import zones; Z=zones.zones(); _mg.append(shapely.union_all([Z['gravel'],Z['sand'],Z['hill'],Z['stairs']]).buffer(.05))
    return shapely.contains_xy(_mg[0],*np.asarray(q)[:,:2].T)
def bank(m,path,top,far=5.,z0=60.,step=.17,seed=1):
    """earth behind a wall: from its upper edge back to the slope of the hill, without a gap; uneven ground, moss near the stones, bare soil where water runs, leaves in the hollows"""
    from scipy.ndimage import gaussian_filter as G
    s=np.arange(0,path.len+step,step).clip(0,path.len); p,d,nn=path.at(s); R=np.random.default_rng(seed); K=np.r_[0,.10,np.arange(.25,far-.15,.19),far]; n=lambda a:(lambda q:q/max(q.std(),1e-9))(G(R.normal(0,1,(len(K),len(s))),a)); hu=.050*n(3.2)+.016*n(1.); rows=[]; zt=top(s)+z0
    for i,k in enumerate(K): q=p-nn*(.28+k); g=ground(q); w=np.clip(k/far,0,1); w=w*w*(3-2*w); z=np.maximum(g,zt-.10)*(1-w)+g*w+(hu[i]*min(1,k/.5)+.045 if 0<k<far else -.02 if k==0 else -.06); rows.append(np.c_[q,z]-O)
    P=np.stack(rows); on=np.stack([made(r+O) for r in P])
    for j in np.flatnonzero(on.any(0)):      # where a made floor begins behind the wall the earth fills up to it evenly and ends just below it
        i=int(np.argmax(on[:,j])); gz_=float(ground([(P[i,j]+O)[:2]])[0])-O[2]; f=K[:i]/max(K[i],.1); f=f*f*(3-2*f); P[:i,j,2]=(zt[j]-O[2]-.10)*(1-f)+(gz_+.015)*f+.35*hu[:i,j]*np.minimum(1,K[:i]/.5)*(1-f); P[i:,j,2]=np.array([float(v) for v in ground((P[i:,j]+O)[:,:2])])-O[2]-.05
    al=np.r_[[np.zeros(len(s))],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=2),0)]; uv=np.stack([np.broadcast_to(s+O[0],al.shape),al],-1)      # the picture runs along the slope, so it keeps its size where the earth is steep
    up=unit(np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0)))[...,2].mean()<0; e=np.exp(-K/.7)[:,None]; mo=np.clip(-.10+.26*n(.9)+.22*n(2.4)+.35*e,0,.85); li=np.clip(.38+.28*n(1.6)-.16*hu/.05-.15*e,.03,.8); so=np.clip(.40+.30*n(2.8),.05,1); W=np.stack([li,so,mo],-1); W/=W.sum(-1,keepdims=True); skin(m,P,'mix:litter+soil+moss',uv=uv,flip=bool(up),tint=W.reshape(-1,3))
def ferns(geo,org,K,seed=1,s=(.35,.8),near=99.):
    """ferns on a piece of earth: stand on its own points, upright, more of them close to the wall"""
    f=GEO+'/%s.npz'%geo
    if not os.path.exists(f): return
    m=Mesh.load(f); P=np.concatenate([B['pos'][0] for B in m.b.values() if B['n'] and B['n'][0]]); R=np.random.default_rng(seed)
    for i in R.choice(len(P),K,replace=False):
        q=P[i]+A(*org)
        if made(q[None]+A(.35,0,0))[0] or made(q[None]-A(.35,0,0))[0] or made(q[None]+A(0,.35,0))[0] or made(q[None]-A(0,.35,0))[0]: continue      # not in the gravel
        put('plants/fern_%s'%'abcd'[int(R.integers(4))],place((q[0],q[1],q[2]-.03),R.uniform(0,6.28),R.uniform(*s)))
def pickets(m,path,top,s0,s1,h=1.15,pitch=.115,a=.062,z0=60.,back=.16,mat=RED,cap_=True,run=1.82):
    """red fence on a wall: uprights close together between posts, two rails behind, follows the top in steps of one field"""
    R=np.random.default_rng(int(s0*7)+3); n=max(1,int(round((s1-s0)/run))); E=np.linspace(s0,s1,n+1); stick=Mesh(); block(stick,(-a/2,-.018,.07),(a/2,.018,h),mat,.003,1,tint=(1,1,1)); 
    if cap_: block(stick,(-a/2-.002,-.020,h-.085),(a/2+.002,.020,h+.004),'sumi',.003,1)
    for a0,a1 in zip(E[:-1],E[1:]):
        (p0,p1),_,(n0,n1)=path.at(A(a0,a1)); z_=float(np.max(top(np.linspace(a0,a1,7)))); off=back+.10*z_; q0,q1=p0-n0*off,p1-n1*off; L=float(np.linalg.norm(q1-q0)); d=(q1-q0)/L; M=frame(A(*q0,z_+z0)-O,(*d,0),(-d[1],d[0],0),(0,0,1)); k=max(3,int(round(L/pitch))); many(m,stick,[M@move((i+.5)*L/k,0,R.normal(0,.003))@turn('y',R.normal(0,.35)) for i in range(k)],tint=tone())
        sqpost(m,0,.05,-.05,h+.10,.105,.010,mat,M=M); block(m,(-.058,-.008,h+.06),(.058,.108,h+.135),'sumi',.004,M=M)
        for z in (.22,h-.28): bar(m,(0,.045,z),(L,.045,z),.050,.075,mat,M=M,tint=tone())
        bar(m,(-.03,.02,-.02),(L+.03,.02,-.02),.14,.10,'sumi',M=M)
    (p1,),_,(n1,)=path.at(A(s1)); z_=float(top(A(s1))[0]); q1=p1-n1*(back+.10*z_); M=frame(A(*q1,z_+z0)-O,(1,0,0),(0,1,0),(0,0,1)); sqpost(m,0,.05,-.05,h+.10,.105,.010,mat,M=M); block(m,(-.058,-.008,h+.06),(.058,.108,h+.135),'sumi',.004,M=M)
def coping_line(m,path,top,s0,s1,z0=60.,w=.34,h=.10,mat='granite_old',tint=(.50,.50,.47)):
    """dark flat stones that close a wall above"""
    R=np.random.default_rng(3); s=s0
    while s<s1-.1:
        e=min(s1,s+R.uniform(.55,1.0)); (p0,p1),_,(n0,n1)=path.at(A(s+.006,e-.006)); za,zb=float(top(A(s))[0]),float(top(A(e))[0]); q0,q1=p0-n0*(.10*za+.10),p1-n1*(.10*zb+.10); bar(m,A(*q0,za+z0-.02)-O,A(*q1,zb+z0-.02)-O,w*R.uniform(.94,1.06),h*R.uniform(.9,1.1),mat,b=.016,tint=tuple(A(*tint)*R.uniform(.8,1.2)),size=(2.2,1.)) if False else bar(m,A(*q0,za+z0-.02)-O,A(*q1,zb+z0-.02)-O,w*R.uniform(.94,1.06),h*R.uniform(.9,1.1),mat,b=.016,tint=tuple(A(*tint)*R.uniform(.8,1.2))); s=e
def roofcap(m,W,t=.055,up=.05,h=.235,ball=.092,mat='granite_smooth',tint=(1.05,1.05,1.05),n=25):
    """four-sided stone roof of a lantern with curved slopes and lifted corners, and the round dark stone that people lift"""
    u=np.linspace(-1,1,n); U,V=np.meshgrid(u,u); r=np.maximum(np.abs(U),np.abs(V)); c=np.minimum(np.abs(U),np.abs(V)); z=t+h*(1-r)**1.45*.95+h*.05*(1-r)+up*(r**3)*(c/np.maximum(r,1e-6))**2.2; P=np.stack([U*W/2,V*W/2,z],-1); skin(m,P,mat,tint=tint,size=(.6,1.))
    ring=np.r_[np.c_[u,-np.ones(n)],np.c_[np.ones(n),u][1:],np.c_[u[::-1],np.ones(n)][1:],np.c_[-np.ones(n),u[::-1]][1:]]; top_=np.array([np.r_[x*W/2,y*W/2,t+up*min(abs(x),abs(y))**2.2] for x,y in ring]); low=top_*A(.985,.985,0)+np.c_[0*ring,(up*.55*np.minimum(np.abs(ring[:,0]),np.abs(ring[:,1]))**2.2)]; skin(m,np.stack([low,top_]),mat,tint=tuple(A(*tint)*.92),smooth=False); inn=np.c_[ring*W*.24,np.zeros(len(ring))+.012]; skin(m,np.stack([inn,low]),mat,tint=tuple(A(*tint)*.7)); 
def omo_lantern(seed=1):
    """stone lantern with a loose dark ball: base, octagonal shaft, table, fire box with four openings, wide roof; 1.28 m to the roof"""
    m=Mesh(); R=np.random.default_rng(seed); g=dict(mat='granite_smooth'); T=lambda a=1.:tuple(A(1.02,1.02,1.0)*a*R.uniform(.95,1.05)); block(m,(-.27,-.27,-.05),(.27,.27,.10),'granite_old',.018,tint=T(.9)); lathe(m,[(.205,.10),(.215,.15),(.155,.20),(.125,.24),(.118,.62),(.150,.67),(.205,.71),(.215,.755)],'granite_smooth',n=8,crease=10,tint=T()); block(m,(-.21,-.21,.755),(.21,.21,.825),'granite_smooth',.012,tint=T())
    for s in (-1,1):
        for e in (-1,1): block(m,(min(s*.085,s*.155),min(e*.085,e*.155),.825),(max(s*.085,s*.155),max(e*.085,e*.155),1.085),'granite_smooth',.008,tint=T())
    block(m,(-.157,-.157,1.045),(.157,.157,1.10),'granite_smooth',.006,tint=T()); block(m,(-.157,-.157,.822),(.157,.157,.872),'granite_smooth',.006,tint=T()); q=Mesh(); roofcap(q,.66,tint=T()); m.join(q,move(0,0,1.10)); zt=1.10+.055+.235; lathe(m,[(.075,zt-.055),(.085,zt-.02),(.070,zt+.005),(0,zt+.006)],'granite_smooth',n=24,tint=T(.9))
    t=np.linspace(-np.pi/2,np.pi/2,20); rb=.096; lathe(m,[(rb*np.cos(a)*(1+.02*np.sin(3*a)),zt+.092+rb*.96*np.sin(a)) for a in t],'granite_smooth',n=36,tint=(.20,.195,.19),size=(0,.2)); return m
def fox_tablet(seed=0):
    """wooden fox face drawn on by a visitor (sheet ema: 0..19 faces, 20..29 wishes on the back) on a purple cord; hangs from z=0"""
    q=Mesh(); R=np.random.default_rng(seed); fx=Polygon([(-.045,.0),(-.030,-.025),(0,-.019),(.030,-.025),(.045,.0),(.050,-.055),(.034,-.095),(0,-.140),(-.034,-.095),(-.050,-.055)]).buffer(.004); g=R.uniform(.82,1.08); plate(q,fx,.007,'wood_hinoki',.0015,1,upright((0,0,-.045)),tint=(1.15*g,1.2*g,1.3*g)); e=json.load(open(TEX+'/signs.json'))['ema']['items']['e%d'%(seed%30)]; (u0,v0,u1,v1),w,h=e['uv'],e['w'],e['h']; import shapely
    for t in shapely.constrained_delaunay_triangles(fx.buffer(-.0016)).geoms:
        v=np.array(t.exterior.coords)[:3]; v=v if (v[1]-v[0])[0]*(v[2]-v[0])[1]>(v[1]-v[0])[1]*(v[2]-v[0])[0] else v[::-1]; q.add('sign',np.c_[v[:,0],np.full(3,-.0073),v[:,1]-.045],np.array([[0,1,2]]),np.c_[u0+(u1-u0)*(.5+v[:,0]/w),v1+(v1-v0)*(v[:,1]-.005)/h],'ema',nrm=(0,-1,0),tint=(g,g,g))
    tube(q,[(-.012,-.004,-.060),(-.006,-.006,0),(.006,-.006,0),(.012,-.004,-.060)],.0022,('cloth_purple','cloth_red','rope')[int(R.integers(3))] if seed%3==0 else 'cloth_purple',5,ends=False,tint=(1.6,1.6,1.6)); return q
def torii(W=1.6,H=2.0,r=.07,plaque=False,seed=0,foot=.35,words=False,paint='shu_mid'):
    """plain red torii of round posts; W between the posts at the ground, H underside of the upper beam"""
    m=Mesh(); R=np.random.default_rng(seed); ln=.045*W
    for s in (-1,1):
        k=(s*W/2,0),(s*(W/2-ln),0); P=[(s*(W/2-ln*z/H),0,z) for z in np.linspace(foot,H+.01,5)]; tube(m,P,[r]*2+[r*.98]*2+[r*.95],paint,28,tint=tone()); tube(m,[(s*W/2,0,-.1),(s*(W/2-ln*foot/H),0,foot)],[r*1.10,r*1.06],'sumi_foot',28); tube(m,[(s*W/2,0,-.1),(s*W/2,0,.05)],[r*1.5,r*1.38],'footing',24)
    w=W/2+.36*W**.6*.55; zt=H-.19*H**.5; bar(m,(-w*.93,0,zt-r*1.15),(w*.93,0,zt-r*1.15),r*1.05,r*1.95,paint,b=.006,tint=tone()); block(m,(-r*.5,-r*.5,zt+r*.75),(r*.5,r*.5,H+.02),paint,.004)
    x=np.linspace(-1,1,25); lift=.075*W*np.abs(x)**2.6
    for hh,th,wd,e,mt in ((0.,r*1.35,r*1.5,1.10,paint),(r*1.33,r*1.25,r*2.1,1.20,'sumi_old')): bow(m,np.c_[x*w*e,0*x,H+hh+lift*(1.0 if mt==paint else 1.06)],wd,th,mt,b=.006)
    if plaque: bar(m,(0,-r*.9,zt+r*.2),(0,-r*.9,zt+r*.2),.1,.1) if False else boardplate(m,'plaque',.30*W/2.6*1.6,.53*W/2.6*1.6,.05,move(0,-r*1.9,(zt+H)/2+r*1.1)@turn('x',-9),'gold',(.55,.50,.42),.045)
    return m
def table(L=1.8,W=.62,H=.72,mat='wood_dark',tint=(1.2,1.,.9),leg=.07,low=True):
    """long table of boards on four legs"""
    m=Mesh(); n=4
    for i in range(n): block(m,(-L/2,-W/2+i*W/n+.002,H-.035),(L/2,-W/2+(i+1)*W/n-.002,H),mat,.004,tint=tuple(A(*tint)*(.9+.2*((i*7)%3)/2)))
    for s in (-1,1):
        for e in (-1,1): block(m,(s*(L/2-.10)-leg/2,e*(W/2-.06)-leg/2,0),(s*(L/2-.10)+leg/2,e*(W/2-.06)+leg/2,H-.035),mat,.004,tint=tint)
        bar(m,(s*(L/2-.10),-W/2+.05,.16),(s*(L/2-.10),W/2-.05,.16),.045,.06,mat,tint=tint)
    for e in (-1,1): bar(m,(-L/2+.08,e*(W/2-.05),H-.13),(L/2-.08,e*(W/2-.05),H-.13),.03,.09,mat,tint=tint)
    if low: bar(m,(-L/2+.10,0,.165),(L/2-.10,0,.165),.045,.05,mat,tint=tint)
    return m
def tent(L=5.4,W=3.6,ze=2.12,zr=3.15,seed=2):
    """festival tent: steel pipes, white cloth that sags between them and has gone green along the scalloped edge"""
    m=Mesh(); R=np.random.default_rng(seed); st=dict(mat='iron',tint=(1.9,1.95,2.0)); xs=np.linspace(-L/2,L/2,4); pipe=lambda a,b,r=.0165:tube(m,[a,b],r,'iron',12,tint=st['tint'])
    for x in xs:
        for s in (-1,1): pipe((x,s*W/2,0),(x,s*W/2,ze),.019); lathe(m,[(.045,-.01),(.045,.006),(.02,.008)],'iron',at=(x,s*W/2,0),n=14,tint=st['tint']); pipe((x,s*W/2,ze),(x,0,zr)); pipe((x,s*W/2,ze-.55),(x,s*(W/2-.42),ze+.22),.011)
    for s in (-1,1): pipe((-L/2,s*W/2,ze),(L/2,s*W/2,ze)); [pipe((a,s*W/2,ze-.45),(a+e*.45,s*W/2,ze),.010) for a in xs for e in (-1,1) if abs(a+e*.45)<L/2]
    pipe((-L/2,0,zr),(L/2,0,zr)); 
    u=np.linspace(-L/2-.06,L/2+.06,73); ov=.14; wr=gf(R.normal(0,1,(24,73)),(2,5)); wr/=wr.std()
    for s in (-1,1):
        v=np.linspace(0,1,24)[:,None]; sag=.055*np.sin(v*np.pi)*np.abs(np.sin((u+L/2)/(L/3)*np.pi))[None]; Y=s*(v*(W/2+ov)); Z=zr+.022-(zr-ze)*v*(W/2+ov)/(W/2)*1.-sag+.008*wr; P=np.stack([np.broadcast_to(u,(24,73)),np.broadcast_to(Y,(24,73)),Z],-1); d=np.clip(1-.10*np.abs(wr)*(.4+v),.6,1); g=np.clip((v-.72)/.28,0,1)**2; tn=(np.stack([d*(1-.30*g),d*(1-.20*g),d*(1-.42*g)],-1)*1.05); U=np.stack([P[...,0],v*(W/2)*np.ones_like(P[...,0])],-1); skin(m,P,'cloth_white',uv=U,flip=s>0,tint=tn.reshape(-1,3)); B=P-A(0,0,.004); skin(m,B,'cloth_white',uv=U,flip=s<0,tint=(tn*.62).reshape(-1,3))
        e=P[-1]; k=np.linspace(0,1,7)[:,None]; sc=.15+.075*np.abs(np.sin(u*np.pi/.30))[None]; fl=.018*np.sin(u*9+1)[None]*k; Q=np.stack([np.broadcast_to(e[:,0],(7,73)),e[:,1]+s*(.006+fl),e[:,2]-k*sc],-1); t2=np.stack([1-.55*k**1.5,1-.38*k**1.5,1-.68*k**1.5],-1)*np.ones((7,73,1))*(.9+.1*wr[:7,:,None]); skin(m,Q,'cloth_white',flip=s>0,tint=t2.reshape(-1,3)); skin(m,Q-A(0,s*.003,0),'cloth_white',flip=s<0,tint=(t2*.65).reshape(-1,3))
    return m
def box_offer(w=.42,d=.30,h=.46,mat='wood_old',tint=(.95,.72,.5)):
    m=Mesh(); block(m,(-w/2,-d/2,.03),(w/2,d/2,h),mat,.006,tint=tint); [block(m,(-w/2+.03,-d/2+.03+i*(d-.07)/5,h-.004),(w/2-.03,-d/2+.045+i*(d-.07)/5,h+.018),mat,.003,tint=tuple(A(*tint)*.85)) for i in range(6)]; block(m,(-w/2-.01,-d/2-.01,0),(w/2+.01,d/2+.01,.035),mat,.005,tint=tuple(A(*tint)*.8)); return m
