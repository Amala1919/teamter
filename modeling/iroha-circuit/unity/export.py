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
load0=Mesh.load
def load_(f):
    """the waterfall: falling water and mist go to see-through pictures (Sheet_falls, Sheet_mist), still water stays water"""
    m=load0(f)
    if os.path.basename(f)!='falls.npz': return m
    o=Mesh(); A=m.arrays(); W_,M_=[m.names.index(n) for n in ('water','mist')]
    for b,a in A.items():
        p,t=a['pos'],a['tri']; g=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]); g/=np.maximum(np.linalg.norm(g,axis=1),1e-9)[:,None]; k=a['mat'][t[:,0],0]; soft=(b=='solid')&((k==M_)|((k==W_)&(np.abs(g[:,2])<.8)))
        for kind in np.unique(k):
            for q in (False,True):
                w=(k==kind)&(soft==q)
                if not w.any(): continue
                i,j=np.unique(t[w],return_inverse=True); uv=a['uv'][i].copy()
                if q and kind==W_: d=np.array([-FACE[1],FACE[0]]); uv=np.c_[p[i][:,:2]@d/2.6,p[i][:,2]/9.]
                o.add('leaf' if q else b,p[i],j.reshape(-1,3),uv,('mist' if kind==M_ else 'falls') if q else m.names[kind],nrm=a['nrm'][i],tint=a['tint'][i],glow=0. if q else a['glow'][i],size=a['size'][i])
    return o
FACE=np.array(C.n[15036][:2],float); Mesh.load=staticmethod(load_)
def falls(n=1024):
    """falling water: threads that run down, seen through between them, repeats without a seam; mist: a soft cloud"""
    from PIL import Image; r=np.random.default_rng(21); f=np.fft.fftfreq(n)*n; fx,fy=np.meshgrid(f,f); by=lambda q:(np.clip(q,0,1)*255+.5).astype(np.uint8)
    def nz(a): h=np.fft.ifft2(np.fft.fft2(r.standard_normal((n,n)))*a).real; return h/h.std()
    th=nz(np.exp(-(np.log(np.maximum(np.abs(fx),.5)/34)/.8)**2)*np.exp(-(fy/5.)**2)); fi=nz(np.exp(-(np.log(np.maximum(np.abs(fx),.5)/130)/.6)**2)*np.exp(-(fy/16.)**2)); big=nz(np.exp(-(fx/5.)**2-(fy/2.5)**2)); d=np.clip(.62+.24*th+.12*fi+.14*big,0,1); al=np.clip((d-.30)*2.1,0,.97); c=np.clip(.62+.30*d+.05*fi,0,1)[:,:,None]*np.array([.95,.99,1.])
    Image.fromarray(by(np.dstack([c,al])),'RGBA').save(U+'/Textures/Sheet_falls.png'); m=512; y,x=np.mgrid[-1:1:m*1j,-1:1:m*1j]; f=np.fft.fftfreq(m)*m; k=np.maximum(np.hypot(*np.meshgrid(f,f)),1); h=np.fft.ifft2(np.fft.fft2(r.standard_normal((m,m)))*k**-1.9).real; h/=h.std(); a=np.clip(1-np.hypot(x,y)-.10+.13*h,0,1)**1.3*np.clip((1-np.maximum(np.abs(x),np.abs(y)))*5,0,1)*.5; Image.fromarray(by(np.dstack([np.ones((m,m,3))*[.95,.98,1.],a])),'RGBA').save(U+'/Textures/Sheet_mist.png')
def land():
    """heights 2049 x 2049 (u16), holes 2048 x 2048 bits, layers 1024 x 1024 x 4 bytes, plants 5 numbers each; row 0 = south"""
    os.makedirs(U+'/Data',exist_ok=True); G=np.load(OUT+'/ground.npz'); Z=G['z'].astype(float); x0,y0,st=float(G['x0']),float(G['y0']),float(G['step']); h,w=Z.shape; SX,SY=(w-1)*st,(h-1)*st; zl,zh=Z.min(),Z.max()
    g=lambda n:(np.linspace(0,1,n),)*2; at=lambda A,n,o=1:map_coordinates(A,np.meshgrid(np.linspace(0,h-1,n),np.linspace(0,w-1,n),indexing='ij'),order=o,mode='nearest'); q=at(Z,2049); np.round((q-zl)/(zh-zl)*65535).astype('<u2').tofile(U+'/Data/terrain_heights.bytes')
    op=~(C.tunnel.astype(bool)|C.bridge.astype(bool)); T=cKDTree(C.c[op]); hw=np.maximum(C.hwL,C.hwR)[op]; X_,Y_=np.meshgrid(x0+(np.arange(2048)+.5)*SX/2048,y0+(np.arange(2048)+.5)*SY/2048); d,i=T.query(np.c_[X_.ravel(),Y_.ravel()],distance_upper_bound=20.); gy,gx=np.gradient(gaussian_filter(Z,.5),st); steep=at(np.hypot(gx,gy),2048).ravel(); hole=np.where(np.isfinite(d),d<hw[np.minimum(i,len(hw)-1)]+np.interp(steep,[.45,.75],[3.,6.]),False).reshape(2048,2048)      # where it is steep the bank strips are the surface, 8 m wide
    np.packbits(hole,axis=1,bitorder='little').tofile(U+'/Data/terrain_holes.bytes')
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
    falls(); q=json.load(open(U+'/Data/materials.json')); [x.update(soft=True,cut=False,twoSided=True) for x in q['items'] if x['a'] in ('Sheet_falls','Sheet_mist')]; json.dump(q,open(U+'/Data/materials.json','w'),separators=(',',':'))
    j=json.load(open(U+'/Data/course.json')); j['tunnel']=[int(v) for v in C.tunnel]; json.dump(j,open(U+'/Data/course.json','w'),separators=(',',':'))
if __name__=='__main__': a=sys.argv[1]; land() if a=='land' else tab() if a=='tables' else X.all_tints() if a=='tints' else X.run(a)
