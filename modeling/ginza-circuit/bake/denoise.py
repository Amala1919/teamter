"""Takes the grain out of a calculated picture with the denoiser that comes with Blender: clean(a) with a = (h, w, 3) float"""
import numpy as np,os,tempfile
def clean(a,hdr=True):
    import bpy
    h,w=a.shape[:2]; bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=1; s.render.compositor_device='CPU'; s.render.compositor_denoise_device='CPU'; s.render.compositor_precision='FULL'
    im=bpy.data.images.new('n',w,h,float_buffer=True); im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(np.dstack([a,np.ones((h,w))]).astype('f4').ravel()); t=tempfile.mkdtemp(); im.filepath_raw=t+'/n.exr'; im.file_format='OPEN_EXR'; im.save(); im=bpy.data.images.load(t+'/n.exr'); im.colorspace_settings.name='Non-Color'
    g=bpy.data.node_groups.new('c','CompositorNodeTree'); s.compositing_node_group=g; g.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); i=g.nodes.new('CompositorNodeImage'); i.image=im; d=g.nodes.new('CompositorNodeDenoise'); o=g.nodes.new('NodeGroupOutput')
    for k in d.inputs:
        if k.name=='HDR': k.default_value=hdr
    g.links.new(i.outputs[0],d.inputs[0]); g.links.new(d.outputs[0],o.inputs[0]); c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); bpy.context.collection.objects.link(c); s.camera=c
    s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=w,h,100; s.render.use_compositing=True; s.view_settings.view_transform='Raw'; s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_depth='32'; s.render.filepath=t+'/o.exr'; bpy.ops.render.render(write_still=True)
    r=bpy.data.images.load(t+'/o.exr'); r.colorspace_settings.name='Non-Color'; b=np.empty(w*h*4,'f4'); r.pixels.foreach_get(b); [os.remove(t+'/'+f) for f in os.listdir(t)]; os.rmdir(t); return b.reshape(h,w,4)[:,:,:3]
if __name__=='__main__':
    import sys,time; from PIL import Image
    a=np.load(sys.argv[1]); a=a.reshape(2560,2560,-1)[:,:,:3]; t=time.time(); b=clean(a); print('%.1f s'%(time.time()-t),a.mean((0,1)),b.mean((0,1)),'largest change of a corner pixel',np.abs(b[:4,:4]-a[:4,:4]).max())
    e=lambda x:(np.clip(x/3,0,1)**(1/2.2)*255).astype('u1')[::-1]; k=(slice(1300,1700),slice(700,1300)); Image.fromarray(np.hstack([e(a)[k],e(b)[k]])).save(sys.argv[2])
