from tracer import *
import master as M, os, sys, re
from shapely.geometry import box, Point
from shapely.affinity import scale as sc_, translate, rotate
from paths import P as OUT
GREEN='#97c93d'; WHITE='#f1efea'; PURPLE='#5f4b94'; RED='#d8262c'; YELLOW='#f3b53a'; DARK='#5a5e63'; TRIM='#565a5e'; GLASS='#4c555c'; LIN='#56595d'; RIMC='#8d949b'
CF='"CFRP" (density: 1550 kg/m3)'; LAY='made by layup then coat'; ABS='ABS'; INJ='made by injection_mold'
def g(v):
    s='%.1f'%v; s=s[:-2] if s.endswith('.0') else s
    return '0' if s=='-0' else s
def grid(rows): return '[\n    '+',\n    '.join('['+', '.join('[%s, %s, %s]'%tuple(g(c) for c in p) for p in r)+']' for r in rows)+'\n  ]'
WORLD='  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n'
DONE=[]; BACK=[os.environ.get('BACK')=='1']
def part(file,title,color,body,material=CF,made=LAY,mir=False,frame=WORLD):
    s='partdown 2\npart "%s" {\n  material %s\n  color "%s"\n  %s\n'%(title,(material if material[0]=='"' else '"%s"'%material),color,made)+body+frame+'}\n'
    open(OUT+file+'.part.txt','w').write(s); DONE.append(file)
def inward(P,d): P=np.asarray(P,float); return P-normal(P)*d if d else P
def orient(R):
    """columns left to right and rows top to bottom as seen from outside"""
    R=np.asarray(R,float); i,j=R.shape[0]//2,R.shape[1]//2; i=min(max(i,1),R.shape[0]-1); j=min(max(j,1),R.shape[1]-1)
    n=np.cross(R[i,j]-R[i,j-1],R[i,j]-R[i-1,j]); return R[:,::-1] if n@normal(R[i,j][None])[0]>0 else R
def skin(rows,t=6,name='panel',d=0):
    R=orient(np.asarray(rows,float)); assert not np.isnan(R).any(),'nan in grid %d'%np.isnan(R).any(-1).sum()
    A=inward(R,d); return ('  // surface traced from the four-view drawing, with its thickness inward\n  %s = skin(%s, back: %s)\n'%(name,grid(A),grid(inward(R,d+t))) if BACK[0] else '  // surface traced from the four-view drawing, with its thickness inward\n  %s = skin(%s, thick: %g)\n'%(name,grid(A),t))
def sketch(n,plane,shape): return '  sketch %s on %s { outline = %s }\n'%(n,plane,shape)
_c=[0]
def P_(p,tol=.6): return p if isinstance(p,str) else path(p,tol)
def out(plane,p,tol=.6,note='outline'):
    _c[0]+=1; n='edge_%d'%_c[0]; return '  // %s\n'%note+sketch(n+'_plan',plane,P_(p,tol))+'  %s = cut(%s_plan, outside: true)\n'%(n,n)
def cut(plane,p,depth=None,tol=.6,note='opening'):
    _c[0]+=1; n='open_%d'%_c[0]; return '  // %s\n'%note+sketch(n+'_plan',plane,P_(p,tol))+'  %s = cut(%s_plan%s)\n'%(n,n,', depth: %g'%depth if depth else '')
def cutm(plane,ps,depth=None,note='openings',tol=.6):
    _c[0]+=1; n='open_%d'%_c[0]; return '  // %s\n  sketch %s_plan on %s { openings = %s }\n  %s = cut(%s_plan%s)\n'%(note,n,plane,' + '.join(P_(p,tol) for p in ps),n,n,', depth: %g'%depth if depth else '')
SIDE='yz(1000)'; TOP='xy(1400)'; FRONT='xz(2100)'; REAR='xz(-1300)'   # xz planes extrude toward -Y; a cut from FRONT goes back by its depth
def symm(h): h=np.asarray(h); return np.concatenate([h[:,:0:-1]*[-1,1,1],h],1)
def sym(p): return big(unary_union([p,sc_(p,-1,1,origin=(0,0))]).buffer(.05))
def tri_(view,s,closed=True): return poly(tr(view,s,closed))
def curve(view,s,n=None):
    P,C=parse(s); q=view(dense(P,C,False,24)); return q if n is None else resamp(q,n)
def resamp(q,n):
    q=np.asarray(q,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; t=np.linspace(0,s[-1],n) if np.isscalar(n) else np.asarray(n)*s[-1]
    return np.stack([np.interp(t,s,q[:,k]) for k in range(q.shape[1])],-1)
def fan_y(ys,start,zbot,n,zc,a0=5,a1=135,xc=0):
    """section rows of the present surface at constant y. start(y)=x where the top row begins"""
    out_=[]
    for y in ys:
        th=np.linspace(np.radians(a0),np.radians(a1),420); D=np.stack([np.sin(th),0*th,np.cos(th)],-1); p=root(np.array([xc,y,zc]),D,0,1200,n=30,it=18); p=p[~np.isnan(p[:,0])]
        i=np.argmax(p[:,0]>=start(y)); zb=zbot(y) if callable(zbot) else zbot; j=len(p)-1-np.argmax(p[::-1,2]>=zb); out_.append(resamp(p[i:j+1],n))
    return np.stack(out_,1)
def wrap_z(zs,front,ylim,n,xmin=None,w=None):
    """rows of the present surface at constant z, round the nose or the tail"""
    ax=-1200. if front else 1150.; sg=-1 if front else 1; R=[]
    for z in zs:
        th=np.linspace(0,np.radians(108),420); D=np.stack([np.sin(th),sg*np.cos(th),0*th],-1); p=root(np.array([0,ax,z]),D,0,1250,n=30,it=18); p=p[~np.isnan(p[:,0])]
        yl=ylim(z) if callable(ylim) else ylim; k=np.argmax(sg*p[:,1]<sg*yl) or len(p); p=p[:k]
        if xmin is not None: p=p[np.argmax(p[:,0]>=xmin):]; R.append(resamp(p,n))
        else: h=resamp(p,n)[1:]; R.append(np.r_[h[::-1]*[-1,1,1],[p[0]],h])
    return np.array(R)[::-1] if zs[0]<zs[-1] else np.array(R)
def fill(R):
    """points past the end of the surface: carry the column on in a straight line"""
    R=np.array(R)
    for j in range(R.shape[1]):
        ok=np.where(~np.isnan(R[:,j,2]))[0]
        for i in range(R.shape[0]):
            if np.isnan(R[i,j,2]):
                a=ok[np.argmin(abs(ok-i))]; b=a+(1 if a>i else -1); R[i,j]=R[a,j]+(R[a,j]-R[b,j])*(abs(i-a))
    return R
def topgrid(xs,ys): return fill(on_top(np.asarray(xs,float)[None],np.asarray(ys,float)[:,None])[::-1])
def half(xs,ys): return symm(topgrid(xs,ys))
def ribbon(a,b,m,full=True,d=0):
    """strip between two curves given in the top view, lying on the present surface"""
    t=np.linspace(0,1,m)[:,None,None]; q=a[None]*(1-t)+b[None]*t; R=on_top(q[...,0],q[...,1])
    return symm(R) if full else R
def ctr(a,b,step): return np.linspace(a,b,max(4,int(round(abs(b-a)/step))+1))
def splitcol(name,titles,body,regions,outline,plane,mir=False,gap=.45,**k):
    """one panel in several solid colours. regions: [(suffix,colour,polygon)], first match wins; the last takes the rest"""
    rest=outline; names=[]; raw=body[0] if not isinstance(body[0],str) else None
    for sfx,col,reg in regions:
        p=rest if reg is None else rest.intersection(reg)
        if reg is not None: rest=rest.difference(reg)
        gs=[q for q in (p.geoms if hasattr(p,'geoms') else [p]) if q.area>250]
        for i,q in enumerate(gs):
            q=big(q.buffer(-gap,join_style='mitre')) ; n=name+sfx+('' if len(gs)==1 else '_%d'%(i+1)); part(n,titles[sfx],col,(skin(crop(raw,plane,q)) if raw is not None else body[0])+out(plane,q,.35)+body[1],**k); names.append(n)
    return names

def taper(us,ys,xm,x0=0.):
    """top grid whose width follows xm(y), so that it never runs over the round corner"""
    ys=np.asarray(ys,float); us=np.asarray(us,float); X=x0+(np.array([float(xm(y)) for y in ys])[:,None]-x0)*us[None]; return fill(on_top(X,ys[:,None]+0*X)[::-1])

AXES={'yz':(1,2),'xy':(0,1),'xz':(0,2)}
def crop(R,plane,p,m=2):
    """only the part of a grid that the outline needs, with m spare curves all round"""
    R=np.asarray(R); q=R[...,AXES[plane[:2]]]; x0,y0,x1,y1=p.bounds; 
    import shapely
    dx=max(np.linalg.norm(np.diff(q,axis=0),axis=-1).max(),np.linalg.norm(np.diff(q,axis=1),axis=-1).max())
    near=shapely.distance(p,shapely.points(q.reshape(-1,2))).reshape(R.shape[:2]); i,j=np.where(near<=0)
    if len(i)==0: i,j=np.where(near<=near.min()+dx)
    return R[max(0,i.min()-m):i.max()+m+1,max(0,j.min()-m):j.max()+m+1]
