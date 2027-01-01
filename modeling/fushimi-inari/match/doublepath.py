"""The picture `q_fork`: beside photograph 07, taken in the common model. Here stand only the camera, the sky of that morning and what lay there by chance (out/fork_day.json: leaning board, single leaves; made by fork_day.py)."""
import sys,os; H_=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),H_]
from fi import *; import p07,importlib.util as _u; _s=_u.spec_from_file_location('sitefork',H_+'/site/fork.py'); SF=_u.module_from_spec(_s); _s.loader.exec_module(SF)
V=np.array(json.load(open(H_+'/match/fork.json'))['v']); CAM=p07.parts(V)[0]; MM=CAM.F/1280*36; ROLL=math.degrees(math.atan2(CAM.r[2],CAM.u[2])); wp=lambda p:(SF.W@np.r_[p,1.])[:3]; cam=lambda:wp(CAM.p); look=lambda:wp(CAM.p+CAM.f*5)
def day():
    import rk,bpy; backdrop(SHOT); bpy.context.scene.cycles.filter_width=1.05
    for t in json.load(open(OUT+'/fork_day.json')): rk.put(t['geo'],SF.W)
    for o in bpy.context.scene.objects:      # split stakes that only another photograph, of another day, shows
        if 'stake_' in o.name or o.data is not None and 'stake_' in o.data.name: o.hide_render=True
def backdrop(s):
    """a closed cloud cover half an hour after sunrise, as the wood lets it through: dull overhead, bright low before the camera (south-east) and, over the open place, low behind it on the right"""
    import bpy; from mats import Net; S=bpy.context.scene; w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; g=Net(w.node_tree); nt=w.node_tree; d=g.n('TexCoord').outputs['Generated']; x,y,z=g.sep(d); M,A_=(lambda a,b:g.math('MULTIPLY',a,b)),(lambda a,b:g.math('ADD',a,b))
    f=A_(M(x,-SF.S_),M(y,SF.C_)); r=A_(M(x,SF.C_),M(y,SF.S_)); side=A_(A_(M(r,.50),M(f,-.80)),M(z,.33)); low=g.ramp(z,.05,.75,s.get('low',1.),s.get('zenith',.42),False); lum=M(low,g.ramp(f,-.2,.8,1.,s.get('front',2.4),False)); lum=A_(lum,M(g.math('POWER',g.math('MAXIMUM',side,0.),5.),s.get('side',4.2))); lum=M(M(lum,g.ramp(g.noise(d,2.,5,.55,.4),.3,.7,.85,1.15)),s.get('cloud',6.)); g.put((*s.get('tint',(.96,1.,1.05)),1),nt.nodes['Background'].inputs[0]); g.put(lum,nt.nodes['Background'].inputs[1])
SHOT=dict(cam=cam,look=look,mm=MM,roll=-ROLL,f=None,size=(1280,853),light='kumori',halls=('none',),stone=14,near=18,strip=34,more=day,wet=0.,floor=dict(leaf_vary=1.5,paint=(.95,.96,.90),strip=(2.5,2.65,3.0),dry_leaf=(1.38,1.42,1.50)),dev=dict(exposure=-2.5))
