"""Shared ground rules of the shrine scene: places, folders, mesh hand-over. See SPEC.md.
World: metres, x east, y north, z up (real height above sea level; the tower gate stands at the origin, about 40 m)."""
import os,sys,json,math,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); WORK=os.environ.get('FI_WORK') or os.path.abspath(HERE+'/../work/fushimi-inari'); os.environ['GINZA_WORK']=WORK
for p in (HERE+'/site',HERE,HERE+'/../ginza-circuit'):
    if p not in sys.path: sys.path.insert(0,p)
from core import Mesh,place      # the hand-over format of the earlier courses (buckets solid, sign, leaf; one-sided faces, counter-clockwise outside)
DATA,OUT,TEX,GEO=[WORK+'/'+n for n in ('data','out','tex','geo')]
for p in (OUT,TEX,GEO): os.makedirs(p,exist_ok=True)
A=lambda *a: np.array(a,float)
unit=lambda v: v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
_G={}
def ground(xy,what='z'):
    """height of the finished ground (paving, steps, soil) at world points, bilinear on a 0.25 m grid; what='kind': nearest class, see site/ground.py"""
    if not _G: _G.update({k:v for k,v in np.load(OUT+'/ground.npz').items()})
    xy=np.atleast_2d(np.asarray(xy,float)); g=_G[what]; st=float(_G['step']); u=(xy[:,0]-_G['x0'])/st; v=(xy[:,1]-_G['y0'])/st
    if what=='kind': return g[np.clip(v.round().astype(int),0,g.shape[0]-1),np.clip(u.round().astype(int),0,g.shape[1]-1)]
    i=np.clip(np.floor(u).astype(int),0,g.shape[1]-2); j=np.clip(np.floor(v).astype(int),0,g.shape[0]-2); a=np.clip(u-i,0,1); b=np.clip(v-j,0,1)
    return (g[j,i]*(1-a)+g[j,i+1]*a)*(1-b)+(g[j+1,i]*(1-a)+g[j+1,i+1]*a)*b
class Line:
    """a walked line: points (x, y); s = metres along it, d = metres to the LEFT"""
    def __init__(s,pts,step=.25):
        p=np.asarray(pts,float)[:,:2]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; t=np.linspace(0,l[-1],max(2,int(round(l[-1]/step))+1))
        from scipy.interpolate import PchipInterpolator as I
        s.len=l[-1]; s.t=t; s.p=np.c_[I(l,p[:,0])(t),I(l,p[:,1])(t)]; s.dir=unit(np.gradient(s.p,axis=0)); s.n=np.c_[-s.dir[:,1],s.dir[:,0]]
    def at(s,S,D=0.):
        S=np.atleast_1d(np.asarray(S,float)); f=lambda a:np.stack([np.interp(S,s.t,a[:,k]) for k in range(2)],-1); n=unit(f(s.n)); return f(s.p)+n*np.broadcast_to(np.asarray(D,float),S.shape)[...,None],unit(f(s.dir))
    def yaw(s,S): _,d=s.at(S); return np.arctan2(d[:,1],d[:,0])
    def sd(s,xy):
        from scipy.spatial import cKDTree
        xy=np.atleast_2d(xy)[:,:2]; _,i=cKDTree(s.p).query(xy); r=xy-s.p[i]; return s.t[i]+(r*s.dir[i]).sum(1),(r*s.n[i]).sum(1)
def save(name,m,**meta):
    """write a mesh (and facts about it) to work/fushimi-inari/geo/<name>.npz"""
    for B in m.b.values(): B['nrm']=[unit(v) for v in B['nrm']]
    f=GEO+'/%s.npz'%name; os.makedirs(os.path.dirname(f),exist_ok=True); m.save(f); json.dump(meta,open(f[:-4]+'.json','w'),ensure_ascii=False); c=m.count(); print(name,c,'sum',sum(c.values()),flush=True)
