"""The pictures qt_31, qt_03, qt_15 that stand beside photographs 31, 03 and 15 (04 gave way to 33, match/night_stretch.py; cameras: own_cams.json, torii: own.py)"""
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
def panel(way,s0,d0,s1,d1,L,w=.12,h=1.5,z=1.15,col=(1,1,1),then=None):
    """a bright opening behind the photographer, as the glossy posts mirror it: upright strip w x h at (s0,d0), looking towards (s1,d1); L = its brightness (an overcast sky has 6.5)"""
    def f(k=None):
        import bpy,plan; from mathutils import Vector; l=getattr(plan,way); p=l.at(s0,d0)[0][0]; q=l.at(s1,d1)[0][0]; g=float(plan.ground([p])[0]); a=bpy.data.lights.new('panel','AREA'); a.shape='RECTANGLE'; a.size=w; a.size_y=h; a.energy=L*np.pi*w*h; a.color=col; o=bpy.data.objects.new('panel',a); o.location=(*p,g+z); o.rotation_euler=Vector((*(p-q),0)).to_track_quat('Z','Y').to_euler(); o.visible_camera=False; bpy.context.scene.collection.objects.link(o); then and then(k)
    return f
def glow(shot,posts,beams,col=(1.,.70,.40),then=None):
    """sun that stands in the gaps of the left wall and is thrown from lacquer to lacquer: a thin strip of light in the gap before post i (flank towards the gap yellow, the rest deep red), one under the beam before beam i. Numbers i as in own_data.json, W measured against the photograph (own_glow.json)"""
    def f(k=None):
        import bpy,own; from mathutils import Vector; K,line,mid,W,v=own.seen(shot); link=bpy.context.scene.collection.objects.link; S={x['key']:x for x in K}; o_=sorted(K,key=lambda x:-x['s']); g=float(own.ground([line.at(v[0]-1.)[0][0]])[0])
        F=own.flanks(shot); Z_=Vector((0,0,1))
        for i,P in posts.items():
            L=F.get('L%s'%i,[])
            for (p0,e0,*_),(p1,e1,*_) in zip(L[:-1],L[1:]):      # strips that follow the lean of the post, a hand's breadth in front of it on the line of sight, so none stands inside another post
                p=(p0+p1)/2; e=(e0+e1)/2; q=p+e*.034; h=p1-p0; l=float(np.linalg.norm(h)); a=bpy.data.lights.new('gap','AREA'); a.shape='RECTANGLE'; a.size=.010; a.size_y=l; a.energy=P*l; a.color=col; a.spread=np.radians(140); z_=Vector(e-h*(e@h)/l**2).normalized(); y_=Vector(h/l); x_=y_.cross(z_); o=bpy.data.objects.new('gap',a); o.matrix_world=__import__('mathutils').Matrix([(x_[j],y_[j],z_[j],q[j]) for j in range(3)]+[(0,0,0,1)]); o.visible_camera=False; o.visible_glossy=False; link(o)
        for i,P in beams.items():
            x=S.get('L%s'%i)
            if not x or P<=0: continue
            s=x['s']+.15; q,t=line.at(s,-mid-.30); z=float(own.ground([line.at(s)[0][0]])[0]); a=bpy.data.lights.new('under','AREA'); a.shape='RECTANGLE'; a.size=.55; a.size_y=.03; a.energy=P; a.color=col; o=bpy.data.objects.new('under',a); o.location=(*q[0],z+x['nuki']-.07); d_=Vector((t[0][0]*.72,t[0][1]*.72,-.69)); o.rotation_euler=d_.to_track_quat('Z','Y').to_euler(); o.visible_camera=False; o.visible_glossy=False; link(o)
        then and then(k)
    return f
GLOW31=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/own_glow.json'))
def seep(shot,geos,x0,x1,posts,col=(1.,.86,.66),then=None):
    """like glow(), but soft, for an overcast day and for pieces that hold many torii: posts = {number from near to far (own.edges): W per metre}"""
    def f(k=None):
        import bpy,own; from mathutils import Vector,Matrix; R=own.edges(shot,geos,x0,x1)
        for i,P in posts.items():
            L=R[i] if i<len(R) else []
            for (p0,e0,_),(p1,e1,_) in zip(L[:-1],L[1:]):
                p=(p0+p1)/2; e=(e0+e1)/2; q=p+e*.055; h=p1-p0; l=float(np.linalg.norm(h)); a=bpy.data.lights.new('gap','AREA'); a.shape='RECTANGLE'; a.size=.03; a.size_y=l; a.energy=P*l; a.color=col; a.spread=np.radians(150); z_=Vector(e-h*(e@h)/l**2).normalized(); y_=Vector(h/l); x_=y_.cross(z_); o=bpy.data.objects.new('gap',a); o.matrix_world=Matrix([(x_[j],y_[j],z_[j],q[j]) for j in range(3)]+[(0,0,0,1)]); o.visible_camera=False; o.visible_glossy=False; bpy.context.scene.collection.objects.link(o)
        print('seep: posts found',len(R),flush=True); then and then(k)
    return f
def veils(names,then=None):
    """leaves high above the way, out of sight, that break up the sun of one picture (out/place_veil.json from own_things.py)"""
    def f(k=None):
        from rk import put,OUT
        for e in json.load(open(OUT+'/place_veil.json')):
            if e['geo'].split('/')[1] in names: put(e['geo'],np.r_[np.array(e['m']).reshape(3,4),[[0,0,0,1]]])
        then and then(k)
    return f
def flecks(shot,az,el,L,more=()):
    """sun that finds its way between two roofs and lies on a post as a thin bent line (the slits themselves are too fine to be measured). L: (pixel of the photograph, width and length of the beam in m, slant in degrees, W/m2, colour); more: sun thrown back from below, (way, s, d, height, size, W, colour)"""
    def f(k=None):
        import bpy,own; from rk import sunvec; from mathutils import Vector,Quaternion; C,line,v=own.cam(shot); u=np.array(sunvec(az,el)); link=bpy.context.scene.collection.objects.link; D=.62
        for (x,y),w,l,tilt,E,col in L:
            d=C.f*C.F+C.r*(x-C.c[0])-C.u*(y-C.c[1]); d/=np.linalg.norm(d); P=C.p+d*np.arange(.2,9,.01)[:,None]; _,dd=line.sd(P[:,:2]); i=np.flatnonzero(np.abs(dd)>.77); q=P[i[0]] if len(i) else P[300]; q=q-d*.03
            a=bpy.data.lights.new('fleck','SPOT'); a.spot_size=2*np.arctan(l/2/D); a.spot_blend=.80; a.shadow_soft_size=.0012; a.energy=E*4*np.pi*D*D; a.color=col; o=bpy.data.objects.new('fleck',a); o.location=Vector(q+u*D); o.scale=(w/l,1.,1.); o.rotation_euler=(Vector(u).to_track_quat('Z','Y')@Quaternion((0,0,1),np.radians(tilt))).to_euler(); link(o)
        for way,s,d_,h,size,W_,col in more:
            import plan; l_=getattr(plan,way); q=l_.at(s,d_)[0][0]; a=bpy.data.lights.new('bounce','AREA'); a.size=size; a.spread=np.radians(115); a.energy=W_; a.color=col; o=bpy.data.objects.new('bounce',a); o.location=(*q,float(plan.ground([q])[0])+h); o.rotation_euler=(np.pi,0,0); o.visible_camera=False; o.visible_glossy=False; link(o)
    return f
SUN_,GLOW_=(1.,.92,.86),(1.,.55,.30)
FLECKS31=[((1108,112),.0024,.10,14,300,SUN_),((1184,200),.0028,.10,17,300,SUN_),((1124,628),.0028,.10,15,280,SUN_),((1194,806),.0034,.13,16,300,SUN_),((1048,498),.0022,.07,12,180,SUN_),((958,632),.0026,.08,10,180,SUN_),((905,262),.0035,.07,-8,220,SUN_)]
SHOT=dict(m_qt_31=cam('qt_31',light='hiru',wet=0.,sky=dict(az=241.,el=35.)),      # out of the shared model, every tree in its place
 m_qt_03=cam('qt_03',light='kumori',sky=dict(cover=1.,glow=(.998,.066)),wet=0.,strip=26,near=24,extra=40),      # nothing added
 m_qt_15=cam('qt_15',light='kumori',sky=dict(cover=1.,glow=aside('LEFT',9.,3.)),wet=0.,strip=26,near=24,extra=30,props=40,leaves=30),      # the same place out of the shared model: no lamp, no screen, no tint, no exchange
 qt_15=cam('qt_15',more=seep('qt_15',('fork_L',),8,400,{0:.05,1:.07,4:.11,5:.07,6:.10,9:.06,10:.06},then=panel('LEFT',13.3,-.34,9.5,.3,15.,.13,1.7)),dim={'torii_stone':(.50,.55,.47)},light='kumori',sky=dict(cover=1.,glow=aside('LEFT',9.,3.)),wet=0.,strip=26,near=24,extra=30,props=40,leaves=30,gloss=dict(ink=.17,inkspec=.5,inkn=1.1),floor=dict(dry=1,soft=.42,mortar=(.6,.66,.72),tint=(.80,.86,.76))),
 qt_31=cam('qt_31',light='hiru',more=veils(('veil_31','veil_31b','veil_31c','veil_31d'),glow('qt_31',GLOW31['posts'],GLOW31['beams'],then=flecks('qt_31',234.5,24.,FLECKS31))),wet=0.,sky=dict(az=234.5,el=35,tint=(1.,.93,.80)),sunny=lambda:(right(65.),234.5,3.5,40),gloss=dict(ink=.30,inkspec=.4,inkn=.7),floor=dict(dry=1,contrast=.75,tint=(.56,.58,.64),relief=1.9),swap=dict({'torii/s9':'torii/s8','torii/s0':'torii/s5'})),
 qt_03=cam('qt_03',light='kumori',sky=dict(cover=1.,glow=(.998,.066)),more=veils(('veil_03','veil_03b','veil_03c'),sun(106.,47.,44.,2.0,(1.,.93,.90))),sunny=lambda:(__import__('plan').LEFT.at(79.5)[0][0],106.,3.4,60),skip=over('LEFT',72.,80.,0.,6.5)+over('LEFT',80.,84.,0.,9.)+over('END',1.,12.,0.,11.),wet=0.,strip=26,near=24,extra=40,gloss=dict(ink=.45,inkspec=.05,inkn=.5),floor=dict(dry=1,tint=(.575,.60,.585)),swap={'torii/s11':'torii/s12','torii/s15':'torii/s2','torii/s14':'torii/s3','torii/s5':'torii/s4','torii/s8':'torii/s7'}))
# everyday views of the hill way, no photograph behind them: among the posts going up, looking back down, from outside behind the row
def P_(s,d,up): import plan; p=plan.HILL.at(s,d)[0][0]; return np.array([p[0],p[1],plan.ground([p])[0]+up])
def hill_(s0,d0,h0,s1,d1,h1,mm,light,**k): return dict(cam=lambda:P_(s0,d0,h0),look=lambda:P_(s1,d1,h1),mm=mm,size=k.pop('size',(3,2)),light=light,wet=0.,ways=('hill2','hill1','kerbs','lanes'),strip=16,props=16,extra=14,trees=38,under=16,leaves=12,**k)
SHOT.update(hill_up=hill_(128.,.35,1.5,136.,-.1,1.45,26,'kumori'),hill_down=hill_(121.,-.25,1.5,113.,.3,1.0,28,'hiru',size=(2,3)),hill_out=hill_(133.2,2.9,1.45,137.6,-1.0,1.2,28,'kumori'),hill_foot=hill_(126.,.2,1.35,128.1,1.35,.35,35,'hiru'))
# the inner square: from the end of the right tunnel towards the hall, and along its side
def sq_(x0,y0,h0,x1,y1,h1,mm,light,**k): return dict(cam=lambda:np.array([x0,y0,60.+h0]),look=lambda:np.array([x1,y1,60.+h1]),mm=mm,size=k.pop('size',(3,2)),light=light,wet=0.,ways=('end','left','right','kerbs','lanes','square_covers'),strip=16,props=22,extra=24,trees=36,under=16,leaves=12,more=lambda k_:__import__('rk').put('halls/okusha',__import__('plan').at('okusha')),**k)
SHOT.update(sq_front=sq_(249.6,-73.6,1.5,260.,-72.4,1.1,26,'kumori'),sq_side=sq_(253.,-80.6,1.45,257.5,-73.,.4,26,'hiru'))
# the tunnels away from every photograph: an old stretch of the right way, a fresh one of the left
def tun_(line,s0,d0,h0,s1,d1,h1,mm,light,**k):
    def P(s,d,up): import plan; p=getattr(plan,line).at(s,d)[0][0]; return np.array([p[0],p[1],plan.ground([p])[0]+up])
    return dict(cam=lambda:P(s0,d0,h0),look=lambda:P(s1,d1,h1),mm=mm,size=k.pop('size',(3,2)),light=light,wet=0.,strip=18,props=18,extra=14,trees=36,under=14,leaves=10,**k)
SHOT.update(tun_old=tun_('RIGHT',24.,-.2,1.5,20.6,.62,1.25,35,'kumori'),tun_new=tun_('LEFT',50.,.15,1.5,55.,-.2,1.4,26,'kumori',size=(2,3)))
SHOT.update(tun_slot=tun_('RIGHT',40.,.15,1.55,38.9,-.62,1.86,40,'kumori'),hill_near=hill_(124.,.3,1.5,122.2,-1.2,1.35,35,'kumori'))      # close: how a tie beam goes through its post; a thick post with its letters
# the places of a random survey (survey/<list>.json) again, in the light test scene: for laying before and after side by side
def again(l,n):
    p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../work/fushimi-inari/survey/%s.json'%l)
    if not os.path.exists(p): return {}
    v=next(v for v in json.load(open(p)) if v['name']==n); y,q=np.radians(v['yaw']),np.radians(v['pitch']); d=np.array([np.cos(y)*np.cos(q),np.sin(y)*np.cos(q),np.sin(q)])
    def c(): import plan; return np.array([*v['xy'],plan.ground([v['xy']])[0]+v['up']])
    return {'%s_%s'%(l,n):dict(cam=c,look=lambda:c()+10*d,mm=v['mm'],size=(2,3) if v['tall'] else (3,2),f=13.,focus=4.,light='kumori' if v['light']=='cloud' else 'hiru',wet=0.,ways=('hill2','hill1','end','left','right','left33','kerbs'),strip=20,props=22,extra=16,trees=34,under=15,leaves=11,near=12.,**({} if v['light']=='cloud' else dict(sky=dict(az=v['az'],el=v['el']))))}
for n_ in ('v04','v06','v09','v11','v14','v16'): SHOT.update(again('c',n_))
