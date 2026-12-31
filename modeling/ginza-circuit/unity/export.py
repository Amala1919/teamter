"""Everything as FBX for Unity: export.py ground|fronts|landmark|back|props|solid|tables   -> ../work/ginza-circuit/unity/GinzaCircuit
Unity: x east, y up, z north, 1 unit = 1 m. FBX holds (-x, z, y), Unity turns x round while importing.
One material per (surface, tint): name  GC_<surface>  or  GC_<surface>__<n>; tables.json tells the importer script what they are."""
import sys,glob,re; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) if (os:=__import__('os')) else 0
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','bake'))
import bpy; from scene import *
W=OUT+'/..'; U=W+'/unity/GinzaCircuit'; PKG=os.path.dirname(os.path.abspath(__file__))+'/package'; os.makedirs(W+'/unity/parts',exist_ok=True); C=Course()
TINTS={}      # (bucket,mat) -> list of tints
def tints(meshes):
    """at most 6 tints per surface, by weight"""
    acc={}
    for m in meshes:
        for b,a in m.arrays().items():
            for i in np.unique(a['mat']): w=a['mat'][:,0]==i; k,c=np.unique(np.c_[(a['tint'][w]*20).round()/20,(a['glow'][w]*4).round()/4],axis=0,return_counts=True); d=acc.setdefault((b,m.names[i]),{}); [d.__setitem__(tuple(x),d.get(tuple(x),0)+int(n)) for x,n in zip(k,c)]
    for key,d in acc.items():
        L=sorted(d.items(),key=lambda x:-x[1]); keep=[]
        for t,_ in L:
            if len(keep)>=(7 if key[0]!='glass' else 4): break
            if all(np.abs(np.subtract(t,k)).max()>(.15 if key[0]!='glass' else .35) for k in keep): keep.append(t)
        TINTS[key]=keep
def mat_name(b,nm,i): return 'GC_%s%s%s%s'%({'solid':'','glass':'Room_','sign':'Sign_','leaf':'Leaf_'}[b],nm.split(':')[-1],'__'+PART if PART else '','__%d'%i if i else '')
PART=''
def mat(b,nm,i):
    n=mat_name(b,nm,i); return bpy.data.materials.get(n) or bpy.data.materials.new(n)
def obj(mesh,name,lm=None,parent=None):
    V=[];T=[];U0=[];U1=[];CO=[];NR=[];MI=[];mats=[];o=0
    for b,a in mesh.arrays().items():
        n=len(a['pos']); p=a['pos']; V.append(np.c_[-p[:,0],p[:,2],p[:,1]]); NR.append(np.c_[-a['nrm'][:,0],a['nrm'][:,2],a['nrm'][:,1]]); T.append(a['tri']+o); o+=n; uv=a['uv'].copy(); mi=a['mat'][:,0]; loc=np.zeros(n,int); tg=np.c_[a['tint'],a['glow']]
        for k in np.unique(mi):
            nm=mesh.names[k]; w=mi==k
            if b=='solid': uv[w]/=np.array(MAT.get(nm,{}).get('tile_xy') or [MAT.get(nm,{}).get('tile',1.)]*2)
            if b=='glass':
                r=ROOMS.get(nm.split(':')[-1])
                if r: u=r['uv']; uv[w]=np.c_[u[0]+(u[2]-u[0])*uv[w,0],u[1]+(u[3]-u[1])*uv[w,1]]
            L=np.array(TINTS[(b,nm)]); j=np.abs(tg[w][:,None]-L[None]).sum(2).argmin(1); q=np.nonzero(w)[0]
            for t in np.unique(j):
                m=mat(b,nm,int(t)); 
                if m not in mats: mats.append(m)
                loc[q[j==t]]=mats.index(m)
        U0.append(uv); MI.append(loc[a['tri'][:,0]])
        L1=np.zeros((n,2)); K=np.zeros((n,4))
        if lm is not None:
            if lm=='field': K[:,3]=.5      # placed things: the shader takes their light from the two small pictures seen from above
            else:
                if b+'.uv2' in lm: L1=lm[b+'.uv2']
                if b+'.vl' in lm: v=lm[b+'.vl']; own=lm[b+'.has']; K=np.where(own[:,None],np.c_[np.sqrt(np.clip((v[:,:3]+v[:,3:6])/12.,0,1)),np.ones(n)],0.)
        U1.append(L1); CO.append(K)
    if not V: return None
    V,T,U0,U1,CO,NR,MI=[np.concatenate(x) for x in (V,T,U0,U1,CO,NR,MI)]
    me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype('f4').ravel()); me.loops.add(T.size); me.loops.foreach_set('vertex_index',T.astype('i4').ravel()); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start',np.arange(0,T.size,3,dtype='i4')); me.polygons.foreach_set('material_index',MI.astype('i4'))
    for n,u in (('UV0',U0),('UV1',U1)): me.uv_layers.new(name=n).data.foreach_set('uv',u[T.ravel()].astype('f4').ravel())
    if lm is not None: c=me.color_attributes.new('Light','FLOAT_COLOR','CORNER'); c.data.foreach_set('color',CO[T.ravel()].astype('f4').ravel())
    for m in mats: me.materials.append(m)
    me.update(); me.normals_split_custom_set(NR[T.ravel()].tolist()); ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob); ob.parent=parent; return ob
def light_of(k): f=W+'/light/%s.npz'%k; return np.load(f) if os.path.exists(f) else None
def miss(f,n,L):
    if L is not None and n in L.files: print('light does not fit the shape:',f,n)
def merge(files,keyf):
    """several Mesh files to one object, with their light"""
    M=Mesh(); lm={}
    for f in files:
        m=Mesh.load(f); L=light_of(keyf(f)); 
        for b,a in m.arrays().items():
            for s,w in (('.uv2',2),('.vl',6)): lm.setdefault(b+s,[]).append(L[b+s] if L is not None and b+s in L.files and len(L[b+s])==len(a['pos']) else miss(f,b+s,L) or np.zeros((len(a['pos']),w),'f4'))
            lm.setdefault(b+'.has',[]).append(np.full(len(a['pos']),L is not None and b+'.vl' in L.files and b+'.uv2' not in L.files))
        M.join(m)
    lm={k:np.concatenate(v) for k,v in lm.items()}; return M,lm
def write(name):
    import io_scene_fbx.export_fbx_bin as X
    keep=dict(X.RIGHT_HAND_AXES); X.RIGHT_HAND_AXES[('Z','Y')]=keep[('Y','-Z')]      # the points already are Y-up: say so in the file
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.fbx(filepath=U+'/Models/'+name+'.fbx',use_selection=True,object_types={'EMPTY','MESH'},axis_forward='Y',axis_up='Z',apply_scale_options='FBX_SCALE_ALL',mesh_smooth_type='OFF',add_leaf_bones=False,bake_anim=False,colors_type='LINEAR',path_mode='STRIP'); X.RIGHT_HAND_AXES.update(keep); print(name,round(os.path.getsize(U+'/Models/'+name+'.fbx')/1e6,1),'MB',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'),'triangles',flush=True)
def root(n): o=bpy.data.objects.new(n,None); bpy.context.collection.objects.link(o); return o
key=lambda f:os.path.relpath(f,W)[:-4].replace('facade/','')
def seg(f):
    q=Mesh.load(f).arrays(); p=np.concatenate([a['pos'][::7] for a in q.values()]); return int(np.median(C.sd(p)[0])%C.N//192)
FILES=dict(ground='/ground/*.npz',fronts='/facade/fronts/*.npz',landmark='/landmark/*.npz',back='/facade/back/*.npz',props='/props/lib/*.npz')
def all_tints():
    """one list of tints for the whole package, so that a material name means the same in every file"""
    tints([Mesh.load(f) for k in FILES for f in sorted(glob.glob(W+FILES[k]))]); json.dump({'%s|%s'%k:[[round(float(x),3) for x in t] for t in v] for k,v in TINTS.items()},open(W+'/unity/parts/tints.json','w')); print('surfaces',len(TINTS),'materials',sum(len(v) for v in TINTS.values()))
USED=set()
def run(what):
    os.makedirs(U+'/Models',exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); TINTS.update({tuple(k.split('|')):v for k,v in json.load(open(W+'/unity/parts/tints.json')).items()})
    if what in('ground','fronts','landmark','back'):
        files=sorted(glob.glob(W+FILES[what])); G={}
        for f in files:
            b=os.path.basename(f)[:-4]; k={'ground':lambda:'Far' if b.startswith('far') else b.split('_')[0].capitalize()+'_%02d'%seg(f),'fronts':lambda:'Fronts_%02d'%seg(f),'landmark':lambda:b,'back':lambda:b}[what](); G.setdefault(k,[]).append(f)
        for k,L in sorted(G.items()):
            if k!='Far' or what!='ground': M,lm=merge(L,key); obj(M,k,lm); continue
            M,lm=merge(L,key); obj(M,k,lm)
        write({'ground':'Ground','fronts':'Fronts','landmark':'Landmarks','back':'Background'}[what])
    elif what=='props':
        files=sorted(glob.glob(W+'/props/lib/*.npz')); ms={os.path.basename(f)[:-4]:Mesh.load(f) for f in files}; used=placed_names(); fl='field' if os.path.exists(W+'/light/props.npz') else None
        for k,m in ms.items():
            if '@' in k or (used and k not in used): continue
            if k+'@1' in ms: e=root(k); [obj(ms[q],k+'_LOD%d'%i,fl,e) for i,q in enumerate((k,k+'@1',k+'@2')) if q in ms]
            else: obj(m,k,fl)
        write('Props')
    elif what=='solid': collision(); write('Collision')
    json.dump(sorted({m.name for m in bpy.data.materials}),open(W+'/unity/parts/%s.used.json'%what,'w'))
def placed_names(): f=W+'/props/placed.json'; return set(json.load(open(f))) if os.path.exists(f) else set()
def collision():
    def mk(name,V,F): V=np.asarray(V,float); me=bpy.data.meshes.new(name); me.from_pydata(np.c_[-V[:,0],V[:,2],V[:,1]].tolist(),[],[list(f) for f in F]); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    x=np.arange(-740,681,4.); y=np.arange(-540,801,4.); X,Y=np.meshgrid(x,y); P=np.c_[X.ravel(),Y.ravel()]; i=np.arange(len(P)).reshape(X.shape); near=np.abs(C.sd(P)[1])<75; q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); q=q[near[q].any(1)]; u,inv=np.unique(q,return_inverse=True); mk('Col_Ground',np.c_[P[u],ground(P[u])],inv.reshape(-1,4))
    s=np.arange(0,C.N+1,2.)
    for nm,sd in(('Col_WallLeft',1),('Col_WallRight',-1)):
        d=sd*C.at('barL' if sd>0 else 'barR',s); a=C.pos(s,d,-.2); b=C.pos(s,d,1.1); n=len(s); V=np.r_[a,b]; F=[(i,i+1,n+i+1,n+i) if sd<0 else (i+1,i,n+i,n+i+1) for i in range(n-1) if not(sd>0 and (1921<s[i]<1931 or 2132<s[i]<2142))]; mk(nm,V,F)
    V=[];F=[]
    for f in fronts(): o=len(V); a,b=f['p0'],f['p1']; V+=[(*a,f['z0']-1),(*b,f['z0']-1),(*b,f['z0']+12),(*a,f['z0']+12)]; F.append((o,o+1,o+2,o+3))
    mk('Col_Fronts',V,F)
def field(out,step=2.):
    """light at the placed things, spread over the map: two small pictures seen from above (square root of light / range), sides only"""
    from PIL import Image; from scipy.spatial import cKDTree
    L=np.load(W+'/light/props.npz'); Q=json.load(open(W+'/props/placed.json')); K=[k for k in L.files if k in Q and len(Q[k])==len(L[k])]; P=np.concatenate([np.array(Q[k],float)[:,:2] for k in K]); v=np.concatenate([L[k][:,:4].mean(1) for k in K]); lo=np.floor(P.min(0)-24); n=np.ceil((P.max(0)+24-lo)/step).astype(int)
    X,Y=np.meshgrid(lo[0]+(np.arange(n[0])+.5)*step,lo[1]+(np.arange(n[1])+.5)*step); d,i=cKDTree(P).query(np.c_[X.ravel(),Y.ravel()],k=8); w=1/(d+1.)**2; a=(v[i]*(w/w.sum(1)[:,None])[:,:,None]).sum(1).reshape(n[1],n[0],6)[::-1]
    for k,j,g in (('sky',0,2.),('lamp',3,12.)): Image.fromarray((np.sqrt(np.clip(a[:,:,j:j+3]/g,0,1))*255+.5).astype(np.uint8)).save(out+'/field_%s.png'%k)
    print('light for placed things from',len(P),'places',a.shape); return dict(field_x=float(lo[0]),field_z=float(lo[1]),field_w=float(n[0]*step),field_h=float(n[1]*step))
def cars():
    """the three race cars made earlier, if their folders are here"""
    import shutil; M=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/work'
    for a,b in (('crz-gt300','CRZ_GT300'),('vemac-rd350r','VEMAC_RD350R'),('ts010','TOYOTA_TS010')):
        if os.path.isdir(M+'/%s/%s'%(a,b)): shutil.copytree(M+'/%s/%s'%(a,b),U+'/Cars/'+b,dirs_exist_ok=True)
def tables():
    """lists for the builder script, and the pictures in the form Unity wants"""
    cars()
    from PIL import Image; import shutil; from concurrent.futures import ThreadPoolExecutor
    for d in ('Data','Textures','Light'): os.makedirs(U+'/'+d,exist_ok=True)
    wr=lambda n,o:json.dump(o,open(U+'/Data/'+n,'w'),separators=(',',':')); f3=lambda v:round(float(v),3); T={}
    items=[]; need=set(); sh=set(); used={n for f in glob.glob(W+'/unity/parts/*.used.json') for n in json.load(open(f))}
    for f in [W+'/unity/parts/tints.json']:
        for k,v in json.load(open(f)).items():
            b,nm=k.split('|'); q=MAT.get(nm,{}); g=q.get('group','')
            for i,t in enumerate(v):
                n=mat_name(b,nm,i)
                if n not in used: continue
                d=dict(name=n,kind=b,r=f3(t[0]),g=f3(t[1]),b=f3(t[2]),glow=f3(t[3]),porous=float(q.get('porous',0)),metal=float(q.get('metal',0)),ground=nm in GROUND,cut=b=='leaf',twoSided=b=='leaf',e='')
                if b=='solid': need.add(nm); d.update(a=nm+'_BaseColor',n=nm+'_Normal',m=nm+'_Mask',e=nm+'_Glow' if nm.startswith('far_') else '')
                elif b=='glass': r=ROOMS.get(nm.split(':')[-1],{}); s_=r.get('sheet') or 'rooms'; sh.add(('room',nm.split(':')[-1])); d.update(a='Sheet_'+s_,n='',m='',glow=f3(max(t[3],1)*r.get('gain',1.)))
                else: sh.add(('sheet',nm)); d.update(a='Sheet_'+nm,n='',m='')
                if not any(x['name']==n for x in items): items.append(d)
    wr('materials.json',dict(items=items)); rng=np.random.default_rng(5)
    def conv(nm):
        f=TEX+'/'+nm
        if not os.path.exists(f+'_a.jpg'): return nm
        shutil.copy(f+'_a.jpg',U+'/Textures/%s_BaseColor.jpg'%nm); n=np.asarray(Image.open(f+'_n.jpg').convert('RGB')).astype('f4')/255; m=np.asarray(Image.open(f+'_m.jpg').convert('RGB').resize(n.shape[1::-1],Image.LANCZOS)).astype('f4')/255; xy=n[:,:,:2]*2-1; z=np.sqrt(np.clip(1-(xy**2).sum(2),.01,1)); by=lambda a:(np.clip(a,0,1)*255+.5).astype(np.uint8)
        Image.fromarray(by(np.dstack([n[:,:,0],n[:,:,1],z*.5+.5]))).save(U+'/Textures/%s_Normal.jpg'%nm,quality=94,subsampling=0); far=nm.startswith('far_'); met=float(MAT.get(nm,{}).get('metal',0)); mt=np.full(z.shape,met) if far or met in (0,1) else m[:,:,2]
        Image.fromarray(by(np.dstack([mt,m[:,:,0],m[:,:,1],1-n[:,:,2]])),'RGBA').save(U+'/Textures/%s_Mask.png'%nm,compress_level=6)
        if far:
            k=np.repeat(np.repeat(rng.random((4,4))<.5,z.shape[0]//4,0),z.shape[1]//4,1); c=np.array([(1.,.86,.66),(1.,.95,.85),(.85,.93,1.)])[rng.integers(0,3,(4,4))]; c=np.repeat(np.repeat(c*rng.uniform(.45,1,(4,4,1)),z.shape[0]//4,0),z.shape[1]//4,1); gl=(m[:,:,2]>.5)[:,:,None]*k[:,:,None]*c*(.55+.45*m[:,:,1:2]); Image.fromarray(by(np.sqrt(gl))).save(U+'/Textures/%s_Glow.jpg'%nm,quality=90)
        return nm
    list(ThreadPoolExecutor(3).map(conv,sorted(need)))
    for k,n in sorted(sh):
        if k=='sheet' and n in SHEETS: src=SHEETS[n][0]; name='Sheet_'+n
        elif k=='room': r=ROOMS.get(n,{}); s_=r.get('sheet') or 'rooms'; src=TEX+'/'+(r.get('file') or (ROOMS.get('sheets',{}).get(s_,{}) or {}).get('file') or 'rooms.jpg'); name='Sheet_'+s_
        else: print('no picture for',k,n); continue
        if os.path.exists(src): shutil.copy(src,U+'/Textures/'+name+os.path.splitext(src)[1])
    if os.path.exists(TEX+'/sky.jpg'): im=Image.open(TEX+'/sky.jpg'); a=np.asarray(im); a=np.roll(a[:,::-1],0,1); Image.fromarray(np.roll(a,a.shape[1]*3//4,1)).save(U+'/Textures/Sky.jpg',quality=94)
    P=[]; LI=[]
    def lamp(l,M=None):
        p=np.array(l['pos'],float); d=np.array(l.get('dir',(0,0,-1)),float)
        if M is not None: p=M[:3,:3]@p+M[:3,3]; d=M[:3,:3]@d
        if l['power']<40 and l.get('kind') not in ('lamp','flood'): return
        LI.append(dict(kind=l.get('kind','light'),x=f3(p[0]),y=f3(p[2]),z=f3(p[1]),dx=f3(d[0]),dy=f3(d[2]),dz=f3(d[1]),r=f3(l['color'][0]),g=f3(l['color'][1]),b=f3(l['color'][2]),power=f3(l['power']),angle=float(l.get('angle',0)) if 'dir' in l else 0.))
    pf=W+'/props/placed.json'
    for k,L in (json.load(open(pf)) if os.path.exists(pf) else {}).items():
        at=[]; j=W+'/props/lib/%s.json'%k; li=json.load(open(j)).get('lights',[]) if os.path.exists(j) else []
        for l in L: at+=[f3(l[0]),f3(l[2]),f3(l[1]),f3(-np.degrees(l[3])),f3(l[4] if len(l)>4 else 1)]; [lamp(x,place(l[:3],l[3],l[4] if len(l)>4 else 1)) for x in li]
        P.append(dict(name=k,at=at))
    for f in glob.glob(W+'/facade/fronts/*.json')+glob.glob(W+'/facade/back/*.json')+glob.glob(W+'/landmark/*.json'): [lamp(x) for x in (lambda j:j.get('lights',[]) if isinstance(j,dict) else [])(json.load(open(f)))]
    wr('props.json',dict(items=P)); wr('lights.json',dict(items=LI)); q=np.load(OUT+'/raceline.npz'); r=lambda v:[f3(x) for x in v]
    wr('course.json',dict(x=r(C.c[:,0]),y=r(C.z),z=r(C.c[:,1]),leftX=r(C.n[:,0]),leftZ=r(C.n[:,1]),half=r(C.hwL),barrierLeft=r(C.barL),barrierRight=r(C.barR),lineD=r(q['d']),lineSpeed=r(q['v'])))
    lj=W+'/light/light.json'
    if os.path.exists(lj): g=json.load(open(lj)); wr('light.json',dict(gain_sky=g['gain_sky'],gain_lamp=g['gain_lamp'],**field(U+'/Light'))); [shutil.copy(W+'/light/lm_%s.jpg'%k,U+'/Light/') for k in ('sky','lamp')]
    [shutil.copytree(PKG+'/'+d,U+'/'+d,dirs_exist_ok=True) for d in os.listdir(PKG) if os.path.isdir(PKG+'/'+d)]; [shutil.copy(PKG+'/'+x,U) for x in os.listdir(PKG) if x.endswith('.txt')]
    print('materials',len(items),'surfaces',len(need),'props',sum(len(p['at'])//5 for p in P),'lamps',len(LI),'folder MB',round(sum(os.path.getsize(os.path.join(a,f)) for a,_,F in os.walk(U) for f in F)/1e6))
GROUND={'asphalt','asphalt_new','paving_granite','paving_tile','paving_sett','kerb_granite','tactile','grate','concrete','line_white','line_yellow','kerb_paint'}
if __name__=='__main__': tables() if sys.argv[1]=='tables' else all_tints() if sys.argv[1]=='tints' else run(sys.argv[1])
