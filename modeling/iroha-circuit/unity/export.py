"""Iroha course for Unity: export.py tints|ground|landmark|props|land|tables  -> ../work/iroha-circuit/unity/IrohaCircuit
Uses Ginza's exporter for the meshes. New: the mountain as a real Unity terrain (heights, holes under the road strips, painted layers) and all trees and plants as terrain trees."""
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); os.environ['GINZA_WORK']=os.path.abspath(H+'/../../work/iroha-circuit'); sys.path.insert(0,H+'/../../ginza-circuit/unity')
import export as X; from export import *; from scipy.ndimage import map_coordinates,gaussian_filter; from scipy.spatial import cKDTree
X.U=U=W+'/unity/IrohaCircuit'; X.PKG=H+'/package'; X.FILES=dict(ground='/ground/[berw]*_*.npz',landmark='/structures/*.npz',props='/props/lib/*.npz')
def kinds(): f=W+'/props/kinds.json'; return json.load(open(f)) if os.path.exists(f) else {}
base=X.placed_names; X.placed_names=lambda:base()|{n for g in kinds().values() for v in (g.values() if isinstance(g,dict) else [g]) for n in v}
def taken(x,y):
    """inside the places kept clear for houses, bridges and race things"""
    import shapely; L=[shapely.Polygon(np.asarray(c,float)[:,:2]).buffer(0) for d in ('props','structures') if os.path.exists(W+'/%s/clear.json'%d) for c in json.load(open(W+'/%s/clear.json'%d)) if len(c)>2]
    if not L: return np.zeros(len(x),bool)
    u=shapely.union_all(L); shapely.prepare(u); return shapely.contains_xy(u,x,y)
def land():
    """heights 2049 x 2049 (u16), holes 2048 x 2048 bits, layers 1024 x 1024 x 4 bytes, plants 5 numbers each; row 0 = south"""
    os.makedirs(U+'/Data',exist_ok=True); G=np.load(OUT+'/ground.npz'); Z=G['z'].astype(float); x0,y0,st=float(G['x0']),float(G['y0']),float(G['step']); h,w=Z.shape; SX,SY=(w-1)*st,(h-1)*st; zl,zh=Z.min(),Z.max()
    g=lambda n:(np.linspace(0,1,n),)*2; at=lambda A,n,o=1:map_coordinates(A,np.meshgrid(np.linspace(0,h-1,n),np.linspace(0,w-1,n),indexing='ij'),order=o,mode='nearest'); q=at(Z,2049); np.round((q-zl)/(zh-zl)*65535).astype('<u2').tofile(U+'/Data/terrain_heights.bytes')
    op=~(C.tunnel.astype(bool)|C.bridge.astype(bool)); T=cKDTree(C.c[op]); hw=np.maximum(C.hwL,C.hwR)[op]; X_,Y_=np.meshgrid(x0+(np.arange(2048)+.5)*SX/2048,y0+(np.arange(2048)+.5)*SY/2048); d,i=T.query(np.c_[X_.ravel(),Y_.ravel()],distance_upper_bound=20.); hole=np.where(np.isfinite(d),d<hw[np.minimum(i,len(hw)-1)]+3.,False).reshape(2048,2048); np.packbits(hole,axis=1,bitorder='little').tofile(U+'/Data/terrain_holes.bytes')
    n=1024; z=at(Z,n); gy,gx=np.gradient(gaussian_filter(z,.6),SY/(n-1),SX/(n-1)); sl=np.hypot(gx,gy); rng=np.random.default_rng(4); noise=sum(gaussian_filter(rng.standard_normal((n,n)),s)*s for s in (3,9,25)); noise/=noise.std(); rock=np.clip((sl-1.05)*3,0,1); grass=np.clip(noise-.7,0,1)*(1-rock)*np.clip((z-1230)/60,.25,1); grav=np.clip(-noise-1.3,0,1)*(1-rock); leaf=np.maximum(1-rock-grass-grav,0); a=np.stack([leaf,rock,grass,grav],-1); a/=a.sum(2)[:,:,None]; np.round(a*255).astype('u1').tofile(U+'/Data/terrain_layers.bytes')
    K=kinds(); names=[]; rows=[]
    for part,f in (('forest',OUT+'/forest.npz'),('undergrowth',W+'/props/undergrowth.npz')):
        if not os.path.exists(f) or part not in K: continue
        F=np.load(f); k=F['kind'].astype(int); idx=np.arange(len(k)); J=K[part]
        for key,L in (J.items() if isinstance(J,dict) else enumerate([[x] for x in J])):
            L=L if isinstance(L,list) else [L]
            for j,nm in enumerate(L):
                m=(k==int(key))&(idx%len(L)==j)
                if not m.any(): continue
                if nm not in names: names.append(nm)
                p=F['pos'][m]; rows.append(np.c_[(p[:,0]-x0)/SX,(p[:,2]-zl)/(zh-zl),(p[:,1]-y0)/SY,-F['yaw'][m],F['scale'][m],np.full(m.sum(),names.index(nm))])
    R=np.concatenate(rows).astype('<f4') if rows else np.zeros((0,6),'<f4'); R=R[((R[:,[0,2]]>0)&(R[:,[0,2]]<1)).all(1)]; R=R[~taken(R[:,0]*SX+x0,R[:,2]*SY+y0)]; R.tofile(U+'/Data/plants.bytes'); sky=json.load(open(X.TEX+'/sky.json'))['sun']; D=sky['dir']
    json.dump(dict(x=x0,z=y0,low=zl,sizeX=SX,sizeZ=SY,height=zh-zl,resolution=2049,plants=names,count=len(R),layers=['leaf_litter','rock','grass_dry','gravel'],tiles=[X.MAT.get(q,{}).get('tile',3.) for q in ('leaf_litter','rock','grass_dry','gravel')],sunX=D[0],sunY=D[2],sunZ=D[1],sunR=sky['color'][0],sunG=sky['color'][1],sunB=sky['color'][2]),open(U+'/Data/land.json','w'),separators=(',',':')); print('heights %.1f to %.1f m, holes %.2f %%, plants %d of %d kinds'%(zl,zh,hole.mean()*100,len(R),len(names)))
def water(n=1024):
    """small waves that repeat without a seam: colour, normals, smoothness"""
    from PIL import Image; rng=np.random.default_rng(8); f=np.fft.fftfreq(n)*n; fx,fy=np.meshgrid(f,f); k=np.maximum(np.hypot(fx,fy),1); a=np.exp(-(np.log(k/26)/.7)**2)*(1+1.5*np.abs(fx)/k); h=np.fft.ifft2(np.fft.fft2(rng.standard_normal((n,n)))*a).real; h/=h.std(); by=lambda q:(np.clip(q,0,1)*255+.5).astype(np.uint8)
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*.45; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*.45; l=np.sqrt(gx**2+gy**2+1); T=U+'/Textures/water_'
    Image.fromarray(by(np.dstack([-gx/l*.5+.5,gy/l*.5+.5,1/l*.5+.5]))).save(T+'Normal.jpg',quality=94,subsampling=0); c=.5+.08*h[:,:,None]; Image.fromarray(by(np.array([.20,.30,.32])*(c+.5))).save(T+'BaseColor.jpg',quality=92); o=np.ones((n,n)); Image.fromarray(by(np.dstack([0*o,o,.5+.15*h,.93*o])),'RGBA').save(T+'Mask.png')
def tab():
    X.tables(); import shutil
    for q in ('leaf_litter','rock','grass_dry','gravel'):      # terrain layers need their pictures even if no mesh uses them
        if not os.path.exists(U+'/Textures/%s_BaseColor.jpg'%q): shutil.copy(X.TEX+'/%s_a.jpg'%q,U+'/Textures/%s_BaseColor.jpg'%q); shutil.copy(X.TEX+'/%s_n.jpg'%q,U+'/Textures/%s_Normal.jpg'%q)
    if not os.path.exists(U+'/Textures/water_BaseColor.jpg'): water()
    j=json.load(open(U+'/Data/course.json')); j['tunnel']=[int(v) for v in C.tunnel]; json.dump(j,open(U+'/Data/course.json','w'),separators=(',',':'))
if __name__=='__main__': a=sys.argv[1]; land() if a=='land' else tab() if a=='tables' else X.all_tints() if a=='tints' else X.run(a)
