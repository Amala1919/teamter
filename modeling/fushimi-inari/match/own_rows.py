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
def sun(az,el,power,angle,color=(1,.90,.78)):
    """a sun of its own behind thin cloud: power W/m2, angle = how soft its edges are"""
    def f(k=None):
        import bpy; from rk import sunvec; from mathutils import Vector; l=bpy.data.lights.new('haze','SUN'); l.energy=power; l.angle=np.radians(angle); l.color=color; o=bpy.data.objects.new('haze',l); o.rotation_euler=Vector(sunvec(az,el)).to_track_quat('Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o)
    return f
def flecks(shot,az,el,L):
    """sun that finds its way between two roofs and lies on a post as a thin bent line (the slits themselves are too fine to be measured): (pixel of the photograph, width, length in m, slant in degrees, W/m2, softness in degrees, colour)"""
    def f(k=None):
        import bpy,own; from rk import sunvec; from mathutils import Vector; C,line,v=own.cam(shot); u=np.array(sunvec(az,el))
        for (x,y),w,l,tilt,E,soft,col in L:
            d=C.f*C.F+C.r*(x-C.c[0])-C.u*(y-C.c[1]); d/=np.linalg.norm(d); P=C.p+d*np.arange(.2,9,.01)[:,None]; _,dd=line.sd(P[:,:2]); i=np.flatnonzero(np.abs(dd)>.77); q=P[i[0]] if len(i) else P[300]; q=q-d*.03
            a=bpy.data.lights.new('fleck','AREA'); a.shape='RECTANGLE'; a.size=w; a.size_y=l; a.spread=np.radians(soft); a.energy=E*w*l; a.color=col; o=bpy.data.objects.new('fleck',a); o.location=Vector(q+u*.62); o.rotation_euler=(Vector(u).to_track_quat('Z','Y')@__import__('mathutils').Quaternion((0,0,1),np.radians(tilt))).to_euler(); o.visible_camera=False; o.visible_glossy=False; bpy.context.scene.collection.objects.link(o)
    return f
SUN_,GLOW_=(1.,.84,.70),(1.,.55,.30)
FLECKS31=[((1112,118),.005,.17,26,90,.7,SUN_),((1192,206),.0055,.13,-35,95,.7,SUN_),((1127,632),.004,.13,-22,80,.7,SUN_),((1201,812),.007,.19,-26,95,.8,SUN_),((1052,505),.004,.10,-15,80,.8,SUN_),((962,640),.006,.11,-12,90,.9,SUN_),((905,262),.010,.09,10,100,.9,SUN_),((1188,742),.05,.06,0,42,45,GLOW_),((1012,214),.05,.09,0,36,45,GLOW_)]
SHOT=dict(qt_15=cam('qt_15',sheet='donor_04',light='kumori',sky=dict(cover=1.,glow=aside('LEFT',9.,3.)),wet=0.,strip=26,near=24,extra=30,props=40,leaves=30,gloss=dict(coat=.10,rough=.12,ink=.5,foot=.05),floor=dict(dry=1,mortar=(.6,.66,.72),tint=(.84,.80,.70)),swap=dict({k:'strip_lit' for k in ('strip_bare','strip_open','strip_thin','strip_mid','strip_full')},**{'crumbs_':'crumblit_'})),
 qt_31=cam('qt_31',light='hiru',more=flecks('qt_31',234.5,24.,FLECKS31),wet=0.,sky=dict(az=234.5,el=35,tint=(1.,.93,.80)),sunny=lambda:(right(65.),234.5,3.5,40),gloss=dict(coat=.22,rough=.09,ink=.42,foot=.05),floor=dict(dry=1,tint=(.56,.58,.64)),sheet='donor_31',swap=dict({'torii/s9':'torii/s8','torii/s0':'torii/s5'},**{k:'strip_dry' for k in ('strip_bare','strip_open','strip_thin','strip_mid','strip_full')})),
 qt_04=cam('qt_04',sheet='donor_04',light='kumori',sky=dict(cover=1.,glow=aside('LEFT',9.,-3.)),skip=over('LEFT',1.,10.,-2.5,4.),wet=0.,f=18.,focus=12.4,gloss=dict(coat=.15,rough=.2,ink=.5,foot=.05),strip=32,near=30,floor=dict(dry=1,mortar=(.42,.52,.62),tint=(.96,1.06,.97)),swap={k:'strip_dry' for k in ('strip_bare','strip_open','strip_thin','strip_mid')}),
 qt_03=cam('qt_03',sheet='donor_03',light='kumori',sky=dict(cover=1.,glow=(.998,.066)),more=sun(106.,47.,62.,2.0),sunny=lambda:(__import__('plan').LEFT.at(79.5)[0][0],106.,3.4,60),skip=over('LEFT',72.,80.,0.,6.5)+over('LEFT',80.,84.,0.,9.)+over('END',1.,12.,0.,11.),wet=0.,strip=26,near=24,extra=40,gloss=dict(ink=.55,foot=.1,inkspec=.18),floor=dict(dry=1,tint=(.575,.60,.585)),swap={k:'strip_dry' for k in ('strip_bare','strip_open','strip_thin','strip_mid')}))
