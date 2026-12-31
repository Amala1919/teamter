"""track width, barriers, kerbs, pit; ground heights; the list of building fronts -> out/course.npz, ground.npz, fronts.json"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pickle,glob,json,numpy as np,shapely
from core import *
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union
from scipy.spatial import cKDTree
P=pickle.load(open(OUT+'/plan.pkl','rb')); U=P['U']; q=np.load(OUT+'/course0.npz'); c,t,n,z,cur=[q[k].copy() for k in('c','t','n','z','curv')]; L,R=q['L'].copy(),q['R'].copy(); N=len(c)
def sm(v,k): w=np.hanning(2*k+3)[1:-1]; w/=w.sum(); return np.convolve(np.r_[v[-k:],v,v[:k]],w,'valid')
def frame(c):
    t=np.roll(c,-1,0)-np.roll(c,1,0); t/=np.hypot(*t.T)[:,None]; return t,np.c_[-t[:,1],t[:,0]]
drive=unary_union([U['1000'],U['1020'],U['3000']]).buffer(.15).buffer(-.15); walk=U['2000']
def cast(p,k,poly,m=40):
    x=LineString([p,p+k*m]).difference(poly); 
    if x.is_empty: return m
    return Point(p).distance(x)
# clean kerb distances: in crossings carry the street's own kerb across
def clean(v):
    v=np.nan_to_num(v,nan=40.); m=np.array([np.median(np.take(v,range(i-60,i+61),mode='wrap')) for i in range(N)]); bad=v>m+1.6; i=np.arange(N); g=~bad; return np.interp(i,i[g],v[g],period=N)
L,R=clean(L),clean(R)
# Harumi-dori: the track keeps to the right so that the pit lane fits on the left
S=np.arange(N); pit=np.clip((S-1905)/40,0,1)*np.clip((2150-S)/22,0,1); sh=4.3*sm(pit,18); c=c-n*sh[:,None]; L,R=L+sh,R-sh; t,n=frame(c); hd=np.unwrap(np.arctan2(t[:,1],t[:,0])); cur=((np.roll(hd,-3)-np.roll(hd,3)+np.pi)%(2*np.pi)-np.pi)/6
# half width of the track: at most 6.5 m, in the narrow lane by the glass hall kerb plus 1 m of pavement each side
hw=np.minimum(np.minimum(L,R)-.25,6.5); nar=(np.minimum(L,R)<3.8); hw=np.where(nar,np.minimum(L,R)+1.1,hw); hw=sm(np.maximum(hw,4.0),10)
k=sm(np.abs(cur),10); turn=np.clip(k/.035,0,1); left=sm(np.clip(cur/.035,0,1),12); right=sm(np.clip(-cur/.035,0,1),12)
bL=hw+1.0+right*5.0; bR=hw+1.0+left*5.0        # room on the outside of the corners
lim=lambda b,k_: np.minimum(b,np.maximum(k_+.9,hw+.8)); 
# at crossings the outside may use the whole crossing
rawL=np.array([cast(p,k_,drive) for p,k_ in zip(c,n)]); rawR=np.array([cast(p,-k_,drive) for p,k_ in zip(c,n)])
bL=np.minimum(bL,np.maximum(sm(rawL,3)+.9,hw+.8)); bR=np.minimum(bR,np.maximum(sm(rawR,3)+.9,hw+.8)); bL,bR=sm(bL,8),sm(bR,8)
bad=[(i,'L' if sd>0 else 'R') for i in range(N) for sd,b in((1,bL),(-1,bR)) if walk.contains(Point(c[i]+sd*n[i]*(b[i]-1.3)))]
print('barrier stands more than 1.3 m into the pavement at',len(bad),'metres',sorted({b[0]//20*20 for b in bad}))
G=[(b[0],b[1],b[2],b[3]) for b in P['B'] if b[1].area>4]; tr=shapely.STRtree([g[1] for g in G])
hit=[(i,G[j][0]) for i in range(N) for sd,b in((1,bL),(-1,bR)) for j in tr.query(Point(c[i]+sd*n[i]*(b[i]+.4))) if G[j][1].contains(Point(c[i]+sd*n[i]*(b[i]+.4))) and G[j][3]-G[j][2]>3]; print('barrier inside a building:',len(hit),hit[:4])
pitL=np.where((S>=1925)&(S<=2138),1.,0.)
np.savez(OUT+'/course.npz',c=c,t=t,n=n,z=z,curv=cur,hwL=hw,hwR=hw,barL=bL,barR=bR,kerbL=L,kerbR=R,pit=pitL)
print('half width',hw.min().round(1),hw.max().round(1),'narrow part s',S[nar].min(),S[nar].max(),'corners s',[int(a) for a in S[(k>np.roll(k,1))&(k>=np.roll(k,-1))&(k>.03)]])
# ---- ground heights on a 1 m grid: nearest street points, close to the course its own smooth height
V=[];K=[]
for f in sorted(glob.glob(DATA+'/tran_*.pkl')):
    for o in pickle.load(open(f,'rb'))['objs']:
        for p in o['polys']:
            if p[3][:,2].mean()<6.6: V.append(p[3]); K.append(np.full(len(p[3]),p[2]=='2000'))
V=np.concatenate(V);K=np.concatenate(K); road=V[~K]; T=cKDTree(road[:,:2]); x0,y0=-760.,-560.; X,Y=np.meshgrid(np.arange(x0,700,1.),np.arange(y0,820,1.)); XY=np.c_[X.ravel(),Y.ravel()]
d,j=T.query(XY,k=8,workers=4); w=1/(d+1.)**2; h=(road[j,2]*w).sum(1)/w.sum(1); d,j=cKDTree(c).query(XY,workers=4); 
wz=1/(d+1.); a=np.clip((38-d)/14,0,1); h=h*(1-a)+z[j]*a
g=h.reshape(X.shape); from scipy.ndimage import gaussian_filter; g=np.where(a.reshape(X.shape)>.99,g,gaussian_filter(g,2.5))
kind=np.zeros(len(XY),np.uint8); pts=shapely.points(XY)
for k_,u in((1,U['1000'].union(U['3000'])),(2,U['1020']),(3,walk)): shapely.prepare(u); kind[shapely.contains(u,pts)]=k_
kind=kind.reshape(X.shape); lift=np.where((kind==1)|(kind==2),0,.15); np.savez_compressed(OUT+'/ground.npz',z=(g+lift).astype(np.float32),road=g.astype(np.float32),kind=kind,x0=x0,y0=y0,step=1.)
# ---- building fronts seen from the course
CR=Course(OUT+'/course.npz'); F=[]
for bid,poly,lo,hi in G:
    if hi-lo<5 or poly.distance(LineString(np.r_[c,c[:1]]))>62: continue
    for pg in (poly.geoms if poly.geom_type=='MultiPolygon' else [poly]):
        pg=shapely.geometry.polygon.orient(pg.simplify(.45),1.); e=np.array(pg.exterior.coords)
        for p0,p1 in zip(e,e[1:]):
            l=np.hypot(*(p1-p0)); 
            if l<2.2: continue
            nn=np.array([p1[1]-p0[1],p0[0]-p1[0]])/l; m=(p0+p1)/2; s_,d_=CR.sd(m[None]); s_=int(s_[0])%N; v=c[s_]-m; dist=np.hypot(*v)
            if dist>62 or v@nn/max(dist,1e-6)<.45: continue
            see=0
            for a in(.2,.5,.8):
                o=p0+(p1-p0)*a+nn*.6; ln=LineString([o,c[s_]]); see+=not any(G[k_][3]-G[k_][2]>4 and G[k_][1].intersection(ln).length>.6 for k_ in tr.query(ln))
            if see<2: continue
            F.append(dict(b=bid,p0=p0.round(3).tolist(),p1=p1.round(3).tolist(),n=nn.round(4).tolist(),len=round(l,2),z0=round(float(ground(m[None]+nn*.5)[0]),2),z1=round(hi,2),s=s_,side='L' if d_[0]>0 else 'R',dist=round(float(dist),1)))
F.sort(key=lambda f:(f['side'],f['s'])); [f.__setitem__('id',i) for i,f in enumerate(F)]; json.dump(F,open(OUT+'/fronts.json','w'))
print(len(F),'fronts on',len({f['b'] for f in F}),'buildings, total width',round(sum(f['len'] for f in F)),'m')
from PIL import Image,ImageDraw
Z=2.2; f=lambda p:[((x+520)*Z,(560-y)*Z) for x,y in np.asarray(p)[:,:2]]; im=Image.new('RGB',(int(1000*Z),int(900*Z)),'white'); dr=ImageDraw.Draw(im)
def poly(g,col):
    for p in getattr(g,'geoms',[g]):
        if p.geom_type=='Polygon': dr.polygon(f(p.exterior.coords),fill=col); [dr.polygon(f(h.coords),fill='white') for h in p.interiors]
poly(walk,'#d9cfc0'); poly(drive,'#8d8d8d'); [poly(g[1],'#eef') for g in G if g[3]-g[2]>4]
for sd,b in((1,bL),(-1,bR)): dr.line(f(np.r_[c+sd*n*b[:,None],(c+sd*n*b[:,None])[:1]]),fill='red',width=2); dr.line(f(c+sd*n*hw[:,None]),fill='white',width=1)
for x in F: dr.line(f([x['p0'],x['p1']]),fill='blue',width=4)
for s in range(0,N,100): x,y=f([c[s]])[0]; dr.text((x,y),str(s),fill='black')
im.save(OUT+'/track.png')
# ---- the strip between the barriers is level with the road (temporary paving where it takes some pavement)
def strip(a,b):
    out=[]
    for i in range(0,N,8):
        k_=[(i+j)%N for j in range(10)]; out.append(Polygon(np.r_[c[k_]+n[k_]*a[k_][:,None],(c[k_]-n[k_]*b[k_][:,None])[::-1]]).buffer(0))
    return unary_union(out).buffer(.05).buffer(-.05)
band=strip(bL+.45,bR+.45); trackp=strip(hw,hw); pickle.dump(dict(band=band,track=trackp),open(OUT+'/bands.pkl','wb'))
q=dict(np.load(OUT+'/ground.npz')); shapely.prepare(band); inside=shapely.contains(band,shapely.points(XY)).reshape(X.shape); kd=q['kind']; kd=np.where(inside&(kd!=2),1,kd).astype(np.uint8); q['kind']=kd; q['z']=(q['road']+np.where((kd==1)|(kd==2),0,.15)).astype(np.float32); np.savez_compressed(OUT+'/ground.npz',**q); print('strip area',round(band.area),'track',round(trackp.area))
