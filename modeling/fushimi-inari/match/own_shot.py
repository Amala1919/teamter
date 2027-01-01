"""One of the own pairs, with only what this picture can see: own_shot.py <shot> <folder> [w= spp= threads= tl= gb= thr= box=x0,y0,x1,y1 (pixels of the photograph)]"""
import sys,os; from seat import seat
k=dict(spp=16,w=640,thr=.03,threads=2,tl=2048,gb=4.5,box=None); 
for x in sys.argv[3:]: a,b=x.split('='); k[a]=tuple(map(float,b.split(','))) if ',' in b else float(b)
seat(k['gb'],'qt '+sys.argv[1]); import time,resource; T0=time.time()
from shots import *; import own_rows as rows,shots
def own(s,k):
    c=s['cam'](); near=c[:2]; view(c,s['look'](),s['mm'],k['w'] if s['size'][0]>s['size'][1] else k['w']*s['size'][1]/s['size'][0]); L=dict(LIGHT[s['light']]); L.update(s.get('sky',{})); sky(**L)
    for n in ('land/near',)+tuple('stone/'+x for x in s.get('ways',('left','right'))+tuple(os.path.basename(f)[:-4] for f in glob.glob(GEO+'/stone/fork*.npz'))): put(n)
    layout(['torii'],near,s.get('torii',34.)); LIT['v']='_off'; LIT['swap']=s.get('swap',{}); LIT['near']=s.get('near',14.); LIT['skip']=s.get('skip'); LIT['clear']=LIT['clear'][:2]+[(float(x),float(y),1.25) for l in (RIGHT,LEFT) for x,y in l.p[::6]]; LIT['sun']=s['sunny']() if s.get('sunny') else None
    for n,r in dict(strip=s.get('strip',24),props=s.get('props',22),extra=s.get('extra',24),trees=s.get('trees',55),under=s.get('under',22),leaves=s.get('leaves',14)).items():
        if r: layout([n],near,r)
    if s.get('more'): s['more'](k)
    print('triangles %.2f M'%(sum(len(m.polygons) for m in bpy.data.meshes)/1e6),flush=True); camera(c,s['look'](),s['mm'],s.get('f'),s.get('focus'),s.get('roll',0),s.get('shift',(0,0)))
def small(tl):
    """pictures shrunk in memory: wood, paint and stone up to tl, the rest half of it, lettering whole (a limit for all would make mush of the sheets with sixty texts)"""
    if not tl: return
    for im in bpy.data.images:
        n=os.path.basename(im.filepath); w_,h_=im.size
        if n[:5]=='sign_' or not w_: continue
        l=tl if n[:4] in('shu_','sumi','gran','pebb','soil') else tl//2; f=l/max(w_,h_)
        if f<1: im.scale(max(1,round(w_*f)),max(1,round(h_*f)))
name,out=sys.argv[1:3]; s=rows.SHOT[name]; import mats; mats.SIGNS['donor']=mats.SIGNS.get(s.get('sheet','donor'),mats.SIGNS['donor']); W,H_=s['size']; up=H_>W; w=int(k['w']); w,h=(round(w*W/H_),w) if up else (w,round(w*H_/W)); WET['v']=s.get('wet',0.); FLOOR.update(s.get('floor',{})); GLOSS.update(s.get('gloss',{}))
S=start(int(k['spp']),k['thr'],int(k['threads']),w,h); S.cycles.diffuse_bounces=int(s.get('bounce',8)); S.cycles.max_bounces=12; own(s,dict(k,w=w if not up else w)); small(int(k['tl']))
for key,val in s.get('cycles',{}).items(): setattr(S.cycles,key,val)
if k['box']: x0,y0,x1,y1=k['box']; S.render.use_border=S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x=x0/W,x1/W; S.render.border_min_y,S.render.border_max_y=1-y1/H_,1-y0/H_
print('built in %.0f s'%(time.time()-T0),flush=True); f='%s/%s%s'%(out,name,'_box' if k['box'] else ''); shoot(f+'.exr'); import dev; a=dev.load(f+'.exr'); np.save(f+'.npy',a.astype('f4')); print('peak %.2f GB, all in all %.0f s'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,time.time()-T0),flush=True)
