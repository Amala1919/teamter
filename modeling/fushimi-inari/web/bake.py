"""Light of the whole place, baked with Cycles on the light version: sky and bounced sun, what share of the sun arrives, how open a place is.
python3 bake.py points | run <day|dusk> <a|f> [spp] | finish <day|dusk>      -> game/light/<set>.npz
Every place is a small square that fills one pixel of a picture; the sun does not light these squares themselves (light linking), only what stands round them."""
from scene import *; from light import model_places; from flat import MAT,LEAF,SIGN,picture,lin,look,pieces; LT=GAME+'/light'; import time; T0=time.time(); say=lambda *a:print('%5.0f s'%(time.time()-T0),*a,flush=True)
REG=js(GAME+'/models.json'); SOL=js(GAME+'/solid.json')
# ---------------- the places
def points():
    P=[];N=[];tag=[]; o=0
    def put(p,n,t): nonlocal o; P.append(np.asarray(p,'f4')); N.append(np.asarray(n,'f4')); tag.append((*t,o,len(p))); o+=len(p)
    for k in sorted(SOL):
        q=np.load(GAME+'/mesh/s_%s.npz'%k,allow_pickle=True)
        for b in ('solid','land','leaf','sign'):
            if b+'.pos' not in q.files: continue
            p,n,t=q[b+'.pos'].astype(float),q[b+'.nrm'].astype(float),q[b+'.t0']; cen=np.zeros_like(p); cnt=np.zeros(len(p)); g=p[t].mean(1)
            for i in range(3): np.add.at(cen,t[:,i],g); np.add.at(cnt,t[:,i],1)
            cen=np.where(cnt[:,None]>0,cen/np.maximum(cnt,1)[:,None],p); d=cen-p; l=np.linalg.norm(d,axis=1); p=p+d*np.minimum(.30,.10/np.maximum(l,1e-6))[:,None]+n*.018; dist=away(p); gr=np.clip(.035*dist,.07,.9); lv=np.round(np.log2(gr)*2)/2; gr=2**lv; key=np.c_[np.floor(p/gr[:,None]),np.round(n*2.2),lv*2].astype(np.int64); i,inv=np.unique(key,axis=0,return_index=True,return_inverse=True)[1:]; np.save(LT+'/inv_%s.%s.npy'%(k,b),inv.reshape(-1).astype('i4')); put(p[i],n[i],('s',k,b))
    S=js(GAME+'/scene.json'); M_=np.load(GAME+'/scene.npz')
    for m in S['sets']: p,n,K=model_places(m,M_[m+'.m'],np.load(GAME+'/mesh/t_%s.npz'%m,allow_pickle=True)); put(p,n,('m',m))
    P,N=np.concatenate(P),np.concatenate(N); np.savez(LT+'/points.npz',p=P,n=N); json.dump(tag,open(LT+'/points.json','w')); print('places',len(P),{k:sum(t[-1] for t in tag if t[0]==k) for k in 'sm'})
# ---------------- the scene in plain colours
AVG={}
def avg(b,name):
    """mean colour of a surface, and how it lets light through"""
    if (b,name) not in AVG:
        q={'solid':MAT,'leaf':LEAF,'sign':SIGN,'land':MAT}[b].get(name,{}); c=q.get('color'); c=np.array(c if c is not None else (.35,.33,.3),float)
        if name.startswith('top_peb'): c=np.array(MAT['pebble']['color'])*.8
        elif name=='top_hedge': c=np.array(js(GAME+'/layers.json').get(name,{}).get('mean',(.05,.08,.02)))
        elif name.startswith('top_sett'): c=np.array(MAT['granite_rough']['color'])*.85
        elif b=='leaf' and name.startswith('cards_'): p=picture(q['file'],256,'RGBA'); a=p[...,3]; c=(lin(p[...,:3])*a[...,None]).sum((0,1))/a.sum()
        elif b=='leaf' and name.startswith('frond'): c=np.array(LEAF['fern_old' if name=='frond_2' else 'fern']['color'])
        elif b=='sign': f=TEX+'/'+q.get('file','-'); c=np.array((.45,.42,.38)) if not os.path.exists(f) else lin(picture(q['file'],256,'RGB')).mean((0,1))
        if MAT.get(name,{}).get('metal',0)>.5: c=c*.8
        AVG[(b,name)]=c
    return AVG[(b,name)]
def colours(b,a):
    c=np.zeros((len(a['mat']),3))
    for m in np.unique(a['mat']):
        w=a['mat']==m; m=str(m)
        if b=='land' or m.startswith('mix:'): t=a['tint'][w]; L=[avg('solid',x) for x in m[4:].split('+')]; k=t/np.maximum(t.sum(1,keepdims=True),1e-6); c[w]=k@np.array(L)
        else: c[w]=avg(b,m)*a['tint'][w]
    return np.clip(c,0,.92)
def bucket(q,b): return {k.split('.',1)[1]:q[k] for k in q.files if k.startswith(b+'.')}
def scene(which,z,dusk):
    import bpy; from mathutils import Matrix; import rk; from seat import seat; seat(4.8); S=rk.start(64,.0,int(os.environ.get('THREADS','1')),64,64); c=S.cycles; c.use_denoising=False; c.use_adaptive_sampling=False; c.max_bounces=6; c.diffuse_bounces=5; c.glossy_bounces=0; c.transmission_bounces=3; c.transparent_max_bounces=2; c.sample_clamp_indirect=6; S.render.use_persistent_data=True
    def mat(name,tr=0.,glow=False,black=False):
        m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); d=nt.nodes.new('ShaderNodeBsdfDiffuse'); at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='col'; L=nt.links; m.cycles.emission_sampling='FRONT' if glow else 'NONE'
        if black: d.inputs[0].default_value=(0,0,0,1); L.new(d.outputs[0],o.inputs[0]); return m
        L.new(at.outputs['Color'],d.inputs[0]); last=d
        if tr: t=nt.nodes.new('ShaderNodeBsdfTranslucent'); x=nt.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value=tr; L.new(at.outputs['Color'],t.inputs[0]); L.new(d.outputs[0],x.inputs[1]); L.new(t.outputs[0],x.inputs[2]); last=x
        if glow: e=nt.nodes.new('ShaderNodeEmission'); g=nt.nodes.new('ShaderNodeAttribute'); g.attribute_name='glow'; L.new(at.outputs['Color'],e.inputs[0]); L.new(g.outputs['Fac'],e.inputs[1]); y=nt.nodes.new('ShaderNodeAddShader'); L.new(last.outputs[0],y.inputs[0]); L.new(e.outputs[0],y.inputs[1]); last=y
        L.new(last.outputs[0],o.inputs[0]); return m
    MT=dict(solid=mat('solid'),leaf=mat('leaf',.42),glow=mat('glow',0,True))
    def mesh(name,parts):
        """parts = [(bucket, arrays, triangles)]"""
        V=[];T=[];C=[];G=[];I=[];o=0
        for b,a,t in parts:
            if not len(t): continue
            u,inv=np.unique(t,return_inverse=True); p=a['pos'][u].astype(float); t=inv.reshape(-1,3); col=colours(b,{k:a[k][u] for k in('mat','tint')}); g=a['glow'][u][:,0] if 'glow' in a else np.zeros(len(u))
            if b=='leaf' and len(t) and str(a['mat'][u[0]]).startswith('cards_'):      # a twig picture covers a third of its card: a smaller solid card throws the same shade
                n=len(p)//4
                if len(p)==4*len(t)//2: k=t.reshape(-1,6); ce=p[k].mean(1); idx=np.repeat(np.arange(len(k)),6); q=p.copy(); q[k.ravel()]=ce[idx]+(p[k.ravel()]-ce[idx])*.62; p=q
            hot=(g[t].max(1)>.001) if dusk else np.zeros(len(t),bool); V.append(p); T.append(t+o); C.append(col); G.append(g); I.append(np.where(hot,2,1 if b=='leaf' else 0)); o+=len(p)
        if not V: return None
        V,T,C,G,I=[np.concatenate(x) for x in (V,T,C,G,I)]; me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype('f4').ravel()); me.loops.add(T.size); me.loops.foreach_set('vertex_index',T.astype('i4').ravel()); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start',np.arange(0,T.size,3,dtype='i4')); me.polygons.foreach_set('material_index',I.astype('i4')); me.update(); x=me.attributes.new('col','FLOAT_COLOR','POINT'); x.data.foreach_set('color',np.c_[C,np.ones(len(C))].astype('f4').ravel())
        if dusk and G.max()>0: x=me.attributes.new('glow','FLOAT','POINT'); x.data.foreach_set('value',G.astype('f4'))
        [me.materials.append(MT[k]) for k in('solid','leaf','glow')]; return me
    def obj(me,M=None,cast=True):
        o=bpy.data.objects.new(me.name,me); S.collection.objects.link(o); o.visible_shadow=cast
        if M is not None: o.matrix_world=Matrix(np.r_[np.asarray(M).reshape(3,4),[[0,0,0,1]]].tolist())
        return o
    lo,hi=(-1e9,150.) if z=='a' else (35.,1e9); tri=0
    if os.environ.get('TRY'): lo,hi=map(float,os.environ['TRY'].split(','))      # a trial on a slice of the place: TRY=190,215
    for k,s in SOL.items():
        if s['box'][3]<lo or s['box'][0]>hi: continue
        q=np.load(GAME+'/mesh/s_%s.npz'%k,allow_pickle=True); me=mesh(k,[(b,bucket(q,b),q[b+'.t1'] if k[0]!='c' else q[b+'.t0']) for b in('solid','land','leaf','sign') if b+'.pos' in q.files]); 
        if me: obj(me); tri+=len(me.polygons)
    X=js(GAME+'/scene.json')['sets']; M_=np.load(GAME+'/scene.npz'); n=0
    for m in X:
        r=REG[m]; t=np.load(GAME+'/mesh/t_%s.npz'%m,allow_pickle=True); M=M_[m+'.m']; F=M_[m+'.f']; w=(M[:,3]>lo)&(M[:,3]<hi)
        if not w.any() or (r['kind']=='litter'): continue
        lv=1 if r['kind'] in('tree','torii','common') else r['lods']-1 if r['kind']=='bed' else 1 if r['lods']>1 else 0; me=mesh(m,[(b,bucket(t,b),t['%s.t%d'%(b,lv)]) for b in('solid','leaf','sign') if b+'.pos' in t.files]); tri+=len(me.polygons)
        for a,f in zip(M[w],F[w]): obj(me,a,f[3]>0 or dusk); n+=1
    say('scene',z,'objects',n,'triangles %.2f M'%(tri/1e6)); return S
def run(which,z,spp=128):
    import bpy,rk; from mathutils import Vector; dusk=which=='dusk'; Q=np.load(LT+'/points.npz'); zone=zone_of(Q['p'][:,0])==z
    if os.environ.get('TRY'): a,b=map(float,os.environ['TRY'].split(',')); w=np.flatnonzero((Q['p'][:,0]>a+5)&(Q['p'][:,0]<b-5)); zone=np.zeros(len(zone),bool); zone[w[::max(1,len(w)//6000)]]=True; which='try_'+which
    p,n=Q['p'][zone].astype(float),Q['n'][zone].astype(float); S=scene(which,z,dusk); k=len(p); s=SUN[z]
    if dusk: rk.sky(az=245,el=-4.5,sun=0,strength=.55,veil=.6,veil_seed=5.1)
    else: rk.sky(az=s['az'],el=s['el'],**s['sky'])
    white=bpy.data.materials.new('white'); white.use_nodes=True; nt=white.node_tree; nt.nodes.clear(); o_=nt.nodes.new('ShaderNodeOutputMaterial'); d_=nt.nodes.new('ShaderNodeBsdfDiffuse'); d_.inputs[0].default_value=(1,1,1,1); nt.links.new(d_.outputs[0],o_.inputs[0]); tx=nt.nodes.new('ShaderNodeTexImage'); nt.nodes.active=tx; W=2048; H=int(np.ceil(k/W))
    def squares(n):
        up=np.where(np.abs(n[:,2:3])<.9,[[0,0,1.]],[[1.,0,0]]); u=unit(np.cross(up,n)); v=np.cross(n,u); r=.012; V=np.stack([p-u*r-v*r,p+u*r-v*r,p+u*r+v*r,p-u*r+v*r],1).reshape(-1,3); i=np.arange(k); x,y=i%W,i//W; UV=np.stack([np.c_[x,y],np.c_[x+1,y],np.c_[x+1,y+1],np.c_[x,y+1]],1).reshape(-1,2)/[W,H]
        me=bpy.data.meshes.new('places'); me.vertices.add(4*k); me.vertices.foreach_set('co',V.astype('f4').ravel()); me.loops.add(4*k); me.loops.foreach_set('vertex_index',np.arange(4*k,dtype='i4')); me.polygons.add(k); me.polygons.foreach_set('loop_start',np.arange(0,4*k,4,dtype='i4')); me.update(); me.uv_layers.new(name='UVMap').data.foreach_set('uv',UV.astype('f4').ravel()); me.materials.append(white); o=bpy.data.objects.new('places',me); S.collection.objects.link(o)
        for a in ('camera','diffuse','glossy','transmission','volume_scatter','shadow'): setattr(o,'visible_'+a,False)
        return o
    def bake(o,spp,direct,indirect,f):
        im=bpy.data.images.new('pt',W,H,float_buffer=True); tx.image=im; S.cycles.samples=spp; b=S.render.bake; b.use_pass_direct=direct; b.use_pass_indirect=indirect; b.use_pass_color=False; b.margin=0; b.target='IMAGE_TEXTURES'; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='DIFFUSE',pass_filter={x for x,y in(('DIRECT',direct),('INDIRECT',indirect)) if y},margin=0,use_clear=True); a=np.empty(W*H*4,'f4'); im.pixels.foreach_get(a); a=a.reshape(-1,4)[:k,:3].copy(); np.save(LT+'/raw_%s_%s_%s.npy'%(which,z,f),a); bpy.data.images.remove(im); say(f,'mean',a.mean(0).round(4),'black %.3f'%(a.max(1)<=1e-6).mean()); return a
    o=squares(n); sun=bpy.data.objects.get('sun')
    if sun: c=bpy.data.collections.new('not the places'); S.collection.children.link(c); sun.light_linking.receiver_collection=c; c.objects.link(o); c.collection_objects[0].light_linking.link_state='EXCLUDE'
    if dusk: lamps(z)
    bake(o,int(spp),True,True,'light')
    if dusk: return
    if sun:      # the sun alone, on squares that face it
        sun.light_linking.receiver_collection=None; w=S.world; S.world=None; o.hide_render=True; az,el=np.radians(s['az']),np.radians(s['el']); u=A(np.sin(az)*np.cos(el),np.cos(az)*np.cos(el),np.sin(el)); o2=squares(np.repeat(u[None],k,0)); bake(o2,24,True,False,'sun'); sun.hide_render=True; o2.hide_render=True; o.hide_render=False
        w=bpy.data.worlds.new('even'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.; bake(o,24,True,False,'open')
def lamps(z):
    import rk
    for n in ('props','halls','approach'):
        for l,g,M,k in places([n]):
            if g.endswith('_on') and (M[0,3]<100)==(z=='a') : zz,w=next(((a,b) for q,a,b in (('black',-.17,.9),('red',2.9,2.2),('chochin',-.45,1.4),('stone',1.25,1.0),('zodiac',-.25,.8),('gilt',0.,.5),('porch',0.,1.2)) if q in g),(0,1.)); rk.lamp(M[:3,3]+(0,0,zz),w,r=.05)
# ---------------- smoothing
def quiet(v,p,n,kn=14,R=.9,sel=None):
    """few rays per place: share with neighbours that look the same way; places inside something take theirs from outside"""
    d_=away(p); r=np.clip(.05*d_,.14,1.6); q=p/r[:,None]; t=cKDTree(np.c_[q+np.round(np.log2(r))[:,None]*1e3,n*1.1]); d,i=t.query(np.c_[q+np.round(np.log2(r))[:,None]*1e3,n*1.1],k=kn,distance_upper_bound=2.2); ok=i<len(p); i=np.where(ok,i,0); l=v.reshape(len(v),-1)[:,:3].mean(1); med=np.array(np.where(ok,l[i],np.nan)); import warnings; warnings.simplefilter('ignore'); m=np.nanmedian(med,1); dead=l<np.maximum(.10*m,1e-7); w=np.where(ok&~dead[i],np.exp(-(d/R)**2),0.); s=w.sum(1); a=(v[i]*w[:,:,None]).sum(1)/np.maximum(s,1e-9)[:,None]; return np.where(s[:,None]>1e-9,a,v),dead
def finish(which):
    Q=np.load(LT+'/points.npz'); p,n=Q['p'].astype(float),Q['n'].astype(float); z=zone_of(p[:,0]); k=len(p); L=np.zeros((k,5),'f4'); day=which=='day'
    for q in 'af':
        w=z==q; f=lambda x:np.load(LT+'/raw_%s_%s_%s.npy'%(which,q,x)) if os.path.exists(LT+'/raw_%s_%s_%s.npy'%(which,q,x)) else None; a=f('light')
        if a is None: print('no',which,q); continue
        L[w,:3]=a
        if day: s=f('sun'); top=np.percentile(s.mean(1),99.5); L[w,3]=np.clip(s.mean(1)/top,0,1); L[w,4]=np.clip(f('open').mean(1)/np.pi*1. if f('open').max()>1.5 else f('open').mean(1),0,1); print(q,'full sun',top,'open max',f('open').max())
    R,dead=quiet(L,p,n); print('inside something %.3f'%dead.mean()); np.savez_compressed(LT+'/%s.npz'%which,light=R.astype('f4'),raw=L[:0]); print(which,R.mean(0),np.percentile(R[:,:3],[1,50,99]))
if __name__=='__main__':
    a=sys.argv; {'points':lambda:points(),'run':lambda:run(a[2],a[3],float(a[4]) if len(a)>4 else 128),'finish':lambda:finish(a[2])}[a[1]]()
