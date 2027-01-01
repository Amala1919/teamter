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
# ---- the picture is taken in the shared model; only the things of one day (match/romon_day.json) are added --------------------------
L_=lambda x,y,z,turn=0.,s=1.:(lambda M:M@np.diag([*(s if np.ndim(s) else (s,s,s)),1.]))(place((x,y,z),math.radians(turn)))
def things():
    """everything in front of the gate in its frame, for the quick viewer: [(geometry, 4x4)]"""
    Gi=np.linalg.inv(G); T=[]
    for n in ('approach','props','halls'):
        for e in json.load(open(OUT+'/place_%s.json'%n)):
            M=Gi@np.r_[np.array(e['m'],float).reshape(3,4),[[0,0,0,1]]]; d=M[:3,3]-EYE
            if d[1]>-3 and abs(d[0])<d[1]*.75+6 and np.hypot(*d[:2])<75: T.append((e['geo'],M))
    T+=[('halls/gate',np.eye(4)),('halls/gate_wing',np.eye(4)),('halls/outer',Gi@plan.at('outer'))]+[(e['geo'],Gi@np.r_[np.array(e['m']).reshape(3,4),[[0,0,0,1]]]) for e in json.load(open(HERE+'/match/romon_day.json')) if 'm' in e]
    return [(g,M) for g,M in T if os.path.exists(GEO+'/%s.npz'%g)]
def day():
    """called by render/shots.py when the scene stands"""
    import rk,bpy; bpy.context.scene.cycles.filter_width=1.15; J=json.load(open(HERE+'/match/romon_day.json'))
    for e in J:
        if 'm' in e: rk.put(e['geo'],np.r_[np.array(e['m'],float).reshape(3,4),[[0,0,0,1]]])
    for o in bpy.data.objects:      # colours of 2020: the same things before they were painted anew
        for e in J:
            if e['geo'] not in o.name or 'm' in e or o.data.get('aged'): continue
            me=o.data; me['aged']=1; n=len(me.polygons); mi=np.empty(n,'i4'); me.polygons.foreach_get('material_index',mi); vi=np.empty(n*3,'i4'); me.loops.foreach_get('vertex_index',vi); vi=vi.reshape(-1,3); a=me.attributes['tint']; c=np.empty(len(me.vertices)*4,'f4'); a.data.foreach_get('color',c); c=c.reshape(-1,4)
            for k,m in enumerate(me.materials):
                t=e.get('paint',{}).get(m.name.split(':')[1].split('.')[0])
                if t: w=np.unique(vi[mi==k]); c[w,:3]*=np.array(t,'f4')
            a.data.foreach_set('color',c.ravel())
            off=[k for k,m in enumerate(me.materials) if m.name.split(':')[1].split('.')[0] in e.get('hide',())]      # cloth that was another one in 2020 (match/rm_bib_*)
            if off: import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.delete(b,geom=[f for f in b.faces if f.material_index in off],context='FACES'); b.to_mesh(me); b.free()
def jpg(a,out,ev=0.,wb=(1.,1.,1.),sat=1.06,sharp=.95,noise=.0035,toe=.0,seed=3):
    """what a plain digital camera makes of the light: white balance, its tone curve, sRGB, sharpening, a trace of noise"""
    from scipy.ndimage import gaussian_filter as GF_; from PIL import Image
    a=a*2.**ev*np.array(wb); l=(a@np.array([.2126,.7152,.0722]))[...,None]; a=np.maximum(l+(a-l)*sat,0); a=a+np.stack([0*a[...,0],.012*np.maximum(a[...,0]-a[...,1],0),0*a[...,0]],-1); R=np.random.default_rng(seed); x=np.maximum(a-toe,0)
    K=np.array([[0,0],[.002,.013],[.01,.058],[.03,.150],[.07,.280],[.13,.415],[.20,.545],[.32,.690],[.50,.820],[.72,.915],[1.,.968],[1.4,.992],[2.2,1.],[50,1.]]); y=np.interp(x,K[:,0],K[:,1])      # encoded values of a 'standard' picture style: more contrast than sRGB, soft shoulder
    Y=y@np.array([.299,.587,.114]); d=Y-GF_(Y,.85); y=y+(np.clip(d,-.16,.16)*sharp)[...,None]; n=GF_(R.normal(0,1,y.shape),(.45,.45,0)); n/=n.std(); y=y+n*noise*(.6+.8*(1-Y))[...,None]
    im=Image.fromarray((np.clip(y,0,1)*255+.5).astype('u1')); im.save(out,quality=93,subsampling=1); print('developed',out,im.size,'mean',np.round(np.asarray(im).mean((0,1))),flush=True)
SHOT=dict(gb=9.2,cam=cam,look=look,mm=FPX/W*36,roll=-math.degrees(ROLL),f=None,size=(1280,847),light='kumori',sky=dict(cloud=4450.,cover=1.,glow=(plan.hall(-10,0)-plan.hall(0,-4.)).tolist()),wet=0.,stone=40,near=9,ahead=4.,halls=('gate','outer','inner'),more=day,jpg=jpg,dev=dict(ev=-2.7))
