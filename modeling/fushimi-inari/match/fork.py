"""The picture `q_fork`: beside photograph 07. Everything stands in the frame of that photograph (fork_set.py), nothing of the common scene is used but the plants and lanterns as shapes."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from fi import *; import p07
V=np.array(json.load(open(os.path.dirname(os.path.abspath(__file__))+'/fork.json'))['v']); CAM=p07.parts(V)[0]; MM=CAM.F/1280*36; cam=lambda:CAM.p; look=lambda:CAM.p+CAM.f*5; ROLL=math.degrees(math.atan2(CAM.r[2],CAM.u[2]))
def things(): return [(t['geo'],np.r_[np.array(t['m']).reshape(3,4),[[0,0,0,1]]],t) for t in json.load(open(OUT+'/fk_things.json')) if os.path.exists(GEO+'/%s.npz'%t['geo'])]
def own(s,k):
    """the whole scene of this picture, called by render/shots.py"""
    import rk,bpy; w=k['w']; rk.view(cam(),look(),MM,w,s.get('keep',.4)); backdrop(s); c=cam(); n=0
    L=[(g,M,t,float(np.linalg.norm(M[:3,3]-c)),(M[:3,3]-c)@CAM.f) for g,M,t in things() if not (k.get('only') and not g.startswith('match'))]; D={}
    reach=lambda g,d,f:max(.5,d-(1. if 'strip' in g or 'floor' in g else 3.))*(6. if f<-1 else 1.)
    for g,M,t,d,f in L: D[g]=min(D.get(g,1e9),reach(g,d,f))      # every shape is loaded once, as fine as its nearest place needs
    for g,M,t,d,f in L: kw={a:b for a,b in t.items() if a not in('geo','m')}; rk.put(g,M,**({} if g.startswith('match/') else dict(dist=D[g])),**kw); n+=1
    rk.camera(c,look(),MM,None,None,-ROLL); S=bpy.context.scene; S.cycles.filter_width=1.2; print('things',n,'triangles %.2f M'%(sum(len(m.polygons) for m in bpy.data.meshes)/1e6),flush=True)
def backdrop(s):
    """a closed bright cloud cover half an hour after sunrise: no sun, brightest overhead and behind the camera, a little blue"""
    import bpy; from mats import Net; S=bpy.context.scene; w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; g=Net(w.node_tree); nt=w.node_tree; d=g.n('TexCoord').outputs['Generated']; x,y,z=g.sep(d); up=g.math('MAXIMUM',z,0.); a=g.noise(d,2.,5,.55,.4); lum=g.math('MULTIPLY',g.math('ADD',.50,g.math('MULTIPLY',up,.60)),g.ramp(a,.3,.7,.85,1.15)); lum=g.math('MULTIPLY',lum,g.ramp(y,-1.,1.,s.get('back',.62),s.get('front',1.75),False)); lum=g.math('MULTIPLY',lum,s.get('cloud',6.)); g.put((*s.get('tint',(.94,1.,1.07)),1),nt.nodes['Background'].inputs[0]); g.put(lum,nt.nodes['Background'].inputs[1])
SHOT=dict(cam=cam,look=look,mm=MM,roll=-ROLL,f=None,size=(1280,853),light='kumori',own=own,wet=0.,dev=dict(exposure=-2.5))
