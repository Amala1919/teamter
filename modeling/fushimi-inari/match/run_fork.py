"""Takes the picture `q_fork` and lays it beside the photograph: run_fork.py <out folder> [spp=] [w=] [thr=] [threads=] [crop=x0,y0,x1,y1 in pixels of the photograph] [tl=] [only=1: without plants] [gb=]"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../render',H+'/..']
k=dict(spp=24.,w=1280.,thr=.05,threads=3.,tl=2048.,gb=8.,crop=None); out=sys.argv[1]; k.update({a:(tuple(map(float,b.split(','))) if ',' in b else float(b)) for a,b in (x.split('=') for x in sys.argv[2:])})
from seat import seat; seat(k['gb'],'q_fork')
from rk import *; import doublepath,shots,time; from mats import WET,FLOOR
def small_textures(n,keep=('q7_','honou','donor')):
    """only what stands right before the camera (q7_*) keeps its large pictures; all others come as copies of n pixels: saves about 2 GB"""
    from PIL import Image; D=os.path.join(os.path.dirname(TEX),'tex_%d'%n); os.makedirs(D,exist_ok=True); c=0
    for im in bpy.data.images:
        f=bpy.path.abspath(im.filepath); b=os.path.basename(f)
        if not os.path.isfile(f) or b.startswith(keep): continue
        q=Image.open(f); w,h=q.size
        if max(w,h)<=n: continue
        o=os.path.join(D,b); e=n/max(w,h)
        if not os.path.exists(o) or os.path.getmtime(o)<os.path.getmtime(f): q.resize((round(w*e),round(h*e)),Image.LANCZOS if q.mode in('RGB','L','RGBA') else Image.NEAREST).save(o+'.t',format='JPEG' if b.endswith('jpg') else 'PNG',**(dict(quality=93) if b.endswith('jpg') else {})); os.replace(o+'.t',o)
        im.filepath=o; c+=1
    print('textures made smaller',c,'of',len(bpy.data.images),flush=True)
s=doublepath.SHOT; k['plants']=0 if k.get('only') else 1; WET['v']=s['wet']; FLOOR.update(s['floor']); w=int(k['w']); h=round(w*853/1280); S=start(int(k['spp']),k['thr'],int(k['threads']),w,h); S.render.use_simplify=True; S.cycles.texture_limit_render=str(int(k['tl'])); t=time.time(); shots.scene(s,k); small_textures(1024); print('built in %.0f s'%(time.time()-t),flush=True)
if k['crop']: x0,y0,x1,y1=k['crop']; R=S.render; R.use_border=R.use_crop_to_border=True; R.border_min_x,R.border_max_x,R.border_min_y,R.border_max_y=x0/1280,x1/1280,1-y1/853,1-y0/853
os.makedirs(out,exist_ok=True); n='/q_fork%s'%('_c' if k['crop'] else ''); f=H+'/fork_sky.json'
if os.path.exists(f) and k.get('sky',1):      # two exposures added up: trees that shade, and the light that their thin crowns let through (relight.py)
    import json; from relight import sky_image,sky_world,tree_shade,gap; from fork_dev import exr; J=json.load(open(f)); s_=0; c_=bpy.context; c_.view_layer.cycles.denoising_store_passes=True; q_=c_.scene.render.image_settings; hasattr(q_,'media_type') and setattr(q_,'media_type','MULTI_LAYER_IMAGE'); q_.file_format='OPEN_EXR_MULTILAYER'; q_.color_depth='16'; q_.exr_codec='ZIP'; raw=0; c_.view_layer.use_pass_mist=True; L_=[gap(a,v) for a,v in J.get('gaps',{}).items() if v>0]
    for q,part in ((True,'shade'),(False,'open')):
        if max(J[part])<=0: continue
        [setattr(o,'hide_render',not q) for o in L_]; tree_shade(q); sky_world(sky_image(J[part],doublepath.SF.AN),seen=J.get('seen',0) if q else 0); ms=c_.scene.world.mist_settings; ms.start=24.; ms.depth=50.; ms.falloff='LINEAR'; shoot(out+n+'_%s.exr'%part); f_=out+n+'_%s.exr'%part; s_=s_+exr(f_,'Combined'); raw=raw+exr(f_,'Noisy Image'); mist=exr(f_,'Mist')
    np.savez_compressed(out+n+'.npz',a=s_.astype('f4'),raw=raw.astype('f4'),mist=mist[...,0].astype('f2'),seen=float(J.get('seen',0))); print('added up',out+n+'.npz')
else: shoot(out+n+'.exr')
