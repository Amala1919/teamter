"""Old crooked trunks for the wood round the fork: trunk of its own with rough ridged bark, limbs, and a loose crown of leaves taken from the grown trees of veg.py -> geo/plants/bent_*_near.npz"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from kit import *; from scipy.ndimage import gaussian_filter as gf
KIND=dict(a=(.33,.45,1),b=(.24,.30,2),c=(.21,.22,3))      # radius at the foot, sway in metres, seed
def limb(m,P,r,R,sides=64,rough=1.,tone=.62):
    """a trunk or limb along the points P with radii r: ridges of bark that run up it, split and end, dark in the hollows, patches of moss"""
    n=len(P); t=unit(np.gradient(P,axis=0)); u=unit(np.cross(t,(0,1.,.12))); v=np.cross(t,u); a=np.linspace(0,2*np.pi,sides+1); nz=lambda s:(lambda q:q/q.std())(gf(R.normal(0,1,(n,sides)),s,mode=('nearest','wrap')))
    tw=.7*nz((3.2,1.0))+.55*nz((1.1,.8)); ridge=1-np.abs(tw)*1.1; lump=nz((16,6)); h=.060*ridge+.075*lump+.035*nz((1.2,1.)); h=np.c_[h,h[:,:1]]; k=r[:,None]*(1+rough*h); X=P[:,None]+u[:,None]*(np.cos(a)*k)[...,None]+v[:,None]*(np.sin(a)*k)[...,None]; d=np.clip(.44+.48*ridge+.22*nz((.8,.8)),.06,1.15)*tone; d=np.c_[d,d[:,:1]]; g=np.clip(nz((9,5))+.15,0,1); g=np.c_[g,g[:,:1]][...,None]*.6; T=d[...,None]*((1-g)*A(.86,.80,.72)+g*A(.80,1.10,.36)); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    skin(m,X,'bark_kusu',uv=np.stack([np.broadcast_to(a*max(r[0],.05),(n,sides+1)),np.broadcast_to(L[:,None],(n,sides+1))],-1),tint=T.reshape(-1,3),size=(1.2,1.))
def bent(k):
    r0,sw,sd=KIND[k]; R=np.random.default_rng(sd*17); m=Mesh(); z=np.arange(-.3,12.,.05); s=np.clip(z/2.5,0,1); ph=R.uniform(0,6.28,4); x=sw*s*(np.sin(z*.62+ph[0])*.7+.35*np.sin(z*1.45+ph[1])); y=sw*s*(.5*np.sin(z*.55+ph[2])+.25*np.sin(z*1.3+ph[3])); P=np.stack([x-x[6],y-y[6],z],-1); r=r0*np.interp(z,[-.3,.0,.5,1.5,7,12],[1.5,1.32,1.10,1.,.72,.34]); limb(m,P,r,R)
    for i in range(9):      # limbs rise and wander off
        j=int(np.interp(R.uniform(7.8,11.5),z,np.arange(len(z)))); a=R.uniform(0,6.28); L=R.uniform(1.2,3.2); n=int(L/.06); q=[P[j]]; d=unit(A(math.cos(a),math.sin(a),R.uniform(.25,.9)))
        for _ in range(n): d=unit(d+R.normal(0,.07,3)+(0,0,.012)); q.append(q[-1]+d*.06)
        limb(m,np.array(q),np.linspace(r[j]*.34,.010,n+1),R,16,.6,.5)
    S=Mesh.load(GEO+'/plants/shii_a_near.npz').b['leaf']; T=S['tri'][0]; p=S['pos'][0]; q=T[:,0]//4; ok=(R.random(q.max()+1)<.42)[q]&(p[T[:,0],2]>5.6); use=np.unique(T[ok]); re=np.zeros(len(p),int); re[use]=np.arange(len(use)); nm=Mesh.load(GEO+'/plants/shii_a_near.npz').names; mt=np.asarray(S['mat'][0]).ravel(); t_=re[T[ok]]; pu=p[use]
    for i in np.unique(mt[use]): w=mt[use]==i; rr=np.full(len(use),-1); rr[w]=np.arange(w.sum()); tt=t_[w[t_[:,0]]]; m.add('leaf',pu[w],rr[tt],S['uv'][0][use][w],nm[i],nrm=S['nrm'][0][use][w],tint=S['tint'][0][use][w])
    save('plants/bent_%s_near'%k,m)
if __name__=='__main__': [bent(k) for k in KIND]
