"""The flash picture qt_18 (close-up of carved letters; stands beside photograph 18), at the bend of the row of thick torii (HILL, s 79).
How to make it again:
  1. camera and posts: match/night18.json (fitted to the edges of the posts)
  2. lettering: night_post.py p1 p2 p3   (sheets n18_* and data/n18_p1_n.npy; about 2 minutes, measured peak 3.3 GB, asks the memory desk itself and stops rather than take more)
  3. render: night_flash.py <folder> w=1707 spp=96 tl=768 trees=13 thr=.01 gb=3.6 threads=4 name=qt_18   (w = long side; measured peak 3.2 GB; about 20 minutes)
  4. develop: night_dev.py qt_18 <folder>/qt_18.npy <out.jpg> fit
Options: w spp threads tl gb thr box coat cr spec ci inkcoat (shine of the black) sky late (sky behind the leaves) far trees dn.
Learnt: no noise filter and the relief of the first post in full precision; eight bits and the filter drew contour lines into the flash spot. Names on the posts are invented and stand in none of the lists of torii/letters.py."""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../render',H+'/../torii',H+'/..',H+'/../site']; from seat import seat
k=dict(spp=32,w=900,thr=.02,threads=2,tl=1024,gb=4.5,box=None,coat=.72,cr=.135,spec=.22,ci=2.1,sky=.0001,far=1,ex=1.,name='qt_18',fx=.012,fz=.008,trees=16.,late=.22,dn=0,clamp=.6,inkcoat=.42)
for x in sys.argv[2:]: a,b=x.split('='); k[a]=tuple(map(float,b.split(','))) if ',' in b else b if a=='name' else float(b)
seat(k['gb'],'night 18'); import time,resource; T0=time.time()
from kit import skin,lathe; from rk import *; import json,glob,night_post as NP; from night_post import POST,TOP,R0,TAPER,hit; from plan import HILL; from torii import torii
WET['v']=0.; wl=int(k['w']); w,h=round(wl*1280/1707),wl; S=start(int(k['spp']),k['thr'],int(k['threads']),w,h); S.cycles.diffuse_bounces=4; S.cycles.glossy_bounces=4; S.cycles.max_bounces=8; S.cycles.sample_clamp_direct=0; S.cycles.sample_clamp_indirect=k['clamp']; S.cycles.use_denoising=bool(k['dn'])
# ---- the picture frame in the world: first post on the left of who comes down, the row runs 24 degrees to the right of the view
S1=78.9; ROW=math.radians(24.); p,d=HILL.at(S1); dn=-d[0]; left=A(-dn[1],dn[0]); P1=p[0]+left*1.28; a=math.atan2(dn[1],dn[0])+ROW; fy=A(math.cos(a),math.sin(a)); fx=A(fy[1],-fy[0]); g0=float(ground(p[0])[0]); zf=hit((1122,1556),'p3')[1]; hc=.50-zf; C0=np.r_[P1-fx*POST['p1'][0]-fy*POST['p1'][1],g0+hc]; print('camera %.2f m above the way'%hc,C0.round(2))
W_=lambda q:C0+np.r_[fx*q[0]+fy*q[1],q[2]]; R3=np.c_[np.r_[fx,0],np.r_[fy,0],[0,0,1.]]
F,f,r,u=NP.cam(); cam=C0; look=C0+R3@f*2; ro=math.degrees(math.atan2((R3@r)[2],(R3@u)[2])); mm=F*36/1707
view(cam,look,mm,wl); wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[1].default_value=k['sky']; wd.node_tree.nodes['Background'].inputs[0].default_value=(.4,.5,1,1)
def exact(g,n,uv):
    a=np.load(DATA+'/n18_%s_n.npy'%n).astype('f4'); h_,w_=a.shape[:2]; im=bpy.data.images.new('n18_exact_'+n,w_,h_,float_buffer=True,alpha=False); im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(np.dstack([a,np.ones((h_,w_),'f4')])[::-1].ravel()); im.update(); x=g.n('TexImage'); x.image=im; x.interpolation='Cubic'; g.put(uv,x.inputs[0]); return x.outputs[0]
def lacquered(n):
    m=bpy.data.materials.new('n18_'+n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=Net(nt); out=g.n('OutputMaterial'); p=g.n('BsdfPrincipled'); g.L.new(p.outputs[0],out.inputs[0]); uv=g.n('UVMap',uv_map='UVMap').outputs[0]; t=lambda s,d:exact(g,n,uv) if s=='n' and n=='p1' else g.tex(TEX+'/n18_%s_%s.png'%(n,s),uv,d).outputs[0]; g.put(t('a',False),p.inputs['Base Color']); q=g.sep(t('r',True)); g.put(q[0],p.inputs['Roughness']); x=g.n('NormalMap',uv_map='UVMap'); g.put(t('n',True),x.inputs['Color']); g.put(x.outputs[0],p.inputs['Normal']); g.put(x.outputs[0],p.inputs['Coat Normal']); g.put(g.math('MULTIPLY',q[2],g.lerp(q[1],k['coat']*(.35 if n=='p3' else 1.),k['inkcoat'])),p.inputs['Coat Weight']); g.put(g.lerp(q[1],k['cr'],.10),p.inputs['Coat Roughness']); g.put(g.lerp(q[1],k['spec'],.07),p.inputs['Specular IOR Level']); p.inputs['IOR'].default_value=1.5; p.inputs['Coat IOR'].default_value=k['ci']; return m
def skinned(n):
    """the painted face of one post with its sheet"""
    x,y,lx,ly=POST[n]; z1,z0,px=TOP[n]; ph=np.linspace(-math.radians(97),math.radians(97),121); zz=np.linspace(z0,z1,90); PH,Z=np.meshgrid(ph,zz); rr=R0*(1-TAPER*Z); P=np.stack([x+lx*Z+rr*np.sin(PH),y+ly*Z-rr*np.cos(PH),Z],-1).reshape(-1,3); N=np.stack([np.sin(PH),-np.cos(PH),0*PH+TAPER*R0],-1).reshape(-1,3); N=unit(N); i=np.arange(89)[:,None]*121+np.arange(120); T=np.concatenate([np.stack([i,i+1,i+122],-1).reshape(-1,3),np.stack([i,i+122,i+121],-1).reshape(-1,3)]); UV=np.stack([(PH-ph[0])/(ph[-1]-ph[0]),(Z-z0)/(z1-z0)],-1).reshape(-1,2)
    me=bpy.data.meshes.new(n); me.from_pydata((P@R3.T+C0).tolist(),[],T.tolist()); me.uv_layers.new(name='UVMap').data.foreach_set('uv',UV[T.ravel()].astype('f4').ravel()); me.polygons.foreach_set('use_smooth',np.ones(len(T),bool)); q=me.attributes.new('custom_normal','FLOAT_VECTOR','POINT'); q.data.foreach_set('vector',(N@R3.T).astype('f4').ravel()); me.materials.append(lacquered(n)); o=bpy.data.objects.new(n,me); S.collection.objects.link(o)
def place_torii(axis,ang,zg,seed,rad=.131,paint='shu_mid',lean=.0,tone=(1.,1.,1.),sl=.50,**kw):
    """torii whose left post (for who comes down) stands at axis (x, y world)"""
    R_=np.random.default_rng(seed); W=2.56; m=torii(r=rad,W=W,H=3.16+R_.normal(0,.03),sleeve=sl+(R_.normal(0,.01) if sl else 0),nuki=.50,ring=0.,lean=lean,big=True,over=.55,rise=.085,paint=paint,ho=seed,seed=300+seed,plaque=True,front=False,moss=1.,tint=tuple(np.array(tone)*(1+R_.normal(0,.06))),beam='shu_beam' if seed%2 else paint,**kw); xl=np.r_[math.cos(ang),math.sin(ang)]; c=np.asarray(axis)-xl*W/2; M=place((*c,zg),ang); put(m,M,'t%d'%seed,ins=seed)
yaw=math.atan2(-dn[1],-dn[0])-math.pi/2      # local +x = left of who comes down
for i,n in enumerate(('p1','p2','p3')):
    x,y,lx,ly=POST[n]; c=W_((x-lx*hc,y-ly*hc,0)); place_torii(c[:2],yaw+math.radians((0.,-1.5,1.)[i]),g0-.0,20+i,paint='shu_new' if i<2 else 'shu_old',**(dict(sl=0.) if i==2 else {})); skinned(n)
def collar():
    """the cast ring in which the third post stands, a second wider one below it"""
    z=hit((1122,1556),'p3')[1]; x,y,lx,ly=POST['p3']; m=Mesh(); t=(.20,.18,.15); lathe(m,[(.190,-.40),(.189,-.05),(.184,-.022),(.172,-.006),(.155,.001),(.12,.003)],'footing',n=64,tint=t,size=(1.3,1.5)); lathe(m,[(.25,-.6),(.25,-.19),(.243,-.165),(.225,-.150),(.18,-.146)],'footing',n=64,tint=t,size=(1.5,1.5)); M=np.eye(4); M[:3,:3]=R3; M[:3,3]=W_((x+lx*z,y+ly*z,z)); put(m,M,'collar')
collar()
def bank():
    """outside the row the ground rises, deep in dead leaves"""
    R_=np.random.default_rng(18); X=np.linspace(-4.2,-.15,60); Y=np.linspace(.5,9.,110); YY,XX=np.meshgrid(Y,X,indexing='ij'); from scipy.ndimage import gaussian_filter as gf; n=gf(R_.normal(0,1,YY.shape),5); n/=n.std(); H_=lambda x,y:-hc+.02+.30*np.clip(y-1.2,0,9)+.10*np.clip(-x-.8,0,9); ZZ=H_(XX,YY)+.035*n; P=np.stack([W_((a,b,c_)) for a,b,c_ in zip(XX.ravel(),YY.ravel(),ZZ.ravel())]).reshape(YY.shape+(3,)); m=Mesh(); skin(m,P,'litter',uv=np.stack([XX,YY],-1),tint=(.55,.6,.7),size=(0,0)); put(m,None,'bank')
    FL=[]
    for q_ in 'abc':
        fm=Mesh.load(GEO+'/plants/floor_full_%s.npz'%q_); fm.b={b:B for b,B in fm.b.items() if B['n'][0]}; [B.__setitem__('tint',[np.asarray(t_)*3.2 for t_ in B['tint']]) for B in fm.b.values()]; FL.append(data(fm,'leaves_'+q_))
    for y in np.arange(.9,7.,.62):
        for x in np.arange(-4.,-.45,.62):
            if x<-.40*y-1.: continue
            u=x+R_.uniform(-.15,.15); v=y+R_.uniform(-.15,.15); a=R_.uniform(0,6.28); ex=W_((u+.3,v,H_(u+.3,v)))-W_((u-.3,v,H_(u-.3,v))); ey=W_((u,v+.3,H_(u,v+.3)))-W_((u,v-.3,H_(u,v-.3))); ex,ey=unit(ex),unit(ey); ez=unit(np.cross(ex,ey)); ey=np.cross(ez,ex); M=np.eye(4); M[:3,0]=ex*math.cos(a)+ey*math.sin(a); M[:3,1]=-ex*math.sin(a)+ey*math.cos(a); M[:3,2]=ez; M[:3,3]=W_((u,v,H_(u,v)+.02)); put(FL[int(R_.integers(3))],M)
bank()
def canopy():
    """evergreen crowns high on the left: thousands of small dark leaves 5 to 7 m away, a little late sky shows through where they stand thin"""
    R_=np.random.default_rng(182); F_,f_,r_,u_=NP.cam(); thin=[(75,70,26,46,.97),(150,150,30,20,.96),(95,18,26,18,.95),(42,165,15,13,.85),(78,182,12,10,.8),(314,92,12,26,.8),(212,172,14,10,.7),(252,116,9,8,.75),(290,190,22,10,.5),(268,228,14,26,.5),(305,296,16,9,.6),(150,346,16,9,.6),(190,350,10,10,.4),(20,445,6,5,.5),(330,210,6,6,.6)]; V=[];T=[]; x,y=[],[]
    for cx,cy,sx,sy,a in thin:      # crowns closed all round, thin in the middle of each place
        n=int(np.pi*3.6*(sx+3)*(sy+3)*6.0/12.); rr=1.9*np.sqrt(R_.random(n)); t=R_.uniform(0,2*np.pi,n); wob=1+.45*np.sin(2*t+R_.uniform(0,6))+.3*np.sin(3*t+R_.uniform(0,6)); ok=R_.random(n)>.80*a*np.exp(-.5*(rr/(.62*wob.clip(.35)))**2); x.append((cx+(sx+3)*rr*np.cos(t))[ok]); y.append((cy+(sy+3)*rr*np.sin(t))[ok])
    x,y=np.concatenate(x),np.concatenate(y)
    for px,py in zip(x,y):
        D=R_.uniform(5.,7.); c=(f_+r_*(px-640)/F_-u_*(py-853.5)/F_)*D; a=unit(R_.normal(0,1,3)+(0,0,-.6)); nn=unit(R_.normal(0,.7,3)+(0,-.6,.5)); b_=unit(np.cross(nn,a)); a=np.cross(b_,nn); L_=R_.uniform(.018,.045); w_=L_*R_.uniform(.15,.23); o=len(V); V+=[W_(c+a*L_*t+b_*w_*q+nn*L_*.10*t*t) for t,q in ((0,0),(.25,.8),(.5,1.),(.78,.62),(1.,0),(.78,-.62),(.5,-1.),(.25,-.8))]; T+=[tuple(o+i for i in range(8))]
    def twig(px,py,an,l,w,dep):      # boughs and twigs that cross the gaps, each forking into thinner ones
        n_=int(max(4,l/9)); a_=an+np.cumsum(R_.normal(0,.09,n_)); qx=px+np.cumsum(np.cos(a_))*l/n_; qy=py+np.cumsum(np.sin(a_))*l/n_; W2=w*np.linspace(1,.45,n_); D=R_.uniform(7.2,8.6); o=len(V)
        for x_,y_,t_,h_ in zip(qx,qy,a_,W2):
            for e_ in (-1,1): u2,v2=x_-math.sin(t_)*h_*e_/2,y_+math.cos(t_)*h_*e_/2; V.append(W_((f_+r_*(u2-640)/F_-u_*(v2-853.5)/F_)*D))
        T.extend((o+2*i,o+2*i+1,o+2*i+3,o+2*i+2) for i in range(n_-1))
        if dep:
            for _ in range(int(R_.integers(2,5))): i=int(R_.integers(1,n_)); twig(qx[i],qy[i],a_[i]+R_.choice([-1,1])*R_.uniform(.4,1.),l*R_.uniform(.35,.65),w*.5,dep-1)
    twig(104,640,-1.52,640,30,0); twig(96,330,-2.2,190,9,2); twig(112,260,-.75,260,10,3); twig(20,-20,1.2,190,7,2); twig(360,60,2.7,200,6,2); twig(110,420,-.4,230,7,2); twig(150,60,.5,150,5,2)
    me=bpy.data.meshes.new('canopy'); me.from_pydata([tuple(v) for v in V],[],T); m=bpy.data.materials.new('crown'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(.020,.034,.012,1); p.inputs['Roughness'].default_value=.38; me.materials.append(m); o=bpy.data.objects.new('canopy',me); S.collection.objects.link(o)
    q=[]; Q=[]
    for cx,cy,sx,sy,a in thin:
        t=np.linspace(0,2*np.pi,15)[:-1]; rr=R_.uniform(.55,1.5,14); o=len(q); q+=[W_((f_+r_*(px-640)/F_-u_*(py-853.5)/F_)*9.5) for px,py in zip(cx+sx*1.25*rr*np.cos(t),cy+sy*1.25*rr*np.sin(t))]; Q.append(tuple(o+i for i in range(14)))
    me=bpy.data.meshes.new('evening'); me.from_pydata([tuple(v) for v in q],[],Q); m=bpy.data.materials.new('evening'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); e=nt.nodes.new('ShaderNodeEmission'); ou=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0],ou.inputs[0]); e.inputs[0].default_value=(.80,.88,1.,1); g_=nt.nodes.new('ShaderNodeTexNoise'); g_.inputs['Scale'].default_value=2.2; cv=nt.nodes.new('ShaderNodeMapRange'); nt.links.new(g_.outputs[0],cv.inputs[0]); [setattr(cv.inputs[i_],'default_value',v_) for i_,v_ in ((1,.38),(2,.66),(3,.25*k_sky),(4,2.2*k_sky))]; nt.links.new(cv.outputs[0],e.inputs[1]); me.materials.append(m); o=bpy.data.objects.new('evening',me); S.collection.objects.link(o); o.visible_diffuse=o.visible_glossy=o.visible_shadow=False
k_sky=k['late']; canopy()
if k['far']:
    for i,(px,D,dz,tw) in enumerate(((1046,2.12,0.,3.),(1078,3.05,0.,5.),(1092,4.15,-.02,4.),(1102,5.35,-.05,6.),(1108,6.7,-.05,5.),(1172,8.1,.42,4.),(1205,9.3,.45,7.),(1238,10.4,.46,5.),(1262,11.6,.5,6.))):      # the row goes on behind the three: beams to the right of the third post, the next posts low in the corner
        c=W_(((px-640)/F*D,D,0)); place_torii(c[:2],yaw-math.radians(tw),g0+dz,30+i,rad=.135,paint=('shu_mid','shu_new','shu_old')[i%3],lean=.02,tone=(.95,.40,.25))
    c=W_((0,1.5,0))[:2]
    for n in ('land/near',)+tuple('stone/'+os.path.basename(f_)[:-4] for f_ in glob.glob(GEO+'/stone/hill*.npz')): put(n)
    LIT['near']=16; LIT['skip']=[(*W_((1.6,3.2,0))[:2],4.5),(*W_((3.4,7.,0))[:2],4.)]
    LIT['clear']=[(*W_((-1.5,2.5,0))[:2],4.6),(*W_((1.5,3.,0))[:2],4.)]; k['trees'] and layout(['trees'],c,k['trees']); LIT['clear']=[]; layout(['leaves'],c,9.)
fl=C0+R3@(f*.0+r*k['fx']+u*k['fz']); l=bpy.data.lights.new('flash','AREA'); l.shape='RECTANGLE'; l.size=.028; l.size_y=.045; l.energy=4.; l.color=(1.,.97,.93); o=bpy.data.objects.new('flash',l); o.location=fl; o.rotation_euler=Vector(tuple(R3@f)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); l.spread=math.radians(150)
print('triangles %.2f M'%(sum(len(m.polygons) for m in bpy.data.meshes)/1e6),flush=True); camera(cam,look,mm,None,None,ro)
for im in bpy.data.images:
    n=os.path.basename(im.filepath); w_,h_=im.size
    if n[:4]=='n18_' or not w_ or not k['tl']: continue
    q=k['tl']/max(w_,h_); q<1 and im.scale(max(1,round(w_*q)),max(1,round(h_*q)))
if k['box']: x0,y0,x1,y1=k['box']; S.render.use_border=S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x=x0/1280,x1/1280; S.render.border_min_y,S.render.border_max_y=1-y1/1707,1-y0/1707
print('built in %.0f s'%(time.time()-T0),flush=True); f_='%s/%s'%(sys.argv[1],k['name']); shoot(f_+'.exr'); import dev; np.save(f_+'.npy',dev.load(f_+'.exr').astype('f4')); print('peak %.2f GB, all in all %.0f s'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,time.time()-T0),flush=True)
