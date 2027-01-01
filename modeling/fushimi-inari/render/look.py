"""One thing on a grey floor: look.py <geo or several with +> <out.png> [az= el= dist= mm= at=x,y,z light= spp= w= h= threads= wet= fig=1 exp=]"""
from rk import *; import dev
k=dict(az=30.,el=12.,dist=0.,mm=50.,light='hiru',spp=24,w=800,h=600,threads=1,wet=0.,fig=1,exp=None,at=None)
for x in sys.argv[3:]: a,b=x.split('='); k[a]=b if a=='light' else tuple(map(float,b.split(','))) if ',' in b else float(b)
from seat import seat; seat(2.)
WET['v']=k['wet']; S=start(int(k['spp']),.05,int(k['threads']),int(k['w']),int(k['h'])); lo=np.full(3,1e9); hi=-lo
for n in sys.argv[1].split('+'): o=put(n); V=np.empty(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',V); V=V.reshape(-1,3); lo=np.minimum(lo,V.min(0)); hi=np.maximum(hi,V.max(0)); print(n,'size',(V.max(0)-V.min(0)).round(3),'triangles',len(o.data.polygons))
c=(lo+hi)/2; c=A(*k['at']) if k['at'] else c; r=np.linalg.norm(hi-lo)/2; d=k['dist'] or r*k['mm']/36*2.5; a,e=np.radians(k['az']),np.radians(k['el']); camera(c+d*A(np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)),c,k['mm'])
m=Mesh(); R=max(r*12,20); z=min(0.,lo[2]) if lo[2]<-.5 else 0.; m.add('solid',[(-R,-R,z),(R,-R,z),(R,R,z),(-R,R,z)],[(0,1,2),(0,2,3)],[(-R,-R),(R,-R),(R,R),(-R,R)],'grey_floor',nrm=(0,0,1),tint=(.6,.6,.6))
if k['fig']:
    from kit import lathe
    x=hi[0]+.45; lathe(m,[(.10,0),(.13,.75),(.17,.95),(.13,1.1),(.19,1.35),(.06,1.42),(.05,1.45),(.085,1.5),(.085,1.56),(.03,1.6),(0,1.6)],'grey_figure',at=(x,0,z),n=16,tint=(.6,.6,.6))
put(m,name='stage')
if k['light']=='yoi': sky(245,-4,sun=0,strength=.5); lamp(c+A(-r,-r*1.2,r*.8),max(r*r*3,2)); E=5.
elif k['light']=='asa': sky(125-180+np.degrees(0)+180,12); E=-3.4
else: sky(215,32); E=-4.6
f=sys.argv[2]; shoot(f+'.exr'); dev.develop(dev.load(f+'.exr'),f,exposure=E if k['exp'] is None else k['exp'],bloom=.02,vig=0,grain=0); os.remove(f+'.exr')
