"""The pictures: shots.py <shot> <out folder> [spp=] [w=] [thr=] [threads=] [plants=1] [exp=]   -> <shot>.exr and .jpg"""
from rk import *; import dev,glob; sys.path.insert(0,HERE+'/site'); from plan import *
LIGHT=dict(yuu=dict(az=239,el=8.5,dust=1.2,veil=.85,veil_seed=2.3),asa=dict(az=125,el=12,dust=1.6),hiru=dict(az=228,el=19,dust=.8),yoi=dict(az=245,el=-4.5,sun=0,strength=.55),kumori=dict(az=150,el=38,cloud=14000.,tint=(.98,1.,1.04)))
def P(line,s,d=0.,up=1.5): p=line.at(s,d)[0][0]; return A(p[0],p[1],ground([p])[0]+up)
SHOT=dict(
 # the fork in front of the two tunnels, stone torii as a frame
 fork=dict(cam=lambda:P(HILL,HILL.len-4.4,.0,1.50),look=lambda:P(RIGHT,8,1.7,1.10),mm=27,f=8,size=(3,2),light='hiru',wet=.55,dev=dict(exposure=-.2)),
 # the approach: second torii, stairs, gate
 sando=dict(gb=9.2,cam=lambda:A(-50.19,-3.94,37.30),look=lambda:A(-11.35,-1.77,46.55),mm=31,f=8,size=(3,2),light='yuu',wet=.0,stone=60,near=30,skip=[(-33.5,9.6,1.5)],halls=('gate','outer'),sunny=lambda:(hall(-8,0),239,13,150),dev=dict(exposure=-2.6,bloom=.06,warm=.15,sat=1.10,shadow=(.93,.98,1.08),vig=.35,orange=.03)),
 gate=dict(gb=9.2,cam=lambda:P(SANDO,SANDO.len-13.5,-1.2,1.45),look=lambda:P(SANDO,SANDO.len+11,-.2,6.4),mm=24,f=8,size=(4,5),light='yuu',wet=.0,stone=40,near=25,halls=('gate','outer'),sunny=lambda:(hall(-8,0),239,15,150),dev=dict(exposure=-2.5,bloom=.06,warm=.15,sat=1.10,shadow=(.93,.98,1.08),vig=.35,orange=.03)),
 # the famous bend: top end of the right tunnel, looking down, lettering left and right
 bend=dict(cam=lambda:P(RIGHT,RIGHT.sd([(239.6,-73.0)])[0][0],.10,1.02),look=lambda:P(RIGHT,RIGHT.sd([(231.5,-71.9)])[0][0],.28,1.02),mm=21,f=9,size=(3,2),light='hiru',sky=dict(az=241,el=31),sunny=lambda:(RIGHT.at(RIGHT.len-16)[0][0],241,11,34),wet=.25,near=14,dev=dict(exposure=.1,bloom=.06,warm=.2,sat=1.12,shadow=(.92,.98,1.12),vig=.4,orange=.035,black=.006,look='High Contrast')),
 # the long arc of the left tunnel
 arc=dict(cam=lambda:P(LEFT,LEFT.sd([(236.5,-67.7)])[0][0],-.18,1.30),look=lambda:P(LEFT,LEFT.sd([(228.5,-61.0)])[0][0],.15,1.15),mm=35,f=5.6,size=(2,3),light='kumori',wet=.3,near=14,dev=dict(exposure=2.9,bloom=.05,warm=.12,sat=1.12,shadow=(.93,.99,1.08),vig=.4,orange=.03)),
 # the row of large torii in the morning, looking up the way towards the sun, mist between the posts
 asagiri=dict(cam=lambda:P(HILL,HILL.sd([(155.5,-.2)])[0][0],-.15,1.25),look=lambda:P(HILL,HILL.sd([(176,-8.6)])[0][0],.1,1.55),mm=32,f=5.6,size=(3,2),light='asa',sky=dict(az=152,el=31,veil=.5),wet=.8,near=16,sunny=lambda:(A(165,-4.),152,9,30),mist=dict(density=.017,lo=(120,-75,48),hi=(235,40,82),g_=.72,height=14,base=54),dev=dict(exposure=-2.6,bloom=.08,warm=.25,sat=1.15,shadow=(.90,.97,1.12),light=(1.05,1,.92),vig=.35,orange=.05,black=.02,look='High Contrast')),
 # blue hour at the gate: lanterns lit, the wet lane mirrors them
 yoigate=dict(cam=lambda:P(SANDO,SANDO.len-19,-.25,.55),look=lambda:P(SANDO,SANDO.len+11,-.1,5.0),mm=26,f=5.6,size=(3,2),light='yoi',sky=dict(veil=.7,veil_seed=5.1),wet=1.,stone=40,near=25,halls=('gate','outer'),dev=dict()),
 # the bronze fox with the key, the gate behind
 fox=dict(cam=lambda:np.r_[hall(-10.2,8.4),39.45],look=lambda:np.r_[hall(-5.3,5.5),43.25],mm=50,f=3.2,size=(2,3),light='yuu',wet=0.,near=20,halls=('gate',),sunny=lambda:(hall(-6,5),239,12,120),dev=dict()),
 # the inner hall: curved porch, bells, green copper roof
 naihai=dict(cam=lambda:np.r_[hall(28.2,-2.6),42.15],look=lambda:np.r_[hall(44,-.1),46.5],mm=27,f=8,size=(3,2),light='hiru',sky=dict(az=222,el=28,veil=.7,veil_seed=8.),wet=0.,near=20,halls=('inner','main'),sunny=lambda:(hall(40,0),222,14,60),dev=dict(exposure=-3.5,bloom=.06,warm=.12,sat=1.08,shadow=(.93,.98,1.08),vig=.35,orange=.03)),
 # under the eaves of the outer hall: iron lanterns of the zodiac, blue hour
 gaihai=dict(cam=lambda:np.r_[hall(10.4,10.6),41.75],look=lambda:np.r_[hall(20,1.5),43.9],mm=28,f=5.6,size=(3,2),light='yoi',sky=dict(veil=.6),wet=.8,near=20,halls=('gate','outer','inner'),dev=dict(exposure=6.1,bloom=.09,warm=.05,sat=1.12,shadow=(.88,.96,1.14),light=(1.04,1,.94),vig=.45,orange=.03,look='High Contrast')),
 # low over wet stone, morning mist
 mistway=dict(cam=lambda:P(RIGHT,16,.05,.42),look=lambda:P(RIGHT,30,0,.95),mm=35,f=4,size=(3,2),light='asa',wet=1.,mist=dict(density=.022,lo=(150,-110,45),hi=(290,20,82),g_=.62,height=12,base=55),dev=dict()),
 # night, lanterns, wet stone
 night=dict(cam=lambda:P(RIGHT,RIGHT.sd([(239.6,-73.0)])[0][0],.10,.62),look=lambda:P(RIGHT,RIGHT.sd([(231.5,-71.9)])[0][0],.28,1.0),mm=28,f=4,size=(3,2),light='yoi',wet=1.,near=10,dev=dict(exposure=8.6,bloom=.10,sat=1.14,shadow=(.86,.95,1.16),light=(1.02,1,.96),vig=.45,orange=.09,look='High Contrast')))
def _match():
    sys.path.insert(0,HERE+'/match'); import romon,rows,kitsune,own_rows; return dict(q_romon=romon.SHOT,q_fox=kitsune.SHOT,**rows.SHOT,**own_rows.SHOT)
SHOT.update(_match())      # pictures that stand beside a photograph
def scene(s,k):
    if s.get('own'): return s['own'](s,k)
    view(s['cam'](),s['look'](),s['mm'],k['w'] if s['size'][0]>s['size'][1] else k['w']*s['size'][1]/s['size'][0])
    L=dict(LIGHT[s['light']]); L.update(s.get('sky',{})); sky(**L); c=s['cam'](); near=c[:2]; R=k.get('far',90.)
    for n in ('land/near','land/far')+tuple(x for x in ('land/hills','land/town') if os.path.exists(GEO+'/%s.npz'%x))+tuple('stone/'+os.path.basename(f)[:-4] for f in glob.glob(GEO+'/stone/*.npz') if not any(q in f for q in ('/peb','/sett'))): put(n)
    LIT['ahead']=s.get('ahead'); layout(['torii'],near,R); layout(['stone'],near,s.get('stone',26))
    LIT['v']='_on' if s['light']=='yoi' else '_off'; LIT['near']=s.get('near',45.); LIT['swap']=s.get('swap',{}); LIT['skip']=s.get('skip'); LIT['clear']=LIT['clear'][:2]+[(float(x),float(y),1.25) for l in (RIGHT,LEFT) for x,y in l.p[::6]]; LIT['sun']=s['sunny']() if s.get('sunny') else None
    for n in ('strip','props','extra','approach','gateside','precinct','halls','trees','under','leaves','scatter'):
        if os.path.exists(OUT+'/place_%s.json'%n) and k.get('plants',1): layout([n],near,dict(strip=s.get('strip',24),extra=70,trees=170,under=45,leaves=22,scatter=24,props=70,approach=140 if near[0]<60 else 75,gateside=140 if near[0]<60 else 75,precinct=110,halls=70)[n])
    for h in HALLS:
        if os.path.exists(GEO+'/halls/%s.npz'%h) and h in s.get('halls',HALLS) and np.hypot(*(HALLS[h]['at']-near))<130: put('halls/'+h,at(h)); [put('halls/'+x,at(h)) for x in ((('gate_wing',)+(('gate_lamps',) if s['light']=='yoi' else ())) if h=='gate' else ()) if os.path.exists(GEO+'/halls/%s.npz'%x)]
    if s.get('mist'): mist(**s['mist'])
    if s.get('more'): s['more']()
    LAMP.clear(); LAMP.update(s.get('lamp',{}))
    if s['light']=='yoi': lanterns(near)
    print('triangles %.2f M'%(sum(len(m.polygons) for m in bpy.data.meshes)/1e6),'most:',', '.join('%s %.2f'%(m.name,len(m.polygons)/1e6) for m in sorted(bpy.data.meshes,key=lambda m:-len(m.polygons))[:28]),flush=True); camera(c,s['look'](),s['mm'],s.get('f'),s.get('focus'),s.get('roll',0),s.get('shift',(0,0)))
LAMP={}
def lanterns(near,R=60):
    """light of its own in every lantern that is switched on"""
    for n in ('props','halls'):
        f=OUT+'/place_%s.json'%n
        for e in json.load(open(f)) if os.path.exists(f) else []:
            g=e['geo']; M=np.array(e['m']).reshape(3,4)
            if g.endswith(('_on','_off')) and np.hypot(M[0,3]-near[0],M[1,3]-near[1])<R: z,w=next(((z,w) for k,z,w in (('black',-.24,.45),('red',2.15,3.),('chochin',-1.05,1.6),('zodiac',-.60,1.6),('gilt',-.32,.7),('porch',-.55,1.8)) if k in g),(0,0)); w and lamp(M[:,3]+(0,0,z),w*LAMP.get('gain',1.),color=LAMP.get('color',(1,.62,.30)),r=.05)
    if np.hypot(*(HALLS['gate']['at']-near))<R and os.path.exists(GEO+'/halls/gate_lamps.npz'):      # the four lanterns of the gate
        B=Mesh.load(GEO+'/halls/gate_lamps.npz').b['solid']['pos'][0].reshape(-1,3); M=at('gate'); K=np.round(B[:,:2]/.5).astype(int)
        for q in np.unique(K,axis=0): c=np.array([*np.mean(B[(np.abs(K-q)<=1).all(1)],0)-(0,0,.5),1.]); lamp((M@c)[:3],1.6/max(1,sum((np.abs(u-q)<=1).all() for u in np.unique(K,axis=0))),r=.05)
def small(tl):
    """pictures shrunk in memory for tests: wood, paint and stone to tl, the rest to half of it, sheets with lettering whole (from match/own_shot.py)"""
    if not tl: return
    for im in bpy.data.images:
        n=os.path.basename(im.filepath); w_,h_=im.size
        if n[:5]=='sign_' or not w_: continue
        f=(tl if n[:4] in('shu_','sumi','gran','pebb','soil') else tl//2)/max(w_,h_)
        if f<1: im.scale(max(1,round(w_*f)),max(1,round(h_*f)))
if __name__=='__main__':
    from seat import seat; seat(max(SHOT[sys.argv[1]].get('gb',0),8.5 if any(x.startswith('w=') and int(float(x[2:]))>1300 for x in sys.argv) else 7.))
    name,out=sys.argv[1:3]; k=dict(spp=32,w=720,thr=.04,threads=3); k.update({a:float(b) for a,b in (x.split('=') for x in sys.argv[3:])}); s=SHOT[name]; w=int(k['w']); h=int(round(w*s['size'][1]/s['size'][0])); WET['v']=s.get('wet',0.); FLOOR.update(s.get('floor',{})); GLOSS.update(s.get('gloss',{})); S=start(int(k['spp']),k['thr'],int(k['threads']),w,h); tl=int(k.get('tl',1024 if w<1100 else 0));  import time; t=time.time(); scene(s,k); small(tl); print('built in %.0f s'%(time.time()-t),flush=True); f='%s/%s'%(out,name); shoot(f+'.exr'); d=dict(s['dev']); 
    if 'exp' in k: d['exposure']=k['exp']
    if s.get('jpg'): d.pop('exposure',None) if 'exp' not in k else d.update(ev=d.pop('exposure')); s['jpg'](dev.load(f+'.exr'),f+'.jpg',**d)
    else: dev.develop(dev.load(f+'.exr'),f+'.jpg',**d)
