"""mkglb.py : STL per part -> one coloured GLB (glTF axes: +Y up, metres, front toward +Z)"""
import numpy as np, trimesh, re, sys, os
from concurrent.futures import ProcessPoolExecutor
from paths import W, P, S as STL, NAME
TOL=float(os.environ.get('RED','0')) 
def load(p):
    import pymeshlab as ml
    s=ml.MeshSet(verbose=False); s.load_new_mesh(STL+'%s.stl'%p); s.meshing_remove_duplicate_vertices(); a=trimesh.load(STL+'%s.stl'%p).area; n=s.current_mesh().face_number()
    fine=p in('rim','grille','intake_grille','antenna','rear_wiper','wiper_left','wiper_right','front_door_handle','rear_door_handle','tire','camera_box','exhaust') or p.startswith('mirror')
    target=int(max(1500,min(n,a/(70 if fine else 200))))
    if n>target: s.meshing_decimation_quadric_edge_collapse(targetfacenum=target,qualitythr=.35,preserveboundary=True,preservenormal=True,preservetopology=True,optimalplacement=True,planarquadric=True,planarweight=.002)
    v=np.asarray(s.current_mesh().vertex_matrix(),np.float64); f=np.asarray(s.current_mesh().face_matrix())
    m=trimesh.Trimesh(v,f,process=True); m.update_faces(m.nondegenerate_faces()); m.remove_unreferenced_vertices()
    # normals smooth within 32 degrees, sharp elsewhere
    fn=m.face_normals; a=m.area_faces; vf=m.vertex_faces; V=m.vertices[m.faces].reshape(-1,3); N=np.zeros_like(V); F=m.faces.reshape(-1); own=np.repeat(np.arange(len(m.faces)),3)
    nb=vf[F]; ok=nb>=0; c=np.einsum('ijk,ik->ij',fn[nb],fn[own])>np.cos(np.radians(32)); w=(ok&c)*a[nb]; N=np.einsum('ij,ijk->ik',w,fn[nb]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    key=np.round(np.c_[V*100,N*200]).astype(np.int64); _,i,inv=np.unique(key,axis=0,return_index=True,return_inverse=True)
    return p,V[i].astype(np.float32),N[i].astype(np.float32),inv.reshape(-1,3),n
def srgb(h): c=np.array([int(h[i:i+2],16)/255 for i in (1,3,5)]); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
if __name__=='__main__':
    txt=open(P+'main.asm.txt').read(); uses=re.findall(r'use (\w+) = part\("(\w+)\.part"(, mirror: yz)?\)',txt); parts=sorted({u[1] for u in uses})
    fr={'front_axle':(0,-1168,287),'rear_axle':(0,1333,287)}
    M={}
    with ProcessPoolExecutor(4) as ex:
        for p,V,N,F,n in ex.map(load,parts): M[p]=(V,N,F); 
    from trimesh.visual.material import PBRMaterial
    S=trimesh.Scene(); tot=0; mats={}
    for name,p,mir in uses:
        t=open(P+p+'.part.txt').read(); title=re.search(r'part "(.*?)"',t)[1]; col=re.search(r'color "(#\w+)"',t)[1]
        V,N,F=M[p]; V=V.copy(); N=N.copy(); F=F.copy()
        if mir: V[:,0]*=-1; N[:,0]*=-1; F=F[:,::-1]
        if p in('tire','rim','brake'): V=V+np.array([0,-1168 if '_front_' in name else 1333,287],np.float32)
        V=np.stack([V[:,0],V[:,2],-V[:,1]],-1)/1000; N=np.stack([N[:,0],N[:,2],-N[:,1]],-1)
        kind='glass' if 'glass' in p and p!='mirror_glass' or p=='windshield' else 'paint' if col=='#e9e6df' else 'chrome' if p=='mirror_glass' else 'rim' if p in('rim','exhaust') else 'lens' if 'lamp' in p or 'marker' in p or 'reflector' in p else 'rubber' if p=='tire' else 'dark'
        base={'glass':'#1c232a','paint':'#efece6','chrome':'#c8d0d6','rim':'#cfd3d6','rubber':'#1c1d1f','dark':'#26282b'}.get(kind,col)
        if p in('headlamp',): base='#26282b'
        if p.endswith('liner') or p.endswith('well') or p=='underbody': base='#101112'
        if 'plate' in p and 'recess' not in p: base='#f2f2ee'; kind='plate'
        k=(kind,base)
        if k not in mats:
            m,r={'glass':(.0,.06),'paint':(.0,.28),'chrome':(1.,.05),'rim':(.85,.32),'lens':(.0,.12),'rubber':(0,.85),'dark':(0,.6),'plate':(0,.5)}[kind]
            mats[k]=PBRMaterial(name='%s %s'%k,baseColorFactor=[int(round(255*x)) for x in list(srgb(base))]+[255],metallicFactor=m,roughnessFactor=r)
        T=trimesh.Trimesh(V,F,vertex_normals=N,process=False); T.visual=trimesh.visual.TextureVisuals(material=mats[k]); tot+=len(F)
        S.add_geometry(T,node_name=name,geom_name=name)
    out=sys.argv[1] if len(sys.argv)>1 else W+NAME+'.glb'; S.export(out,include_normals=True); print(out,tot,'triangles',os.path.getsize(out)//1024,'KB')
