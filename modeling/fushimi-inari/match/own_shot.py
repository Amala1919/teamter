"""One of the own pairs, with only what this picture can see: own_shot.py <shot> <folder> [w= spp= threads= tl= gb= thr= box=x0,y0,x1,y1 (pixels of the photograph)]"""
import sys,os; from seat import seat
k=dict(spp=16,w=640,thr=.03,threads=2,tl=2048,gb=4.5,box=None); 
for x in sys.argv[3:]: a,b=x.split('='); k[a]=tuple(map(float,b.split(','))) if ',' in b else float(b)
PEAK=dict(qt_31=(7.95,8.3),qt_03=(7.75,8.2),qt_15=(9.27,9.8),qt_04=(8.32,8.7),m_qt_15=(9.10,9.6),m_qt_31=(7.16,7.9),m_qt_03=(7.06,7.9),**{n:(5.73,6.3) for n in ('hill_up','hill_out','hill_down','hill_foot','sq_front','sq_side','tun_old','tun_new','tun_slot','hill_near','c_v04','c_v06','c_v09','c_v11','c_v14','c_v16')})      # GB: highest measured at w=1600 with the full pictures (1 January 2027), and what is asked for. With tl=2800 less; see own_peak.json. The everyday views hill_* and sq_*: 5.73 measured on tun_old at w=780 with the small pictures, only for that size. Never ask for less than was measured: others share the machine
PJ=os.path.dirname(os.path.abspath(__file__))+'/own_peak.json'; import json; PK=json.load(open(PJ)) if os.path.exists(PJ) else {}; KEY='%s w=%d tl=%d'%(sys.argv[1],k['w'],k['tl'])
k['gb']=max(k['gb'],PK[KEY]+.5) if KEY in PK else max(k['gb'],8.6 if KEY=='qt_15 w=1500 tl=2800' else PEAK.get(sys.argv[1],(0,9.))[1])      # qt_15 with tl=2800 took 7.31 at w=720; the larger picture adds about .5 (as in qt_31: 6.28 to 6.76), and a margin
k['gb']=max(k['gb'],9.1) if k['tl']==2048 and k['w']<1000 and KEY not in PK else k['gb']      # small pictures with surfaces of 2048 points: 8.55 measured on c_v11
seat(k['gb'],'qt '+sys.argv[1]); import time,resource; T0=time.time()
from shots import *; import own_rows as rows,shots
def own(s,k):
    c=s['cam'](); near=c[:2]; view(c,s['look'](),s['mm'],k['w'] if s['size'][0]>s['size'][1] else k['w']*s['size'][1]/s['size'][0]); L=dict(LIGHT[s['light']]); L.update(s.get('sky',{})); sky(**L)
    for n in ('land/near',)+tuple('stone/'+x for x in s.get('ways',('left','right'))+tuple(os.path.basename(f)[:-4] for f in glob.glob(GEO+'/stone/fork*.npz'))): put(n)
    layout(['torii'],near,s.get('torii',34.)); LIT['v']='_off'; LIT['swap']=s.get('swap',{}); LIT['near']=s.get('near',14.); LIT['skip']=s.get('skip'); LIT['clear']=LIT['clear'][:2]+[(float(x),float(y),1.25) for l in (RIGHT,LEFT) for x,y in l.p[::6]]; LIT['sun']=s['sunny']() if s.get('sunny') else None
    for n,r in dict(strip=s.get('strip',24),props=s.get('props',22),extra=s.get('extra',24),trees=s.get('trees',55),under=s.get('under',22),leaves=s.get('leaves',14)).items():
        if r: layout([n],near,r)
    if s.get('more'): s['more'](k)
    for g_,c_ in s.get('dim',{}).items():      # stone that stands darker on this day
        for me in {o.data for o in bpy.context.scene.objects if o.type=='MESH' and g_ in o.name+o.data.name}:
            at_=me.attributes.get('tint'); v_=np.empty(len(at_.data)*(4 if 'COLOR' in at_.data_type else 3),'f4'); ky='color' if 'COLOR' in at_.data_type else 'vector'; at_.data.foreach_get(ky,v_); v_=v_.reshape(len(at_.data),-1); v_[:,:3]*=c_; at_.data.foreach_set(ky,v_.ravel()); print('dimmed',me.name)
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

if k['w']<1000: mats.SMALL.update(tl=int(k['tl']) if k['tl'] in(1024,2048) else 1024,sign=.5); k['tl']=0      # small test pictures: shrunken copies from disk
if k['tl']==2800: import own_tex; own_tex.main(); mats.TEX=own_tex.OUT_; k['tl']=0      # smaller copies from disk: nothing large is ever loaded
S=start(int(k['spp']),k['thr'],int(k['threads']),w,h); S.cycles.diffuse_bounces=int(s.get('bounce',8)); S.cycles.max_bounces=12; own(s,dict(k,w=w if not up else w)); small(int(k['tl']))
for key,val in s.get('cycles',{}).items(): setattr(S.cycles,key,val)
if k['box']: x0,y0,x1,y1=k['box']; S.render.use_border=S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x=x0/W,x1/W; S.render.border_min_y,S.render.border_max_y=1-y1/H_,1-y0/H_
print('built in %.0f s'%(time.time()-T0),flush=True); f='%s/%s%s'%(out,name,'_box' if k['box'] else ''); shoot(f+'.exr'); import dev; a=dev.load(f+'.exr'); np.save(f+'.npy',a.astype('f4')); print('peak %.2f GB, all in all %.0f s'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,time.time()-T0),flush=True)
PK=json.load(open(PJ)) if os.path.exists(PJ) else {}; PK[KEY]=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,2); json.dump(PK,open(PJ,'w'),indent=0) if not k['box'] else None
