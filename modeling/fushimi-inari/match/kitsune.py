"""The picture `q_fox`: the north fox of the gate from below, taken inside the model. Here are only the camera, a high summer sun, the sky and the tent of that day; fox, stand and granite come from place_props.json, house, lantern and trees behind from place_gateside.json.
Camera read from the photograph (granite, stand and slab edges, mean error 4 px of 1707). Frame: the fox looks to -y, z=0 is the top of the granite, 1 unit = 1.24 m."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/site')
from kit import *; import plan
W,H=1280,1707; EYE=A(-.9472,-2.7833,-.2888); YAW,PITCH,ROLL=.23569,.33020,-.02977; FPX=2319.7; M0=plan.at('gate')@move(-5.42,-6.071,2.028)@turn('z',90)@np.diag([1.24,1.24,1.24,1.])
SUN=dict(az=192.,el=67.); SK=dict(sun=.80,sky=1.9,tint=(1.10,1.,.86))      # in the frame of the fox: 0 = +y (behind it), 90 = +x
def axes():
    """camera axes: right, down, forwards"""
    cy,sy,cp,sp=np.cos(YAW),np.sin(YAW),np.cos(PITCH),np.sin(PITCH); f=A(sy*cp,cy*cp,sp); r=A(cy,-sy,0.); d=np.cross(f,r); c,s=np.cos(ROLL),np.sin(ROLL); return np.stack([c*r+s*d,-s*r+c*d,f])
def see(X): v=(np.atleast_2d(np.asarray(X,float))-EYE)@axes().T; return np.c_[W/2+FPX*v[:,0]/v[:,2],H/2+FPX*v[:,1]/v[:,2]]
def ray(u,v,dist):
    """the point `dist` metres (on the ground plan) away on the ray through a pixel"""
    d=A((u-W/2)/FPX,(v-H/2)/FPX,1.)@axes(); return EYE+d*dist/np.hypot(d[0],d[1])
world=lambda p:(M0@np.r_[np.asarray(p,float),1.])[:3]
def cam(): return world(EYE)
def look(): return world(EYE+axes()[2]*10)
L_=lambda x,y,z,turn=0.,s=1.:(lambda M:M@np.diag([*(s if np.ndim(s) else (s,s,s)),1.]))(place((x,y,z),math.radians(turn)))
def things():
    T=[]
    if os.path.exists(OUT+'/qf_things.json'): T+=[(a,np.array(b)) for a,b in json.load(open(OUT+'/qf_things.json'))]
    return [(g,M) for g,M in T if os.path.exists(GEO+'/%s.npz'%g)]
def surfaces():
    """sheet of the market tent: lets light through"""
    import bpy,mats; from mats import Net; m=bpy.data.materials.new('solid:qf_tent'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=Net(nt); o=g.n('OutputMaterial'); p=g.n('BsdfPrincipled'); m.cycles.emission_sampling='NONE'; mats._mt[('solid','qf_tent',False)]=m
    col=g.attr('tint'); v=g.ramp(g.noise(g.n('TexCoord').outputs['Object'],1.6,4,.6),.3,.7,.86,1.10); col=g.scale(col,v); g.put(col,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.55; t=g.n('BsdfTranslucent'); g.put(col,t.inputs[0]); mx=g.n('MixShader'); mx.inputs[0].default_value=.30; g.L.new(p.outputs[0],mx.inputs[1]); g.L.new(t.outputs[0],mx.inputs[2]); g.L.new(mx.outputs[0],o.inputs[0])
def seen(p): d=((np.linalg.inv(M0)@np.r_[p,1.])[:3]-EYE)@axes().T; return d[2]>0 and abs(d[0])<d[2]*.35+2
def own(s,k):
    import rk,bpy,glob; S=bpy.context.scene; rk.view(cam(),look(),s['mm'],k['w']*H/W,.5); backdrop(s); surfaces(); near=cam()[:2]; rk.LIT.update(v='_off',near=20.,skip=None,sun=None)
    for n,R in (('props',14),('gateside',110)): rk.layout([n],near,R)
    for e in json.load(open(OUT+'/place_approach.json')):      # what stands close by (light from below and from the sides) or inside the picture
        M=np.r_[np.array(e['m'],float).reshape(3,4),[[0,0,0,1]]]; d=float(np.hypot(*(M[:2,3]-near)))
        if (d<12 or d<45 and seen(M[:3,3])): rk.put(e['geo'],M,dist=d)
    for e in json.load(open(OUT+'/place_trees.json')):
        M=np.r_[np.array(e['m'],float).reshape(3,4),[[0,0,0,1]]]; d=float(np.hypot(*(M[:2,3]-near)))
        if d<110 and seen(M[:3,3]): rk.put(e['geo'],M,dist=d)
    for n in ('land/near','stone/podium','stone/lane','stone/stairs_gate'): os.path.exists(GEO+'/%s.npz'%n) and rk.put(n)
    rk.put('halls/gate',plan.at('gate')); rk.put('halls/gate_wing',plan.at('gate'))
    for g,M in things(): rk.put(g,M0@M)
    rk.camera(cam(),look(),s['mm'],None,None,s['roll']); S.cycles.filter_width=1.2; print('triangles %.2f M'%(sum(len(m.polygons) for m in bpy.data.meshes)/1e6),flush=True)
def backdrop(s):
    """light: clear sky with a high sun; what the camera sees behind is a painted summer sky (tex/qf_sky.npy, own work, see kitsune_sky.py) laid on the window"""
    import bpy,rk; az=90-(np.degrees(plan.AX)+90-s['sun']['az']); rk.sky(az,s['sun']['el'],dust=1.6,sun=SK['sun'],strength=SK['sky'],tint=SK['tint'],angle=.75); w=bpy.context.scene.world; nt=w.node_tree; f=TEX+'/qf_sky.npy'
    if os.path.exists(f):
        from mats import Net; g=Net(nt); bg=nt.nodes['Background']; old=bg.inputs[0].links[0].from_socket; t=g.n('TexImage'); q=np.load(f); im=bpy.data.images.new('qf_sky',W,H,float_buffer=True,is_data=True); im.pixels.foreach_set(np.concatenate([q/SK['sky'],np.ones((H,W,1),'f4')],2)[::-1].astype('f4').ravel()); im.update(); t.image=im; t.extension='EXTEND'; g.L.new(g.n('TexCoord').outputs['Window'],t.inputs[0]); lp=g.n('LightPath').outputs['Is Camera Ray']; g.put(g.mix(lp,old,t.outputs[0]),bg.inputs[0])
# ---- the little camera: one curve for all three colours after the white balance, small sensor, strong JPEG, blown up afterwards
DEV=dict(ev=-4.1,wb=(1.,1.,1.),c=1.25,toe=.004,blur=.55,sharp=.55,noise=.0036,q=82)
def _curve(x,c,t): k=(.18**c)*(1/.18-1); x=np.maximum(x,0)**c; return np.clip((x/(x+k)-t)/(1-t),0,1)
def undo(y,d=DEV):
    """light that the little camera would show as the picture y (sRGB 0..1)"""
    c,t=d['c'],d['toe']; y=np.clip(y,0,.995); l=np.where(y<.04045,y/12.92,((y+.055)/1.055)**2.4); v=l*(1-t)+t; x=(v/(1-v)*(.18**c)*(1/.18-1))**(1/c); return x/(2.**d['ev']*np.array(d['wb']))
def tone(a,d=DEV): y=_curve(a*2.**d['ev']*np.array(d['wb']),d['c'],d['toe']); return np.where(y<.0031308,y*12.92,1.055*np.maximum(y,1e-9)**(1/2.4)-.055)
def jpg(a,out,seed=5,**over):
    """picture of 480 x 640 points with the faults of a pocket camera, enlarged to 1280 x 1707"""
    from scipy.ndimage import gaussian_filter as G; from PIL import Image; import io
    d=dict(DEV,**over); h,w=a.shape[:2]; im=lambda x:np.stack([np.asarray(Image.fromarray(x[...,i].astype('f4')).resize((480,640),Image.BOX if w%480==0 and h%640==0 else Image.LANCZOS),float) for i in range(3)],-1)
    a=np.stack([G(a[...,i],.35*w/480) for i in range(3)],-1); y=tone(np.maximum(im(a),0),d); y=np.stack([G(y[...,i],d['blur']) for i in range(3)],-1); R=np.random.default_rng(seed); L_=(y@A(.299,.587,.114))[...,None]; n=G(R.normal(0,1,(640,480)),.55); n/=n.std(); c=np.stack([G(R.normal(0,1,(640,480)),1.6) for _ in range(3)],-1); c/=c.std(); y=y+d['noise']*(1.25-L_)*(n[...,None]+.55*c)
    y=y+.060*(1-np.clip(y,0,1))**4; l=y@A(.299,.587,.114); s=l-G(l,1.0); y=y+(np.clip(s,-.12,.12)*d['sharp'])[...,None]; b=io.BytesIO(); Image.fromarray((np.clip(y,0,1)*255+.5).astype('u1')).save(b,'JPEG',quality=int(d['q']),subsampling=2); p=Image.open(b).convert('RGB').resize((W,H),Image.BICUBIC); p.save(out,quality=90) if out.endswith('jpg') else p.save(out); print('developed',out,p.size,flush=True)
SHOT=dict(cam=cam,look=look,mm=FPX/H*36,roll=-math.degrees(ROLL),f=None,size=(3,4.0008),light='hiru',own=own,sun=SUN,jpg=jpg,dev=dict())
