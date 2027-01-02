"""The night picture m_qt_33 (black and white, one lantern; stands beside photograph 33), taken in the shared model: everything in it comes from the shared lists (out/place_*.json) and shared meshes; the light is what the burning panes of the shared lanterns give.
How to make it again:
  1. shared model: match/night_course.py, site/ground.py, stone/paths.py, torii/tunnels.py, nature/strips.py place, props/place.py, site/extra.py, nature/place.py (shapes and surfaces of this stretch: match/night_own.py)
  2. render: night_shot.py <folder> w=1440 spp=64 thr=.01 gb=6.6 threads=4 name=m_qt_33   (measured peak 6.40 GB; 32 minutes with another job beside it)
  3. develop: night_dev.py qt_33 <folder>/m_qt_33.npy <out.jpg> fit   (writes <out>_pair.png for looking; numbers in night_grade.json)
Options: w spp threads tl gb thr box=x0,y0,x1,y1 (pixels of the photograph: renders only this part, at the same place and size) pane (brightness of the panes) clamp dn=0 (no noise filter) f focus sky.
Of this picture only: lens, hour (all lanterns of the row burn, a trace of night sky), development.
Learnt: indirect light is clamped low, because the scene is so dark; with a high limit the noise filter frayed every edge."""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../render']; from seat import seat
k=dict(spp=16,w=640,thr=.02,threads=2,tl=2048,gb=6.,box=None,pane=1.,f=12.,focus=7.5,clamp=.02,dn=1.,seed=0,sky=6e-6,name='m_qt_33',trees=0,sun=0)
for x in sys.argv[2:]: a,b=x.split('='); k[a]=tuple(map(float,b.split(','))) if ',' in b else b if a=='name' else float(b)
seat(k['gb'],'night 33'); import time,resource; T0=time.time()
import json,night_rows as NR; q=NR.record(NR.load().C,(1280,1280)); c=NR.np.array(q['p'])
from shots import *
w=int(k['w']); S=start(int(k['spp']),k['thr'],int(k['threads']),w,w); C=S.cycles; C.diffuse_bounces=6; C.glossy_bounces=4; C.max_bounces=9; C.sample_clamp_indirect=k['clamp']; C.sample_clamp_direct=0; C.seed=int(k['seed']); C.use_denoising=bool(k['dn'])
view(c,q['look'],q['mm'],w); wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; n=wd.node_tree.nodes['Background']; n.inputs[0].default_value=(.35,.5,1,1); n.inputs[1].default_value=k['sky']
LIT['v']='_on'; LIT['near']=14.; LIT['clear']=LIT['clear'][:2]; PANE['black']=k['pane']
for n in ('land/near','stone/left','stone/left33'): put(n)
for n,r in (('torii',27.),('strip',21.),('props',30.),('extra',14.),('under',13.),('leaves',12.))+((('trees',k['trees']),) if k['trees'] else ()): layout([n],c[:2],r)
if k['sun']: lamp(c+(0,0,3.),k['sun']*400,color=(1,1,1),r=.5)      # only to look at the scene in plain light
print('triangles %.2f M'%(sum(len(m.polygons) for m in bpy.data.meshes)/1e6),flush=True); camera(c,q['look'],q['mm'],k['f'],k['focus'],q['roll'],(0.,q['cy']/1280)); small(int(k['tl']))
if k['box']: x0,y0,x1,y1=k['box']; S.render.use_border=S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x=x0/1280,x1/1280; S.render.border_min_y,S.render.border_max_y=1-y1/1280,1-y0/1280
print('built in %.0f s'%(time.time()-T0),flush=True); f='%s/%s'%(sys.argv[1],k['name']); shoot(f+'.exr'); import dev; np.save(f+'.npy',dev.load(f+'.exr').astype('f4')); print('peak %.2f GB, all in all %.0f s'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,time.time()-T0),flush=True)
