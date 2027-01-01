"""The flash picture qt_18 at the bend of the row of thick torii (HILL, s 79): night_flash.py <folder> [w= spp= threads= tl= gb= thr= box= coat= cr= name= far=]   w = long side"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../render',H+'/../torii']; from seat import seat
k=dict(spp=32,w=900,thr=.02,threads=2,tl=1024,gb=4.5,box=None,coat=.5,cr=.10,far=1,ex=1.,name='qt_18',fx=.012,fz=.008)
for x in sys.argv[2:]: a,b=x.split('='); k[a]=tuple(map(float,b.split(','))) if ',' in b else b if a=='name' else float(b)
seat(k['gb'],'night 18'); import time,resource; T0=time.time()
from rk import *; import json,glob,night_post as NP; from night_post import POST,TOP,R0,TAPER,hit; from plan import HILL; from torii import torii
WET['v']=0.; wl=int(k['w']); w,h=round(wl*1280/1707),wl; S=start(int(k['spp']),k['thr'],int(k['threads']),w,h); S.cycles.diffuse_bounces=4; S.cycles.glossy_bounces=4; S.cycles.max_bounces=8; S.cycles.sample_clamp_direct=0; S.cycles.sample_clamp_indirect=8
# ---- the picture frame in the world: first post on the left of who comes down, the row runs 24 degrees to the right of the view
S1=78.9; ROW=math.radians(24.); p,d=HILL.at(S1); dn=-d[0]; left=A(-dn[1],dn[0]); P1=p[0]+left*1.28; a=math.atan2(dn[1],dn[0])+ROW; fy=A(math.cos(a),math.sin(a)); fx=A(fy[1],-fy[0]); g0=float(ground(p[0])[0]); zf=hit((1122,1556),'p3')[1]; hc=.50-zf; C0=np.r_[P1-fx*POST['p1'][0]-fy*POST['p1'][1],g0+hc]; print('camera %.2f m above the way'%hc,C0.round(2))
W_=lambda q:C0+np.r_[fx*q[0]+fy*q[1],q[2]]; R3=np.c_[np.r_[fx,0],np.r_[fy,0],[0,0,1.]]
F,f,r,u=NP.cam(); cam=C0; look=C0+R3@f*2; ro=math.degrees(math.atan2((R3@r)[2],(R3@u)[2])); mm=F*36/1707
view(cam,look,mm,wl); wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[1].default_value=1e-5; wd.node_tree.nodes['Background'].inputs[0].default_value=(.4,.5,1,1)
def lacquered(n):
    m=bpy.data.materials.new('n18_'+n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=Net(nt); out=g.n('OutputMaterial'); p=g.n('BsdfPrincipled'); g.L.new(p.outputs[0],out.inputs[0]); uv=g.n('UVMap',uv_map='UVMap').outputs[0]; t=lambda s,d:g.tex(TEX+'/n18_%s_%s.png'%(n,s),uv,d).outputs[0]; g.put(t('a',False),p.inputs['Base Color']); q=g.sep(t('r',True)); g.put(q[0],p.inputs['Roughness']); x=g.n('NormalMap',uv_map='UVMap'); g.put(t('n',True),x.inputs['Color']); g.put(x.outputs[0],p.inputs['Normal']); g.put(x.outputs[0],p.inputs['Coat Normal']); g.put(g.lerp(q[1],k['coat']*(.35 if n=='p3' else 1.),.9),p.inputs['Coat Weight']); p.inputs['Coat Roughness'].default_value=k['cr']; p.inputs['IOR'].default_value=1.5; return m
def skinned(n):
    """the painted face of one post with its sheet"""
    x,y,lx,ly=POST[n]; z1,z0,px=TOP[n]; ph=np.linspace(-math.radians(97),math.radians(97),121); zz=np.linspace(z0,z1,90); PH,Z=np.meshgrid(ph,zz); rr=R0*(1-TAPER*Z); P=np.stack([x+lx*Z+rr*np.sin(PH),y+ly*Z-rr*np.cos(PH),Z],-1).reshape(-1,3); N=np.stack([np.sin(PH),-np.cos(PH),0*PH+TAPER*R0],-1).reshape(-1,3); N=unit(N); i=np.arange(89)[:,None]*121+np.arange(120); T=np.concatenate([np.stack([i,i+1,i+122],-1).reshape(-1,3),np.stack([i,i+122,i+121],-1).reshape(-1,3)]); UV=np.stack([(PH-ph[0])/(ph[-1]-ph[0]),(Z-z0)/(z1-z0)],-1).reshape(-1,2)
    me=bpy.data.meshes.new(n); me.from_pydata((P@R3.T+C0).tolist(),[],T.tolist()); me.uv_layers.new(name='UVMap').data.foreach_set('uv',UV[T.ravel()].astype('f4').ravel()); me.polygons.foreach_set('use_smooth',np.ones(len(T),bool)); q=me.attributes.new('custom_normal','FLOAT_VECTOR','POINT'); q.data.foreach_set('vector',(N@R3.T).astype('f4').ravel()); me.materials.append(lacquered(n)); o=bpy.data.objects.new(n,me); S.collection.objects.link(o)
def place_torii(axis,ang,zg,seed,rad=.131,paint='shu_mid',lean=.0,**kw):
    """torii whose left post (for who comes down) stands at axis (x, y world)"""
    R_=np.random.default_rng(seed); W=2.56; m=torii(r=rad,W=W,H=3.16+R_.normal(0,.03),sleeve=.50+R_.normal(0,.01),nuki=.50,ring=.13,lean=lean,big=True,over=.55,rise=.085,paint=paint,ho=seed,seed=300+seed,plaque=True,front=False,moss=1.,tint=tuple(np.ones(3)*(1+R_.normal(0,.06))),beam='shu_beam' if seed%2 else paint,**kw); xl=np.r_[math.cos(ang),math.sin(ang)]; c=np.asarray(axis)-xl*W/2; M=place((*c,zg),ang); put(m,M,'t%d'%seed,ins=seed)
yaw=math.atan2(-dn[1],-dn[0])-math.pi/2      # local +x = left of who comes down
for i,n in enumerate(('p1','p2','p3')):
    x,y,lx,ly=POST[n]; c=W_((x-lx*hc,y-ly*hc,0)); place_torii(c[:2],yaw+math.radians((0.,-1.5,1.)[i]),g0-.0,20+i,paint='shu_new' if i<2 else 'shu_old'); skinned(n)
lo=S1-1.5
if k['far']:
    for i,(s,off) in enumerate(((76.55,1.30),(75.55,1.27),(74.65,1.30),(73.60,1.28),(72.55,1.3),(71.5,1.28),(70.4,1.28))):
        q,dd=HILL.at(s); v=-dd[0]; l=A(-v[1],v[0]); place_torii(q[0]+l*off,math.atan2(-v[1],-v[0])-math.pi/2,float(ground(q[0])[0]),30+i,rad=.135,paint=('shu_mid','shu_new','shu_old')[i%3],lean=.02)
    c=W_((0,1.5,0))[:2]
    for n in ('land/near',)+tuple('stone/'+os.path.basename(f_)[:-4] for f_ in glob.glob(GEO+'/stone/hill*.npz')): put(n)
    LIT['near']=16; LIT['clear']=LIT['clear'][:2]
    for n,rad in (('trees',26.),('under',14.),('leaves',9.)): layout([n],c,rad)
fl=C0+R3@(f*.0+r*k['fx']+u*k['fz']); l=bpy.data.lights.new('flash','AREA'); l.shape='RECTANGLE'; l.size=.014; l.size_y=.024; l.energy=4.; l.color=(1.,.97,.93); o=bpy.data.objects.new('flash',l); o.location=fl; o.rotation_euler=Vector(tuple(R3@f)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); l.spread=math.radians(150)
print('triangles %.2f M'%(sum(len(m.polygons) for m in bpy.data.meshes)/1e6),flush=True); camera(cam,look,mm,None,None,ro)
for im in bpy.data.images:
    n=os.path.basename(im.filepath); w_,h_=im.size
    if n[:4]=='n18_' or not w_ or not k['tl']: continue
    q=k['tl']/max(w_,h_); q<1 and im.scale(max(1,round(w_*q)),max(1,round(h_*q)))
if k['box']: x0,y0,x1,y1=k['box']; S.render.use_border=S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x=x0/1280,x1/1280; S.render.border_min_y,S.render.border_max_y=1-y1/1707,1-y0/1707
print('built in %.0f s'%(time.time()-T0),flush=True); f_='%s/%s'%(sys.argv[1],k['name']); shoot(f_+'.exr'); import dev; np.save(f_+'.npy',dev.load(f_+'.exr').astype('f4')); print('peak %.2f GB, all in all %.0f s'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,time.time()-T0),flush=True)
