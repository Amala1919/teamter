"""Several plants side by side: row.py name+name*3... out.png gap=.5 [cols= az= el= dist= mm= at= light= spp= w= h= turn= wall=0 floor=soil exp= wet=]   ('_' = gap)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/render')
from rk import *; import dev
k=dict(gap=.5,cols=99.,az=0.,el=25.,dist=0.,mm=50.,light='hiru',spp=16,w=900,h=500,threads=1,turn=0.,wall=0,floor='soil',exp=None,at=None,wet=0.,mist=0.,sun=0.,sunel=0.)
for x in sys.argv[3:]: a,b=x.split('='); k[a]=b if a in('light','floor') else tuple(map(float,b.split(','))) if ',' in b else float(b)
from seat import seat; seat(2.5); WET['v']=k['wet']; start(int(k['spp']),.05,int(k['threads']),int(k['w']),int(k['h'])); S_=bpy.context.scene; S_.render.use_simplify=True; S_.cycles.texture_limit_render='1024'; N=sys.argv[1].split('+'); nc=int(min(k['cols'],len(N))); nr=-(-len(N)//nc); g=k['gap']
for i,n in enumerate(N):
    if n!='_': put('plants/'+n,place(((i%nc-(nc-1)/2)*g,(i//nc-(nr-1)/2)*g,0),np.radians(k['turn'])+(i*2.4 if k['turn']==1 else 0)))
m=Mesh(); R=60; zf=float(k.get('floorz',0)); m.add('solid',[(-R,-R,zf),(R,-R,zf),(R,R,zf),(-R,R,zf)],[(0,1,2),(0,2,3)],[(-R,-R),(R,-R),(R,R),(-R,R)],k['floor'],nrm=(0,0,1),size=(0,.5))
if k['wall']: m.add('solid',[(-R,.01,-3),(R,.01,-3),(R,.01,3),(-R,.01,3)],[(0,1,2),(0,2,3)],[(-R,-3),(R,-3),(R,3),(-R,3)],'granite_old',nrm=(0,-1,0))
put(m,name='stage'); c=A(*k['at']) if k['at'] else A(0,0,.05); a,e=np.radians(k['az']),np.radians(k['el']); d=k['dist'] or nc*g*1.15*k['mm']/36; camera(c+d*A(np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)),c,k['mm'])
if k['light']=='asa': sky(k['sun'] or 125,k['sunel'] or 12); E=-3.4
else: sky(k['sun'] or 215,k['sunel'] or 32); E=-4.6
if k['mist']: mist(k['mist'],(-40,-40,-.1),(40,40,30),.75)
f=sys.argv[2]; shoot(f+'.exr'); dev.develop(dev.load(f+'.exr'),f,exposure=E if k['exp'] is None else k['exp'],bloom=.03,vig=0,grain=0); os.remove(f+'.exr')
