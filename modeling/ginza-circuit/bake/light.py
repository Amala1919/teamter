"""Light of the whole scene, baked with Cycles: light.py plan | atlas <sky|lamp> | points <sky|lamp> | env <sky|lamp> k n | finish
Two sets: sky (dusk sky only) and lamp (windows, signs, lamps). Result: ../work/ginza-circuit/light, form as in SPEC and engine/README
Shapes are read from light/snap, a copy that bakeall.sh makes, so that nothing changes during the calculation."""
import sys,glob,time; from scene import *
from PIL import Image
LT=OUT+'/../light'; os.makedirs(LT+'/env',exist_ok=True); W=LT+'/snap'; PG,X0,Y0=60.,-760.,-560.; C=Course(); A=sys.argv; T0=time.time(); say=lambda *a:print('%5.0f s'%(time.time()-T0),*a,flush=True)
THREADS=int(os.environ.get('THREADS','4')); GAIN=dict(sky=2.,lamp=12.); EGAIN=dict(sky=4.,lamp=24.); RNG=np.random.default_rng(1)
def statics(): return [f for k in ('ground','facade/fronts','facade/back','landmark') for f in sorted(glob.glob('%s/%s/*.npz'%(W,k)))]
key=lambda f:os.path.relpath(f,W)[:-4].replace('facade/','')
def info(f): j=f[:-4]+'.json'; return json.load(open(j)) if os.path.exists(j) else {}
def placed(): f=W+'/props/placed.json'; return json.load(open(f)) if os.path.exists(f) else {}
def build(textured=True):
    s=start(THREADS); s.cycles.use_denoising=False; s.cycles.diffuse_bounces=2; s.cycles.max_bounces=3; s.cycles.glossy_bounces=1
    for f in statics(): add(Mesh.load(f),key(f),simple=True); lights(info(f).get('lights',[]))
    n=0
    for k,L in placed().items():
        g=W+'/props/lib/%s.npz'%k
        if not os.path.exists(g): continue
        me=data(Mesh.load(g),k,simple=True); li=info(g).get('lights',[])
        for l in L: M=place(l[:3],l[3],l[4] if len(l)>4 else 1); add(me,k,M=M); lights(li,M=M); n+=1
    say('scene built,',len(bpy.data.objects),'objects,',n,'props,',sum(1 for o in bpy.data.objects if o.type=='LIGHT'),'lamps'); return s
def light_set(which):
    sky(1. if which=='sky' else 0.); glow_all(0. if which=='sky' else 1.); [setattr(m.cycles,'emission_sampling','NONE') for m in bpy.data.materials if which=='sky']
    for o in bpy.data.objects:
        if o.type=='LIGHT': o.hide_render=which=='sky'
def ghost(o):      # receives, but is not seen by any ray
    for a in ('camera','diffuse','glossy','transmission','volume_scatter','shadow'): setattr(o,'visible_'+a,False)
def white(img=None):
    m=bpy.data.materials.new('white'); m.use_nodes=True; N=m.node_tree.nodes; N.clear(); o=N.new('ShaderNodeOutputMaterial'); d=N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(1,1,1,1); m.node_tree.links.new(d.outputs[0],o.inputs[0])
    if img: t=N.new('ShaderNodeTexImage'); t.image=img; N.active=t
    return m
def bake(o,spp,target):
    s=bpy.context.scene; s.cycles.samples=spp; b=s.render.bake; b.use_pass_direct=b.use_pass_indirect=True; b.use_pass_color=False; b.margin=0; b.target=target; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target=target,margin=0,use_clear=True)
# ---------------- atlas layout: ground pages and flat fronts
def plan():
    d=C.c; pages={}
    for f in statics():
        k=key(f)
        if k.startswith('ground/') and '/far' not in k:
            i,j=map(int,k.split('_')[-2:]); x,y=X0+i*PG+30,Y0+j*PG+30; near=np.hypot(np.maximum(np.abs(d[:,0]-x)-30,0),np.maximum(np.abs(d[:,1]-y)-30,0)).min(); pages[(i,j)]=208 if near<32 else 104
    R=[(('g',i,j),n,n) for (i,j),n in pages.items()]
    for f in statics():
        q=info(f)
        if q.get('lightmap','plane' if 'p0' in q else 'vertex')=='plane' and 'p0' in q: l=np.hypot(*(np.subtract(q['p1'],q['p0']))[:2]); R.append((('p',key(f)),max(6,int(np.ceil(l/.4))+3),max(6,int(np.ceil((q['z1']-q['z0'])/.45))+3)))
    R.sort(key=lambda r:(-r[2],-r[1])); size=2560; x=y=h=0; out={}
    for k,w,hh in R:
        if x+w>size: x=0; y+=h; h=0
        out['|'.join(map(str,k))]=[x,y,w,hh]; x+=w; h=max(h,hh)
    H=int(np.ceil((y+h)/64)*64); json.dump(dict(w=size,h=H,rect=out),open(LT+'/atlas.json','w')); say('atlas',size,H,len(out),'fields')
def rects(): q=json.load(open(LT+'/atlas.json')); return q
# world <-> atlas: texel centres sit on the edge of the field, one texel is kept as a border
def uv_ground(xy,i,j,r,q): n=r[2]; u=(xy[:,0]-(X0+i*PG-2))/64*(n-2)+1; v=(xy[:,1]-(Y0+j*PG-2))/64*(n-2)+1; return np.c_[(r[0]+u)/q['w'],(r[1]+v)/q['h']]
def uv_plane(p,q_,r,q): p0,p1=np.array(q_['p0'][:2],float),np.array(q_['p1'][:2],float); l=np.hypot(*(p1-p0)); t=(p1-p0)/l; u=np.clip((p[:,:2]-p0)@t/l,0,1); v=np.clip((p[:,2]-q_['z0'])/(q_['z1']-q_['z0']),0,1); return np.c_[(r[0]+1.+u*(r[2]-2))/q['w'],(r[1]+1.+v*(r[3]-2))/q['h']]
def hidden(xy):
    """places inside a building, or far from the lap: no light needed there"""
    import shapely,pickle; global _TR
    if '_TR' not in globals(): _TR=shapely.STRtree([b[1] for b in pickle.load(open(OUT+'/plan.pkl','rb'))['B'] if b[3]-b[2]>3 and b[1].area>10])
    m=np.zeros(len(xy),bool); i,_=_TR.query(shapely.points(xy),predicate='within'); m[i]=True; return m|(np.abs(C.sd(xy)[1])>95)
def atlas(which):
    q=rects(); s=build(); light_set(which); V=[];F=[];UV=[]; o=0; g=np.load(OUT+'/ground.npz'); G=Mesh
    def patch(P,U,nu,nv):
        nonlocal o; idx=np.arange(nu*nv).reshape(nv,nu)+o; V.append(P); UV.append(U); F.append(np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1).reshape(-1,4)); o+=len(P)
    ground([[0,0]]); from core import _G
    def rz(xy): z=_G['z']; k=_G['road']; _G['z']=k; r=ground(xy); _G['z']=z; return r
    for k,r in q['rect'].items():
        k=k.split('|')
        if k[0]=='g': i,j=int(k[1]),int(k[2]); a=np.linspace(-2-64/(r[2]-2),62+64/(r[2]-2),34); X,Y=np.meshgrid(X0+i*PG+a,Y0+j*PG+a); xy=np.c_[X.ravel(),Y.ravel()]; patch(np.c_[xy,rz(xy)+.25],uv_ground(xy,i,j,r,q),34,34); m=hidden(xy); F[-1]=F[-1][~m[F[-1]-F[-1].min()].all(1)]
        else:
            f=[f for f in ('%s/%s'%(W,k[1]),'%s/facade/%s'%(W,k[1])) if os.path.exists(f+'.json')][0]; p=json.load(open(f+'.json')); p0,p1=np.array(p['p0'][:2],float),np.array(p['p1'][:2],float); l=np.hypot(*(p1-p0)); t=(p1-p0)/l; nn=np.array([t[1],-t[0]]); au=np.array([-1/(r[2]-2),1+1/(r[2]-2)])*l; av=np.array([-1/(r[3]-2),1+1/(r[3]-2)])*(p['z1']-p['z0'])+p['z0']; P=[]; U=[]
            for v in av:
                for u in au: P.append(np.r_[p0+t*u+nn*(.25+p.get('out',0.)),v]); U.append([(r[0]+1+u/l*(r[2]-2))/q['w'],(r[1]+1+(v-p['z0'])/(p['z1']-p['z0'])*(r[3]-2))/q['h']])
            patch(np.array(P),np.array(U),2,2)
    V=np.concatenate(V);F=np.concatenate(F);UV=np.concatenate(UV); me=bpy.data.meshes.new('fields'); me.from_pydata(V.tolist(),[],F.tolist()); me.uv_layers.new(name='UVMap').data.foreach_set('uv',UV[F.ravel()].astype('f4').ravel()); im=bpy.data.images.new('lm',q['w'],q['h'],float_buffer=True); me.materials.append(white(im)); ob=bpy.data.objects.new('fields',me); bpy.context.collection.objects.link(ob); ghost(ob)
    say('baking',which); bake(ob,int(os.environ.get('SPP','48')),'IMAGE_TEXTURES'); a=np.empty(q['w']*q['h']*4,'f4'); im.pixels.foreach_get(a); np.save(LT+'/raw_%s.npy'%which,a.reshape(q['h'],q['w'],4)[:,:,:3]); say('done',a.reshape(-1,4)[:,:3].mean(0))
# ---------------- points: vertices of everything else, props, course
def dedupe(p,n,g=.05): k=np.unique(np.c_[(p/g).round(),(n*6).round()].astype(np.int64),axis=0,return_index=True,return_inverse=True); return k[1],k[2].ravel()
GR=lambda k:3. if '/far' in k else 1.6 if k.startswith('back/') else .3 if 'rail' in k or 'road_' in k or 'glasshall' in k else .12      # how close two places may be before they share their light
def points():
    """all sample places as (position, normal); returns arrays and how to put them back"""
    P=[];Nn=[];back=[]; o=0
    def put(p,n,tag): nonlocal o; P.append(p); Nn.append(n); back.append((tag,o,len(p))); o+=len(p)
    q=rects()['rect']
    for f in statics():
        k=key(f)
        if k.startswith('ground/') and '/far' not in k or 'p|'+k in q: continue
        for b,a in Mesh.load(f).arrays().items():
            t=a['tri']; cen=np.zeros_like(a['pos']); cnt=np.zeros(len(cen)); g=a['pos'][t].mean(1)
            for i in range(3): np.add.at(cen,t[:,i],g); np.add.at(cnt,t[:,i],1)
            cen/=np.maximum(cnt,1)[:,None]; dl=cen-a['pos']; l=np.linalg.norm(dl,axis=1); p=a['pos']+dl*np.minimum(.12,.35/np.maximum(l,1e-6))[:,None]+a['nrm']*.05; i,inv=dedupe(p,a['nrm'],GR(k)); np.save(LT+'/inv_%s.npy'%(k.replace('/','__')+'.'+b),inv.astype('i4')) ; put(p[i],a['nrm'][i],('v',k,b))
    D=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]],float)
    for k,L in placed().items():
        g=W+'/props/lib/%s.npz'%k
        if not os.path.exists(g): continue
        a=np.concatenate([x['pos'] for x in Mesh.load(g).arrays().values()]); lo,hi=a.min(0),a.max(0); hi=np.minimum(hi,[1.6,1.6,4.]); lo=np.maximum(lo,[-1.6,-1.6,0]); c=(lo+hi)/2; c[2]=min(max(c[2],.5),2.2); p=[]
        for l in L:
            M=place(l[:3],l[3],l[4] if len(l)>4 else 1); m=M[:3,:3]@c+M[:3,3]; h=np.abs(M[:3,:3])@((hi-lo)/2)+.12; p.append(m+D*h)
        put(np.concatenate(p),np.tile(D,(len(L),1)),('p',k,len(L)))
    s=np.arange(0,C.N,4); f=np.array([-1,-.5,0,.5,1.]); d=np.stack([np.where(x>=0,C.at('hwL',s),C.at('hwR',s))*x for x in f],1); q=np.stack([C.pos(s,d[:,i],.8) for i in range(5)],1).reshape(-1,3); put((q[:,None]+D*.05).reshape(-1,3),np.tile(D,(len(q),1)),('c',len(s),d.tolist())); return np.concatenate(P),np.concatenate(Nn),back
def bake_points(which):
    """every place is a 6 cm square that fills one pixel of a picture"""
    p,n,back=points(); k=len(p); say(k,'places'); build(); light_set(which); up=np.where(np.abs(n[:,2:3])<.9,[[0,0,1.]],[[1.,0,0]]); u=np.cross(up,n); u/=np.linalg.norm(u,axis=1)[:,None]; v=np.cross(n,u); r=.03; w=2048; h=int(np.ceil(k/w)); V=np.stack([p-u*r-v*r,p+u*r-v*r,p+u*r+v*r,p-u*r+v*r],1).reshape(-1,3); i=np.arange(k); x,y=i%w,i//w; UV=np.stack([np.c_[x,y],np.c_[x+1,y],np.c_[x+1,y+1],np.c_[x,y+1]],1).reshape(-1,2)/[w,h]
    me=bpy.data.meshes.new('pts'); me.vertices.add(4*k); me.vertices.foreach_set('co',V.astype('f4').ravel()); me.loops.add(4*k); me.loops.foreach_set('vertex_index',np.arange(4*k,dtype='i4')); me.polygons.add(k); me.polygons.foreach_set('loop_start',np.arange(0,4*k,4,dtype='i4')); me.update(); me.uv_layers.new(name='UVMap').data.foreach_set('uv',UV.astype('f4').ravel()); im=bpy.data.images.new('pt',w,h,float_buffer=True); me.materials.append(white(im)); ob=bpy.data.objects.new('pts',me); bpy.context.collection.objects.link(ob); ghost(ob); say('baking',which); bake(ob,int(os.environ.get('SPP','20')),'IMAGE_TEXTURES'); a=np.empty(w*h*4,'f4'); im.pixels.foreach_get(a); a=a.reshape(-1,4)[:k,:3]; np.save(LT+'/pts_%s.npy'%which,a); json.dump(back,open(LT+'/pts.json','w')); np.savez(LT+'/pts_pos.npz',p=p.astype('f4'),n=n.astype('f4')); say('done',a.mean(0),'black',int((a.max(1)<=0).sum()))
def env(which,k,n):
    S=np.arange(0,C.N,26); s=build(); light_set(which); s.cycles.samples=int(os.environ.get('ESPP','6')); s.cycles.use_denoising=True; ew=int(os.environ.get('ENVW','256')); c=bpy.data.cameras.new('c'); c.type='PANO'; c.panorama_type='EQUIRECTANGULAR'; o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); s.camera=o; c.clip_start=.05; c.clip_end=3000; s.render.resolution_x,s.render.resolution_y=ew,ew//2; s.render.image_settings.file_format='OPEN_EXR'; s.view_settings.view_transform='Raw'; o.rotation_euler=(math.pi/2,0,-math.pi/2)
    for i in range(k,len(S),n): o.location=C.pos(S[i],0,2.1); f=LT+'/env/%s_%02d.exr'%(which,i); s.render.filepath=f; bpy.ops.render.render(write_still=True)
    say('env',which,k,'done')
# ---------------- clean up and write the files the renderers read
def fill(a,bad,it=60):
    """grow good values into the places that lie inside things"""
    from scipy.ndimage import gaussian_filter
    w=(~bad).astype('f4'); o=a.copy(); done=w>0
    for sg in (1.,2.,4.,8.,16.):
        k=gaussian_filter(w,sg,mode='nearest'); m=(~done)&(k>.02)
        if m.any():
            for c in range(3): o[:,:,c][m]=(gaussian_filter(a[:,:,c]*w,sg,mode='nearest')/np.maximum(k,1e-6))[m]
            done|=m
    return o
def enc(a,g): return (np.sqrt(np.clip(a/g,0,1))*255+.5).astype(np.uint8)
def finish():
    import shapely; q=rects(); out=dict(gain_sky=GAIN['sky'],gain_lamp=GAIN['lamp'],env_gain_sky=EGAIN['sky'],env_gain_lamp=EGAIN['lamp'],atlas=dict(file_sky='lm_sky.jpg',file_lamp='lm_lamp.jpg',size=[q['w'],q['h']]),env=[],files={}); R={}
    for w in ('sky','lamp'):
        f=LT+'/raw_%s.npy'%w; R[w]=np.load(f) if os.path.exists(f) else np.full((q['h'],q['w'],3),.1,'f4')
        if os.path.exists(f): from denoise import clean; R[w]=np.maximum(clean(np.minimum(R[w],60.)),0); say('grain gone',w)
    from shapely.ops import unary_union; B=[b[1] for b in __import__('pickle').load(open(OUT+'/plan.pkl','rb'))['B'] if b[3]-b[2]>3 and b[1].area>10]; tr=shapely.STRtree(B); L={k:np.zeros_like(v) for k,v in R.items()}
    for k,r in q['rect'].items():
        t=k.split('|'); x,y,w,h=r; sl=(slice(y,y+h),slice(x,x+w))
        if t[0]=='g':
            a=(np.arange(w)+.5-1)/(w-2)*64-2; X,Y=np.meshgrid(X0+int(t[1])*PG+a,Y0+int(t[2])*PG+a); pt=shapely.points(X.ravel(),Y.ravel()); bad=np.zeros(w*h,bool); i,_=tr.query(pt,predicate='within'); bad[i]=True; bad=bad.reshape(h,w)
        else: lum=sum(R[z][sl].mean(2) for z in R); bad=lum<.25*np.median(lum)
        for z in R: a=R[z][sl]; L[z][sl]=fill(a,bad)
    for z in L: Image.fromarray(enc(L[z][::-1],GAIN[z])).save(LT+'/lm_%s.jpg'%z,quality=91,subsampling=0)      # row 0 = top
    PT={}
    for w in ('sky','lamp'): f=LT+'/pts_%s.npy'%w; PT[w]=np.load(f) if os.path.exists(f) else None
    back=json.load(open(LT+'/pts.json')) if os.path.exists(LT+'/pts.json') else []; vl={}; props={}
    get=lambda o,n:np.concatenate([PT['sky'][o:o+n],PT['lamp'][o:o+n]],1)
    def quiet(o,n):
        """few samples per place: share the light with neighbours that look the same way; places that lie inside something take theirs from the others"""
        from scipy.spatial import cKDTree
        v=get(o,n); p=PP['p'][o:o+n]; m=PP['n'][o:o+n]; t=cKDTree(np.c_[p,m*1.2]); d,i=t.query(np.c_[p,m*1.2],k=min(12,n),distance_upper_bound=2.6)
        if i.ndim<2: return v
        ok=i<n; i=np.where(ok,i,0); dead=(v[:,:3].mean(1)<=1e-6); w=np.where(ok&~dead[i],np.exp(-(d/1.1)**2),0.); s=w.sum(1); a=(v[i]*w[:,:,None]).sum(1); return np.where(s[:,None]>1e-6,a/np.maximum(s,1e-9)[:,None],v)
    PP=np.load(LT+'/pts_pos.npz') if back else None
    for tag,o,n in back:
        if tag[0]=='v': inv=np.load(LT+'/inv_%s.%s.npy'%(tag[1].replace('/','__'),tag[2])); vl.setdefault(tag[1],{})[tag[2]+'.vl']=quiet(o,n)[inv].astype('f4')
        elif tag[0]=='p':
            v=get(o,n).reshape(-1,6,6); m=np.median(v.mean(2),1)[:,None]; dark=v.mean(2)<.18*m; good=np.where(dark[:,:,None],0,v).sum(1)/np.maximum((~dark).sum(1),1)[:,None]; v=np.where(dark[:,:,None],good[:,None]*.55,v); props[tag[1]]=v.astype('f4')
        else: np.savez(LT+'/course.npz',amb=get(o,n).reshape(tag[1],5,6,6).astype('f4'),d=np.array([-1,-.5,0,.5,1.]),dm=np.array(tag[2]),step=4.)
    np.savez(LT+'/props.npz',**props)
    for f in statics():
        k=key(f); M=Mesh.load(f); D=vl.get(k,{}); t=k.split('/')
        if t[0]=='ground' and not t[1].startswith('far'):
            i,j=map(int,t[1].split('_')[-2:]); r=q['rect']['g|%d|%d'%(i,j)]
            for b,a in M.arrays().items(): D[b+'.uv2']=uv_ground(a['pos'],i,j,r,q).astype('f4')
        elif 'p|'+k in q['rect']:
            for b,a in M.arrays().items(): D[b+'.uv2']=uv_plane(a['pos'],info(f),q['rect']['p|'+k],q).astype('f4')
        os.makedirs(LT+'/'+t[0],exist_ok=True); np.savez_compressed(LT+'/%s.npz'%k,**D)
    S=np.arange(0,C.N,26)
    for i,s_ in enumerate(S):
        if not os.path.exists(LT+'/env/sky_%02d.exr'%i): continue
        e=dict(pos=[round(float(v),2) for v in C.pos(s_,0,2.1)],s=int(s_),file='env/sky_%02d.jpg'%i,file_lamp='env/lamp_%02d.jpg'%i); out['env'].append(e)
        for w in ('sky','lamp'):
            im=bpy.data.images.load(LT+'/env/%s_%02d.exr'%(w,i)); wd,h=im.size; a=np.empty(wd*h*4,'f4'); im.pixels.foreach_get(a); a=a.reshape(h,wd,4)[::-1,:,:3]; a=np.roll(a[:,::-1],wd//2,1)      # to: row 0 zenith, column 0 = +x, columns toward north
            Image.fromarray(enc(a,EGAIN[w])).save(LT+'/env/%s_%02d.jpg'%(w,i),quality=88,subsampling=0); bpy.data.images.remove(im)
    json.dump(out,open(LT+'/light.json','w')); say('written',len(out['env']),'panoramas',len(props),'props')
if __name__=='__main__':
    {'plan':plan,'atlas':lambda:atlas(A[2]),'points':lambda:bake_points(A[2]),'finish':finish,'env':lambda:env(A[2],int(A[3]),int(A[4]))}[A[1]]()
