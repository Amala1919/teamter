"""racing line (least curvature within the track) and a speed for each metre in the wet -> out/raceline.npz"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import *
import scipy.sparse as sp
C=Course(); h=4 if np.abs(C.curv).max()<1/14 else 2; k=np.arange(0,C.N,h); n=len(k); c,nn=C.c[k],C.n[k]; I=sp.identity(n,format='csr'); r=lambda m:sp.csr_matrix((np.ones(n),(np.arange(n),(np.arange(n)+m)%n)),(n,n)); D2=r(1)-2*I+r(-1); D1=r(1)-I
lo,hi=-(C.hwR[k]-1.25),C.hwL[k]-1.25; x=np.zeros(n)
for turn in range(8):      # true curvature: the way is shorter on the inside of a bend, so weigh again with the real step lengths
    Q=c+nn*x[:,None]; ds=(np.hypot(*(np.roll(Q,-1,0)-Q).T)+np.hypot(*(Q-np.roll(Q,1,0)).T))/2; w=np.clip((h/np.maximum(ds,.2))**1.5,.3,6.); w=(w+np.roll(w,1)+np.roll(w,-1))/3; Wd=sp.diags(w)
    A=sp.vstack([Wd@D2@sp.diags(nn[:,0]),Wd@D2@sp.diags(nn[:,1]),D1*(.045*h/4),I*(.0012*(h/4)**2)]); b=-np.r_[w*(D2@c[:,0]),w*(D2@c[:,1]),np.zeros(2*n)]
    H=(A.T@A).tocsr(); g=A.T@b; L=abs(H).sum(1).max(); y=x; t=1.; x0=x
    for _ in range(6000):      # projected gradient with momentum: quick also for a long lap
        z_=np.clip(y-(H@y-g)/L,lo,hi); t2=(1+np.sqrt(1+4*t*t))/2; m=(t-1)/t2; m,t2=(0,1.) if (y-z_)@(z_-x)>0 else (m,t2); y=z_+m*(z_-x); e=np.abs(z_-x).max(); x=z_; t=t2
        if e<1e-5: break
    x=x*.6+x0*.4 if turn and turn<7 else x
d=np.interp(np.arange(C.N),np.r_[k,C.N],np.r_[x,x[:1]]); w=np.hanning(13)[1:-1]; w/=w.sum(); d=np.convolve(np.r_[d[-5:],d,d[:5]],w,'valid')
P=C.c+C.n*d[:,None]; g=lambda v:(np.roll(v,-3,0)-np.roll(v,3,0)); T=g(P); L=np.hypot(*T.T); h=np.unwrap(np.arctan2(T[:,1],T[:,0])); dh=(np.roll(h,-3)-np.roll(h,3)+np.pi)%(2*np.pi)-np.pi; kap=np.abs(dh)/L
v=np.minimum(np.sqrt(9.81*1.25/np.maximum(kap,1e-4)),72.); ds=np.hypot(*(np.roll(P,-1,0)-P).T)
for _ in range(3):
    for i in range(-C.N,C.N): v[(i+1)%C.N]=min(v[(i+1)%C.N],np.sqrt(v[i%C.N]**2+2*min(7.5,330/max(v[i%C.N],8))*ds[i%C.N]))
    for i in range(C.N,-C.N,-1): v[i%C.N]=min(v[i%C.N],np.sqrt(v[(i+1)%C.N]**2+2*11.*ds[i%C.N]))
np.savez(OUT+'/raceline.npz',d=d,v=v); print('lap estimate s',round((ds/v).sum(),1),'top km/h',round(v.max()*3.6),'slowest',round(v.min()*3.6),'min radius',round(1/kap.max(),1),'d range',d.min().round(1),d.max().round(1))
