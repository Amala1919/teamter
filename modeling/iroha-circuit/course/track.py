"""The mountain lap from the road lines and heights: up the second slope, past the lake, down the first one. -> out/course.npz (same form as Ginza)"""
import sys,os,pickle; H=os.path.dirname(os.path.abspath(__file__)); os.environ['GINZA_WORK']=os.path.join(H,'..','..','work','iroha-circuit'); sys.path.insert(0,os.path.join(H,'..','..','ginza-circuit'))
from core import *; from scipy.interpolate import splprep,splev; from scipy.ndimage import gaussian_filter1d as gf
d=pickle.load(open(DATA+'/road.pkl','rb')); R=d['road']; st=d['state']; P=R[:,:2]; print('states',{k:int((st==k).sum()*5) for k in set(st)},'widths',{float(k):int((d['width']==k).sum()*5) for k in set(d['width'])})
def even(P,step=1.):
    Q=np.r_[P,P[:1]]; s=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; n=int(round(s[-1]/step)); u=np.arange(n)*s[-1]/n; return np.c_[np.interp(u,s,Q[:,0]),np.interp(u,s,Q[:,1])],u/s[-1]
def curv(P,k=2): T=np.roll(P,-k,0)-np.roll(P,k,0); h=np.arctan2(T[:,1],T[:,0]); return ((np.roll(h,-k)-np.roll(h,k)+np.pi)%(2*np.pi)-np.pi)/(np.hypot(*T.T))
Q,u=even(P); Q0=Q.copy()
# the narrow U-turns become bulbs, as wide as a car can drive: points on both sides of a bend are pushed apart, the rest stays where it is
Q=np.c_[gf(Q[:,0],1.5,mode='wrap'),gf(Q[:,1],1.5,mode='wrap')]; Q,_=even(Q); A=Q.copy(); RM=9.2; n=len(Q)
for it in range(1500):
    F=np.zeros_like(Q); W=np.zeros(n)
    for h in (4,6,8,10,12,14):
        a_,b_=np.roll(Q,-h,0),np.roll(Q,h,0); v=a_-b_; l=np.hypot(*v.T)+1e-9; need=2*RM*np.sin(h/RM); e=np.clip(need-l,0,None); m=e>1e-4; q=(v/l[:,None])*(e*.5)[:,None]; F+=np.roll(q,h,0); F-=np.roll(q,-h,0); W+=np.roll(m,h)+np.roll(m,-h)
    Q=Q+F/np.maximum(W,1)[:,None]*.9; Q+=(A-Q)*.012
    v=np.roll(Q,-1,0)-Q; l=np.hypot(*v.T); q=v*((l-1.)/l*.25)[:,None]; Q+=q-np.roll(q,1,0); Q+=((np.roll(Q,1,0)+np.roll(Q,-1,0))/2-Q)*.35
Q=np.c_[gf(Q[:,0],1.5,mode='wrap'),gf(Q[:,1],1.5,mode='wrap')]
Q,_=even(Q); from scipy.spatial import cKDTree
k=curv(Q,3); t0=cKDTree(Q0); off=t0.query(Q)[0]; print('length',len(Q),'min radius',round(1/np.abs(k).max(),1),'moved max',off.max().round(1),'mean',off.mean().round(2),)
r=cKDTree(P); i=r.query(Q,k=2)[1]
# heights follow the way along, not the nearest point across a slope: match by distance along the lap
S0=np.r_[0,np.cumsum(np.hypot(*np.diff(np.r_[P,P[:1]],axis=0).T))]; n=len(Q); g=np.zeros(n); j=0; m=len(P)
for a in range(n):
    c=[(j+o)%m for o in range(-3,9)]; b=min(c,key=lambda q:(P[q,0]-Q[a,0])**2+(P[q,1]-Q[a,1])**2); j=b; g[a]=b
z=R[g.astype(int),2]; z=gf(z,8,mode='wrap')
def env(z,g,sg):      # steepest climb g: the least curve above, or the greatest below
    z=sg*z.copy()
    for _ in range(2):
        for i in range(n): z[i]=max(z[i],z[i-1]-g)
        for i in range(n-1,-1,-1): z[i]=max(z[i],z[(i+1)%n]-g)
    return sg*z
z=(env(z,.098,1)*.6+env(z,.098,-1)*.4); z=gf(z,9,mode='wrap'); st1=st[g.astype(int)]; slope=np.gradient(z); print('height',z.min().round(1),z.max().round(1),'slope 99 %',np.percentile(np.abs(slope),99).round(3),'max',np.abs(slope).max().round(3))
T=np.roll(Q,-1,0)-np.roll(Q,1,0); T/=np.hypot(*T.T)[:,None]; N=np.c_[-T[:,1],T[:,0]]; k=gf(curv(Q,3),4,mode='wrap'); wide=np.clip((np.abs(k)-.02)/.05,0,1); hw=3.55+0*k; hwL=hw+np.where(k>0,1.7,.5)*gf(wide,8,mode='wrap'); hwR=hw+np.where(k<0,1.7,.5)*gf(wide,8,mode='wrap'); hwL,hwR=gf(hwL,6,mode='wrap'),gf(hwR,6,mode='wrap')
tun=np.isin(st1,['トンネル','雪覆い']); bri=st1=='橋・高架'
runs=lambda m:[(int(a),int(b)) for a,b in zip(np.nonzero(np.diff(np.r_[0,m.astype(int)])==1)[0],np.nonzero(np.diff(np.r_[m.astype(int),0])==-1)[0]+1)]
print('tunnels',runs(tun),'bridges',runs(bri)); hair=np.abs(k)>1/22.; print('hairpins',len([q for q in runs(gf(hair.astype(float),6)>.3)]))
np.savez(OUT+'/course.npz',c=Q,t=T,n=N,z=z,curv=k,hwL=hwL,hwR=hwR,barL=hwL+1.1,barR=hwR+1.1,kerbL=0*k,kerbR=0*k,pit=0*k,tunnel=tun,bridge=bri)
