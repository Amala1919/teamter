"""One or more pieces alone on grey ground under a cloudy or sunny sky: one.py <out.jpg> geo[,geo..] [dist=1.6 yaw=-70 z=1.3 at=1.5 gap=1.2 mm=35 light=kumori w=800 spp=24 gb=2.5]; camera on the -y side"""
import sys,os,math; H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[H+'/render',H+'/match',H+'/site',H]
k=dict(dist=1.6,yaw=-70.,z=1.3,at=1.5,gap=1.2,mm=35.,light='kumori',w=800.,spp=24.,gb=2.5,tall=0.,turn=0.,az=215.,el=40.); out=sys.argv[1]; names=sys.argv[2].split(','); k.update({a:(b if a=='light' else float(b)) for a,b in (q.split('=') for q in sys.argv[3:])})
from seat import seat; seat(k['gb'],'one '+os.path.basename(out)); from shots import *; import dev,survey
W=int(k['w']); w,h=(round(W/1.5),W) if k['tall'] else (W,round(W/1.5)); a=math.radians(k['yaw']); look=A(0,0,k['at']); c=A(k['dist']*math.cos(a),k['dist']*math.sin(a),k['z']); S=start(int(k['spp']),.05,2,w,h); view(c,look,k['mm'],k['w'],.5); L_=dict(LIGHT[k['light']]); L_.update({} if k['light']=='kumori' else dict(az=k['az'],el=k['el'])); sky(**L_)
from fi import place; import bpy
bpy.ops.mesh.primitive_plane_add(size=60); mt=bpy.data.materials.new('floor'); mt.use_nodes=True; mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.20,.19,.17,1); mt.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9; bpy.context.object.data.materials.append(mt)
for i,n in enumerate(names): put(n,place((i*k['gap']*(-math.sin(a)),i*k['gap']*math.cos(a),0),math.radians(k['turn'])))
camera(c,look,k['mm'],None,None,0); small(2048); shoot(out+'.exr'); survey.write(dev.load(out+'.exr').astype(float),out); os.remove(out+'.exr')
