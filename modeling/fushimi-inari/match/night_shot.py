"""The night picture qt_33 (black and white, one lantern; stands beside photograph 33).
How to make it again, in this order:
  1. photograph read: match/q33.py (edges of the paving, joints, beams in pixels) -> camera, course and posts in match/night33.json (night_rows.py)
  2. parts: night_own.py sheet stone strips litter paving torii list   (all without Blender, under 2 minutes; `list` last, it writes out/place_night33.json with camera and lantern)
  3. render: night_shot.py <folder> w=1440 spp=60 thr=.01 tl=2048 gb=5.6 threads=4 name=qt_33   (measured peak 5.2 to 5.5 GB; 15 to 25 minutes on 3 to 4 cores)
  4. develop: night_dev.py qt_33 <folder>/qt_33.npy <out.jpg> fit   (writes <out>_pair.png for looking; numbers in night_grade.json)
Options: w spp threads tl gb thr box=x0,y0,x1,y1 (pixels of the photograph: renders only this part, at the same place and size) coat rough foot lamp pane relief ripple clamp dn=0 (no noise filter).
Learnt: indirect light is clamped very low (clamp=.05), because the scene is so dark; with 6 the noise filter frayed every edge. The stones beside the posts belong to the stretch of photograph 04 in the shared model, so only torii from s 25.7 to 36 go there (night_merge.py).
Open: the near floor is too light in the scene; night_dev.burn() darkens the foreground by a plain gradient of at most 30 %. To be looked for: second lantern (lamp2) too strong or too near, or the dry stone too pale."""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../render']; from seat import seat
k=dict(spp=16,w=640,thr=.02,threads=2,tl=2048,gb=5.,box=None,coat=.9,rough=.04,foot=.5,cn=.012,ci=1.75,bn=.10,cr=.30,base=.42,br=.50,lamp=1.,pane=45.,relief=.62,tint=1.,f=12.,focus=7.5,lamp2=.55,ripple=.7,clamp=.05,dn=1.,seed=0,down=.16,around=1,sky=2e-5,name='qt_33')
for x in sys.argv[2:]: a,b=x.split('='); k[a]=tuple(map(float,b.split(','))) if ',' in b else b if a=='name' else float(b)
seat(k['gb'],'night 33'); import time,resource; T0=time.time()
from rk import *; import rk,mats,json,night_own as NO; mats.SIGNS['donor']=NO.SIGN; mats.MAT['n33_stone']=dict(NO.STONE,n_gain=float(k['relief'])); mats.MAT['n33_dull']=dict({a_:b_ for a_,b_ in mats.MAT['shu_mid'].items() if a_ not in('n','r')},coat=0.,rough=.5,macro=0.,dirt=0.,moss=0.); J=json.load(open(OUT+'/place_night33.json')); q=J['cam']
WET['v']=0.; mats.MAT['n33_gloss']=dict(mats.MAT['n33_dull'],coat=1.,coat_rough=.07,rough=.20); FLOOR.update(dry=1,tint=(k['tint'],)*3,relief=k['relief']); GLOSS.update(coat=k['coat'],rough=k['rough'],foot=k['foot'])
w=int(k['w']); S=start(int(k['spp']),k['thr'],int(k['threads']),w,w); S.cycles.diffuse_bounces=6; S.cycles.glossy_bounces=4; S.cycles.max_bounces=9; S.cycles.sample_clamp_indirect=k['clamp']; S.cycles.sample_clamp_direct=0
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
m=Mesh.load(GEO+'/props/n33_lamp.npz'); m.b={b:B for b,B in m.b.items() if B['n'][0]}; o=put(m,L,name='lantern'); o.visible_shadow=False; o.visible_glossy=o.visible_diffuse=False; p=(L@np.array([0,0,-.145,1]))[:3]; bulb=lamp(p,1.35*k['lamp'],color=(1,.66,.34),r=.034)
no=bpy.data.collections.new('not lit by the bulb'); no.objects.link(bpy.data.objects['lantern']); bulb.light_linking.receiver_collection=no; no.collection_objects[0].light_linking.link_state='EXCLUDE'      # roof and frame are opaque: from outside they never see the bulb
e=.075; rf=Mesh(); rf.add('solid',np.array([(-e,-e,-.085),(e,-e,-.085),(e,e,-.085),(-e,e,-.085)]),np.array([(0,1,2),(0,2,3)]),np.zeros((4,2)),'sumi',nrm=np.array([(0,0,1.)]*4)); o=put(rf,L,name='roof'); o.visible_camera=o.visible_diffuse=o.visible_glossy=False      # the cap under the roof
for m_ in bpy.data.materials:
    if m_.name=='solid:n33_gloss': pb=next(x for x in m_.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); pb.inputs['Specular IOR Level'].default_value=.9; pb.inputs['Coat IOR'].default_value=2.0
for m_ in bpy.data.materials:      # the varnish lies smoother than the wood under it
    if m_.name[:10]=='solid:shu_':
        nt=m_.node_tree; pb=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); nm=[x for x in nt.nodes if x.type=='NORMAL_MAP']
        pb.inputs['Coat IOR'].default_value=k['ci']; pb.inputs['Specular IOR Level'].default_value=k['base']
        rl=pb.inputs['Roughness'].links
        if rl: nt.links.remove(rl[0]); pb.inputs['Roughness'].default_value=k['cr']      # one even shine under the varnish: a picture of roughness made the lights fray
        for l_ in list(pb.inputs['Coat Normal'].links): nt.links.remove(l_)
        for x in nm: x.inputs['Strength'].default_value=k['bn']
        if nm and k['cn']: x=nt.nodes.new('ShaderNodeNormalMap'); x.uv_map=nm[0].uv_map; nt.links.new(nm[0].inputs['Color'].links[0].from_socket,x.inputs['Color']); x.inputs['Strength'].default_value=k['cn']; nt.links.new(x.outputs[0],pb.inputs['Coat Normal'])
        # lacquer laid on by hand: every post its own ripples and dents, its own shine
        g=Net(nt); oi=nt.nodes.new('ShaderNodeObjectInfo').outputs['Random']; ge=nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']; mp=nt.nodes.new('ShaderNodeMapping'); nt.links.new(ge,mp.inputs[0]); mp.inputs[3].default_value=(1.,1.,.55); n1=g.noise(mp.outputs[0],38.,3,.55); n2=g.noise(mp.outputs[0],9.,2,.5); r1=g.math('POWER',g.math('FRACT',g.math('MULTIPLY',oi,17.3)),2.2); r2=g.math('FRACT',g.math('MULTIPLY',oi,41.7)); bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1.; g.put(g.math('MULTIPLY',g.math('ADD',.00006,g.math('MULTIPLY',r1,.00085)),k['ripple']),bp.inputs['Distance']); g.put(g.math('ADD',n1,g.math('MULTIPLY',n2,1.6)),bp.inputs['Height']); cn_=pb.inputs['Coat Normal'].links; cn_ and nt.links.new(cn_[0].from_socket,bp.inputs['Normal']); nt.links.new(bp.outputs[0],pb.inputs['Coat Normal']); g.put(g.ramp(r2,0.,1.,.45,1.,False),pb.inputs['Coat Weight']); g.put(g.ramp(g.math('FRACT',g.math('MULTIPLY',oi,73.1)),0.,1.,.032,.085,False),pb.inputs['Coat Roughness'])
c_=NO.load(); p2=c_.at(20.2,.15)[0]+np.array([0,0,1.62]); lamp(p2,1.35*k['lamp']*k['lamp2'],color=(1,.66,.34),r=.05)      # the next lantern, out of sight behind the bend: it draws thin lights along the far posts
S.cycles.seed=int(k['seed']); S.cycles.use_denoising=bool(k['dn'])
ld=bpy.data.lights.new('down','AREA'); ld.shape='DISK'; ld.size=.13; ld.energy=1.35*k['lamp']*k['down']; ld.color=(1,.66,.34); od=bpy.data.objects.new('down',ld); od.location=p-np.array([0,0,.05]); od.visible_glossy=od.visible_camera=False; S.collection.objects.link(od)      # the white roof inside throws its light down (an area light looks down by itself)
print('triangles %.2f M'%(sum(len(m.polygons) for m in bpy.data.meshes)/1e6),flush=True); camera(q['p'],q['look'],q['mm'],k['f'],k['focus'],q['roll'],(0.,q['cy']/1280))
def small(tl):
    if not tl: return
    for im in bpy.data.images:
        n=os.path.basename(im.filepath); w_,h_=im.size
        if n[:5]=='sign_' or n[:4]=='n33_' or not w_: continue
        l=tl if n[:4] in('shu_','sumi','gran','pebb','soil') else tl//2; f=l/max(w_,h_)
        if f<1: im.scale(max(1,round(w_*f)),max(1,round(h_*f)))
small(int(k['tl']))
if k['box']: x0,y0,x1,y1=k['box']; S.render.use_border=S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x=x0/1280,x1/1280; S.render.border_min_y,S.render.border_max_y=1-y1/1280,1-y0/1280
print('built in %.0f s'%(time.time()-T0),flush=True); f='%s/%s'%(sys.argv[1],k['name']); shoot(f+'.exr'); import dev; np.save(f+'.npy',dev.load(f+'.exr').astype('f4')); print('peak %.2f GB, all in all %.0f s'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,time.time()-T0),flush=True)
