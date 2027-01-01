"""Everything that only the picture `q_fox` needs: the north fox of the gate from below, a high summer sun, the trees and roofs behind it.
Camera read from the photograph (granite, stand and slab edges, mean error 4 px of 1707). Frame: the fox looks to -y, the letters of the granite stand on the -x face, z=0 is the top of the granite."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/site')
from kit import *; import plan
W,H=1280,1707; EYE=A(-.9472,-2.7833,-.2888); YAW,PITCH,ROLL=.23569,.33020,-.02977; FPX=2319.7; M0=place((*plan.hall(-5.45,5.65),41.96),plan.AX)
SUN=dict(az=180.,el=66.)      # in the frame of the fox: 0 = +y (behind it), 90 = +x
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
    T=[('props/gate_granite',np.eye(4)),('props/gate_stand',np.eye(4)),('props/gate_key',L_(0,0,.4944))]
    if os.path.exists(OUT+'/qf_things.json'): T+=[(a,np.array(b)) for a,b in json.load(open(OUT+'/qf_things.json'))]
    return [(g,M) for g,M in T if os.path.exists(GEO+'/%s.npz'%g)]
def surfaces():
    """three surfaces of this picture only: milled granite that years have greyed, a bronze skin without gloss, tent sheet that lets light through"""
    import bpy,mats; from mats import Net
    def new(n): m=bpy.data.materials.new('solid:'+n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=Net(nt); o=g.n('OutputMaterial'); p=g.n('BsdfPrincipled'); g.L.new(p.outputs[0],o.inputs[0]); m.cycles.emission_sampling='NONE'; mats._mt[('solid',n,False)]=m; return g,p,o
    def pos(g,w=(0,0,0)): v=g.n('TexCoord').outputs['Object']; return v
    g,p,o=new('qf_granite'); x=pos(g); sp=g.noise(x,330.,2,.5); sq=g.noise(x,150.,3,.6); bg=g.noise(x,2.2,4,.55); md=g.noise(x,9.,5,.6); col=g.mix(g.ramp(sp,.38,.62),(.400,.372,.330),(.560,.530,.478)); col=g.mix(g.ramp(sq,.60,.70),col,(.285,.272,.252)); col=g.mix(g.math('MULTIPLY',g.ramp(g.noise(x,520.,1,.5),.66,.72),.75),col,(.09,.085,.08))
    col=g.mix(g.ramp(bg,.38,.72,0.,.30),col,(.330,.318,.298)); ln=g.n('Mapping'); g.put(x,ln.inputs[0]); ln.inputs[3].default_value=(3.,3.,120.); tool=g.noise(ln.outputs[0],1.,2,.5); col=g.mix(g.ramp(tool,.3,.7,0.,.16),col,(.30,.285,.26)); st=g.ramp(g.math('ABSOLUTE',g.math('SUBTRACT',g.noise(x,1.7,5,.62,.6),.5)),.012,.0,0.,1.); col=g.mix(g.math('MULTIPLY',st,g.ramp(md,.45,.65,0.,.34)),col,(.17,.165,.155)); col=g.mix(1.,col,g.attr('tint'),'MULTIPLY'); g.put(col,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.86; p.inputs['IOR'].default_value=1.45; b=g.n('Bump'); b.inputs['Strength'].default_value=.5; b.inputs['Distance'].default_value=.0011; g.put(g.math('ADD',g.noise(x,260.,3,.6),g.math('MULTIPLY',tool,.5)),b.inputs['Height']); g.put(b.outputs[0],p.inputs['Normal'])
    g,p,o=new('qf_bronze'); x=pos(g); a=g.noise(x,7.,6,.62,.4); c=g.noise(x,31.,5,.6); f=g.noise(x,140.,4,.6); rn=g.n('Mapping'); g.put(x,rn.inputs[0]); rn.inputs[3].default_value=(34.,34.,3.2); rr=g.noise(rn.outputs[0],1.,5,.62,.5)
    col=g.mix(g.ramp(a,.36,.66),(.060,.092,.112),(.112,.140,.140)); col=g.mix(g.ramp(c,.42,.70,0.,.55),col,(.155,.180,.162)); col=g.mix(g.ramp(rr,.56,.74,0.,.62),col,(.205,.215,.165)); col=g.mix(g.ramp(rr,.44,.30,0.,.45),col,(.034,.052,.060)); col=g.mix(g.ramp(f,.3,.7,0.,.25),col,(.075,.100,.108)); col=g.mix(1.,col,g.attr('tint'),'MULTIPLY'); g.put(col,p.inputs['Base Color']); g.put(g.ramp(g.math('ADD',g.math('MULTIPLY',a,.6),g.math('MULTIPLY',c,.4)),.35,.65,.44,.66),p.inputs['Roughness']); p.inputs['IOR'].default_value=1.52; b=g.n('Bump'); b.inputs['Strength'].default_value=.35; b.inputs['Distance'].default_value=.0012; g.put(g.math('ADD',f,c),b.inputs['Height']); g.put(b.outputs[0],p.inputs['Normal'])
    g,p,o=new('qf_tent'); col=g.attr('tint'); v=g.ramp(g.noise(pos(g),1.6,4,.6),.3,.7,.86,1.10); col=g.scale(col,v); g.put(col,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.55; t=g.n('BsdfTranslucent'); g.put(col,t.inputs[0]); mx=g.n('MixShader'); mx.inputs[0].default_value=.30; g.L.new(p.outputs[0],mx.inputs[1]); g.L.new(t.outputs[0],mx.inputs[2]); g.L.new(mx.outputs[0],o.inputs[0])
SWAP=dict(granite_smooth='qf_granite',bronze='qf_bronze')
def own(s,k):
    import rk,bpy,mats; S=bpy.context.scene; only=os.environ.get('QF_ONLY'); rk.view(cam(),look(),s['mm'],k['w']*H/W,.5); backdrop(s); surfaces()
    mats._mt[('leaf','kusu_old',False)]=mats._mt[('leaf','ever_old',False)]=mats.material('leaf','kusu')      # no red leaves in July
    for g,M in things():
        if only and not any(x in g for x in only.split(',')): continue
        if 'camphor' in g or 'plants' in g: rk.put(g,M0@M); continue
        m=Mesh.load(GEO+'/%s.npz'%g); m.names=[SWAP.get(n,n) for n in m.names]; rk.put(m,M0@M,name=g); del m
    rk.camera(cam(),look(),s['mm'],None,None,s['roll']); S.cycles.filter_width=1.2; print('triangles %.2f M'%(sum(len(m.polygons) for m in bpy.data.meshes)/1e6),flush=True)
def backdrop(s):
    """light: clear sky with a high sun; what the camera sees behind is a painted summer sky (tex/qf_sky.npy, own work, see kitsune_sky.py) laid on the window"""
    import bpy,rk; az=90-(np.degrees(plan.AX)+90-s['sun']['az']); rk.sky(az,s['sun']['el'],dust=1.2,strength=s.get('sky_k',1.),angle=.6); w=bpy.context.scene.world; nt=w.node_tree; f=TEX+'/qf_sky.exr'
    if os.path.exists(f):
        from mats import Net; g=Net(nt); bg=nt.nodes['Background']; old=bg.inputs[0].links[0].from_socket; t=g.n('TexImage'); t.image=bpy.data.images.load(f); t.image.colorspace_settings.name='Non-Color'; t.extension='EXTEND'; g.L.new(g.n('TexCoord').outputs['Window'],t.inputs[0]); lp=g.n('LightPath').outputs['Is Camera Ray']; g.put(g.mix(lp,old,t.outputs[0]),bg.inputs[0])
# ---- the little camera: one curve for all three colours after the white balance, small sensor, strong JPEG, blown up afterwards
DEV=dict(ev=-3.6,wb=(1.,1.,1.),c=1.25,toe=.004,blur=.55,sharp=.55,noise=.011,q=82)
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
    l=y@A(.299,.587,.114); s=l-G(l,1.0); y=y+(np.clip(s,-.12,.12)*d['sharp'])[...,None]; b=io.BytesIO(); Image.fromarray((np.clip(y,0,1)*255+.5).astype('u1')).save(b,'JPEG',quality=int(d['q']),subsampling=2); p=Image.open(b).convert('RGB').resize((W,H),Image.BICUBIC); p.save(out,quality=90) if out.endswith('jpg') else p.save(out); print('developed',out,p.size,flush=True)
SHOT=dict(cam=cam,look=look,mm=FPX/H*36,roll=-math.degrees(ROLL),f=None,size=(3,4.0008),light='hiru',own=own,sun=SUN,jpg=jpg,dev=dict())
