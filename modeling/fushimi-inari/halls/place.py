"""Hanging lanterns of the halls behind the gate -> out/place_halls.json (entries of others stay)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from wood_b import *; sys.path.insert(0,HERE+'/site'); from plan import at
R=np.random.default_rng(12); E=[]; add=lambda h,g,M:os.path.exists(GEO+'/%s.npz'%g) and E.append(dict(geo=g,m=[round(float(v),5) for v in (at(h)@M)[:3].ravel()],dry=1,by='b'))
for i,(x,y,a) in enumerate(PLACES_OUTER): add('outer','halls/zodiac_%d_off'%(i+1),move(x,y,3.535)@turn('z',math.degrees(a)+TURN_OUTER[i]))
for s in (-1,1): add('inner','halls/porch_lamp_off',move(*PORCH_LAMP(s)))
for h,f in (('inner',PLACES_INNER),('main',PLACES_MAIN),('gon',PLACES_GON)):
    for x,y,z in f: add(h,'halls/gilt_lamp_off',move(x,y,z)@turn('z',R.normal(0,5)))
add('kagura','halls/kagura_bridge',np.eye(4))
f=OUT+'/place_halls.json'; old=[e for e in (json.load(open(f)) if os.path.exists(f) else []) if e.get('by')!='b']; json.dump(old+E,open(f,'w')); print('lanterns',len(E),'others',len(old))
