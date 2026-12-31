"""core.Mesh files -> Blender objects, for baking light and for test pictures"""
import sys,os,json,math; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy,numpy as np
from core import *
TEX=OUT+'/../tex'
def js(n):
    try: return json.load(open(TEX+'/'+n))
    except FileNotFoundError: return {}
MAT,ROOMS,SIGNS,LEAVES=js('materials.json'),js('rooms.json'),js('signs.json'),js('leaves.json'); SHEETS={}
def sheets():
    SHEETS.update({k:(TEX+'/'+v['file'],v) for src in (SIGNS,LEAVES) for k,v in src.items() if isinstance(v,dict) and 'file' in v})
    f=OUT+'/../props/sheets.json'
    if os.path.exists(f): SHEETS.update({k:(OUT+'/../props/'+v['file'],v) for k,v in json.load(open(f)).items()})
sheets()
def image(f,data=False):
    i=bpy.data.images.load(f,check_existing=True)
    if data: i.colorspace_settings.name='Non-Color'
    return i
def start(threads=2,samples=16):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.samples=samples; c.use_denoising=True; c.max_bounces=4; c.diffuse_bounces=3; c.glossy_bounces=2; c.transparent_max_bounces=12; c.sample_clamp_indirect=6; c.caustics_reflective=c.caustics_refractive=False; s.render.threads_mode='FIXED'; s.render.threads=threads; s.view_settings.view_transform='AgX'; s.render.use_persistent_data=True; return s
_mt={}; SW=[]
def glow_all(v):
    for i in SW: i.default_value=v
def material(bucket,name,simple=False,emit=1.,on=True):
    """simple: flat average colour, for baking"""
    key=(bucket,name,simple,on)
    if key in _mt: return _mt[key]
    m=bpy.data.materials.new(bucket+':'+name+('' if on else ':off')); m.use_nodes=True; m.cycles.emission_sampling='FRONT' if on else 'NONE'; nt=m.node_tree; N,L=nt.nodes,nt.links; N.clear(); out=N.new('ShaderNodeOutputMaterial')
    def tex(f,data=False,uv='UVMap'): t=N.new('ShaderNodeTexImage'); t.image=image(f,data); u=N.new('ShaderNodeUVMap'); u.uv_map=uv; L.new(u.outputs[0],t.inputs[0]); return t
    def mul(a,b): x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; L.new(a,x.inputs[6]); L.new(b,x.inputs[7]); return x.outputs[2]
    at=lambda n:(lambda a:(setattr(a,'attribute_name',n),a)[1])(N.new('ShaderNodeAttribute')); tint=at('tint').outputs['Color']; gl=N.new('ShaderNodeMath'); gl.operation='MULTIPLY'; gl.inputs[1].default_value=1; L.new(at('glow').outputs['Fac'],gl.inputs[0]); glow=gl.outputs[0]; SW.append(gl.inputs[1]) if on else None; p=N.new('ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value=.6
    if bucket=='solid':
        f=TEX+'/'+name; q=MAT.get(name,{})
        if os.path.exists(f+'_a.jpg'):
            c=mul(tex(f+'_a.jpg').outputs[0],tint); 
            if not simple:
                t=tex(f+'_n.jpg',True); sp=N.new('ShaderNodeSeparateColor'); L.new(t.outputs[0],sp.inputs[0]); cb=N.new('ShaderNodeCombineColor'); L.new(sp.outputs[0],cb.inputs[0]); L.new(sp.outputs[1],cb.inputs[1]); cb.inputs[2].default_value=1; nm=N.new('ShaderNodeNormalMap'); nm.uv_map='UVMap'; L.new(cb.outputs[0],nm.inputs['Color']); L.new(nm.outputs[0],p.inputs['Normal']); L.new(sp.outputs[2],p.inputs['Roughness'])
        else: c=tint
        L.new(c,p.inputs['Base Color']); p.inputs['Metallic'].default_value=q.get('metal',0) if not simple else 0; L.new(c,p.inputs['Emission Color']); (L.new(glow,p.inputs['Emission Strength']) if on else setattr(p.inputs['Emission Strength'],'default_value',0.)); L.new(p.outputs[0],out.inputs[0])
    elif bucket=='glass':
        r=ROOMS.get(name.split(':')[-1]); e=N.new('ShaderNodeEmission'); g=N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.03; fr=N.new('ShaderNodeFresnel'); mx=N.new('ShaderNodeMixShader'); L.new(fr.outputs[0],mx.inputs[0]); L.new(e.outputs[0],mx.inputs[1]); L.new(g.outputs[0],mx.inputs[2])
        if r:
            sh=ROOMS.get('sheets',{}); f=TEX+'/'+(r.get('file') or (sh.get(r.get('sheet'),{}) or {}).get('file') or 'rooms.jpg'); t=tex(f,uv='UVroom'); L.new(mul(t.outputs[0],tint),e.inputs[0]); e.inputs[1].default_value=r.get('gain',1.)*emit
        else: L.new(tint,e.inputs[0]); e.inputs[1].default_value=2*emit
        k=N.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[0].default_value=e.inputs[1].default_value; k.inputs[1].default_value=1; L.new(k.outputs[0],e.inputs[1]); SW.append(k.inputs[1]); L.new((e if simple else mx).outputs[0],out.inputs[0])
    else:
        sh=SHEETS.get(name); 
        if sh:
            t=tex(sh[0]); c=mul(t.outputs[0],tint); L.new(c,p.inputs['Base Color']); L.new(c,p.inputs['Emission Color'])
            if bucket=='leaf' and simple: p.inputs['Base Color'].links and L.remove(p.inputs['Base Color'].links[0]); p.inputs['Base Color'].default_value=(.16,.10,.03,1); L.new(p.outputs[0],out.inputs[0])
            elif bucket=='leaf': tr=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader'); L.new(t.outputs[1],mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(p.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],out.inputs[0])
            else: L.new(p.outputs[0],out.inputs[0])
        else: L.new(tint,p.inputs['Base Color']); L.new(tint,p.inputs['Emission Color']); L.new(p.outputs[0],out.inputs[0])
        (L.new(glow,p.inputs['Emission Strength']) if on else setattr(p.inputs['Emission Strength'],'default_value',0.))
    _mt[key]=m; return m
def data(mesh,name,simple=False,emit=1.):
    """one Blender mesh from all buckets"""
    A=mesh.arrays()
    if simple and 'leaf' in A:      # for light: no see-through cards. Fences go, of the leaf cards every third stays, as a solid piece
        a=A['leaf']; t=a['tri']; q=len(t)//2; keep=np.repeat(np.arange(q+1)%3==0,2)[:len(t)]&~np.isin(a['mat'][t[:,0],0],[i for i,n in enumerate(mesh.names) if 'fence' in n or 'net' in n]); a=dict(a); a['tri']=t[keep]; A=dict(A); A['leaf']=a
        if not keep.any(): del A['leaf']
    V=[];T=[];UV=[];UR=[];TI=[];GL=[];MI=[];NR=[];mats=[]; o=0
    for b,a in A.items():
        n=len(a['pos']); V.append(a['pos']); T.append(a['tri']+o); o+=n; TI.append(a['tint']); GL.append(a['glow'][:,0]); NR.append(a['nrm']); uv=a['uv'].copy(); mi=a['mat'][:,0]; loc=np.zeros(n,int); ur=uv.copy()
        for k in np.unique(mi):
            nm=mesh.names[k]; w=mi==k
            if b=='solid': uv[w]/=np.array(MAT.get(nm,{}).get('tile_xy') or [MAT.get(nm,{}).get('tile',1.)]*2)
            if b=='glass':
                r=ROOMS.get(nm.split(':')[-1])
                if r: u=r['uv']; ur[w]=np.c_[u[0]+(u[2]-u[0])*uv[w,0],u[1]+(u[3]-u[1])*uv[w,1]]
            hot=(a['glow'][:,0]>.001)|(b=='glass')
            for on in (False,True):      # faces that give no light must not be counted as lamps: that makes sampling slow
                z=w&(hot==on)
                if not z.any(): continue
                m=material(b,nm,simple,emit,on)
                if m not in mats: mats.append(m)
                loc[z]=mats.index(m)
        UV.append(uv); UR.append(ur); MI.append(loc[a['tri'][:,0]])
    if not V: return None
    V,T,UV,UR,TI,GL,MI,NR=[np.concatenate(x) for x in (V,T,UV,UR,TI,GL,MI,NR)]
    me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype('f4').ravel()); me.loops.add(T.size); me.loops.foreach_set('vertex_index',T.astype('i4').ravel()); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start',np.arange(0,T.size,3,dtype='i4')); me.polygons.foreach_set('material_index',MI.astype('i4'))
    for n,u in (('UVMap',UV),('UVroom',UR)): me.uv_layers.new(name=n).data.foreach_set('uv',u[T.ravel()].astype('f4').ravel())
    c=me.attributes.new('tint','FLOAT_COLOR','POINT'); c.data.foreach_set('color',np.c_[TI,np.ones(len(TI))].astype('f4').ravel()); g=me.attributes.new('glow','FLOAT','POINT'); g.data.foreach_set('value',GL.astype('f4'))
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('use_smooth',np.ones(len(T),bool)); me.update()
    if not simple: me.normals_split_custom_set_from_vertices(NR.tolist())
    return me
def add(mesh,name,simple=False,emit=1.,M=None):
    me=data(mesh,name,simple,emit) if isinstance(mesh,Mesh) else mesh
    if me is None: return None
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    if M is not None: from mathutils import Matrix; o.matrix_world=Matrix(M.tolist())
    return o
def lights(L,scale=1.,M=None):
    for i,l in enumerate(L):
        sp='angle' in l and 'dir' in l; d=bpy.data.lights.new('l','SPOT' if sp else 'POINT'); d.energy=l['power']*scale; d.color=l['color'][:3]; d.shadow_soft_size=max(l.get('radius',.1),.03); p=np.array(l['pos'],float); o=bpy.data.objects.new('l',d)
        if M is not None: p=M[:3,:3]@p+M[:3,3]
        o.location=p
        if sp:
            from mathutils import Vector; v=np.array(l['dir'],float); v=M[:3,:3]@v if M is not None else v; d.spot_size=math.radians(min(l['angle'],179)); d.spot_blend=.6; o.rotation_euler=Vector(v).to_track_quat('-Z','Y').to_euler()
        bpy.context.collection.objects.link(o)
def sky(strength=1.,f=None):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND'); bg.inputs[1].default_value=strength; f=f or TEX+'/sky.npy'
    if os.path.exists(f):
        a=np.load(f); h,wd=a.shape[:2]; im=bpy.data.images.new('sky',wd,h,float_buffer=True); a=a[::-1,::-1]; a=np.roll(a,wd//2,1)      # Blender: u=0.5 looks along -y? set below by a test
        im.pixels.foreach_set(np.concatenate([a,np.ones((h,wd,1),'f4')],2).astype('f4').ravel()); im.pack() if 0 else None; t=nt.nodes.new('ShaderNodeTexEnvironment'); t.image=im; nt.links.new(t.outputs[0],bg.inputs[0])
    else: bg.inputs[0].default_value=(.16,.24,.42,1)
    return w
def camera(pos,look,lens=24,res=(640,360)):
    from mathutils import Vector
    s=bpy.context.scene; c=s.camera.data if s.camera else bpy.data.cameras.new('c'); o=s.camera or bpy.data.objects.new('c',c)
    if not s.camera: bpy.context.collection.objects.link(o); s.camera=o
    c.lens=lens; c.clip_start=.05; c.clip_end=3000; o.location=pos; o.rotation_euler=(Vector(look)-Vector(pos)).to_track_quat('-Z','Y').to_euler(); s.render.resolution_x,s.render.resolution_y=res; return o
def shot(f): s=bpy.context.scene; s.render.filepath=f; bpy.ops.render.render(write_still=True)
