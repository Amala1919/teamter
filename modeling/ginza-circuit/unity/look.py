"""Picture made from the finished Unity package alone (FBX, Data/*.json, Textures, Light), with the package's own light rule and without any of the sources: shows wrong materials, UVs, places.
look.py out.png "x,y,z,yaw,pitch;..." [WxH]   (Unity coordinates, yaw from +Z clockwise; pictures side by side)"""
import sys,os,json,math,time; import bpy,numpy as np; from mathutils import Matrix,Euler
H=os.path.dirname(os.path.abspath(__file__)); W=os.environ.get('GINZA_WORK',H+'/../../work/ginza-circuit'); PK=W+'/unity/'+os.environ.get('PKG','GinzaCircuit'); out,views=sys.argv[1],[[float(v) for v in q.split(',')] for q in sys.argv[2].split(';')]; w,h=[int(v) for v in (sys.argv[3] if len(sys.argv)>3 else '640x360').split('x')]; R=float(os.environ.get('RANGE','260')); t0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; M={m['name']:m for m in json.load(open(PK+'/Data/materials.json'))['items']}
L=json.load(open(PK+'/Data/light.json')) if os.path.exists(PK+'/Data/light.json') else None
im={}
def img(n,linear=False):
    if n not in im:
        f=next((PK+d+n+e for d in ('/Textures/','/Light/') for e in ('.jpg','.png','.jpeg') if os.path.exists(PK+d+n+e)),None)
        if not f: print('missing picture',n); return None
        im[n]=bpy.data.images.load(f); im[n].colorspace_settings.name='Non-Color' if linear else 'sRGB'
    return im[n]
def shade(mt):
    m=M.get(mt.name.split('.')[0]); mt.use_nodes=True; T=mt.node_tree; N,K=T.nodes,T.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission')
    if not m: print('no entry for material',mt.name); e.inputs[0].default_value=(1,0,1,1); K.new(e.outputs[0],o.inputs[0]); return
    def tex(n,uv=None,lin=False): t=N.new('ShaderNodeTexImage'); t.image=img(n,lin); u=N.new('ShaderNodeUVMap'); u.uv_map=uv or 'UV0'; K.new(u.outputs[0],t.inputs[0]); return t
    def op(k,a,b):
        q=N.new('ShaderNodeVectorMath'); q.operation=k
        for i,v in enumerate((a,b)):
            if isinstance(v,(tuple,list)): q.inputs[i].default_value=v
            else: K.new(v,q.inputs[i])
        return q.outputs[0]
    a=tex(m['a']) if m['a'] else None; tint=(m['r'],m['g'],m['b']); col=op('MULTIPLY',a.outputs[0],tint) if a else None
    if col is None: r=N.new('ShaderNodeRGB'); r.outputs[0].default_value=(*tint,1); col=r.outputs[0]
    if L:
        s=tex('lm_sky','UV1',True).outputs[0]; l=tex('lm_lamp','UV1',True).outputs[0]; vc=N.new('ShaderNodeVertexColor'); vc.layer_name=CN; v2=op('MULTIPLY',op('MULTIPLY',vc.outputs[0],vc.outputs[0]),(12*1.,)*3); pic=op('ADD',op('MULTIPLY',op('MULTIPLY',s,s),(L['gain_sky'],)*3),op('MULTIPLY',op('MULTIPLY',l,l),(L['gain_lamp'],)*3)); mx=N.new('ShaderNodeMix'); mx.data_type='VECTOR'; K.new(vc.outputs[1],mx.inputs[0]); K.new(pic,mx.inputs[4]); K.new(v2,mx.inputs[5]); light=mx.outputs[1]
        # placed things (vertex alpha .5): the two small pictures seen from above
        g=N.new('ShaderNodeNewGeometry'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(-1/L['field_w'],-1/L['field_h'],1); mp.inputs['Location'].default_value=(-L['field_x']/L['field_w'],-L['field_z']/L['field_h'],0); K.new(g.outputs[0],mp.inputs[0]); fl=[]
        for n,q in (('field_sky',L['gain_sky']),('field_lamp',L['gain_lamp'])): t=N.new('ShaderNodeTexImage'); t.image=img(n,True); t.extension='EXTEND'; K.new(mp.outputs[0],t.inputs[0]); fl.append(op('MULTIPLY',op('MULTIPLY',t.outputs[0],t.outputs[0]),(q,)*3))
        a5=N.new('ShaderNodeMath'); a5.operation='COMPARE'; a5.inputs[1].default_value=.5; a5.inputs[2].default_value=.25; K.new(vc.outputs[1],a5.inputs[0]); m2=N.new('ShaderNodeMix'); m2.data_type='VECTOR'; K.new(a5.outputs[0],m2.inputs[0]); K.new(light,m2.inputs[4]); K.new(op('ADD',fl[0],fl[1]),m2.inputs[5]); light=m2.outputs[1]
    else: g=N.new('ShaderNodeNewGeometry'); d=op('DOT_PRODUCT',g.outputs[1],(.75,-.3,.45)); d=N[-1].outputs[1]; c=N.new('ShaderNodeMath'); c.operation='MULTIPLY_ADD'; K.new(d,c.inputs[0]); c.inputs[1].default_value=.45; c.inputs[2].default_value=.6; light=c.outputs[0]
    r=op('MULTIPLY',col,light); r=op('ADD',r,op('MULTIPLY',col,(m['glow'],)*3)) if m['glow'] else r
    if m['e']: r=op('ADD',r,op('MULTIPLY',tex(m['e']).outputs[0],(1.5,)*3))
    K.new(r,e.inputs[0]); last=e.outputs[0]
    if m.get('soft') and a: x=N.new('ShaderNodeMixShader'); tr=N.new('ShaderNodeBsdfTransparent'); K.new(a.outputs[1],x.inputs[0]); K.new(tr.outputs[0],x.inputs[1]); K.new(last,x.inputs[2]); last=x.outputs[0]
    if m['cut'] and a: x=N.new('ShaderNodeMixShader'); tr=N.new('ShaderNodeBsdfTransparent'); c=N.new('ShaderNodeMath'); c.operation='GREATER_THAN'; c.inputs[1].default_value=.4; K.new(a.outputs[1],c.inputs[0]); K.new(c.outputs[0],x.inputs[0]); K.new(tr.outputs[0],x.inputs[1]); K.new(last,x.inputs[2]); last=x.outputs[0]
    if not m['twoSided']: x=N.new('ShaderNodeMixShader'); tr=N.new('ShaderNodeBsdfTransparent'); g=N.new('ShaderNodeNewGeometry'); K.new(g.outputs[6],x.inputs[0]); K.new(last,x.inputs[1]); K.new(tr.outputs[0],x.inputs[2]); last=x.outputs[0]
    K.new(last,o.inputs[0])
cam=np.array([[v[0],v[2]] for v in views])
def near(p,r=0): return min(np.hypot(*(cam-np.array(p)).T))<R+r
for n in ('Ground','Fronts','Landmarks','Background','Props'):
    if not os.path.exists(PK+'/Models/'+n+'.fbx'): continue
    old=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=PK+'/Models/'+n+'.fbx',colors_type='LINEAR'); new=[x for x in bpy.data.objects if x not in old and x.type=='MESH']; print(n,len(new),'objects',round(time.time()-t0),'s',flush=True)
    if n=='Props': lib={x.name:x for x in new}; continue
    for x in new:
        if x.name.rstrip('0123456789.').endswith(('_LOD','LOD')) and not x.name.endswith('LOD0'): bpy.data.objects.remove(x)
kinds={}
for x in lib.values():
    k=x.name.split('.')[0]; b=k.replace('_LOD0',''); 
    if '_LOD' in k and not k.endswith('_LOD0'): continue
    kinds.setdefault(b,x)
cnt=0; miss=set()
for q in json.load(open(PK+'/Data/props.json'))['items']:
    a=np.array(q['at']).reshape(-1,5); x=kinds.get(q['name'])
    if x is None: miss.add(q['name']); continue
    base=x.matrix_world.copy(); base.translation=(0,0,0)
    for px,py,pz,yaw,s in a:
        if not near((px,pz)): continue
        o=bpy.data.objects.new(x.name,x.data); sc.collection.objects.link(o); o.matrix_world=Matrix.Translation((-px,-pz,py))@Matrix.Rotation(-math.radians(yaw),4,'Z')@Matrix.Scale(s,4)@base; cnt+=1
if os.path.exists(PK+'/Data/land.json'):      # Unity terrain and its plants, from the raw files as the builder reads them
    q=json.load(open(PK+'/Data/land.json')); n=q['resolution']; H_=np.fromfile(PK+'/Data/terrain_heights.bytes','<u2').reshape(n,n)/65535*q['height']+q['low']; hole=np.unpackbits(np.fromfile(PK+'/Data/terrain_holes.bytes','u1').reshape(n-1,-1),axis=1,bitorder='little')[:,:n-1]; A=np.fromfile(PK+'/Data/terrain_layers.bytes','u1').reshape(1024,1024,4)
    gx=q['x']+np.linspace(0,q['sizeX'],n); gz=q['z']+np.linspace(0,q['sizeZ'],n); X,Y=np.meshgrid(gx,gz); far=np.min([np.hypot(X-c[0],Y-c[1]) for c in cam],0)<R*2.4; k=np.arange(n*n).reshape(n,n); ok=(hole==0)&far[:-1,:-1]; F=np.stack([k[:-1,:-1],k[:-1,1:],k[1:,1:],k[1:,:-1]],-1)[ok]; u_,F=np.unique(F,return_inverse=True); F=F.reshape(-1,4); V=np.c_[-X.ravel()[u_],-Y.ravel()[u_],H_.ravel()[u_]]
    me=bpy.data.meshes.new('Terrain'); me.from_pydata(V.tolist(),[],F.tolist()); me.shade_smooth(); uv=me.uv_layers.new(name='UV0'); li=np.zeros(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',li); uv.data.foreach_set('uv',(V[li,:2]).astype('f4').ravel()); ix=np.clip(((-V[:,0]-q['x'])/q['sizeX']*1024).astype(int),0,1023); iz=np.clip(((-V[:,1]-q['z'])/q['sizeZ']*1024).astype(int),0,1023); w4=A[iz,ix]/255.; ca=me.color_attributes.new('Light','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',w4.astype('f4').ravel()); ob=bpy.data.objects.new('Terrain',me); sc.collection.objects.link(ob)
    mt=bpy.data.materials.new('GROUND_LAYERS'); me.materials.append(mt); LAY=(q['layers'],q['tiles'])
    P=np.fromfile(PK+'/Data/plants.bytes','<f4').reshape(-1,6); px=P[:,0]*q['sizeX']+q['x']; pz=P[:,2]*q['sizeZ']+q['z']; py=P[:,1]*q['height']+q['low']; dd=np.min([np.hypot(px-c[0],pz-c[1]) for c in cam],0); near_=np.nonzero(dd<R)[0]; other={}
    for x in lib.values():
        k_=x.name.split('.')[0]
        if k_.endswith('_LOD1'): other[k_[:-5]]=x
    no=set()
    for i in near_:
        nm=q['plants'][int(P[i,5])]; x=(other.get(nm) if dd[i]>45 else None) or kinds.get(nm)
        if x is None: no.add(nm); continue
        b=x.matrix_world.copy(); b.translation=(0,0,0); o=bpy.data.objects.new(x.name,x.data); sc.collection.objects.link(o); o.matrix_world=Matrix.Translation((-px[i],-pz[i],py[i]))@Matrix.Rotation(-P[i,3],4,'Z')@Matrix.Scale(P[i,4],4)@b
    print('terrain',len(F),'plants',len(near_),'without a model',sorted(no)[:6])
for x in lib.values(): x.hide_render=True
print('placed',cnt,'kinds without a model',sorted(miss)[:8])
g=[x for x in bpy.data.objects if x.type=='MESH' and not x.hide_render][:400]; print('extent',np.min([np.array(x.matrix_world.translation) for x in g],0),x.name,[u.name for u in g[0].data.uv_layers],[c.name for c in g[0].data.color_attributes])
cs={c.name for x in bpy.data.objects if x.type=='MESH' for c in x.data.color_attributes}; print('colours',cs); CN=(sorted(cs) or [''])[0]
def ground_layers(mt):
    mt.use_nodes=True; T=mt.node_tree; N,K=T.nodes,T.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission'); vc=N.new('ShaderNodeVertexColor'); vc.layer_name='Light'; sp=N.new('ShaderNodeSeparateColor'); K.new(vc.outputs[0],sp.inputs[0]); w=[sp.outputs[0],sp.outputs[1],sp.outputs[2],vc.outputs[1]]; tot=None
    for i,(n,t) in enumerate(zip(*LAY)): u=N.new('ShaderNodeUVMap'); u.uv_map='UV0'; m=N.new('ShaderNodeMapping'); m.inputs['Scale'].default_value=(1/t,1/t,1); K.new(u.outputs[0],m.inputs[0]); x=N.new('ShaderNodeTexImage'); x.image=img(n+'_BaseColor'); K.new(m.outputs[0],x.inputs[0]); v=N.new('ShaderNodeVectorMath'); v.operation='SCALE'; K.new(x.outputs[0],v.inputs[0]); K.new(w[i],v.inputs['Scale']); a=N.new('ShaderNodeVectorMath'); K.new(v.outputs[0],a.inputs[0]); tot and K.new(tot,a.inputs[1]); tot=a.outputs[0]
    K.new(tot,e.inputs[0]); K.new(e.outputs[0],o.inputs[0])
for mt in bpy.data.materials: ground_layers(mt) if mt.name=='GROUND_LAYERS' else shade(mt)
sc.render.engine='CYCLES'; sc.cycles.samples=int(os.environ.get('SPP','6')); sc.cycles.use_denoising=False; sc.cycles.max_bounces=0; sc.cycles.transparent_max_bounces=12; sc.render.threads_mode='FIXED'; sc.render.threads=3; sc.view_settings.view_transform='AgX'; sc.view_settings.exposure=float(os.environ.get('EXPO','4.6')); wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(.06,.1,.2,1)
sc.render.resolution_x,sc.render.resolution_y=w,h; c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; c.lens=24; c.clip_end=8000; F=[]
for i,(x,y,z,yaw,pitch) in enumerate(views):      # Blender's importer turns the scene by half a turn, hence the signs
    co.location=(-x,-z,y); co.rotation_euler=Euler((math.radians(90+pitch),0,math.radians(180-yaw)));  sc.render.filepath=out+'.%d.png'%i; bpy.ops.render.render(write_still=True); F.append(sc.render.filepath)
from PIL import Image
S=Image.new('RGB',(w*len(F),h)); [S.paste(Image.open(f).convert('RGB'),(w*i,0)) for i,f in enumerate(F)]; S.save(out); [os.remove(f) for f in F]; print('done',round(time.time()-t0),'s')
