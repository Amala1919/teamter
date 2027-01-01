"""The pictures: shots.py <shot> <out folder> [spp=] [w=] [thr=] [threads=] [plants=1] [exp=]   -> <shot>.exr and .jpg"""
from rk import *; import dev,glob; sys.path.insert(0,HERE+'/site'); from plan import *
LIGHT=dict(yuu=dict(az=239,el=8.5,dust=1.2,veil=.85,veil_seed=2.3),asa=dict(az=125,el=12,dust=1.6),hiru=dict(az=228,el=19,dust=.8),yoi=dict(az=245,el=-4.5,sun=0,strength=.55),kumori=dict(az=150,el=38,cloud=14000.,tint=(.98,1.,1.04)))
def P(line,s,d=0.,up=1.5): p=line.at(s,d)[0][0]; return A(p[0],p[1],ground([p])[0]+up)
SHOT=dict(
 # the fork in front of the two tunnels, stone torii as a frame
 fork=dict(cam=lambda:P(HILL,HILL.len-4.4,.0,1.50),look=lambda:P(RIGHT,8,1.7,1.10),mm=27,f=8,size=(3,2),light='hiru',wet=.55,dev=dict(exposure=-.2)),
 # the approach: second torii, stairs, gate
 sando=dict(cam=lambda:A(-50.19,-3.94,37.30),look=lambda:A(-11.35,-1.77,46.55),mm=31,f=8,size=(3,2),light='yuu',wet=.0,stone=60,near=30,halls=('gate','outer'),sunny=lambda:(hall(-8,0),239,13,150),dev=dict()),
 gate=dict(cam=lambda:P(SANDO,SANDO.len-13.5,-1.2,1.45),look=lambda:P(SANDO,SANDO.len+11,-.2,6.4),mm=24,f=8,size=(4,5),light='yuu',wet=.0,stone=40,near=25,halls=('gate','outer'),sunny=lambda:(hall(-8,0),239,15,150),dev=dict()),
 # the famous bend: top end of the right tunnel, looking down, lettering left and right
 bend=dict(cam=lambda:P(RIGHT,RIGHT.sd([(239.6,-73.0)])[0][0],.10,1.02),look=lambda:P(RIGHT,RIGHT.sd([(231.5,-71.9)])[0][0],.28,1.02),mm=21,f=9,size=(3,2),light='hiru',sky=dict(az=241,el=31),sunny=lambda:(RIGHT.at(RIGHT.len-16)[0][0],241,11,34),wet=.25,near=14,dev=dict()),
 # the long arc of the left tunnel
 arc=dict(cam=lambda:P(LEFT,LEFT.sd([(236.5,-67.7)])[0][0],-.18,1.30),look=lambda:P(LEFT,LEFT.sd([(228.5,-61.0)])[0][0],.15,1.15),mm=35,f=5.6,size=(2,3),light='kumori',wet=.3,near=14,dev=dict()),
 # low over wet stone, morning mist
 mistway=dict(cam=lambda:P(RIGHT,16,.05,.42),look=lambda:P(RIGHT,30,0,.95),mm=35,f=4,size=(3,2),light='asa',wet=1.,mist=dict(density=.022,lo=(150,-110,45),hi=(290,20,82),g_=.62,height=12,base=55),dev=dict()),
 # night, lanterns, wet stone
 night=dict(cam=lambda:P(RIGHT,RIGHT.sd([(239.6,-73.0)])[0][0],.10,.62),look=lambda:P(RIGHT,RIGHT.sd([(231.5,-71.9)])[0][0],.28,1.0),mm=28,f=4,size=(3,2),light='yoi',wet=1.,near=10,dev=dict()))
def scene(s,k):
    view(s['cam'](),s['look'](),s['mm'],k['w'] if s['size'][0]>s['size'][1] else k['w']*s['size'][1]/s['size'][0])
    L=dict(LIGHT[s['light']]); L.update(s.get('sky',{})); sky(**L); c=s['cam'](); near=c[:2]; R=k.get('far',90.)
    for n in ('land/near','land/far')+tuple('stone/'+os.path.basename(f)[:-4] for f in glob.glob(GEO+'/stone/*.npz') if not any(q in f for q in ('/peb','/sett'))): put(n)
    layout(['torii'],near,R); layout(['stone'],near,s.get('stone',26))
    LIT['v']='_on' if s['light']=='yoi' else '_off'; LIT['near']=s.get('near',45.); LIT['sun']=s['sunny']() if s.get('sunny') else None
    for n in ('props','approach','halls','trees','under','leaves'):
        if os.path.exists(OUT+'/place_%s.json'%n) and k.get('plants',1): layout([n],near,dict(trees=170,under=45,leaves=22,props=70,approach=140,halls=70)[n])
    for h in HALLS:
        if os.path.exists(GEO+'/halls/%s.npz'%h) and h in s.get('halls',HALLS) and np.hypot(*(HALLS[h]['at']-near))<130: put('halls/'+h,at(h)); [put('halls/'+x,at(h)) for x in ((('gate_wing',)+(('gate_lamps',) if s['light']=='yoi' else ())) if h=='gate' else ()) if os.path.exists(GEO+'/halls/%s.npz'%x)]
    if s.get('mist'): mist(**s['mist'])
    if s.get('more'): s['more']()
    if s['light']=='yoi': lanterns(near)
    print('triangles %.2f M'%(sum(len(m.polygons) for m in bpy.data.meshes)/1e6),flush=True); camera(c,s['look'](),s['mm'],s.get('f'),s.get('focus'),s.get('roll',0),s.get('shift',(0,0)))
def lanterns(near,R=60):
    """light of its own in every lantern that is switched on"""
    for n in ('props','halls','approach'):
        f=OUT+'/place_%s.json'%n
        for e in json.load(open(f)) if os.path.exists(f) else []:
            g=e['geo']; M=np.array(e['m']).reshape(3,4)
            if g.endswith(('_on','_off')) and np.hypot(M[0,3]-near[0],M[1,3]-near[1])<R: z,w=next(((z,w) for k,z,w in (('black',-.17,.9),('red',2.9,2.2),('chochin',-.45,1.4),('stone',1.25,1.0),('zodiac',-.25,.8)) if k in g),(0,1.)); lamp(M[:,3]+(0,0,z),w,r=.05)
if __name__=='__main__':
    from seat import seat; seat(8.5 if any(x.startswith('w=') and int(float(x[2:]))>1300 for x in sys.argv) else 7.)
    name,out=sys.argv[1:3]; k=dict(spp=32,w=720,thr=.04,threads=3); k.update({a:float(b) for a,b in (x.split('=') for x in sys.argv[3:])}); s=SHOT[name]; w=int(k['w']); h=int(round(w*s['size'][1]/s['size'][0])); WET['v']=s.get('wet',0.); S=start(int(k['spp']),k['thr'],int(k['threads']),w,h); tl=int(k.get('tl',1024 if w<1100 else 0)); S.render.use_simplify=tl>0; S.cycles.texture_limit_render=str(tl) if tl else 'OFF'; import time; t=time.time(); scene(s,k); print('built in %.0f s'%(time.time()-t),flush=True); f='%s/%s'%(out,name); shoot(f+'.exr'); d=dict(s['dev']); 
    if 'exp' in k: d['exposure']=k['exp']
    dev.develop(dev.load(f+'.exr'),f+'.jpg',**d)
