"""test picture of everything near a spot: look.py out.png s d up [turn deg] [tilt] [lens] [w h samples] [what,...]"""
import sys,glob; from scene import *
a=sys.argv; f=a[1]; s,d,u=map(float,a[2:5]); turn=float(a[5]) if len(a)>5 else 0; tilt=float(a[6]) if len(a)>6 else 0; lens=float(a[7]) if len(a)>7 else 22; w,h,sm=[int(x) for x in a[8:11]] if len(a)>10 else (640,360,12); what=a[11].split(',') if len(a)>11 else ['ground','facade/fronts','facade/back','landmark','props']
FAST=os.environ.get('FAST'); C=Course(); S=start(2,sm);
if FAST: lights=lambda *a,**k:None; S.cycles.max_bounces=2; S.cycles.diffuse_bounces=1      # shapes and colours only, lamps left out
p=C.pos(s,d,u); W=OUT+'/..'; n=0
def near(m,r=230): 
    A=m.arrays(); q=[x['pos'] for x in A.values()]
    return bool(q) and np.hypot(*(np.concatenate(q)[:,:2]-p[:2]).T).min()<r
for k in what:
    if k=='props': continue
    for g in sorted(glob.glob('%s/%s/*.npz'%(W,k))):
        m=Mesh.load(g)
        if near(m): add(m,os.path.basename(g)[:-4]); n+=1
        j=g[:-4]+'.json'
        if os.path.exists(j): lights(json.load(open(j)).get('lights',[]))
if 'props' in what and os.path.exists(W+'/props/placed.json'):
    for k,L in json.load(open(W+'/props/placed.json')).items():
        L=[l for l in L if np.hypot(l[0]-p[0],l[1]-p[1])<200]; g=W+'/props/lib/%s.npz'%k
        if not L or not os.path.exists(g): continue
        me=data(Mesh.load(g),k); li=json.load(open(g[:-4]+'.json')).get('lights',[]) if os.path.exists(g[:-4]+'.json') else []
        for l in L: M=place(l[:3],l[3],l[4] if len(l)>4 else 1); add(me,k,M=M); lights(li,M=M)
sky(1.6 if FAST else 1.); [setattr(m.cycles,'emission_sampling','NONE') for m in bpy.data.materials if FAST]; y=C.yaw(s)+np.radians(turn); t=np.radians(tilt); camera(p,p+np.array([np.cos(y)*np.cos(t),np.sin(y)*np.cos(t),np.sin(t)]),lens,(w,h)); shot(f); print('meshes',n)
