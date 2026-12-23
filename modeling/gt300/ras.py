"""small orthographic painter for checks: triangles sampled as dots with a depth buffer"""
import numpy as np
def raster(tris,ids,W,H,to_px,depth,over=1.6):
    """tris (n,3,3) mm, ids (n,) -> id image (0 = nothing), shade image"""
    P=to_px(tris); d=depth(tris)
    e=np.max([np.linalg.norm(P[:,1]-P[:,0],axis=1),np.linalg.norm(P[:,2]-P[:,0],axis=1),np.linalg.norm(P[:,2]-P[:,1],axis=1)],0)
    n=np.clip(np.ceil(e*over),1,4000); q_=np.unique(np.ceil(1.18**np.arange(0,52))); n=q_[np.searchsorted(q_,n).clip(0,len(q_)-1)].astype(int); D=np.full(W*H,-1e9); I=np.zeros(W*H,int); T=np.zeros(W*H,int)-1
    for k in np.unique(n):
        s=np.where(n==k)[0]; u,v=np.meshgrid((np.arange(k)+.34)/k,(np.arange(k)+.34)/k); m=u+v<1.0001; u,v=u[m],v[m]
        for c in range(0,len(s),max(1,int(3e6/len(u)))):
            q=s[c:c+max(1,int(3e6/len(u)))]; w=np.stack([1-u-v,u,v],0); xy=np.einsum('nij,ik->nkj',P[q],w).reshape(-1,2); z=np.einsum('ni,ik->nk',d[q],w).ravel(); t=np.repeat(q,len(u))
            ix=np.floor(xy[:,0]).astype(int); iy=np.floor(xy[:,1]).astype(int); ok=(ix>=0)&(iy>=0)&(ix<W)&(iy<H); f=iy[ok]*W+ix[ok]; z=z[ok]; t=t[ok]
            o=np.argsort(z,kind='stable'); f,z,t=f[o],z[o],t[o]; last=np.zeros(W*H,int)-1; last[f]=np.arange(len(f)); h=np.where(last>=0)[0]; l=last[h]; b=z[l]>D[h]; D[h[b]]=z[l[b]]; T[h[b]]=t[l[b]]
    I=np.where(T>=0,ids[np.maximum(T,0)],0); return I.reshape(H,W),T.reshape(H,W),D.reshape(H,W)
