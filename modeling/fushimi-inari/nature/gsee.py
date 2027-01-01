"""Only the plants of the fox or the gate picture, in the camera and light of that picture, beside the photograph. gsee.py <fox|gate> <out.png> box=x0,y0,x1,y1 [zoom=2] [spp=32] [f=1]. Also writes <out>_s.png: photo and ours at phone size"""
import sys,os; H_=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[H_+'/render',H_+'/match',H_+'/site',H_]
from seat import seat; seat(3.); from rk import *; import rk; from PIL import Image
k=dict(zoom=2.,spp=32.,f=1.,threads=3.); k.update({a:tuple(map(float,b.split(','))) if ',' in b else float(b) for a,b in (x.split('=') for x in sys.argv[3:])}); fox=sys.argv[1]=='fox'; import plan
if fox: import kitsune as P; W0,H0=1280,1707; PH='kitsune01_key'; names=('foxtree',); more=['gateside/house','gateside/lantern']
else: import romon as P; W0,H0=1280,847; PH='romon05_roumon1'; names=('gateplants',); more=[]
s=P.SHOT; import mats
def vary_(name,old=mats.foliage,ramp=mats.Net.ramp):      # what render/mats.py should do: brightness from plant to plant follows `vary` too
    v=.2*min(1.,LEAVES.get(name,{}).get('vary',1.)); mats.Net.ramp=lambda s,x,a,b,lo=0.,hi=1.,smooth=True: ramp(s,x,a,b,*((1-v,1+v) if (lo,hi)==(.8,1.2) else (lo,hi)),smooth); m=old(name); mats.Net.ramp=ramp; return m
mats.foliage=vary_; w,h=int(W0*k['f']),int(H0*k['f']); S=start(int(k['spp']),.02,int(k['threads']),w,h); S.render.use_simplify=True; S.cycles.texture_limit_render='1024'; WET['v']=0.
if fox: P.backdrop(s); G_=json.load(open(OUT+'/place_gateside.json')); near=[e for e in G_ if e['geo'] in more]
else:
    sky(150,38,tint=(.98,1.,1.04),**s['sky']); g='approach/'; near=[e for e in json.load(open(OUT+'/place_approach.json')) if e['geo'] in (g+'front_walls',g+'front_beds',g+'front_kerbs',g+'front_sides')]; m=Mesh(); from kit import block; M_=plan.at('gate'); block(m,(-30,-3.,0),(30,-2.5,3.55),'wood_dark',M=M_,tint=(.5,.5,.5)); put(m,name='corridor')
for e in near+[e for n in names for e in json.load(open(OUT+'/place_%s.json'%n))]: put(e['geo'],np.r_[np.array(e['m'],float).reshape(3,4),[[0,0,0,1]]])
put('land/near') if fox else None; print('triangles %.2f M, objects %d'%(sum(len(m.polygons) for m in bpy.data.meshes)/1e6,len(bpy.data.objects)),flush=True)
camera(P.cam(),P.look(),s['mm'],None,None,s['roll']); S.cycles.filter_width=1.2; b=tuple(map(int,k['box'])); R=S.render; R.use_border=True; R.use_crop_to_border=False; R.border_min_x,R.border_max_x=max(0,b[0]-8)/W0,min(W0,b[2]+8)/W0; R.border_min_y,R.border_max_y=1-min(H0,b[3]+8)/H0,1-max(0,b[1]-8)/H0
o=sys.argv[2]; shoot(o+'.exr'); import dev; a=dev.load(o+'.exr'); os.remove(o+'.exr'); P.jpg(a,o+'.jpg',**s['dev']); u=Image.open(o+'.jpg').convert('RGB').resize((W0,H0),Image.LANCZOS); ph=Image.open(WORK+'/refs/arch/%s.jpg'%PH).convert('RGB')
def side(x,y,z,f): x,y=[i.resize((int(i.width*z),int(i.height*z)),Image.LANCZOS) for i in (x,y)]; v=x.width>x.height*1.5; I=Image.new('RGB',(x.width,x.height*2+6) if v else (x.width*2+6,x.height)); I.paste(x,(0,0)); I.paste(y,(0,x.height+6) if v else (x.width+6,0)); I.save(f)
side(ph.crop(b),u.crop(b),k['zoom'],o); q=ph.copy(); q.paste(u.crop(b),b[:2]); side(ph.resize((400,int(400*H0/W0)),Image.LANCZOS),q.resize((400,int(400*H0/W0)),Image.LANCZOS),1,o[:-4]+'_s.png')
st=lambda I:np.asarray(I.crop(b),float).reshape(-1,3); print('photo mean',st(ph).mean(0).round(),'std %.0f'%st(ph).mean(1).std(),'| ours',st(u).mean(0).round(),'std %.0f'%st(u).mean(1).std()); print('saved raw')
