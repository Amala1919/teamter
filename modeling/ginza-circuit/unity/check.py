"""reads the Unity files back and lays them over the course: check.py [name ...]   (another course: GINZA_WORK=... PKG=IrohaCircuit)"""
import sys,os,glob; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import *; import ufbx
C=Course(); D=OUT+'/../unity/'+os.environ.get('PKG','GinzaCircuit')+'/Models/'; L=sys.argv[1:] or [os.path.basename(f)[:-4] for f in sorted(glob.glob(D+'*.fbx'))]
def world(n): m=n.geometry_to_world; return np.array([[getattr(c,k) for c in (m.c0,m.c1,m.c2,m.c3)] for k in 'xyz'])
for n in L:
    s=ufbx.load_file(D+n+'.fbx'); N=[x for x in s.nodes if x.mesh]; lo=np.full(3,1e9); hi=-lo; T=0; flip=0; far=0
    for x in N:
        m=x.mesh; M=world(x); V=np.array(m.vertices)[:, :3] if not hasattr(m.vertices[0],'x') else np.array([(v.x,v.y,v.z) for v in m.vertices]); V=V@M[:,:3].T+M[:,3]; e=np.c_[-V[:,0],V[:,1],V[:,2]]; lo=np.minimum(lo,e.min(0)); hi=np.maximum(hi,e.max(0)); T+=m.num_triangles
        idx=np.array(m.vertex_indices); 
        if m.num_faces*3==len(idx): t=e[idx.reshape(-1,3)]; g=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); vn=np.array([(v.x,v.y,v.z) for v in m.vertex_normal.values]) if hasattr(m.vertex_normal.values[0],'x') else np.array(m.vertex_normal.values); vn=vn[np.array(m.vertex_normal.indices)].reshape(-1,3,3).mean(1)@M[:,:3].T; vn[:,0]*=-1; flip+=int(((g*vn).sum(1)>1e-9).sum())      # mirrored: a front face turns the other way
    print('%-11s up %s front %s unit %s | %d meshes %d triangles %d materials | Unity x %.0f..%.0f y %.1f..%.1f z %.0f..%.0f | faces against their normal %d'%(n,s.settings.axes.up,s.settings.axes.front,s.settings.unit_meters,len(N),T,len(s.materials),lo[0],hi[0],lo[1],hi[1],lo[2],hi[2],flip))
