"""The studio: loads the meshes, sets sky, sun, mist and camera, takes a picture as an open-ended EXR. dev.py develops it."""
from mats import *; from mats import _mt; from mathutils import Vector,Matrix
def start(spp=64,thr=.02,threads=4,w=960,h=540):
    bpy.ops.wm.read_factory_settings(use_empty=True); _mt.clear(); _me.clear(); S=bpy.context.scene; S.render.engine='CYCLES'; c=S.cycles; c.samples=spp; c.adaptive_threshold=thr; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='ACCURATE'; c.max_bounces=10; c.diffuse_bounces=5; c.glossy_bounces=4; c.transmission_bounces=6; c.transparent_max_bounces=32; c.volume_bounces=1; c.sample_clamp_indirect=10; c.caustics_reflective=c.caustics_refractive=False; c.use_light_tree=True
    S.render.threads_mode='FIXED'; S.render.threads=threads; S.render.resolution_x,S.render.resolution_y=w,h; S.render.image_settings.file_format='OPEN_EXR'; S.render.image_settings.color_depth='16'; S.view_settings.view_transform='AgX'; return S
LIT=dict(v='_off',near=45.,clear=[(195.42,-12.84,1.),(192.34,-17.87,1.)])
_me={}
def data(mesh,name):
    """one Blender mesh from all buckets of a Mesh"""
    V,T,UV,TI,GL,SZ,MI,NR,mats=[],[],[],[],[],[],[],[],[]; o=0
    for b,a in mesh.arrays().items():
        n=len(a['pos']); V.append(a['pos']); T.append(a['tri']+o); o+=n; TI.append(a['tint']); GL.append(a['glow'][:,0]); SZ.append(a['size']); NR.append(a['nrm']); UV.append(a['uv']); mi=a['mat'][:,0]; loc=np.zeros(n,int)
        for k in np.unique(mi):
            for hot in (False,True):
                z=(mi==k)&((a['glow'][:,0]>.001)==hot)
                if z.any():
                    m=material(b,mesh.names[k],hot)
                    if m not in mats: mats.append(m)
                    loc[z]=mats.index(m)
        MI.append(loc[a['tri'][:,0]])
    V,T,UV,TI,GL,SZ,MI,NR=[np.concatenate(x) for x in (V,T,UV,TI,GL,SZ,MI,NR)]; me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype('f4').ravel()); me.loops.add(T.size); me.loops.foreach_set('vertex_index',T.astype('i4').ravel()); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start',np.arange(0,T.size,3,dtype='i4')); me.polygons.foreach_set('material_index',MI.astype('i4')); me.polygons.foreach_set('use_smooth',np.ones(len(T),bool))
    me.uv_layers.new(name='UVMap').data.foreach_set('uv',UV[T.ravel()].astype('f4').ravel())
    for n,t,v in (('tint','FLOAT_COLOR',np.c_[TI,np.ones(len(TI))]),('glow','FLOAT',GL),('size','FLOAT_VECTOR',np.c_[SZ,np.zeros(len(SZ))])):
        if n=='glow' and GL.max()<=.001: continue
        a=me.attributes.new(n,t,'POINT'); a.data.foreach_set({'FLOAT_COLOR':'color','FLOAT':'value','FLOAT_VECTOR':'vector'}[t],v.astype('f4').ravel())
    for m in mats: me.materials.append(m)
    del TI,GL,SZ,UV,T,MI
    a=me.attributes.new('custom_normal','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',NR.astype('f4').ravel()); me.update(); return me
VIEW=dict(on=False); PANE=dict(zodiac=.42,gilt=.25,porch=.8,gate_lamps=.5,chochin=.6,black=.5,red=.4)      # how bright the panes are against the light they give
def view(cam,look,mm,w,keep=.32):
    """from now on shapes are loaded only as finely as this picture can show: points closer together than `keep` pixels become one"""
    VIEW.update(on=True,cam=A(*cam),dir=unit(A(*look)-A(*cam)),half=math.atan(18/mm*1.25)+.2,px=keep*36/mm/w)
def cells(d): return np.exp2(np.floor(np.log2(np.maximum(d*VIEW['px'],1e-4))))
def mixh(*c):
    """one well mixed 62 bit number from several whole numbers per point"""
    h=np.zeros(len(c[0]),np.uint64)
    for x in c: h=(h^np.asarray(x).astype(np.int64).astype(np.uint64))*np.uint64(0x9E3779B97F4A7C15); h^=h>>np.uint64(29); h*=np.uint64(0xBF58476D1CE4E5B9); h^=h>>np.uint64(32)
    return (h>>np.uint64(2)).astype(np.int64)
def lighter(m,cell,leaf=False):
    """joins points that share a cell (size per point or one for all), the same picture and about the same direction; positions stay common to a cell, so nothing tears"""
    for b,B in m.b.items():
        if b=='leaf' and not leaf: continue
        a={k:np.concatenate(v) for k,v in B.items() if k!='n'}; p=a['pos'].astype(float); n=len(p); c=np.broadcast_to(cell[b] if isinstance(cell,dict) else cell,(n,)); busy=c>.0016
        if not busy.any(): continue
        lv=np.round(np.log2(c)).astype(np.int64)+40; q=np.floor(p/c[:,None]).astype(np.int64); h=np.where(busy,mixh(q[:,0],q[:,1],q[:,2],lv)|(1<<62),np.arange(n)); _,cid=np.unique(h,return_inverse=True); cnt=np.bincount(cid); pm=np.stack([np.bincount(cid,p[:,i])/cnt for i in range(3)],-1)
        nq=np.round(a['nrm']*1.2).astype(np.int64); uq=np.floor(a['uv']/(c[:,None]*6 if b=='solid' else .02)).astype(np.int64); h2=np.where(busy,mixh(cid,nq[:,0]*9+nq[:,1]*3+nq[:,2],a['mat'][:,0],uq[:,0],uq[:,1])|(1<<62),np.arange(n)); _,f,g=np.unique(h2,return_index=True,return_inverse=True); w=np.bincount(g); o={'pos':pm[cid[f]].astype('f4'),'mat':a['mat'][f]}
        for k in ('nrm','uv','tint','glow','size'): o[k]=np.stack([np.bincount(g,a[k][:,i])/w for i in range(a[k].shape[1])],-1).astype('f4')
        t=g[a['tri']]; k=cid[a['tri']]; t=t[(k[:,0]!=k[:,1])&(k[:,1]!=k[:,2])&(k[:,0]!=k[:,2])]; s=np.sort(t,1); _,i=np.unique(mixh(s[:,0],s[:,1],s[:,2]),return_index=True); t=t[np.sort(i)]; used=np.unique(t); re=np.zeros(len(f),int); re[used]=np.arange(len(used)); B.update({k:[v[used]] for k,v in o.items()},tri=[re[t]],n=[len(used)])
    return m
def geo(name,M=None,dist=None):
    """a stored mesh; with a view set: thinned for its nearest use (dist) or, when it stands only once (M), point by point"""
    if not VIEW['on'] or (M is None and dist is None) or name[:6]=='torii/': key=(name,0)      # torii are light enough and carry thin lettering
    elif dist is not None: key=(name,float(cells(dist)))
    else: key=(name,'one')
    if key not in _me:
        m=Mesh.load(GEO+'/%s.npz'%name); m.b={b:B for b,B in m.b.items() if B['n'][0]}; gf=next((v for k,v in PANE.items() if k in name),1.) if LIT['v']=='_on' else 1.
        if gf!=1:
            for B in m.b.values(): B['glow'][0]=B['glow'][0]*gf
        if key[1]=='one':
            M=np.asarray(M) if M is not None else np.eye(4); C={}
            for b,B in m.b.items(): p=B['pos'][0]@M[:3,:3].T+M[:3,3]; r=p-VIEW['cam']; d=np.linalg.norm(r,axis=1); off=(r@VIEW['dir'])<np.cos(VIEW['half'])*d; C[b]=cells(d*np.where(off&(d>1.5),4.,1.))
            lighter(m,C)
        elif key[1]>.0016: lighter(m,key[1])
        _me[key]=data(m,name)
    return _me[key]
def put(me,M=None,name=None,dist=None,**props):
    me=(geo(me,dist=dist) if dist is not None else geo(me,np.eye(4) if M is None else M)) if isinstance(me,str) else data(me,name or 'm') if isinstance(me,Mesh) else me; o=bpy.data.objects.new(name or me.name,me); bpy.context.scene.collection.objects.link(o)
    if M is not None: o.matrix_world=Matrix(np.asarray(M).tolist())
    for k,v in props.items(): o[k]=v
    return o
def _shades(p,target,az,half,reach):
    """does a tree at p stand between the target and the sun? (those are left out of a picture that needs the sun)"""
    r=np.asarray(p)-np.asarray(target)[:2]; a=np.radians(az); u=A(np.sin(a),np.cos(a)); return 0<r@u<reach and abs(r[0]*u[1]-r[1]*u[0])<half
def layout(names,near=None,far=1e9):
    """objects listed in out/place_<name>.json: [{geo, m (12 numbers, rows), ...props}]; near=(x,y): only what stands within `far` metres"""
    k=0; L=[]
    for n in names:
        E_=json.load(open(OUT+'/place_%s.json'%n)); f=OUT+'/place_%s_lod.json'%n
        if near is not None and os.path.exists(f):      # trees far off in one piece instead of bough by bough (same id, same place)
            F_=json.load(open(f)); far_={e['id'] for e in F_ if np.hypot(e['m'][3]-near[0],e['m'][7]-near[1])>LIT.get('whole',32.)}; E_=[e for e in E_ if e.get('id') not in far_]+[e for e in F_ if e['id'] in far_]
        for e in E_:
            M=np.r_[np.array(e['m'],float).reshape(3,4),[[0,0,0,1]]]; d=0. if near is None else np.hypot(M[0,3]-near[0],M[1,3]-near[1])
            if d>far: continue
            if LIT.get('ahead') and VIEW['on'] and (M[:3,3]-VIEW['cam'])@VIEW['dir']<-LIT['ahead']: continue
            if n in('under','leaves') and any(np.hypot(M[0,3]-x,M[1,3]-y)<r for x,y,r in LIT['clear']): continue
            if n=='trees' and any(np.hypot(M[0,3]-x,M[1,3]-y)<r for x,y,r in LIT.get('skip') or ()): continue
            if n=='trees' and LIT.get('sun') and _shades(M[:2,3],*LIT['sun']): continue
            g=e['geo']; g=g[:-4]+LIT['v'] if g.endswith('_off') else g[:-3]+LIT['v'] if g.endswith('_on') else g
            if g.endswith('_near') and d>LIT['near'] and os.path.exists(GEO+'/%s_mid.npz'%g[:-5]): g=g[:-5]+'_mid'
            for a_,b_ in LIT.get('swap',{}).items(): g=g.replace(a_,b_)      # another year: a picture may ask for other pieces in the same places
            r=M[:3,3]-VIEW['cam'] if VIEW['on'] else None; dd=None if r is None else max(.3,np.linalg.norm(r)-1.)*(4. if np.linalg.norm(r)>6 and r@VIEW['dir']<np.cos(VIEW['half'])*np.linalg.norm(r)-3 else 1.); L.append((g,M,dd,{a:b for a,b in e.items() if a not in('geo','m','id','by')})); k+=1
    import collections; N=collections.Counter(g for g,*_ in L); D={}
    for g,M,dd,_ in L: D[g]=min(D.get(g,1e9),dd if dd is not None else 0)
    for g,M,dd,p in L: put(g,M,dist=None if dd is None or N[g]==1 else D[g],**p)
    print('placed',k,flush=True)
def sunvec(az,el): a,e=np.radians(az),np.radians(el); return A(np.sin(a)*np.cos(e),np.cos(a)*np.cos(e),np.sin(e))
def veil_lum(el): return float(np.interp(el,[-8,-4,0,5,12,25,45],[.004,.05,.9,2.6,5.2,9.,13.]))      # brightness of a thin lit cloud, 683 cd/m2 each
def sky(az,el,sun=1.,air=1.,dust=1.,strength=1.,angle=.53,tint=(1,1,1),sun_tint=None,cloud=0.,cover=0.,glow=None,veil=0.,veil_seed=0.,veil_col=(1.,.93,.88)):
    """physical sky and a sun of its own (compass degrees, height in degrees). Units: 1 = 683 lx or cd/m2"""
    import mats; mats.SKY.clear(); mats.SKY.update(az=az,el=el,air=air,dust=dust,strength=strength,cloud=cloud,tint=tint)
    S=bpy.context.scene; w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; g=Net(nt)
    if cloud and cover:      # bright broken cover: soft lumps of cloud, faint blue where it is thin, brightest on the side `glow` (x, y) points to; `cloud` lux on the ground
        d=g.n('TexCoord').outputs['Generated']; z=g.math('MAXIMUM',g.sep(d)[2],0.); q=unit(A(*(glow or sunvec(az,45.)[:2]),0.))*.78+A(0,0,.62); dt=lambda v:(lambda x:(g.put(d,x.inputs[0]),setattr(x.inputs[1],'default_value',tuple(v)),x.outputs['Value'])[-1])(g.n('VectorMath',operation='DOT_PRODUCT')); a=g.noise(d,2.3,6,.56,.5); b=g.noise(d,6.,5,.52,.3); t=g.math('ADD',g.math('MULTIPLY',a,.72),g.math('MULTIPLY',b,.28)); side=A(-q[1],q[0],0); t=g.math('ADD',t,g.math('MULTIPLY',dt(unit(side)),.060*cover))
        col=g.mix(g.ramp(t,.40,.545),(.70,.845,1.06),(.965,1.0,1.05)); lum=g.math('MULTIPLY',g.math('ADD',.85,g.math('MULTIPLY',z,.45)),cloud/683.); lum=g.math('MULTIPLY',lum,g.ramp(t,.36,.64,.95,1.07)); lum=g.math('MULTIPLY',lum,g.ramp(dt(unit(q)),-.55,1.,1.,2.1)); g.put(col,nt.nodes['Background'].inputs[0]); g.put(lum,nt.nodes['Background'].inputs[1]); return w
    if cloud:      # overcast sky (CIE): `cloud` lux on the open ground, three times brighter above than at the horizon
        z=g.sep(g.n('TexCoord').outputs['Generated'])[2]; lz=cloud/683/(7*np.pi/9); v=g.math('MULTIPLY',g.math('ADD',g.math('MULTIPLY',g.math('MAXIMUM',z,0.),2/3),1/3),lz); g.put(tuple(tint)+(1,),nt.nodes['Background'].inputs[0]); g.put(v,nt.nodes['Background'].inputs[1]); return w
    k=g.n('TexSky'); k.sky_type='MULTIPLE_SCATTERING'; k.sun_elevation=math.radians(el); k.sun_rotation=math.radians(az); k.sun_disc=False; k.altitude=60; k.air_density=air; v_=g.n('VectorMath',operation='MAXIMUM'); g.put(g.n('TexCoord').outputs['Generated'],v_.inputs[0]); v_.inputs[1].default_value=(-2,-2,.012); g.put(v_.outputs[0],k.inputs[0])      # below the horizon: haze, not a black sea
    for n in ('aerosol_density','dust_density'):
        if hasattr(k,n): setattr(k,n,dust)
    bg=nt.nodes['Background']; col=g.mix(1.,k.outputs[0],(*tint,1),'MULTIPLY')
    if veil:      # high thin clouds on a flat layer: streaks and small puffs, brighter towards the sun, lost in the haze of the horizon
        d=g.n('TexCoord').outputs['Generated']; x,y,z=g.sep(d); zz=g.math('ADD',g.math('MAXIMUM',z,0.),.09); cb=g.n('CombineXYZ'); g.put(g.math('DIVIDE',x,zz),cb.inputs[0]); g.put(g.math('DIVIDE',y,zz),cb.inputs[1]); cb.inputs[2].default_value=veil_seed; p0=cb.outputs[0]
        mp=g.n('Mapping'); g.put(p0,mp.inputs[0]); mp.inputs[2].default_value=(0,0,.62); mp.inputs[3].default_value=(.34,1.5,1.); a=g.noise(mp.outputs[0],.85,9,.60,.9); b=g.noise(p0,.42,3,.5); c=g.noise(p0,3.6,7,.62,.4); dens=g.math('MULTIPLY',g.ramp(g.math('ADD',g.math('MULTIPLY',a,.72),g.math('MULTIPLY',c,.28)),.47,.72),g.ramp(b,.36,.62)); dens=g.math('MULTIPLY',dens,g.ramp(z,.02,.20)); s_=sunvec(az,max(el,0)); dp=g.n('VectorMath',operation='DOT_PRODUCT'); g.put(d,dp.inputs[0]); dp.inputs[1].default_value=tuple(s_); near=g.ramp(dp.outputs['Value'],.2,1.,1.,3.2)
        lum=g.math('MULTIPLY',near,veil_lum(el)); cc=g.n('VectorMath',operation='SCALE'); cc.inputs[0].default_value=veil_col; g.put(lum,cc.inputs['Scale']); col=g.mix(g.math('MULTIPLY',dens,veil,clamp=True),col,cc.outputs[0])
    g.put(col,bg.inputs[0]); bg.inputs[1].default_value=strength
    if sun>0 and el>-1:
        T=np.array([[0,.35,(1,.38,.12)],[2,.9,(1,.42,.15)],[6,5.3,(1,.56,.30)],[10,19,(1,.66,.42)],[20,76,(1,.78,.60)],[30,126,(1,.83,.69)],[45,136,(1,.86,.75)],[60,141,(1,.88,.77)],[90,150,(1,.89,.79)]],dtype=object); E=np.array([t[0] for t in T],float); P=np.interp(el,E,[t[1] for t in T]); C=[np.interp(el,E,[t[2][i] for t in T]) for i in range(3)]      # W/m2 across the beam, from guide/40
        L=bpy.data.lights.new('sun','SUN'); L.energy=P*sun; L.color=sun_tint or C; L.angle=math.radians(angle); o=bpy.data.objects.new('sun',L); o.rotation_euler=Vector(sunvec(az,el)).to_track_quat('Z','Y').to_euler(); S.collection.objects.link(o)
    return w
def mist(density,lo,hi,g_=.6,height=None,base=None,patch=.0,color=(1,1,1)):
    """a box of thin air-borne water: density 1/m (3.9 / visibility), thinning upwards with `height` metres"""
    m=bpy.data.materials.new('mist'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=Net(nt); out=g.n('OutputMaterial'); v=g.n('VolumeScatter'); v.inputs['Color'].default_value=(*color,1); v.inputs['Anisotropy'].default_value=g_; d=density; pos=g.n('NewGeometry').outputs['Position']
    if height: d=g.math('MULTIPLY',density,g.math('EXPONENT',g.math('DIVIDE',g.math('SUBTRACT',base if base is not None else lo[2],g.sep(pos)[2]),height)),None)
    if patch: d=g.math('MULTIPLY',d,g.ramp(g.noise(pos,.05,3),.35,.65,1-patch,1+patch))
    g.put(d,v.inputs['Density']); g.L.new(v.outputs[0],out.inputs['Volume']); lo,hi=np.array(lo,float),np.array(hi,float); me=bpy.data.meshes.new('mist'); P=[(x,y,z) for z in (lo[2],hi[2]) for x,y in ((lo[0],lo[1]),(hi[0],lo[1]),(hi[0],hi[1]),(lo[0],hi[1]))]; me.from_pydata(P,[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); me.materials.append(m); o=bpy.data.objects.new('mist',me); bpy.context.scene.collection.objects.link(o)
    if not (height or patch): m.cycles.homogeneous_volume=True if hasattr(m.cycles,'homogeneous_volume') else None
    return o
def lamp(p,watt,color=(1,.62,.30),r=.06,kind='POINT',look=None,cone=70): L=bpy.data.lights.new('l',kind); L.energy=watt; L.color=color; L.shadow_soft_size=r; o=bpy.data.objects.new('l',L); o.location=p; bpy.context.scene.collection.objects.link(o); (setattr(L,'spot_size',math.radians(cone)),setattr(L,'spot_blend',.7),setattr(o,'rotation_euler',Vector(np.subtract(look,p)).to_track_quat('-Z','Y').to_euler())) if look is not None else None; return o
def camera(pos,look,mm=35,f=None,focus=None,roll=0.,shift=(0,0)):
    S=bpy.context.scene; c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); S.collection.objects.link(o); S.camera=o; c.lens=mm; c.sensor_width=36; c.sensor_fit='AUTO'; c.clip_start=.03; c.clip_end=40000; o.location=pos; q=Vector(np.subtract(look,pos)).to_track_quat('-Z','Y'); o.rotation_euler=(q@__import__('mathutils').Quaternion((0,0,1),math.radians(roll))).to_euler(); c.shift_x,c.shift_y=shift
    if f: c.dof.use_dof=True; c.dof.aperture_fstop=f; c.dof.focus_distance=focus or float(np.linalg.norm(np.subtract(look,pos))); c.dof.aperture_blades=9
    return o
def shoot(f):
    import time; t=time.time(); S=bpy.context.scene; S.render.filepath=f; bpy.ops.render.render(write_still=True); print('TIME %.0f s'%(time.time()-t),f,flush=True)
