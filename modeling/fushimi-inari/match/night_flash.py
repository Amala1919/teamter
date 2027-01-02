"""The flash picture m_qt_18 (close-up of carved letters; stands beside photograph 18), taken in the shared model: posts, bank, leaves and wood come from the shared lists (out/place_*.json).
How to make it again:
  1. sheets of the three posts: night_post.py   (camera and posts: night18.json; measured peak 3.3 GB, asks the memory desk itself)
  2. shared model: torii/tunnels.py and nature/place.py (they call night_stretch.posts18() and leaves(); HILL s 114)
  3. render: night_flash.py <folder> w=1707 spp=96 tl=768 thr=.01 gb=4.6 threads=4 name=m_qt_18   (w = long side; measured peak 3.92 GB; 32 minutes with another job beside it)
  4. develop: night_dev.py m_qt_18 <folder>/m_qt_18.npy <out.jpg> fit
Options: w spp threads tl gb thr box sky late (sky behind the leaves) trees (radius) crowns=0 (without the leaves of that evening in front of the sky) sun (plain light, only for looking) dn.
Of this picture only: lens, flash, a trace of evening sky, the crowns in front of it (canopy(): the sky of the shared model is too open on the right and its wood too closed on the left), development.
Learnt: no noise filter and the relief of the posts in 16 bits; eight bits and the filter drew contour lines into the flash spot. Names on the posts are invented and stand in none of the lists of torii/letters.py."""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../render',H+'/../torii',H+'/..',H+'/../site']; from seat import seat
k=dict(spp=32,w=900,thr=.02,threads=2,tl=1024,gb=4.5,box=None,sky=.0003,name='m_qt_18',fx=.012,fz=.008,trees=16.,late=.22,dn=0,clamp=.6,crowns=1,sun=0)
for x in sys.argv[2:]: a,b=x.split('='); k[a]=tuple(map(float,b.split(','))) if ',' in b else b if a=='name' else float(b)
seat(k['gb'],'night 18'); import time,resource; T0=time.time()
import json,glob,night_post as NP,night_stretch as NS; from shots import *; from kit import unit
WET['v']=0.; wl=int(k['w']); w,h=round(wl*1280/1707),wl; S=start(int(k['spp']),k['thr'],int(k['threads']),w,h); C=S.cycles; C.diffuse_bounces=4; C.glossy_bounces=4; C.max_bounces=8; C.sample_clamp_direct=0; C.sample_clamp_indirect=k['clamp']; C.use_denoising=bool(k['dn'])
C0,R3,hc=NS.frame18(); W_=lambda q:C0+R3@np.asarray(q,float); F,f,r,u=NP.cam(); cam=C0; look=C0+R3@f*2; ro=math.degrees(math.atan2((R3@r)[2],(R3@u)[2])); mm=F*36/1707; print('camera %.2f m above the way'%hc,C0.round(2))
view(cam,look,mm,wl); wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; n=wd.node_tree.nodes['Background']; n.inputs[0].default_value=(.55,.68,1,1) if not k['sun'] else (1,1,1,1); n.inputs[1].default_value=k['sky'] if not k['sun'] else k['sun']
LIT['v']='_off'; LIT['near']=14.
for n in ('land/near',)+tuple('stone/'+os.path.basename(x)[:-4] for x in glob.glob(GEO+'/stone/hill*.npz')): put(n)
for n,x in (('torii',17.),('strip',10.),('props',12.),('extra',8.),('leaves',9.),('under',12.))+((('trees',k['trees']),) if k['trees'] else ()): layout([n],C0[:2],x)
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
if k['crowns']: k_sky=k['late']; canopy()
fl=C0+R3@(r*k['fx']+u*k['fz']); l=bpy.data.lights.new('flash','AREA'); l.shape='RECTANGLE'; l.size=.028; l.size_y=.045; l.energy=4.; l.color=(1.,.97,.93); o=bpy.data.objects.new('flash',l); o.location=fl; o.rotation_euler=Vector(tuple(R3@f)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); l.spread=math.radians(150)
print('triangles %.2f M'%(sum(len(m.polygons) for m in bpy.data.meshes)/1e6),flush=True); camera(cam,look,mm,None,None,ro)
for im in bpy.data.images:      # shots.small(), but the three posts stay whole
    n=os.path.basename(im.filepath); w_,h_=im.size
    if n[:4]=='n18_' or not w_ or not k['tl']: continue
    q=k['tl']/max(w_,h_); q<1 and im.scale(max(1,round(w_*q)),max(1,round(h_*q)))
if k['box']: x0,y0,x1,y1=k['box']; S.render.use_border=S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x=x0/1280,x1/1280; S.render.border_min_y,S.render.border_max_y=1-y1/1707,1-y0/1707
print('built in %.0f s'%(time.time()-T0),flush=True); f_='%s/%s'%(sys.argv[1],k['name']); shoot(f_+'.exr'); import dev; np.save(f_+'.npy',dev.load(f_+'.exr').astype('f4')); print('peak %.2f GB, all in all %.0f s'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,time.time()-T0),flush=True)
