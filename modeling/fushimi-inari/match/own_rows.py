"""The pictures qt_31, qt_04, qt_03 that stand beside photographs 31, 04 and 03 (cameras: own_cams.json, torii: own.py)"""
import json,os,sys; import numpy as np; J=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/own_cams.json'))
def cam(n,**k): q=J[n]; W,H=q['size']; d=dict(cam=lambda:np.array(q['p']),look=lambda:np.array(q['look']),mm=q['mm']*W/max(W,H),roll=q['roll'],shift=(0.,q['cy']/max(W,H)),size=(W,H),dev=dict(),near=14); d.update(k); return d
def right(s): from plan import RIGHT; return RIGHT.at(s)[0][0]
def over(line,s0,s1,d=0.,r=4.5):
    """no trees just above this stretch"""
    import plan; l=getattr(plan,line); return [(*l.at(s,d)[0][0],r) for s in np.arange(s0,s1,2.)]
def aside(line,s,d):
    """compass vector across the way"""
    import plan; l=getattr(plan,line); v=l.at(s,d)[0][0]-l.at(s,0.)[0][0]; return tuple(float(x) for x in v/np.hypot(*v))
DAY=dict(tint=(.82,1.03,1.20))      # light of an overcast sky that comes through leaves and off blue clouds
SHOT=dict(qt_31=cam('qt_31',light='hiru',wet=0.,sky=dict(az=234.5,el=35,tint=(1.,.93,.80)),sunny=lambda:(right(65.),234.5,3.5,40),gloss=dict(coat=.30,rough=.17,ink=.42,foot=.06),floor=dict(dry=1,tint=(.56,.58,.64)),swap={'torii/s9':'torii/s8','torii/s0':'torii/s5'}),
 qt_04=cam('qt_04',light='kumori',sky=dict(cover=1.,glow=aside('LEFT',9.,-3.)),skip=over('LEFT',1.,10.,-2.5,4.),wet=0.,f=18.,focus=12.4,gloss=dict(coat=.15,rough=.2,ink=.5,foot=.05),strip=32,near=30,floor=dict(dry=1,mortar=(.42,.52,.62),tint=(.96,1.06,.97)),swap={k:'strip_dry' for k in ('strip_bare','strip_open','strip_thin','strip_mid')}),
 qt_03=cam('qt_03',light='kumori',sky=dict(cover=1.,glow=(.998,.066)),skip=over('LEFT',72.,80.,0.,6.5)+over('LEFT',80.,84.,0.,9.)+over('END',1.,12.,0.,11.),wet=0.,strip=26,near=24,extra=40,gloss=dict(ink=.6,foot=.1),floor=dict(dry=1,tint=(.575,.60,.585)),swap={k:'strip_dry' for k in ('strip_bare','strip_open','strip_thin','strip_mid')}))
