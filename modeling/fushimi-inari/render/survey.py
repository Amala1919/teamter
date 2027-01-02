"""Does the model look real wherever one takes a picture? Places, directions, heights and lenses drawn by lot over everything one can walk on (game/walk.npz), an ordinary camera, no helpers of any kind.
survey.py list <seed> <n> <list.json>            draws the views
survey.py shot <list.json> <i> <folder> [w=800 spp=16 tl=1024 gb=8.5 threads=4]   -> <folder>/<name>.jpg and .npy (linear)
survey.py develop <file.npy> <out.jpg>           again with the plain camera"""
import sys,os,json,math,numpy as np; HERE_=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE_,HERE_+'/../match',HERE_+'/../site',HERE_+'/..']
GAME_=HERE_+'/../../work/fushimi-inari/game/walk.npz'
PART=(('stairs',.20),('row',.25),('fork',.10),('tunnel',.30),('square',.15))      # share of the views in every part: stairs and terrace, thick torii, fork, both tunnels, square of the inner hall
def part(x,y,L):
    import plan,shapely; sd=lambda n:[float(np.ravel(q)[0]) for q in L[n].sd([(x,y)])]
    for n in('RIGHT','LEFT'):
        q=sd(n)
        if abs(q[1])<.5 and 3<q[0]<L[n].len-1: return 'tunnel'
    if shapely.contains_xy(shapely.Polygon(plan.FLAT['square']['poly']),x,y) or x>249: return 'square'
    q=sd('HILL')
    if math.hypot(x-L['HILL'].p[-1,0],y-L['HILL'].p[-1,1])<4.5 and q[0]<L['HILL'].len+2.5: return 'fork'
    if 57<q[0]<L['HILL'].len-5 and abs(q[1])<.9: return 'row'
    return 'stairs' if 4<q[0]<56 and abs(q[1])<2.6 or shapely.contains_xy(shapely.Polygon(plan.FLAT['terrace']['poly']),x,y) else None
def draw(seed,n):
    import plan; L=dict(RIGHT=plan.RIGHT,LEFT=plan.LEFT,HILL=plan.HILL); w=np.load(GAME_); F=w['free']*.02; X0,Y0,ST=float(w['x0']),float(w['y0']),float(w['step']); R=np.random.default_rng(seed); J,I=np.nonzero(F>.32); want=[p for p,s in PART for _ in range(round(s*n))]; want=(want+['row','tunnel','square','stairs']*9)[:n] if len(want)<n else want[:n]; V=[]
    for m,p in enumerate(want):
        for _ in range(20000):
            k=int(R.integers(len(I))); x,y=X0+I[k]*ST,Y0+J[k]*ST
            if p=='tunnel': l=L[('RIGHT','LEFT')[int(R.integers(2))]]; q=l.at(R.uniform(2,l.len-2),R.uniform(-.22,.22))[0][0]; x,y=float(q[0]),float(q[1])
            if part(x,y,L)==p and (not V or min(math.hypot(x-v['xy'][0],y-v['xy'][1]) for v in V)>3.5): break
        else: raise SystemExit('no place for '+p)
        sun=R.random()<.55; V.append(dict(name='v%02d'%m,part=p,xy=[round(x,2),round(y,2)],up=round(float(R.uniform(1.25,1.65)),2),yaw=round(float(R.uniform(0,360)),1),pitch=round(float(np.clip(R.normal(3,8),-18,28)),1),mm=round(float(R.choice([24,26,28,35,50])),1),tall=bool(R.random()<.3),light='day' if sun else 'cloud',az=round(float(R.uniform(120,240)),0),el=round(float(R.uniform(26,50)),0)))
    return V
def plain(a):
    """a telephone or a small camera: exposure by the meter with bright parts protected, grey stays grey, one curve, a little sharpening and noise"""
    import own_grade as G; l=a@G.LW; m=np.exp(np.log(np.maximum(l,1e-6)).mean()); e=min(np.log2(.15/m),np.log2(1.9/np.quantile(l,.985))+.6); p=G.N0.copy(); p[0]=e; p[3]=1.22; p[4]=.004; p[5]=.99; q=a.reshape(-1,3); c=np.median(q/np.maximum(q.mean(1,keepdims=True),1e-9),axis=0); p[1],p[2]=-.35*np.log2(c[0]/c[1]),-.35*np.log2(c[2]/c[1]); p[1:3]=np.clip(p[1:3],-.35,.35); return G.camera(a,p,bloom=.015,blur=.45,sharp=.6,noise=.006,clar=.15,sat=1.06)
def write(a,f): from PIL import Image; Image.fromarray((plain(a)*255+.5).astype('u1')).save(f,quality=90,subsampling=2)
if __name__=='__main__':
    if sys.argv[1]=='list': V=draw(int(sys.argv[2]),int(sys.argv[3])); json.dump(V,open(sys.argv[4],'w'),indent=0); [print(v) for v in V]; sys.exit()
    if sys.argv[1]=='develop': write(np.load(sys.argv[2]).astype(float),sys.argv[3]); sys.exit()
    k=dict(w=800,spp=16,tl=1024,gb=8.5,threads=4,thr=.04); k.update({a:float(b) for a,b in (x.split('=') for x in sys.argv[5:])}); from seat import seat; v=json.load(open(sys.argv[2]))[int(sys.argv[3])]; seat(k['gb'],'survey '+v['name']); import time,resource; T=time.time()
    from shots import *; import shots
    g=float(ground([v['xy']])[0]); c=A(*v['xy'],g+v['up']); y,q=math.radians(v['yaw']),math.radians(v['pitch']); look=c+10*A(math.cos(y)*math.cos(q),math.sin(y)*math.cos(q),math.sin(q)); W_=int(k['w']); w,h=(round(W_/1.5),W_) if v['tall'] else (W_,round(W_/1.5))
    s=dict(cam=lambda:c,look=lambda:look,mm=v['mm'],size=(w,h),f=5.6,focus=6.,light='kumori' if v['light']=='cloud' else 'hiru',sky={} if v['light']=='cloud' else dict(az=v['az'],el=v['el']),near=22.,stone=34,strip=40); WET['v']=0.; S=start(int(k['spp']),k['thr'],int(k['threads']),w,h); S.cycles.diffuse_bounces=7; S.cycles.max_bounces=10; import mats; mats.SMALL.update(tl=int(k['tl']),sign=.5 if W_<1000 else 0); scene(s,dict(k,w=w)); dg=bpy.context.evaluated_depsgraph_get(); d_=Vector(unit(look-c)); hit=bpy.context.scene.ray_cast(dg,Vector(c)+d_*.05,d_); far_=float(np.clip((hit[1]-Vector(c)).length if hit[0] else 15.,.45,15.)); cd=bpy.context.scene.camera.data; cd.dof.focus_distance=far_; cd.dof.aperture_fstop=9.      # focus on what stands in the middle, as a telephone does
    print('built in %.0f s, focus %.1f m'%(time.time()-T,far_),flush=True); f=sys.argv[4]+'/'+v['name']; shoot(f+'.exr'); import dev; a=dev.load(f+'.exr'); np.save(f+'.npy',a.astype('f4')); os.remove(f+'.exr'); write(a,f+'.jpg'); print('%s %s peak %.2f GB %.0f s'%(v['name'],v['part'],resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,time.time()-T),flush=True)
