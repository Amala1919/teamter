"""The night picture qt_33: night_shot.py <folder> [w= spp= threads= tl= gb= thr= box=x0,y0,x1,y1 (pixels of the photograph) coat= rough= foot= lamp= pane= relief=]"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../render']; from seat import seat
k=dict(spp=16,w=640,thr=.02,threads=2,tl=2048,gb=5.,box=None,coat=.9,rough=.05,foot=.5,cn=.05,lamp=1.,pane=22.,relief=.5,tint=1.,f=14.,focus=8.5,around=1,sky=2e-5,name='qt_33')
for x in sys.argv[2:]: a,b=x.split('='); k[a]=tuple(map(float,b.split(','))) if ',' in b else b if a=='name' else float(b)
seat(k['gb'],'night 33'); import time,resource; T0=time.time()
from rk import *; import rk,mats,json,night_own as NO; mats.SIGNS['donor']=NO.SIGN; mats.MAT['n33_stone']=dict(NO.STONE,n_gain=float(k['relief'])); J=json.load(open(OUT+'/place_night33.json')); q=J['cam']
WET['v']=0.; FLOOR.update(dry=1,tint=(k['tint'],)*3,relief=k['relief']); GLOSS.update(coat=k['coat'],rough=k['rough'],foot=k['foot'])
w=int(k['w']); S=start(int(k['spp']),k['thr'],int(k['threads']),w,w); S.cycles.diffuse_bounces=6; S.cycles.glossy_bounces=4; S.cycles.max_bounces=9; S.cycles.sample_clamp_indirect=6; S.cycles.sample_clamp_direct=0
view(q['p'],q['look'],q['mm'],w); wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(.35,.5,1,1); wd.node_tree.nodes['Background'].inputs[1].default_value=k['sky']
put('stone/n33'); put('plants/n33_litter')
if k['around']: put('land/near')
mat=lambda e:np.r_[np.array(e['m'],float).reshape(3,4),[[0,0,0,1]]]
for e in J['torii']: put(e['geo'],mat(e),ins=e['ins'])
cam=np.array(q['p']); D={}
for e in J['strip']: d=max(1.,np.linalg.norm(mat(e)[:3,3]-cam)-.4); D[e['geo']]=min(D.get(e['geo'],99),d)
for e in J['strip']: put(e['geo'],mat(e),dist=D[e['geo']])
L=np.array(J['lantern']).reshape(4,4); sc=np.linalg.norm(L[:3,0])
if k['around']:      # leaves and low plants behind the posts, as they lie in the shared model
    for n,r in (('under',9.),('leaves',7.)):
        for e in json.load(open(OUT+'/place_%s.json'%n)):
            M=mat(e)
            if np.hypot(M[0,3]-L[0,3],M[1,3]-L[1,3])<r and NO.ground(M[:2,3][None])[0]<M[2,3]+1.:
                c_=NO.LEFT.sd(M[:2,3])[1][0]
                if abs(c_)>1.15: put(e['geo'],M,dist=max(3.,np.linalg.norm(M[:3,3]-cam)-1),**{a:b for a,b in e.items() if a not in('geo','m')})
m=Mesh.load(GEO+'/props/lantern_black_on.npz'); [B.__setitem__('glow',[g*k['pane'] for g in B['glow']]) for B in m.b.values()]; m.b={b:B for b,B in m.b.items() if B['n'][0]}; o=put(m,L,name='lantern'); o.visible_shadow=False; p=(L@np.array([0,0,-.235,1]))[:3]; lamp(p,1.35*k['lamp'],color=(1,.66,.34),r=.045)
      # the lantern is open below: only its roof keeps the light back
e=.151*1.0; rf=Mesh(); rf.add('solid',np.array([(-e,-e,-.158),(e,-e,-.158),(e,e,-.158),(-e,e,-.158)]),np.array([(0,1,2),(0,2,3)]),np.zeros((4,2)),'sumi',nrm=np.array([(0,0,1.)]*4)); o=put(rf,L,name='roof'); o.visible_camera=o.visible_diffuse=o.visible_glossy=False
for m_ in bpy.data.materials:      # the varnish lies smoother than the wood under it
    if m_.name[:10]=='solid:shu_':
        nt=m_.node_tree; pb=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); nm=[x for x in nt.nodes if x.type=='NORMAL_MAP']
        for l_ in list(pb.inputs['Coat Normal'].links): nt.links.remove(l_)
        if nm and k['cn']: x=nt.nodes.new('ShaderNodeNormalMap'); x.uv_map=nm[0].uv_map; nt.links.new(nm[0].inputs['Color'].links[0].from_socket,x.inputs['Color']); x.inputs['Strength'].default_value=k['cn']; nt.links.new(x.outputs[0],pb.inputs['Coat Normal'])
print('triangles %.2f M'%(sum(len(m.polygons) for m in bpy.data.meshes)/1e6),flush=True); camera(q['p'],q['look'],q['mm'],k['f'],k['focus'],q['roll'],(0.,q['cy']/1280))
def small(tl):
    if not tl: return
    for im in bpy.data.images:
        n=os.path.basename(im.filepath); w_,h_=im.size
        if n[:5]=='sign_' or not w_: continue
        l=tl if n[:4] in('shu_','sumi','gran','pebb','soil') else tl//2; f=l/max(w_,h_)
        if f<1: im.scale(max(1,round(w_*f)),max(1,round(h_*f)))
small(int(k['tl']))
if k['box']: x0,y0,x1,y1=k['box']; S.render.use_border=S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x=x0/1280,x1/1280; S.render.border_min_y,S.render.border_max_y=1-y1/1280,1-y0/1280
print('built in %.0f s'%(time.time()-T0),flush=True); f='%s/%s'%(sys.argv[1],k['name']); shoot(f+'.exr'); import dev; np.save(f+'.npy',dev.load(f+'.exr').astype('f4')); print('peak %.2f GB, all in all %.0f s'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,time.time()-T0),flush=True)
