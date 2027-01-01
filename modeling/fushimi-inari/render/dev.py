"""Develops an EXR: dev.py in.exr out.jpg [exposure=0] [look='Medium High Contrast'] [warm=0] [bloom=.05] [vig=.35] [grain=.008] [sat=1] [shadow=r,g,b] [light=r,g,b] [size=w]"""
import sys,os,bpy,numpy as np; from scipy.ndimage import gaussian_filter,zoom
def load(f): i=bpy.data.images.load(f); w,h=i.size; a=np.empty(w*h*4,'f4'); i.pixels.foreach_get(a); bpy.data.images.remove(i); return a.reshape(h,w,4)[::-1,:,:3].astype('f8')
def develop(a,out,exposure=0.,look='Medium High Contrast',warm=0.,bloom=.05,vig=.35,grain=.008,sat=1.,shadow=(1,1,1),light=(1,1,1),quality=94,size=None,pivot=.18,orange=0.,black=0.):
    a=a*2.**exposure; h,w=a.shape[:2]; a=a*np.array([1+.10*warm,1.,1-.12*warm])
    if bloom:      # light spills round what is bright: three widths, added in proportion
        b=np.minimum(a,60.); s=max(1,w//960); q=b[::s,::s]; acc=sum(k*np.stack([gaussian_filter(q[...,c],w/s*r) for c in range(3)],-1) for k,r in ((.5,.004),(.3,.014),(.2,.045))); acc=np.stack([zoom(acc[...,c],(h/acc.shape[0],w/acc.shape[1]),order=1)[:h,:w] for c in range(3)],-1); a=a*(1-bloom)+acc*bloom
    Y,X=np.mgrid[0:h,0:w]; r2=((X/w-.5)**2+((Y/h-.5)*h/w)**2)/.25/(1+(h/w)**2); a=a*(1/(1+vig*r2)**2)[...,None]
    l=a@np.array([.2126,.7152,.0722]); t=(l/(l+pivot))[...,None]; a=a*(np.array(shadow)*(1-t)+np.array(light)*t); l=(a@np.array([.2126,.7152,.0722]))[...,None]; a=np.maximum(l+(a-l)*sat,0)
    if orange: r,g_,b_=a[...,0],a[...,1],a[...,2]; k=np.clip((r-np.maximum(g_,b_))/np.maximum(r,1e-6),0,1)**2; a[...,1]=g_+orange*k*r; a[...,2]=b_*(1-.5*orange*k)      # reds lean to orange, nothing else moves
    if black: a=np.maximum(a-black,0)
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - '+look if look!='None' else 'None'; im=bpy.data.images.new('x',w,h,float_buffer=True); im.pixels.foreach_set(np.concatenate([a,np.ones((h,w,1))],2)[::-1].astype('f4').ravel()); S.render.image_settings.file_format='PNG'; S.render.image_settings.color_depth='16'; tmp=out+'.tmp.png'; im.save_render(tmp,scene=S)
    i=bpy.data.images.load(tmp); i.colorspace_settings.name='Non-Color'; W,H=i.size; q=np.empty(W*H*4,'f4'); i.pixels.foreach_get(q); q=q.reshape(H,W,4)[::-1,:,:3]; os.remove(tmp)
    if grain: r=np.random.default_rng(1); n=gaussian_filter(r.normal(0,1,(H,W)),.6*w/1920); n/=n.std(); q=q+(n*grain*(1.2-q.mean(2)))[...,None]
    from PIL import Image
    p=Image.fromarray((q.clip(0,1)*255+r.uniform(0,1,q.shape) if grain else q.clip(0,1)*255+.5).clip(0,255).astype('u1'))
    if size: p=p.resize((int(size),int(round(int(size)*H/W))),Image.LANCZOS)
    p.save(out,quality=quality,subsampling=0) if out.endswith('jpg') else p.save(out); print('developed',out,p.size,'mean %.0f  over %.2f%%  under %.2f%%'%(q.mean()*255,(q.max(2)>.985).mean()*100,(q.max(2)<.02).mean()*100),flush=True)
if __name__=='__main__':
    k={}
    for x in sys.argv[3:]: a,b=x.split('='); k[a]=tuple(map(float,b.split(','))) if ',' in b else b if a=='look' else float(b)
    develop(load(sys.argv[1]),sys.argv[2],**k)
