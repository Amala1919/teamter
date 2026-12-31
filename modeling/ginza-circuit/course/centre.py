"""centre line of the course, kerbs and building fronts at every metre -> out/course.npz"""
import pickle,numpy as np,shapely,glob
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import unary_union
from shapely import prepared,STRtree
import os; W=os.path.abspath(os.environ.get('GINZA_WORK',os.path.dirname(os.path.abspath(__file__))+'/../../work/ginza-circuit'))+'/'
P=pickle.load(open(W+'out/plan.pkl','rb')); U=P['U']; drive=unary_union([U['1000'],U['1020'],U['3000']]).buffer(.15).buffer(-.15)
g=np.load(W+'data/course_xy0.npy')
def resample(p,step=1.,closed=False):
    if closed: p=np.r_[p,p[:1]]
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; n=max(2,int(round(s[-1]/step))); u=np.linspace(0,s[-1],n+(0 if closed else 1),endpoint=not closed); return np.c_[np.interp(u,s,p[:,0]),np.interp(u,s,p[:,1])]
def smooth(v,k):
    if len(v)<5: return v
    k=min(k,(len(v)-1)//2); w=np.hanning(2*k+3)[1:-1]; w/=w.sum(); q=np.pad(v,(k,k),mode='edge') if v.ndim==1 else np.pad(v,((k,k),(0,0)),mode='edge')
    if v.ndim==1:
        return np.convolve(q,w,'valid')
    return np.stack([np.convolve(q[:,i],w,'valid') for i in range(v.shape[1])],1)
corner=np.array([(-41,-248),(383,300),(-37,461),(-170,238),(-357,290),(-421,55)],float)
# order GSI points along the loop beginning at Ginza 4-chome
i0=np.argmin(np.hypot(*(g-corner[0]).T)); g=np.r_[g[i0:-1],g[:i0]] ; ci=[int(np.argmin(np.hypot(*(g-c).T))) for c in corner]+[len(g)]; print(ci)
def cast(p,n,poly,m=40):
    l=LineString([p,p+n*m]).intersection(poly); 
    if l.is_empty: return np.nan
    L=[l] if l.geom_type=='LineString' else [x for x in getattr(l,'geoms',[]) if x.geom_type=='LineString']
    for x in sorted(L,key=lambda x:x.distance(Point(p))):
        if x.distance(Point(p))<.3: return max(np.hypot(*(np.array(c)-p)) for c in x.coords)
    return np.nan
legs=[]
for a,b in zip(ci,ci[1:]):
    q=g[a:b+1] if b<len(g) else np.r_[g[a:],g[:1]]; q=resample(q,2.); q=smooth(q,6)
    for it in range(3):
        t=np.gradient(q,axis=0); t/=np.hypot(*t.T)[:,None]; n=np.c_[-t[:,1],t[:,0]]; L=np.array([cast(p,k,drive) for p,k in zip(q,n)]); R=np.array([cast(p,-k,drive) for p,k in zip(q,n)]); w=L+R; med=np.nanmedian(w); ok=(w<med*1.22)&(w>med*.6)
        i=np.arange(len(q)); ok[:3]=ok[-3:]=False; off=np.interp(i,i[ok],((L-R)/2)[ok]); wi=np.interp(i,i[ok],w[ok]); off=smooth(off,12); q=q+n*np.clip(off,-9,9)[:,None]; q=smooth(q,5)
    print('leg',len(q)*2,'m, width median',round(med,1),'range',np.round(np.nanpercentile(w[ok],[5,95]),1)); legs.append((q,wi))
# extend legs, intersect neighbours, fillet
def ext(q,m=40):
    a=q[4]-q[0]; a/=np.hypot(*a); b=q[-1]-q[-5]; b/=np.hypot(*b); return np.r_[[q[0]-a*m],q,[q[-1]+b*m]]
E=[ext(q) for q,_ in legs]; n=len(E); X=[]
for k in range(n):
    a,b=LineString(E[k-1]),LineString(E[k]); x=a.intersection(b); x=x if x.geom_type=='Point' else min(x.geoms,key=lambda t:t.distance(Point(corner[k]))); X.append(np.array(x.coords[0])); 
RAD=[17,17,15,15,13,14]; out=[]
trim=[]
for k in range(n):
    a=LineString(E[k-1]); b=LineString(E[k]); r=RAD[k]; sa=a.project(Point(X[k])); sb=b.project(Point(X[k])); ta=np.array(a.interpolate(sa-5).coords[0])-X[k]; tb=np.array(b.interpolate(sb+5).coords[0])-X[k]; ta/=np.hypot(*ta); tb/=np.hypot(*tb); th=np.arccos(np.dot(ta,tb)); d=r/np.tan(th/2); print('corner',k,np.round(X[k],1),'turn',round(180-np.degrees(th)),'deg'); trim.append((sa-d,sb+d,X[k],ta,tb,th,r))
for k in range(n):
    x=trim[k]; bis=x[3]+x[4]; bis/=np.hypot(*bis); c=x[2]+bis*x[6]/np.sin(x[5]/2); p0=x[2]+x[3]*x[6]/np.tan(x[5]/2); p1=x[2]+x[4]*x[6]/np.tan(x[5]/2); a0=np.arctan2(*(p0-c)[::-1]); a1=np.arctan2(*(p1-c)[::-1]); da=(a1-a0+np.pi)%(2*np.pi)-np.pi; A=np.linspace(a0,a0+da,14); out+= [c+x[6]*np.array([np.cos(t),np.sin(t)]) for t in A]
    l=LineString(E[k]); s0=x[1]; s1=trim[(k+1)%n][0]; out+=[np.array(l.interpolate(s).coords[0]) for s in np.arange(s0+2,s1-1.5,2.)]
c=resample(np.array(out),1.,True)
q=np.r_[c[-10:],c,c[:10]]; c=smooth(q,5)[10:-10]; c=resample(c,1.,True)
# start line: on Chuo-dori, 190 m before Kyobashi would be tight; put s=0 at 150 m past Ginza 4-chome
i=np.argmin(np.hypot(*(c-(55,-137)).T)); c=np.roll(c,-i,axis=0); N=len(c)
t=np.roll(c,-1,0)-np.roll(c,1,0); t/=np.hypot(*t.T)[:,None]; nn=np.c_[-t[:,1],t[:,0]]
L=np.array([cast(p,k,drive) for p,k in zip(c,nn)]); R=np.array([cast(p,-k,drive) for p,k in zip(c,nn)])
curb=lambda v:v
B=[b for b in P['B'] if b[1].area>4 and not b[1].is_empty]; G=[b[1] for b in B]; tr=STRtree(G)
def front(p,k,m=60):
    l=LineString([p,p+k*m]); best=(np.nan,-1)
    for j in tr.query(l):
        if B[j][3]-B[j][2]<4: continue
        x=l.intersection(G[j])
        if not x.is_empty:
            d=x.distance(Point(p))
            if not d>=best[0]: best=(d,j)
    return best
FL=[front(p,k) for p,k in zip(c,nn)]; FR=[front(p,-k) for p,k in zip(c,nn)]
hd=np.unwrap(np.arctan2(t[:,1],t[:,0])); cur=(np.roll(hd,-3)-np.roll(hd,3)); cur=(cur+np.pi)%(2*np.pi)-np.pi; cur/=6
# road height at the centre line
Z=[];ZP=[]
for f in sorted(glob.glob(W+'data/tran_*.pkl')):
    for o in pickle.load(open(f,'rb'))['objs']:
        for p in o['polys']:
            if p[3][:,2].mean()<6.6 and p[2]!='2000': ZP.append(p[3])
ZP=np.concatenate(ZP); from scipy.spatial import cKDTree
d,j=cKDTree(ZP[:,:2]).query(c,k=12); w=1/(d+.5)**2; z=(ZP[j,2]*w).sum(1)/w.sum(1); zz=np.r_[z[-40:],z,z[:40]]; zz=smooth(smooth(zz,9),9)[40:-40]
np.savez(W+'out/course0.npz',c=c,t=t,n=nn,L=L,R=R,fl=np.array([a for a,_ in FL]),fli=np.array([b for _,b in FL]),fr=np.array([a for a,_ in FR]),fri=np.array([b for _,b in FR]),curv=cur,z=zz,ids=np.array([b[0] for b in B]))
print('length',N,'height',zz.min().round(2),zz.max().round(2),'max slope %',(np.abs(np.gradient(zz)).max()*100).round(1),'tightest radius',(1/np.abs(cur).max()).round(1))
for s in range(0,N,60): print(s,np.round(c[s]).astype(int),'kerb L/R',np.round([L[s],R[s]],1),'front L/R',np.round([FL[s][0],FR[s][0]],1),'h',[round(B[b][3]-B[b][2]) if b>=0 else None for b in (FL[s][1],FR[s][1])])
