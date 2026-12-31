"""roads, track, pavements, kerbs, markings, race kerbs -> out folder ground/*.npz, cut into pages of 60 m (page = square of the light map)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pickle,glob,shapely
from core import *
from shapely.geometry import Polygon,LineString,box as sbox
from shapely.ops import unary_union
C=Course(); N=C.N; S=np.arange(N); PG=60.; X0,Y0=-760.,-560.; CELL=4.; G=OUT+'/../ground'; os.makedirs(G,exist_ok=True); [os.remove(f) for f in glob.glob(G+'/*.npz')]
page=lambda xy:(np.floor((xy[...,0]-X0)/PG).astype(int),np.floor((xy[...,1]-Y0)/PG).astype(int))
P=pickle.load(open(OUT+'/plan.pkl','rb')); U=P['U']; BD=pickle.load(open(OUT+'/bands.pkl','rb')); band=BD['band']
M={}; F={}      # Mesh per (kind,page)
def mesh(kind,pg): return M.setdefault((kind,pg),Mesh())
q=np.load(OUT+'/ground.npz'); rz=q['road']
def road_z(xy):
    u=(xy[:,0]-X0); v=(xy[:,1]-Y0); i=np.clip(np.floor(u).astype(int),0,rz.shape[1]-2); j=np.clip(np.floor(v).astype(int),0,rz.shape[0]-2); a=np.clip(u-i,0,1); b=np.clip(v-j,0,1); return (rz[j,i]*(1-a)+rz[j,i+1]*a)*(1-b)+(rz[j+1,i]*(1-a)+rz[j+1,i+1]*a)*b
def nrm(xy): h=.8; e=np.array([h,0]); f=np.array([0,h]); n=np.c_[-(road_z(xy+e)-road_z(xy-e))/(2*h),-(road_z(xy+f)-road_z(xy-f))/(2*h),np.ones(len(xy))]; return n/np.linalg.norm(n,axis=1)[:,None]
near=LineString(np.r_[C.c,C.c[:1]]).buffer(66); drive=unary_union([U['1000'],U['1020'],U['3000']]).buffer(.15).buffer(-.15); drv=unary_union([drive,band]).buffer(.4).buffer(-.4).simplify(.03)
houses=unary_union([b[1].buffer(-.7) for b in P['B'] if b[3]-b[2]>3 and b[1].area>25 and b[1].intersects(near)])
# streets run along one of a few directions per leg: paving follows them
leg=[(0,362,'g'),(362,548,'t'),(548,832,'t'),(832,991,'t'),(991,1250,'s'),(1250,1442,'s'),(1442,1674,'s'),(1674,2165,'h'),(2165,N,'g')]; yaw=np.zeros(N); look=np.zeros(N,int)
for i,(a,b,k) in enumerate(leg): t=C.t[a+12:b-12].mean(0); yaw[a:b]=np.arctan2(t[1],t[0]); look[a:b]=i
yaw[991:1250]=np.unwrap(np.arctan2(C.t[991:1250,1],C.t[991:1250,0])).mean()
PAVE={'g':('paving_granite',(1,1,1)),'t':('paving_tile',(.92,.9,.88)),'s':('paving_sett',(1,1,1)),'h':('paving_granite',(.8,.82,.85))}
def spread(poly,kind,mat,lift,cell=CELL,tint=(1,1,1),oriented=False,mats=None):
    """fill a flat area with cells; height follows the street"""
    x0,y0,x1,y1=poly.bounds; ix=np.arange(np.floor((x0-X0)/cell),np.ceil((x1-X0)/cell)); iy=np.arange(np.floor((y0-Y0)/cell),np.ceil((y1-Y0)/cell)); A,B=np.meshgrid(ix,iy); A=A.ravel()*cell+X0; B=B.ravel()*cell+Y0; bx=shapely.box(A,B,A+cell,B+cell); shapely.prepare(poly); hit=shapely.intersects(poly,bx); bx,A,B=bx[hit],A[hit],B[hit]; full=shapely.contains(poly,bx); T={}
    def put(key,xy,tri): T.setdefault(key,[[],[],0]); t=T[key]; t[0].append(xy); t[1].append(tri+t[2]); t[2]+=len(xy)
    lk=look[np.clip(C.sd(np.c_[A+cell/2,B+cell/2])[0].astype(int)%N,0,N-1)] if oriented else np.zeros(len(A),int)
    pi,pj=page(np.c_[A+cell/2,B+cell/2])
    for k in np.nonzero(full)[0]: put((pi[k],pj[k],lk[k]),np.array([(A[k],B[k]),(A[k]+cell,B[k]),(A[k]+cell,B[k]+cell),(A[k],B[k]+cell)]),np.array([(0,1,2),(0,2,3)]))
    part=np.nonzero(~full)[0]; cut=shapely.intersection(bx[part],poly)
    for k,g in zip(part,cut):
        for p in getattr(g,'geoms',[g]):
            if p.geom_type!='Polygon' or p.area<.002: continue
            for t in shapely.constrained_delaunay_triangles(p).geoms:
                v=np.array(t.exterior.coords)[:3]; 
                if np.cross(np.r_[v[1]-v[0],0],np.r_[v[2]-v[0],0])[2]<0: v=v[::-1]
                put((pi[k],pj[k],lk[k]),v,np.array([(0,1,2)]))
    for (a,b,l),(xy,tri,_) in T.items():
        xy=np.concatenate(xy); tri=np.concatenate(tri); m,tn=(mats(l) if mats else (mat,tint)); w=yaw[(leg[l][0]+leg[l][1])//2] if oriented else 0; c_,s_=np.cos(w),np.sin(w); uv=np.c_[xy[:,0]*c_+xy[:,1]*s_,-xy[:,0]*s_+xy[:,1]*c_]; mesh(kind,(a,b)).add('solid',np.c_[xy,road_z(xy)+lift],tri,uv,m,nrm=nrm(xy),tint=tn)
def ribbon(kind,s,d0,d1,mat,lift,uvs=None,tint=(1,1,1),h=None):
    """strips along the lap: s (n,), left and right edges d0>d1 (n,), cut at the pages"""
    s=np.asarray(s,float); d0=np.broadcast_to(np.asarray(d0,float),s.shape); d1=np.broadcast_to(np.asarray(d1,float),s.shape); a=C.pos(s,d0)[:,:2]; b=C.pos(s,d1)[:,:2]; l=np.r_[0,np.cumsum(np.hypot(*np.diff((a+b)/2,axis=0).T))]+s[0]; tn=np.broadcast_to(np.asarray(tint,float),(len(s),3))
    m=(a[:-1]+b[1:])/2; pi,pj=page(m)
    for pg in sorted(set(zip(pi.tolist(),pj.tolist()))):
        k=np.nonzero((pi==pg[0])&(pj==pg[1]))[0]; xy=np.stack([b[k],b[k+1],a[k+1],a[k]],1).reshape(-1,2); uv=np.stack([np.c_[l[k],d1[k]],np.c_[l[k+1],d1[k+1]],np.c_[l[k+1],d0[k+1]],np.c_[l[k],d0[k]]],1).reshape(-1,2); t=np.stack([tn[k],tn[k+1],tn[k+1],tn[k]],1).reshape(-1,3); o=np.arange(len(k))[:,None]*4; mesh(kind,pg).add('solid',np.c_[xy,road_z(xy)+lift],np.r_[o+[0,1,2],o+[0,2,3]],uv,mat,nrm=nrm(xy),tint=t)
# ---- road outside the track strip, pavement
track=BD['track'].buffer(-.03); spread(drv.intersection(near).difference(track),'road','asphalt',0.)
pv=near.difference(drv.buffer(.17)).difference(houses); spread(pv,'pave',None,.15,oriented=True,mats=lambda l:PAVE[leg[l][2]])
# ---- track: new asphalt, darker with rubber along the racing line
R=np.load(OUT+'/raceline.npz'); rd,rv=R['d'],R['v']; dv=np.gradient(np.r_[rv[-20:],rv,rv[:20]])[20:-20]; brake=np.clip(-dv/.35,0,1); w=np.hanning(33)[1:-1]; w/=w.sum(); brake=np.convolve(np.r_[brake[-15:],brake,brake[:15]],w,'valid'); cs=np.clip(np.abs(C.curv)/.04,0,1); rub=.16+.22*np.maximum(brake,cs*.7)
sg=[0]; 
while sg[-1]<N: sg.append(sg[-1]+(1 if abs(C.at('curv',sg[-1]))>.008 else 2))
sg=np.minimum(np.array(sg),N).astype(float); f=np.linspace(-1,1,13)
def tn(s,d): i=(s%N).astype(int)%N; g=1-rub[i]*(np.exp(-((d-rd[i]-.75)/.55)**2)+np.exp(-((d-rd[i]+.75)/.55)**2)); return np.c_[g,g,g*1.01]
hwm=C.at('hwL',sg)
for a,b in zip(f,f[1:]):
    s=sg; d1,d0=a*hwm,b*hwm; A=C.pos(s,d0)[:,:2]; B=C.pos(s,d1)[:,:2]; pi,pj=page((A[:-1]+B[1:])/2); t0,t1=tn(s,d0),tn(s,d1)
    for pg in sorted(set(zip(pi.tolist(),pj.tolist()))):
        k=np.nonzero((pi==pg[0])&(pj==pg[1]))[0]; st=lambda u,v:np.stack([v[k],v[k+1],u[k+1],u[k]],1); xy=st(A,B).reshape(-1,2); uv=st(np.c_[s,d0],np.c_[s,d1]).reshape(-1,2); o=np.arange(len(k))[:,None]*4; mesh('track',pg).add('solid',np.c_[xy,road_z(xy)+.004],np.r_[o+[0,1,2],o+[0,2,3]],uv,'asphalt_new',nrm=nrm(xy),tint=st(t0,t1).reshape(-1,3))
# ---- kerb stones and the concrete gutter in front of them
inside=unary_union([b[1].buffer(.1) for b in P['B'] if b[3]-b[2]>3 and b[1].area>25 and b[1].intersects(near)]); ng=0
for pg_ in getattr(drv,'geoms',[drv]):
    pg_=shapely.geometry.polygon.orient(pg_,1.)
    for ring in [pg_.exterior,*pg_.interiors]:
        r=np.array(shapely.segmentize(ring,2.5).coords)[:-1]
        if len(r)<4: continue
        e=np.roll(r,-1,0)-r; e/=np.maximum(np.hypot(*e.T),1e-9)[:,None]; no=np.c_[e[:,1],-e[:,0]]; no=no+np.roll(no,1,0); no/=np.maximum((no**2).sum(1)/2,.35)[:,None]*1.; l=np.r_[0,np.cumsum(np.hypot(*(np.roll(r,-1,0)-r).T))]      # no points out of the road
        n1=np.roll(np.arange(len(r)),-1); mid=(r+r[n1])/2; ok=shapely.contains(near,shapely.points(mid))&~shapely.contains(inside,shapely.points(mid)); inb=shapely.contains(band.buffer(.3),shapely.points(mid)); pi,pj=page(mid)
        prof=[(0.,-.02),(0.,.125),(.025,.15),(.185,.15)]; vv=np.r_[0,np.cumsum([np.hypot(a[0]-b[0],a[1]-b[1]) for a,b in zip(prof,prof[1:])])]
        for i in np.nonzero(ok)[0]:
            j=n1[i]; zi=road_z(r[[i,j]])
            for a in range(3):
                (o0,h0),(o1,h1)=prof[a],prof[a+1]; p=[np.r_[r[j]+no[j]*o0,zi[1]+h0],np.r_[r[i]+no[i]*o0,zi[0]+h0],np.r_[r[i]+no[i]*o1,zi[0]+h1],np.r_[r[j]+no[j]*o1,zi[1]+h1]]; mesh('kerb',(int(pi[i]),int(pj[i]))).add('solid',p,[(0,1,2),(0,2,3)],[(-l[i+1],vv[a]),(-l[i],vv[a]),(-l[i],vv[a+1]),(-l[i+1],vv[a+1])],'kerb_granite',tint=(1,1,1))
            if not inb[i]:
                p=np.array([r[i]-no[i]*.42,r[j]-no[j]*.42,r[j]-no[j]*.0,r[i]-no[i]*.0]); mesh('kerb',(int(pi[i]),int(pj[i]))).add('solid',np.c_[p,road_z(p)+.004],[(0,1,2),(0,2,3)],[(l[i],0),(l[i+1],0),(l[i+1],.42),(l[i],.42)],'concrete',nrm=(0,0,1),tint=(.8,.8,.78))
                if int(l[i]/22)!=int(l[i+1]/22):
                    ng+=1; c_=(r[i]+r[j])/2; ex=e[i]*.3; nn=no[i]/np.hypot(*no[i]); p=np.array([c_-ex-nn*.40,c_+ex-nn*.40,c_+ex-nn*.02,c_-ex-nn*.02]); mesh('kerb',(int(pi[i]),int(pj[i]))).add('solid',np.c_[p,road_z(p)+.010],[(0,1,2),(0,2,3)],[(0,0),(.6,0),(.6,.38),(0,.38)],'grate',nrm=(0,0,1))
# ---- painted lines
W='line_white'; full=np.arange(0,N+1,1.); hwf=C.at('hwL',full); Z=.0105
for sd in (1,-1): d=sd*(hwf-.14); ribbon('marks',full,d+.06,d-.06,W,Z)
def rect(kind,s0,s1,d0,d1,mat,lift,**k):
    s=np.linspace(s0,s1,max(2,int(np.ceil((s1-s0)/2.))+1)); ribbon(kind,s,max(d0,d1),min(d0,d1),mat,lift,**k)
n_=26; w_=2*float(C.at('hwL',0))/n_
for r_ in range(2):
    for i in range(n_):
        if (i+r_)%2==0: rect('marks',r_*w_-w_,r_*w_,-6.5+i*w_,-6.5+(i+1)*w_,W,.0165)
for g in range(16):
    s0=-10.-8*g; dc=2.7 if g%2==0 else -2.7
    rect('marks',s0-.12,s0,dc-1.25,dc+1.25,W,.012); [rect('marks',s0-1.,s0-.12,dc+e_*1.25-.06,dc+e_*1.25+.06,W,.012) for e_ in(1,-1)]
# the real markings of the city data where they exist (Harumi-dori, Sukiyabashi, Kajibashi)
FR=[o for f_ in sorted(glob.glob(DATA+'/frn_*.pkl')) for o in pickle.load(open(f_,'rb'))['objs']]; polys=[(o['attr'].get('function'),Polygon(p[3][:,:2]).buffer(0)) for o in FR for p in o['polys']]; polys=[(k,p) for k,p in polys if p.area>.004]; cen=np.array([p.representative_point().coords[0] for _,p in polys]); fs,fd=C.sd(cen); fs=fs.astype(int)%N
have=np.zeros(N,bool)
for i in fs[np.abs(fd)<13]: have[np.arange(i-9,i+10)%N]=True
for (k,p),i,d in zip(polys,fs,fd):
    lim=C.at('hwL',i); on=abs(d)<lim-.1; 
    if on and (i>2170 or i<20): continue
    wear=.86 if k in('1110',) else (.30 if on else .85); lift=(.0112 if on else .0065)
    if not near.contains(shapely.Point(cen[0])) and not near.intersects(p): continue
    for q_ in getattr(shapely.segmentize(p,4.),'geoms',[shapely.segmentize(p,4.)]):
        if q_.geom_type!='Polygon': continue
        for t in shapely.constrained_delaunay_triangles(q_).geoms:
            v=np.array(t.exterior.coords)[:3]
            if np.cross(np.r_[v[1]-v[0],0],np.r_[v[2]-v[0],0])[2]<0: v=v[::-1]
            pi,pj=page(v.mean(0)[None]); mesh('marks',(int(pi[0]),int(pj[0]))).add('solid',np.c_[v,road_z(v)+lift],[(0,1,2)],v,'line_white',nrm=(0,0,1),tint=(wear,)*3)
print('real markings',len(polys),'metres of lap with them',have.sum())
# crossings: zebra on the course before and after, old lane dashes on the unused lanes
kx=np.array([shapely.contains_xy(U['1020'],*C.c[i]) for i in range(N)]); ed=np.nonzero(np.diff(np.r_[kx[-1],kx].astype(int)))[0]; zb=[]
runl={}      # length of the crossing on both sides of each change
for q_,i in enumerate(ed): a,b=(i,ed[(q_+1)%len(ed)]) if kx[i] else (ed[q_-1],i); runl[i]=(b-a)%N
for i in ed:
    if runl[i]<11 or have[i]: continue
    up=kx[i]; s0,s1=(i-5.2,i-1.2) if up else (i+1.2,i+5.2); 
    if any(abs((s0-z+N/2)%N-N/2)<9 for z in zb) or abs((s0+N/2)%N-N/2)<14: continue
    zb.append(s0); kl,kr=C.at('kerbL',s0),C.at('kerbR',s0); 
    for d in np.arange(-kr+.6,kl-.9,.9):
        ontrack=abs(d+.22)<C.at('hwL',s0); wear=.8+.12*np.sin(d*7.3+s0); rect('marks',s0,s1,d,d+.45,W,.0115 if ontrack else .0065,tint=(wear*(.86 if ontrack else 1),)*3)
print('zebra crossings',len(zb),'grates',ng)
for s in range(0,N,10):
    if any((s-z+12)%N<22 for z in zb) or kx[s] or have[s]: continue
    for sd,k in((1,'kerbL'),(-1,'kerbR')):
        kb=float(C.at(k,s)); hw=float(C.at('hwL',s))
        for q_ in (3.25,6.5,9.75,13.):
            if hw+2.6<q_<kb-2.4 and not(sd>0 and 1900<s<2150): rect('marks',s,s+5,sd*q_-.075,sd*q_+.075,W,.0065,tint=(.85,)*3)
        if kb-hw>3 and not(sd>0 and 1900<s<2150): rect('marks',s,s+10,sd*(kb-1.)-.07,sd*(kb-1.)+.07,W,.0065,tint=(.85,)*3)
# pit lane on the left of Harumi-dori
sp=np.arange(1925,2139,1.); base=C.at('hwL',sp); 
PL=json.load(open(OUT+'/../props/pitlane.json'))['pit'] if os.path.exists(OUT+'/../props/pitlane.json') else None; edge=(lambda q:np.interp(q,PL['lane_outer_from']+np.arange(len(PL['lane_outer'])),PL['lane_outer'])) if PL else (lambda q:C.at('kerbL',q)-.3)
sl_=np.arange(1942,2123,1.); mid=C.at('barL',sl_)+4.3; ribbon('marks',sl_,mid+.12,mid,W,.0065)      # fast lane | working lane
for s0 in (1939.,2124.5): rect('marks',s0,s0+.3,float(C.at('barL',s0))+.45,float(edge(s0))-.35,W,.0065)      # speed limit starts and ends
for a,b in((1915,1932),(2131,2148)): ss=np.arange(a,b+1,1.); ribbon('marks',ss,C.at('hwL',ss)+.4,C.at('hwL',ss)+.28,'line_yellow',.0065)
for g in (PL['garages'] if PL else []):      # one working place in front of every garage
    m=float(g[0]); d1=float(edge(m))-.45; d0=float(C.at('barL',m))+4.75
    for q in (m-2.55,m+2.55): rect('marks',q-.05,q+.05,d0,d1,W,.0065)
    rect('marks',m-2.5,m+2.5,d0,d0+.1,W,.0065); rect('marks',m+1.9,m+2.0,d0+.5,d1-.4,'line_yellow',.0065)
# blocks for the blind on the pavement
for sd,k in((1,'kerbL'),(-1,'kerbR')):
    run=[]
    for s in list(range(N))+[None]:
        ok=False
        if s is not None:
            kb=float(C.at(k,s)); d=sd*(max(kb,float(C.at('barL' if sd>0 else 'barR',s))+.5)+2.35); p=C.pos(s,d)[None,:2]; ok=surface(p)[0] in(0,3) and shapely.contains_xy(pv,*(p[0])) and shapely.contains_xy(pv,*(C.pos(s,d+sd*.5)[:2]))
        if ok: run.append((s,d))
        else:
            if len(run)>8: ss=np.array([a for a,_ in run],float); dd=np.convolve(np.pad([b for _,b in run],4,mode='edge'),np.ones(9)/9,'valid'); ribbon('marks',ss,dd+.15,dd-.15,'tactile',.156)
            run=[]
# ---- raised race kerbs: inside at the apex, outside at entry and exit
def rkerb(a,b,sd):
    s=np.arange(a,b+.1,.75); hw=C.at('hwL',s); pr=np.array([(-.02,.004),(.12,.032),(.5,.056),(.72,.058),(.76,.0)])*1.; e_=np.clip(np.minimum(s-a,b-s)/2.2,0,1)
    for i in range(len(s)-1):
        col=(.62,.035,.03) if int((s[i]-a)/1.5+1e-6)%2==0 else (1.05,1.05,1.03)
        for (o0,h0),(o1,h1) in zip(pr,pr[1:]):
            q=np.array([C.pos(s[i],sd*(hw[i]+o0)),C.pos(s[i+1],sd*(hw[i+1]+o0)),C.pos(s[i+1],sd*(hw[i+1]+o1)),C.pos(s[i],sd*(hw[i]+o1))]); q[:,2]=road_z(q[:,:2])+np.array([h0*e_[i],h0*e_[i+1],h1*e_[i+1],h1*e_[i]])+.0125; uv=[(s[i]-a,o0),(s[i+1]-a,o0),(s[i+1]-a,o1),(s[i]-a,o1)]
            if sd<0: q,uv=q[::-1],uv[::-1]
            pi,pj=page(q.mean(0)[None,:2]); mesh('rkerb',(int(pi[0]),int(pj[0]))).add('solid',q,[(0,1,2),(0,2,3)],uv,'kerb_paint',tint=col)
i=0; cu=np.convolve(np.r_[C.curv[-4:],C.curv,C.curv[:4]],np.ones(9)/9,'valid'); on=np.abs(cu)>.02; ed=np.nonzero(np.diff(np.r_[on[-1],on].astype(int)))[0]
for a in ed:
    if on[a]:
        b=a
        while on[b%N]: b+=1
        sd=1 if cu[a%N]>0 else -1; print('corner kerb',a,b,'left' if sd>0 else 'right'); rkerb(a-3,b+3,sd); rkerb(b+6,b+30,-sd); rkerb(a-30,a-9,-sd)
# ---- the rest of the district, plain
far=sbox(-740,-540,680,800).difference(near.buffer(-.05)); other=far.intersection(drive); spread(other,'far','asphalt',-.01,cell=12.); spread(far.difference(drive.buffer(.05)),'far','paving_tile',.13,cell=20.,tint=(.55,.55,.56))
def tidy(m):
    """no slivers, every face looks the way of its normal"""
    for b in m.b.values():
        p,n,t=np.concatenate(b['pos']).astype(float),np.concatenate(b['nrm']),np.concatenate(b['tri']); c=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]); t=np.where(((c*n[t].mean(1)).sum(1)<0)[:,None],t[:,::-1],t)[np.linalg.norm(c,axis=1)>2e-6]; b['tri']=[t]
tot={}
for (k,(a,b)),m in M.items(): tidy(m); m.save('%s/%s_%d_%d.npz'%(G,k,a,b)); c_=sum(m.count().values()); t=tot.setdefault(k,[0,0]); t[0]+=1; t[1]+=c_
print({k:tuple(v) for k,v in tot.items()},'triangles',sum(v[1] for v in tot.values()))
