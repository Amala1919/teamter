"""Everything that only the picture `q_romon` needs: the camera of a front view of the tower gate under a white sky, and the things that stand in it.
Numbers were read from the photograph (camera solved on the gate itself, 24 points, mean error 2 px of 1280)."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/site')
from kit import *; import plan
W,H=1280,847; EYE=A(-.21,-27.318,-.709); YAW,PITCH,ROLL=np.radians(.37),np.radians(12.39),np.radians(-.16); FPX=1063.1; G=plan.at('gate')      # in the frame of the gate
def axes():
    cy,sy=np.cos(YAW),np.sin(YAW); fx=A(sy,cy,0); r=A(cy,-sy,0); F=fx*np.cos(PITCH)+A(0,0,np.sin(PITCH)); U=-fx*np.sin(PITCH)+A(0,0,np.cos(PITCH)); return r*np.cos(ROLL)+U*np.sin(ROLL),-r*np.sin(ROLL)+U*np.cos(ROLL),F
def see(X):
    """pixels of points given in the frame of the gate"""
    R,U,F=axes(); d=np.atleast_2d(np.asarray(X,float))-EYE; w=d@F; return np.c_[W/2+FPX*(d@R)/w,H/2-FPX*(d@U)/w]
def on(u,v,ax,val):
    """the point on the ray through a pixel where coordinate ax has the value val"""
    R,U,F=axes(); d=F+R*(u-W/2)/FPX-U*(v-H/2)/FPX; return EYE+d*(val-EYE[ax])/d[ax]
def world(p): return (G@np.r_[np.asarray(p,float),1.])[:3]
def cam(): return world(EYE)
def look(): return world(EYE+axes()[2]*20)
# ---- what stands where: geometry, place in the frame of the gate (x, y, z, turn in degrees, scale or three scales) ------------------
L_=lambda x,y,z,turn=0.,s=1.:(lambda M:M@np.diag([*(s if np.ndim(s) else (s,s,s)),1.]))(place((x,y,z),math.radians(turn)))
def things():
    T=[('match/rm_'+n,np.eye(4)) for n in ('stairs','cheeks','ped_l','ped_r','kerbs','terraces','beds','paving','setts','gate','wing','feet','small','notes','hedges','azaleas','pines')]
    T+=[('match/rm_lantern',L_(-5.85,-11.95,-1.50-.54,0,1.08)),('match/rm_lantern',L_(5.39,-11.95,-1.465-.54,0,1.08))]
    T+=[('match/rm_fox_key',L_(-5.42,-6.05,2.03,90,(1.15,1.30,1.22))),('match/rm_fox_jewel',L_(5.21,-6.05,2.07,-90,(1.15,1.30,1.22)))]
    T+=[('match/rm_basin',np.eye(4))]
    T+=[('match/rm_board',L_(4.87,-9.5,-1.43,0,(.92,1,1.)))]+[('approach/barrels',L_(x,-5.55,-.03)) for x in (-10.4,-7.2,8.4)]
    Gi=np.linalg.inv(G); T+=[('match/rm_outer',Gi@plan.at('outer'))]+[(e['geo'],Gi@np.r_[np.array(e['m']).reshape(3,4),[[0,0,0,1]]]) for e in json.load(open(OUT+'/place_halls.json')) if 'zodiac' in e['geo'] and abs((Gi@np.r_[np.array(e['m']).reshape(3,4)[:,3],1])[0])<3]
    T+=[('match/rm_camphor_a',L_(x,y,z,t,q)) for x,y,z,t,q in ((12.0,17.,-7.0,40,1.),(14.2,20.,-6.6,170,1.),(11.0,21.,-6.9,280,1.))]+[('match/rm_camphor_b',L_(x,y,z,t,q)) for x,y,z,t,q in ((7.4,18.5,-7.9,10,1.),(5.6,22.,-7.0,100,1.),(20.5,28.,-8.3,150,1.))]
    if os.path.exists(OUT+'/rm_things.json'): T+=[(a,np.array(b)) for a,b in json.load(open(OUT+'/rm_things.json'))]
    return [(g,M) for g,M in T if os.path.exists(GEO+'/%s.npz'%g)]
def own(s,k):
    """the whole scene of this picture, called by render/shots.py"""
    import rk; rk.view(cam(),look(),s['mm'],k['w'],.5); backdrop(s); 
    for g,M in things(): rk.put(g,G@M)
    c=cam(); rk.camera(c,look(),s['mm'],None,None,s['roll']); import bpy; S=bpy.context.scene; S.cycles.filter_width=1.15; print('triangles %.2f M'%(sum(len(m.polygons) for m in bpy.data.meshes)/1e6),flush=True)
def backdrop(s):
    """white sky: thin bright clouds without a sun, a little blue between them; the light on the ground is that of an overcast noon"""
    import bpy; from mats import Net; S=bpy.context.scene; w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; g=Net(nt); d=g.n('TexCoord').outputs['Generated']; x,y,z=g.sep(d); up=g.math('MAXIMUM',z,0.)
    a=g.noise(d,2.1,6,.55,.5); b=g.noise(d,5.5,5,.5,.3); t=g.math('ADD',g.math('MULTIPLY',a,.7),g.math('MULTIPLY',b,.3)); col=g.mix(g.ramp(t,.36,.60),(.80,.94,1.16),(.955,1.0,1.075)); sd=unit(G[:3,:3]@A(-.35,-.75,.62)); dp=g.n('VectorMath',operation='DOT_PRODUCT'); g.put(d,dp.inputs[0]); dp.inputs[1].default_value=tuple(sd)      # the bright part of the cloud cover is behind the camera
    lum=g.math('MULTIPLY',g.math('ADD',.85,g.math('MULTIPLY',up,.45)),s.get('cloud',6.)); lum=g.math('MULTIPLY',lum,g.ramp(t,.30,.64,.90,1.06)); lum=g.math('MULTIPLY',lum,g.ramp(dp.outputs['Value'],-.55,1.,1.,s.get('glow',1.95))); g.put(col,nt.nodes['Background'].inputs[0]); g.put(lum,nt.nodes['Background'].inputs[1])
def jpg(a,out,ev=0.,wb=(1.,1.,1.),sat=1.06,sharp=.75,noise=.0035,toe=.0,seed=3):
    """what a plain digital camera makes of the light: white balance, its tone curve, sRGB, sharpening, a trace of noise"""
    from scipy.ndimage import gaussian_filter as GF_; from PIL import Image
    a=a*2.**ev*np.array(wb); l=(a@np.array([.2126,.7152,.0722]))[...,None]; a=np.maximum(l+(a-l)*sat,0); R=np.random.default_rng(seed); x=np.maximum(a-toe,0)
    K=np.array([[0,0],[.002,.004],[.01,.030],[.03,.115],[.07,.262],[.13,.415],[.20,.545],[.32,.690],[.50,.820],[.72,.915],[1.,.968],[1.4,.992],[2.2,1.],[50,1.]]); y=np.interp(x,K[:,0],K[:,1])      # encoded values of a 'standard' picture style: more contrast than sRGB, soft shoulder
    Y=y@np.array([.299,.587,.114]); d=Y-GF_(Y,.85); y=y+(np.clip(d,-.16,.16)*sharp)[...,None]; n=GF_(R.normal(0,1,y.shape),(.45,.45,0)); n/=n.std(); y=y+n*noise*(.6+.8*(1-Y))[...,None]
    im=Image.fromarray((np.clip(y,0,1)*255+.5).astype('u1')); im.save(out,quality=93,subsampling=1); print('developed',out,im.size,'mean',np.round(np.asarray(im).mean((0,1))),flush=True)
SHOT=dict(cam=cam,look=look,mm=FPX/W*36,roll=-math.degrees(ROLL),f=None,size=(1280,847),light='kumori',own=own,jpg=jpg,dev=dict(ev=-1.5))
