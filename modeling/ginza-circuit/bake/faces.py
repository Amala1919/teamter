"""faces whose winding disagrees with their normal, per mesh file: faces.py <glob> ..."""
import sys,os,glob; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from core import *
tot={}
for g in sys.argv[1:]:
    for f in sorted(glob.glob(g)):
        M=Mesh.load(f)
        for b,a in M.arrays().items():
            t=a['pos'][a['tri']].astype(float); c=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); w=(c*a['nrm'][a['tri']].mean(1)).sum(1)<-1e-9; A=np.linalg.norm(c,axis=1); k=(os.path.basename(f).split('_')[0] if '/ground/' in f else os.path.basename(f),b); r=tot.setdefault(k,[0,0,0,{}]); r[0]+=len(t); r[1]+=int(w.sum()); r[2]+=int((A<1e-9).sum())
            for i in np.unique(a['mat'][a['tri'][w,0],0]) if w.any() else []: r[3][M.names[i]]=r[3].get(M.names[i],0)+int((a['mat'][a['tri'][w,0],0]==i).sum())
for k,r in tot.items():
    if r[1] or r[2]: print(k,'faces',r[0],'reversed',r[1],'without area',r[2],r[3])
print('files checked',len(tot))
