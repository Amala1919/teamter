"""The ground as surfaces with clean outlines (site/zones.py): land meshes of every kind, lanes of granite slabs, kerbs -> geo/land/near, geo/land/far, geo/stone/lanes, geo/stone/kerbs
Runs after stone/paths.py (that one makes the tunnels, steps, setts and the axis fields) and before nature/."""
import sys,os; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]+[os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'+q for q in ('stone','halls')]
from slabs import *; from plan import *; from zones import *; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter,distance_transform_edt,map_coordinates; from shapely.ops import linemerge
H=lambda q:ground(q)
LOW=dict(stairs=.16,slab=.085,podium=.085,sett=.085,hill=.085,tunnel=.085,plaza=.085)      # stones lie on these
MAT_=dict(gravel='mix:gravel_court+gravel_walked+soil',sand='mix:pebble_washed+earth_trodden+litter',asphalt='mix:asphalt_old+gravel_walked+soil',yard='mix:gravel_walked+asphalt_old+soil',soil='mix:litter+soil+moss')
def polys(g): return [p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>1e-5]
def cut(polys_,mat,m,z,seed=0,tint=(.9,1.08),round_=.006,deep=.07,moss=(.05,.8),step=.0012):
    """stones of any convex outline: a flat face with a rounded rim"""
    R=np.random.default_rng(seed)
    for p in polys_:
        q=np.array(shapely.geometry.polygon.orient(p,1.).exterior.coords)[:-1]; e=np.linalg.norm(np.roll(q,-1,0)-q,axis=1); q=q[e>.012]
        if len(q)<3 or p.area<.004: continue
        c=q.mean(0); a=unit(q-np.roll(q,1,0)); b=unit(np.roll(q,-1,0)-q); n_=unit(np.c_[-(a+b)[:,1],(a+b)[:,0]]); s=np.maximum((n_*np.c_[-b[:,1],b[:,0]]).sum(1,keepdims=True),.4); r=round_*R.uniform(.7,1.4); j=.004; n=len(q); o=q+n_/s*j; i1=q+n_/s*(j+r); zq=z(q); up=R.normal(0,step)
        V=np.concatenate([np.c_[o,zq-deep],np.c_[o,zq-r*.85+up],np.c_[i1,zq+up],[[*c,float(z(c[None])[0])+up]]]); N=np.concatenate([np.c_[-n_,0*zq],unit(np.c_[-n_,0*zq+.7]),np.c_[0*n_,0*zq+1],[[0,0,1]]]); k=np.arange(n); k2=(k+1)%n; T=np.concatenate([np.c_[k,k2,n+k2],np.c_[k,n+k2,n+k],np.c_[n+k,n+k2,2*n+k2],np.c_[n+k,2*n+k2,2*n+k],np.c_[2*n+k,2*n+k2,np.full(n,3*n)]]); uv=V[:,:2]+R.uniform(0,9,2)
        m.add('solid',V,T,uv,mat,nrm=N,tint=np.full(3,R.uniform(*tint)),size=np.c_[np.r_[np.full(2*n,moss[1]),np.full(n+1,moss[0])],np.ones(3*n+1)])
def lanes(m):
    """running bond in every lane; where two lanes meet the later one is cut"""
    used=None; seed=300; nq=0
    for name,q in LANES.items():
        l=np.array(XY(q['l'])); R=np.random.default_rng(seed); seed+=1; area=lane_poly(q); free=area if used is None else area.difference(used.buffer(.001)); whole=[]; part=[]; d=np.linalg.norm(np.diff(l,axis=0),axis=1); W=q['w']; n=q['n']
        for i,(a,b) in enumerate(zip(l[:-1],l[1:])):
            t=unit(b-a); g=A(-t[1],t[0]); seg=LineString([a-t*(W if i else 0),b+t*(W if i<len(d)-1 else 0)]).buffer(W/2,cap_style='flat')
            ed=np.linspace(-W/2,W/2,n+1)+np.r_[0,R.normal(0,.012,n-1),0]
            for c in range(n):
                s=-W-R.uniform(0,q['len'])
                while s<d[i]+W:
                    e=s+q['len']*R.uniform(.82,1.2); k=[a+t*s+g*ed[c],a+t*e+g*ed[c],a+t*e+g*ed[c+1],a+t*s+g*ed[c+1]]; s=e; P=Polygon(k)
                    if i: P=P.difference(before)
                    if not free.intersects(P): continue
                    if P.area>.98*Polygon(k).area and free.buffer(.002).contains(P): whole.append(k)
                    else: part+=[x for x in polys(P.intersection(free)) if x.area>.01]
            before=seg if i==0 else before.union(seg)
        if whole: Q=np.array(whole); slabs(m,Q,H(Q.reshape(-1,2)).reshape(-1,4),'slab_lane',joint=.008,round_=.005,bump=.0009,step=.0012,tilt=.0009,seed=seed+900,tint=(.90,1.08),moss=(.05,.8),corner=.004,inner=1)
        for x in part:
            if x.convex_hull.area>x.area*1.02: part_=[t for t in shapely.constrained_delaunay_triangles(x).geoms]
            else: part_=[x]
            cut(part_,'slab_lane',m,H,seed=seed+500+nq); nq+=1
        used=area if used is None else used.union(area)
    print('lanes: cut stones',nq)
def kerbs(m,Z):
    """a low row of kerb stones where a made surface meets earth"""
    soft=unary_union([Z['soil'],Z['yard']]).buffer(.03); cnt=0
    for kind,w,up,mat in (('gravel',.15,.045,'q_kerb'),('sand',.14,.03,'q_kerb'),('plaza',.15,.05,'q_kerb'),('asphalt',.15,.11,'concrete_old')):
        L=Z[kind].boundary.intersection(soft); L=linemerge(L) if L.geom_type!='LineString' else L
        for l in getattr(L,'geoms',[L]):
            p=np.array(l.simplify(.06).coords); 
            if l.length<.8: continue
            t=unit(np.diff(p,axis=0)); turn_=np.r_[True,(t[1:]*t[:-1]).sum(1)<.90,True]; k=np.flatnonzero(turn_)
            for a,b in zip(k[:-1],k[1:]):
                q=p[a:b+1]; n=np.linalg.norm(np.diff(q,axis=0),axis=1).sum()
                if n<.5: continue
                line=Line(q,.25); cx=line.at(line.len/2,.3)[0][0]; out=1 if soft.contains(shapely.Point(cx)) else -1; edging(m,line,.0,line.len,*sorted((0.,out*w)),lambda x:H(x)+up,(.75,1.1) if kind!='asphalt' else (.95,1.02),seed=int(7000+cnt),mat=mat,joint=.008,round_=.012,deep=.22,bump=.0012,step=.0022,moss=(.5,2.2),inner=0); cnt+=1
    print('kerb lines',cnt)
def boxed(out,P,T,mat,nrm,tint,lim=.74):
    """ground with its picture laid on from above; steep faces get it from the side, so that it is not drawn out into streaks"""
    P=np.asarray(P,float); f=P[T]; n=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0]); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12); steep=np.abs(n[:,2])<lim; side=np.abs(n[:,0])>np.abs(n[:,1]); nrm=np.broadcast_to(np.asarray(nrm,float),P.shape); tint=np.broadcast_to(np.asarray(tint,float),P.shape)
    for k,uv in ((~steep,lambda p:p[:,:2]),(steep&side,lambda p:p[:,[1,2]]+(3.1,7.7)),(steep&~side,lambda p:p[:,[0,2]]+(5.3,1.9))):
        if k.any(): t=T[k]; u=np.unique(t); re=np.zeros(len(P),int); re[u]=np.arange(len(u)); out.add('solid',P[u],re[t],uv(P[u]),mat,nrm=nrm[u],tint=tint[u])
def land(Z):
    g=np.load(OUT+'/ground.npz'); G=g['z'].astype(float); x0,y0,st=float(g['x0']),float(g['y0']),float(g['step']); ny,nx=G.shape; X=x0+np.arange(nx)*st; Y=y0+np.arange(ny)*st; XX,YY=np.meshgrid(X,Y); R=np.random.default_rng(5)
    noise=lambda s:(lambda a:a/a.std())(gaussian_filter(R.normal(0,1,G.shape),s)); n1,n2,n3=noise(1.2),noise(5),noise(22); near_lines=cKDTree(np.concatenate([l.p for l in (SANDO,HILL,RIGHT,LEFT,END)]+[np.array([hall(u,v) for u in np.arange(-6,78,4.) for v in np.arange(-26,30,4.)])]))
    soil=shapely.contains_xy(Z['soil'],XX,YY)|shapely.contains_xy(Z['yard'],XX,YY); path=distance_transform_edt(soil)*st; inner={k:distance_transform_edt(shapely.contains_xy(Z[k],XX,YY))*st for k in ('gravel','sand','asphalt','yard')}; fade=np.clip(path/.8,0,1); relief=(n1*.012+n2*.03)*fade
    w_soil=np.stack([np.clip(.30+.55*np.clip(path/1.6,0,1)+.18*n2,0,1),np.clip(.95*np.exp(-path/1.1)+.10*n2+.10*(n3>1.1),0,1),np.clip(.33+.24*n3+.16*n2+.25*np.exp(-np.abs(path-.7)/.5),0,1)],-1)
    four=os.path.exists(TEX+'/humus_a.jpg')      # baked ground of the wood (nature/): dark humus between, whole leaves only in drifts and hollows, moss at shaded edges, trodden soil along the ways
    if four:
        MAT_['soil']='mix:litter+soil+moss+humus'; n4=noise(3.2); hollow=np.clip((gaussian_filter(G,8)-G)/.10,-1,1); near_=np.exp(-path/.8)
        w_soil=np.stack([np.clip(.20+.20*n4+.14*n2+.30*hollow-.25*near_,0,1),np.clip(.85*near_+.10*n2+.12*(n3>1.1),0,1),np.clip(.02+.20*(n3-.5)+.10*n4+.28*np.exp(-np.abs(path-.9)/.5),0,1)],-1)
        for e in json.load(open(OUT+'/soil_spots.json')) if os.path.exists(OUT+'/soil_spots.json') else []:      # spots of dark earth, and moss at the feet of trunks (nature/place.py)
            r=e['r']; i0,i1=[int(np.clip((v-x0)/st,0,nx-1)) for v in (e['x']-1.6*r,e['x']+1.6*r)]; j0,j1=[int(np.clip((v-y0)/st,0,ny-1)) for v in (e['y']-1.6*r,e['y']+1.6*r)]
            if i1<=i0 or j1<=j0: continue
            a=(slice(j0,j1+1),slice(i0,i1+1)); f=np.clip(1.5-np.hypot(XX[a]-e['x'],YY[a]-e['y'])/r+.22*n1[a],0,1)*e['s']; w=w_soil[a]
            if e['kind']=='moss': w[...,2]=np.maximum(w[...,2],.85*f); w[...,0]*=1-.6*f
            else: w[...,0]*=1-.85*f; w[...,1]*=1-.3*f; w[...,2]*=1-.7*f
    import fork_stone; fs=fork_stone.SF; fq=fs.to_frame(np.stack([XX,YY],-1)); fm=(fq[...,1]>3.3)&(fq[...,1]<34)&(np.abs(fq[...,0])<16); fl,fr=fs.near(fs.way('LEFT'),*fq[fm].T),fs.near(fs.way('RIGHT'),*fq[fm].T); k=(np.abs(fl[1])>.45)&(np.abs(fr[1])>.45)&(fl[1]<2.6)&(fr[1]>-2.6); k=np.flatnonzero(fm)[k]; f3=w_soil.reshape(-1,3); f3[k,0]=1.; f3[k,1]=.06; f3[k,2]*=.4
    trod=(np.abs(fq[...,0])<3.0)&(fq[...,1]>-1.0)&(fq[...,1]<3.2); relief=relief-.06*trod
    def weight(kind):
        if kind=='soil' : return w_soil
        d=inner.get(kind,path); edge=np.exp(-d/.55); tread=np.clip(.45+.30*n3+.20*n2,0,1)      # earth washed in along the edges; the middle walked finer
        if kind=='gravel': return np.stack([np.clip(.95-.40*tread-.3*edge,0,1),np.clip(.02+.62*tread,0,1),np.clip(.55*edge*(.6+.5*n2)+.08*(n3>1.4),0,1)],-1)
        if kind=='sand':      # the pebbles are worn and full of earth where people walk round the hall, along the eaves where the water drops, and along the kerb
            from shapely.geometry import LineString as LS; M=at('okusha'); W=lambda q:[tuple((M@np.array([a,b,0,1]))[:2]) for a,b in q]; k=(XX>244)&(XX<282)&(YY>-94)&(YY<-54); pt=shapely.points(XX[k],YY[k]); way=np.zeros(XX.shape); drop=np.zeros(XX.shape); far_=lambda l:shapely.distance(LS(l),pt)
            way[k]=np.max([np.exp(-(far_(l)/w)**2) for l,w in (([(253.0,-67.6),(256.2,-65.0),(263.,-63.6),(270.,-65.),(276.,-69.)],1.0),([(252.,-77.),(255.6,-81.2),(265.,-81.6),(271.5,-77.5),(276.,-69.)],.9),([(253.,-67.),(251.8,-61.)],.7),([(255.2,-61.5),(255.8,-66.6)],.8),([(262.,-80.6),(267.5,-82.2),(273.5,-82.6)],.7))],0); drop[k]=np.exp(-(far_(W([(-5.05,-3.9),(-5.05,4.0),(5.05,4.0),(5.05,-3.9)]))/.16)**2); lane=np.clip(way*(.85+.30*n2),0,1); pud=np.zeros(XX.shape)
            for px_,py_,pr in ((268.4,-66.8,1.15),(257.2,-83.6,.85),(271.8,-73.6,.65)): q_=np.hypot((XX-px_)/1.35,YY-py_)/pr+.16*n1+.20*n2; pud=np.maximum(pud,np.clip((1.05-q_)/.22,0,1))      # where water stood: fine silt over the pebbles
            return np.stack([np.clip(.85-.2*n2-.60*lane-.45*edge-.75*pud,0,1),np.clip(.35+.25*n2+.2*n3+.70*lane+.45*edge+.8*drop+.9*pud,0,1),np.clip(.95*edge*(.7+.5*n2)+.10*(n3>1.3),0,1)],-1)
        if kind=='asphalt': return np.stack([np.clip(.9-.3*edge,0,1),np.clip(.10+.5*edge,0,1),np.clip(.6*np.exp(-d/.3)*(.6+.6*n2),0,1)],-1)
        return np.stack([np.clip(.55+.4*n3,0,1),np.clip(.35-.3*n3+.2*n2,0,1),np.clip(.45*edge+.15*n2,0,1)],-1)
    lows=unary_union([Z[k] for k in LOW]); near,far=Mesh(),Mesh(); B=int(16/st); cnt=0
    def bil(a,p): u=(p[:,0]-x0)/st; v=(p[:,1]-y0)/st; return map_coordinates(a,[v,u],order=1,mode='nearest')
    gy_,gx_=np.gradient(G,st); fine_=lambda i,j:(lambda d:1 if d<30 else 4 if d<75 else 16)(near_lines.query([X[i]+8,Y[j]+8])[0])
    for kind,poly in Z.items():
        if poly.is_empty: continue
        lowered=kind in LOW; h=G-(LOW[kind] if lowered else 0)+(relief if kind in('soil','yard') else 0)+(n1*.0035 if kind in('gravel','sand') else 0); g_=poly if lowered else unary_union([poly,poly.buffer(.02).intersection(lows)]); mat=MAT_.get(kind,MAT_['soil']); w3=weight(kind if kind in MAT_ else 'soil'); shapely.prepare(g_)
        for j in range(0,ny-1,B):
            for i in range(0,nx-1,B):
                i2,j2=min(i+B,nx-1),min(j+B,ny-1); tile=box(X[i],Y[j],X[i2],Y[j2])
                if not g_.intersects(tile): continue
                d=near_lines.query([X[i]+8,Y[j]+8])[0]; k=fine_(i,j); full=g_.contains(tile); I=np.unique(np.r_[np.arange(i,i2+1,k),i2]); J=np.unique(np.r_[np.arange(j,j2+1,k),j2]); JJ,II=np.meshgrid(J,I,indexing='ij'); r,c=JJ.shape
                if full: ins=np.ones((r-1)*(c-1),bool); tri=[]
                else:
                    gt=g_.intersection(tile); bx=shapely.box(X[II[:-1,:-1]],Y[JJ[:-1,:-1]],X[II[1:,1:]],Y[JJ[1:,1:]]).ravel(); shapely.prepare(gt); ins=shapely.covers(gt,bx); e=np.flatnonzero(~ins&shapely.intersects(gt,bx)); tri=[t for q in shapely.intersection(bx[e],gt) for p in polys(q) for t in (shapely.constrained_delaunay_triangles(p).geoms)]
                P=np.stack([X[II],Y[JJ],h[JJ,II]],-1).reshape(-1,3); N=unit(np.c_[-gx_[JJ,II].ravel(),-gy_[JJ,II].ravel(),np.ones(r*c)]); Wt=w3[JJ,II].reshape(-1,3); out=near if k==1 else far
                T=grid_tri(r,c)[np.tile(ins,2)]
                if len(T): boxed(out,P,T,mat,N,Wt); cnt+=len(T)
                if tri:
                    V=np.array([np.array(t.exterior.coords)[:3] for t in tri]).reshape(-1,2); a=V.reshape(-1,3,2); s=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,1,1]-a[:,0,1])*(a[:,2,0]-a[:,0,0]); V=np.where((s<0)[:,None,None],a[:,::-1],a).reshape(-1,2); u,inv=np.unique(V.round(5),axis=0,return_inverse=True); boxed(out,np.c_[u,bil(h,u)],inv.reshape(-1,3),mat,unit(np.c_[-bil(gx_,u),-bil(gy_,u),np.ones(len(u))]),np.stack([bil(w3[...,q],u) for q in range(3)],-1)); cnt+=len(tri)
    # walls where ground at full height meets ground that lies lower under stones
    top=unary_union([g for k,g in Z.items() if k not in LOW and not g.is_empty]); edge=top.boundary.intersection(lows.buffer(.004)); nw=0
    for l in getattr(edge,'geoms',[edge]):
        if l.geom_type!='LineString' or l.length<.01: continue
        q=np.array(l.segmentize(.25).coords); t=unit(np.diff(q,axis=0)); mid=(q[1:]+q[:-1])/2; left=A(1,1)*np.c_[-t[:,1],t[:,0]]; inl=shapely.contains_xy(lows,*(mid+left*.03).T)      # lower ground to the left of the line?
        for i in range(len(t)):
            a,b=(q[i],q[i+1]) if not inl[i] else (q[i+1],q[i]); z=bil(G,np.array([a,b])); v=np.array([[*a,z[0]-.30],[*b,z[1]-.30],[*b,z[1]+.004],[*a,z[0]+.004]]); n_=unit(A(b[1]-a[1],a[0]-b[0],0)); d=near_lines.query(a)[0]; (near if d<22 else far).add('solid',v,np.array([[0,1,2],[0,2,3]]),np.c_[np.r_[0,1,1,0]*np.linalg.norm(b-a)+a[0],np.r_[0,0,.3,.3]],MAT_['soil'],nrm=n_,tint=(.25,.95,.45)); nw+=1
    print('wall pieces',nw)
    # skirts once per tile, on the soil grid
    for j in range(0,ny-1,B):
        for i in range(0,nx-1,B):
            i2,j2=min(i+B,nx-1),min(j+B,ny-1); k=fine_(i,j); nb=[fine_(i+a,j+b) if 0<=i+a<nx-1 and 0<=j+b<ny-1 else 99 for a,b in ((0,-B),(0,B),(-B,0),(B,0))]; span=lambda a,b:np.unique(np.r_[np.arange(a,b+1,k),b]); zz=G+relief-(.03 if k>1 else .004)
            for n_,(a,b) in zip(nb,((span(i,i2),j),(span(i,i2)[::-1],j2),(i,span(j,j2)[::-1]),(i2,span(j,j2)))):
                if n_==k: continue      # the neighbour has the same fineness: no crack
                a,b=np.broadcast_arrays(a,b); e=np.c_[X[a],Y[b],zz[b,a]]; v=np.r_[e-(0,0,.9),e]; (near if k==1 else far).add('solid',v,grid_tri(2,len(e)),np.c_[v[:,0]+v[:,1],v[:,2]],MAT_['soil'],nrm=(0,0,1),tint=(.3,.9,.3))
    save('land/near',near); save('land/far',far); print('ground triangles',cnt)
if __name__=='__main__':
    Z=zones(); import wood; m=Mesh(); lanes(m); wood.heal(m); check(m,'lanes'); save('stone/lanes',m); m=Mesh(); kerbs(m,Z); wood.heal(m); check(m,'kerbs'); save('stone/kerbs',m); land(Z)
