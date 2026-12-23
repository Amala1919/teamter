from build_side import *
import master as M
XYT='xy'
def res_curve(q,n,w=None):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; t=np.linspace(0,1,n) if w is None else w
    return np.stack([np.interp(t*s[-1],s,q[:,k]) for k in range(3)],-1)
def plan_patch(front,zs,ylim,n,xmin=None,d=0,ax=None):
    """rows at constant height wrapped round the nose or tail. full width unless xmin is given"""
    a0=-900. if front else 1000.; ax=a0 if ax is None else ax; sg=-1 if front else 1; R=[]
    for z in zs:
        th=np.linspace(0,np.radians(100),260); o=np.array([0,ax,z]); D=np.stack([np.sin(th),sg*np.cos(th),0*th],-1)
        p=root(o,D,0,1300,n=26,it=18); p=p[~np.isnan(p[:,0])]
        yl=ylim(z) if callable(ylim) else ylim
        k=np.argmax(sg*p[:,1]<sg*yl) or len(p); p=p[:k]
        if xmin is not None:
            p=p[p[:,0]>=xmin]; R.append(res_curve(p,n))
        else:
            h=res_curve(p,n)[1:]; R.append(np.r_[h[::-1]*[-1,1,1],[p[0]],h])
    R=np.array(R)
    if front is False: R=R[:,::-1]
    return inward(R[::-1] if zs[0]<zs[-1] else R,d)
def symm(h): h=np.asarray(h); return np.concatenate([h[:,:0:-1]*[-1,1,1],h],1)
def frontcut(n,shape,dep=420): return sketch(n+'_plan','xz(1950)',shape)+'  %s = cut(%s_plan, depth: %g)\n'%(n,n,dep)
def rearcut(n,shape,dep=560): return sketch(n+'_plan','xz(-1420)',shape)+'  %s = cut(%s_plan, depth: %g)\n'%(n,n,dep)
def frontout(n,shape): return sketch(n+'_plan','xz(1950)',shape)+'  %s = cut(%s_plan, outside: true)\n'%(n,n)
def topout(n,shape): return sketch(n+'_plan','xy',shape)+'  %s = cut(%s_plan, outside: true)\n'%(n,n)
# ---- lamp outlines seen along the 45 degree direction
def HLz(p): return p
hf=on_front(HL_F[:,0],HL_F[:,1]); hs=HL_S[(HL_S[:,0]>-1450)|((HL_S[:,1]<800)&(HL_S[:,0]>-1490))]; hs3=on_side(hs[:,0],hs[:,1])
FO=np.array([700.,-1600.,0]); FU=np.array([.70710678,.70710678,0]); FZ=np.array([.70710678,-.70710678,0])
RO=np.array([700.,1700.,0]); RU=np.array([-.70710678,.70710678,0]); RZ=np.array([.70710678,.70710678,0])
def proj(P,O,U): return np.stack([(P-O)@U,P[:,2]],-1)
def ring(P2):
    P2=P2[~np.isnan(P2).any(1)]; c=P2.mean(0); a=np.arctan2(P2[:,1]-c[1],P2[:,0]-c[0]); q=P2[np.argsort(a)]
    # smooth resample
    keep=[0]
    for i in range(1,len(q)):
        if np.linalg.norm(q[i]-q[keep[-1]])>7: keep.append(i)
    q=q[keep]; return q
def smoothring(q,s=0.6,it=3):
    for _ in range(it): q=q*(1-s)+s*.5*(np.roll(q,1,0)+np.roll(q,-1,0))
    return q
HL=ring(np.r_[proj(hf,FO,FU),proj(hs3,FO,FU)])
tf=on_rear(TL_R[:,0],TL_R[:,1]); ts=TL_S[(TL_S[:,0]<1650)|((TL_S[:,1]<830)&(TL_S[:,0]<1690))]; ts3=on_side(ts[:,0],ts[:,1])
TL=ring(np.r_[proj(tf,RO,RU),proj(ts3,RO,RU)])
def redo(q,n=90):
    q=np.r_[q,q[:1]]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; t=np.linspace(0,s[-1],n*3,endpoint=False)
    return np.stack([np.interp(t,s,q[:,k]) for k in (0,1)],-1)
HLP=poly(smoothring(redo(HL),.5,6)); TLP=poly(smoothring(redo(TL),.5,10))
_q=np.array(HLP.exterior.coords); HLP=big(HLP.union(Polygon(_q[(_q[:,0]>-12)&(_q[:,0]<128)&(_q[:,1]>905)]).convex_hull)); HLP=big(HLP.buffer(12).buffer(-24).buffer(12))
FF='  frame lamp_view = place(origin: [700, -1600, 0], z: [0.70710678, -0.70710678, 0], x: [0.70710678, 0.70710678, 0])\n'
RF='  frame lamp_view = place(origin: [700, 1700, 0], z: [0.70710678, 0.70710678, 0], x: [-0.70710678, 0.70710678, 0])\n'
FF2=FF.replace('lamp_view','lamp_view_l').replace('[700','[-700').replace('z: [0.7','z: [-0.7').replace('x: [0.70710678, 0.70710678','x: [0.70710678, -0.70710678')
RF2=RF.replace('lamp_view','lamp_view_l').replace('[700','[-700').replace('z: [0.7','z: [-0.7').replace('x: [-0.70710678, 0.70710678','x: [-0.70710678, -0.70710678')
def mirx(p):
    from shapely.affinity import scale
    return scale(p,-1,1,origin=(0,0))
def lampcut(front,both,P=None,g_=GAP):
    P=HLP if front else TLP; s=(FF if front else RF); s+='  // room for the lamp\n'
    b=lambda n,fr,p:'  sketch %s_plan on %s { outline = %s }\n  %s = cut(%s_plan, depth: 900)\n'%(n,fr,path(p),n,n)
    # the frame sits inside the body, so the cut starts from a copy further out
    s=s.replace('origin: [700, -1600, 0]','origin: [1100, -2000, 0]').replace('origin: [700, 1700, 0]','origin: [1100, 2100, 0]')
    s+=b('lamp_gap','lamp_view',off(P,g_)).replace('depth: 900','depth: 760')
    if both:
        t=(FF2 if front else RF2).replace('origin: [-700, -1600, 0]','origin: [-1100, -2000, 0]').replace('origin: [-700, 1700, 0]','origin: [-1100, 2100, 0]')
        s+=t+b('lamp_gap_l','lamp_view_l',off(mirx(P),g_)).replace('depth: 900','depth: 760')
    return s
