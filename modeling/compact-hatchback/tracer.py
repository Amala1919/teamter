import numpy as np
from master import *
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union
# '*' marks a corner. All in crop px.
def parse(s):
    P=[];C=[]
    for t in s.split():
        c=t.endswith('*'); t=t.rstrip('*'); a,b=t.split(','); P.append((float(a),float(b))); C.append(c)
    return np.array(P),C
def dense(P,C,closed=True,n=10):
    """smooth curve through points with corners kept -> dense polyline"""
    N=len(P); cs=[i for i,c in enumerate(C) if c]
    if closed:
        if not cs:
            Q=np.r_[P[-3:],P,P[:3]]; d=crom(Q,n); return d[3*n:-(3*n)]  # approx periodic
        out=[]
        for a,b in zip(cs,cs[1:]+[cs[0]+N]):
            q=P[[i%N for i in range(a,b+1)]]; out.append(crom(q,n)[:-1] if len(q)>2 else np.linspace(q[0],q[1],n,endpoint=False))
        return np.concatenate(out)
    cs=sorted(set([0]+cs+[N-1])); out=[]
    for a,b in zip(cs,cs[1:]):
        q=P[a:b+1]; out.append(crom(q,n)[:-1] if len(q)>2 else np.linspace(q[0],q[1],n,endpoint=False))
    return np.concatenate(out+[P[-1:]])
def tr(view,s,closed=True):
    P,C=parse(s); return view(dense(P,C,closed))
def poly(a): 
    p=Polygon(a); return p if p.is_valid else p.buffer(0)
def big(p):
    return max(p.geoms,key=lambda g:g.area) if hasattr(p,'geoms') else p
def off(p,d): return big(p.buffer(d,join_style='mitre',mitre_limit=3,quad_segs=12))
def corners(R,ang=22,span=6.):
    """indices of corners in a closed dense ring"""
    n=len(R); out=[]
    L=np.linalg.norm(np.roll(R,-1,0)-R,axis=1); s=np.r_[0,np.cumsum(L)]; T=s[-1]
    def at(t): t=t%T; i=min(np.searchsorted(s,t,'right')-1,n-1); u=(t-s[i])/max(L[i],1e-9); return R[i]*(1-u)+R[(i+1)%n]*u
    turn=np.zeros(n)
    for i in range(n):
        a=at(s[i]-span)-R[i]; b=at(s[i]+span)-R[i]
        c=-(a@b)/(np.linalg.norm(a)*np.linalg.norm(b)+1e-9); turn[i]=np.degrees(np.arccos(np.clip(c,-1,1)))
    for i in range(n):
        if turn[i]<ang: continue
        near=[j for j in range(n) if min(abs(s[i]-s[j]),T-abs(s[i]-s[j]))<=span*1.6]
        if turn[i]>=max(turn[near])-1e-6 and not any(j in out for j in near): out.append(i)
    return out
def rdp_curve(Q,tol):
    """choose spline knots so a chord-length cubic through them stays within tol"""
    Q=np.asarray(Q); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]
    if len(Q)<3 or LineString(Q[[0,-1]]).hausdorff_distance(LineString(Q))<tol*.6: return Q[[0,-1]],True
    for m in range(3,80):
        # curvature-weighted knots
        seg=np.diff(Q,axis=0); an=np.unwrap(np.arctan2(seg[:,1],seg[:,0])); k=np.abs(np.gradient(an))/(np.linalg.norm(seg,axis=1)+1e-9) if len(seg)>2 else np.ones(len(seg))
        w=np.linalg.norm(seg,axis=1)*(1/d[-1]*1.0+np.sqrt(np.clip(k,0,.2))/ (np.sum(np.linalg.norm(seg,axis=1)*np.sqrt(np.clip(k,0,.2)))+1e-9)*1.2)
        c=np.r_[0,np.cumsum(w)]; c/=c[-1]
        t=np.interp(np.linspace(0,1,m),c,d); K=np.stack([np.interp(t,d,Q[:,i]) for i in (0,1)],-1)
        kk=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K,axis=0),axis=1))]
        e=make_interp_spline(kk,K,k=min(3,m-1))(np.linspace(0,kk[-1],300))
        if LineString(e).hausdorff_distance(LineString(Q))<tol: return K,False
    return K,False
def fmt(p): return '[%s, %s]'%(('%.1f'%(p[0]+0.0)).replace('-0.0','0'),('%.1f'%(p[1]+0.0)).replace('-0.0','0'))
def path(p,tol=.9,ang=22):
    """shapely polygon / ring -> partdown path text"""
    R=np.asarray(p.exterior.coords[:-1]) if hasattr(p,'exterior') else np.asarray(p)
    keep=[0]
    for i in range(1,len(R)):
        if np.linalg.norm(R[i]-R[keep[-1]])>.4: keep.append(i)
    if np.linalg.norm(R[keep[-1]]-R[keep[0]])<.4: keep.pop()
    R=R[keep]
    c=corners(R,ang); n=len(R)
    if not c:
        i=[int(k) for k in np.linspace(0,n,26,endpoint=False)]; 
        return 'spline([%s])'%', '.join(fmt(R[j]) for j in i)
    s='path(%s'%fmt(R[c[0]])
    for a,b in zip(c,c[1:]+[c[0]+n]):
        Q=R[[i%n for i in range(a,b+1)]]; K,line=rdp_curve(Q,tol); last=(b==c[0]+n)
        if line: 
            if not last: s+=', line(%s)'%fmt(K[-1])
        else: s+=', spline([%s])'%', '.join(fmt(q) for q in K[1:])
    return s+')'
