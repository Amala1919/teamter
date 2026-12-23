"""mkglb.py : STL per part -> one coloured GLB (glTF axes: +Y up, metres, front toward +Z)"""
import numpy as np, trimesh, re, sys, os
from concurrent.futures import ProcessPoolExecutor
import asm
from paths import W, P, S as STL, NAME
FINE=('rim','antenna','wiper','door_handle','door_paddle','front_tire','rear_tire','exhaust','brake','center_nut','headlamp_lens','headlamp_ring','headlamp_small','tail_lamp_lens','tail_lamp_bright')
KEEP=('grille','diffuser_mesh','lower_mesh','rear_outlet','rear_slot')      # straight bars, already few triangles
def load(p):
    import pymeshlab as ml
    s=ml.MeshSet(verbose=False); s.load_new_mesh(STL+'%s.stl'%p); s.meshing_remove_duplicate_vertices(); a=trimesh.load(STL+'%s.stl'%p).area; n=s.current_mesh().face_number()
    fine=p in FINE or p.startswith('mirror') or 'digits' in p or p.startswith('hood_pin'); target=int(max(800 if 'number' in p or 'pin' in p else 1500,min(n,a/(70 if fine else 220))))
    if n>target and p not in KEEP: s.meshing_decimation_quadric_edge_collapse(targetfacenum=target,qualitythr=.35,preserveboundary=True,preservenormal=True,preservetopology=True,optimalplacement=True,planarquadric=True,planarweight=.002)
    v=np.asarray(s.current_mesh().vertex_matrix(),np.float64); f=np.asarray(s.current_mesh().face_matrix())
    m=trimesh.Trimesh(v,f,process=True); m.update_faces(m.nondegenerate_faces()); m.remove_unreferenced_vertices()
    # normals smooth within 32 degrees, sharp elsewhere
    fn=m.face_normals; a=m.area_faces; vf=m.vertex_faces; V=m.vertices[m.faces].reshape(-1,3); F=m.faces.reshape(-1); own=np.repeat(np.arange(len(m.faces)),3)
    nb=vf[F]; ok=nb>=0; c=np.einsum('ijk,ik->ij',fn[nb],fn[own])>np.cos(np.radians(32)); w=(ok&c)*a[nb]; N=np.einsum('ij,ijk->ik',w,fn[nb]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    key=np.round(np.c_[V*100,N*200]).astype(np.int64); _,i,inv=np.unique(key,axis=0,return_index=True,return_inverse=True)
    return p,V[i].astype(np.float32),N[i].astype(np.float32),inv.reshape(-1,3),n
def srgb(h): c=np.array([int(h[i:i+2],16)/255 for i in (1,3,5)]); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def look(p,col):
    """kind, true colour (the page uses lighter greys so that edges show)"""
    if p=='mirror_glass': return 'chrome','#c8d0d6'
    if 'glass' in p and not p.endswith('seal') or p=='windshield': return 'glass','#1c232a'
    if p.startswith('banner') or 'number' in p: return 'film','#141414' if 'digits' in p else col
    if p.endswith('_tire'): return 'rubber','#1b1c1e'
    if p=='rim': return 'metal','#5d6268'
    if p in('exhaust','brake'): return 'metal','#8d857a'
    if p=='center_nut': return 'metal','#8a5638'
    if p.endswith('liner') or p.endswith('well') or p=='underbody': return 'dark','#0e0f10'
    if p in('headlamp_lens','headlamp_small','tail_lamp','tail_lamp_bright','tail_lamp_lens','high_brake_lamp'): return 'lens',col
    if p=='headlamp_cover': return 'lens','#4a5056'
    if col in('#97c93d','#f1efea','#5f4b94','#d8262c','#f3b53a'): return 'paint',col
    if p=='door_paddle': return 'metal','#8d949b'
    return 'dark','#1e2022'
if __name__=='__main__':
    uses=asm.uses(); parts=sorted({u[1] for u in uses}); M={}
    with ProcessPoolExecutor(4) as ex:
        for p,V,N,F,n in ex.map(load,parts): M[p]=(V,N,F)
    from trimesh.visual.material import PBRMaterial
    S=trimesh.Scene(); tot=0; mats={}
    for name,p,mir,o in uses:
        t=open(P+p+'.part.txt').read(); col=re.search(r'color "(#\w+)"',t)[1]; V,N,F=M[p]; V=V.copy(); N=N.copy(); F=F.copy()
        if mir: V[:,0]*=-1; N[:,0]*=-1; F=F[:,::-1]
        V=V+np.array(o,np.float32); piv=np.zeros(3)
        if any(o): piv=np.array([0,o[1],o[2]],float); V=V-piv.astype(np.float32)      # wheels turn about their own axle
        ax=lambda q: np.stack([q[...,0],q[...,2],-q[...,1]],-1); V=ax(V)/1000; N=ax(N); k=look(p,col)
        if k not in mats:
            m,r={'glass':(.0,.06),'paint':(.0,.28),'film':(0,.4),'chrome':(1.,.05),'metal':(.85,.35),'lens':(.0,.12),'rubber':(0,.85),'dark':(0,.6)}[k[0]]
            mats[k]=PBRMaterial(name='%s %s'%k,baseColorFactor=[int(round(255*x)) for x in list(srgb(k[1]))]+[255],metallicFactor=m,roughnessFactor=r)
        T=trimesh.Trimesh(V,F,vertex_normals=N,process=False); T.visual=trimesh.visual.TextureVisuals(material=mats[k]); tot+=len(F)
        X=np.eye(4); X[:3,3]=ax(piv)/1000; S.add_geometry(T,node_name=name,geom_name=name,transform=X)
    out=sys.argv[1] if len(sys.argv)>1 else W+NAME+'.glb'; S.export(out,include_normals=True); b=S.bounds; print(out,tot,'triangles',os.path.getsize(out)//1024,'KB; size m',np.round(b[1]-b[0],3),'low',np.round(b[0],3))
