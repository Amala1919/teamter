from tracer import *
import os,sys
from paths import P as OUT, W
BODY='#e9e6df'; DARK='#5a5e63'; GLASS='#4c555c'; TRIM='#565a5e'
def g(v): 
    s='%.1f'%v; s=s[:-2] if s.endswith('.0') else s
    return '0' if s=='-0' else s
def grid3(rows): return '[\n    '+',\n    '.join('['+', '.join('[%.4f, %.4f, %.4f]'%tuple(p) for p in r)+']' for r in rows)+'\n  ]'
def grid(rows): return '[\n    '+',\n    '.join('['+', '.join('[%s, %s, %s]'%tuple(g(c) for c in p) for p in r)+']' for r in rows)+'\n  ]'
WORLD='  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n'
def part(file,title,color,body,material='1018 steel',made='made by stamp then coat'):
    s='partdown 2\npart "%s" {\n  material %s\n  color "%s"\n  %s\n'%(title,(material if material[0]=='"' else '"%s"'%material),color,made)+body+WORLD+'}\n'
    open(OUT+file+'.part.txt','w').write(s)
def sketch(name,plane,shape): return '  sketch %s on %s { outline = %s }\n'%(name,plane,shape)
def inward(P,d):
    P=np.asarray(P); return P-normal(P)*d if d else P
# ---------- master patches ----------
def section(y,n=420,zc=800.):
    th=np.linspace(np.radians(10),np.radians(134),n); o=np.array([0,y,zc]); D=np.stack([np.sin(th),0*th,np.cos(th)],-1)
    p=root(o,D,0,1100,n=24,it=18); return p[~np.isnan(p[:,0])]
def along(q,t):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; return np.stack([np.interp(np.asarray(t)*s[-1],s,q[:,k]) for k in range(3)],-1)
def side_patch(ys,start,nup,nlo,zbot,belt=None,d=0):
    """rows of constant section position, running along y. start(y)->(xmin,zmax) of the top row; belt(y) = row kept on the belt"""
    out=[]
    for y in ys:
        p=section(y); xm,zm=start(y); i=np.argmax((p[:,0]>=xm)&(p[:,2]<=zm)); j=len(p)-1-np.argmax(p[::-1,2]>=zbot); 
        # exact start point
        q=p[i:j+1]
        if belt is not None:
            zb=belt(y); k=np.argmax(q[:,2]<=zb); k=max(k,2)
            u=np.linspace(0,1,nup); u=1-(1-u)**1.35; w=np.linspace(0,1,nlo)**1.12
            out.append(np.r_[along(q[:k+1],u),along(q[k:],w)[1:]])
        else: out.append(along(q,np.linspace(0,1,nlo)))
    R=np.stack(out,1)
    return inward(R,d)
