"""Where everything of the approach stands -> out/place_approach.json"""
from common import *
P=[]
def put(geo,M,**k): P.append(dict(geo='approach/'+geo,m=np.asarray(M)[:3].round(5).ravel().tolist(),**k))
def spot(u,v,z=None,turnz=0.,s=1.): return place((*hall(u,v),gz(u,v) if z is None else z),YAW+math.radians(turnz),s)
put('stairs_left',FRONT); GATE=at('gate')
for n in ('front_steps','front_sides','front_kerbs','front_walls','front_beds','front_lane','front_setts','front_feet','front_wires','temizuya'): put(n,GATE)      # made in the frame of the gate by front.py
import glob
for f in sorted(f for k in ('hedge','azalea','pine') for f in glob.glob(GEO+'/approach/%s_front_*.json'%k)): put(os.path.basename(f)[:-5],GATE@np.r_[np.array(json.load(open(f))['at']).reshape(3,4),[[0,0,0,1]]])
R=RNG(3)
def row(name,a,b,z=None,step=2.,end=True,flip=False,s=1.,sink=.03,zs=1.):
    """hedge pieces from a to b (u, v): full pieces and a clipped end piece at b (and at a when end='both')"""
    a,b=A(*a),A(*b); L=np.linalg.norm(b-a); d=(b-a)/L; pa,pb=hall(*a),hall(*b); yaw=math.atan2(*(pb-pa)[::-1]); ends=(1 if end else 0)+(1 if end=='both' else 0); n=max(0,int(round((L-ends)/step))); k=L/(n*step+ends) if n or ends else 1.; x=0.
    for i in range(n+ends):
        w=1. if (end=='both' and i==0) or (end and i==n+ends-1) else step; c=a+d*(x+w/2)*k; lo=end=='both' and i==0; z0=(gz(*c) if z is None else z if not callable(z) else z(*c))-sink; M=place((*hall(*c),z0),yaw+(math.pi if lo else math.pi*int(R.integers(2)) if w==step else 0)); put(name+('_end' if w!=step or ends and step==1. else ''),M@np.diag([k,1,zs*R.uniform(.985,1.015),1])); x+=w
# ---- the garden on the right: soil
import terrace
gar=lambda u,v:BASE+float(terrace.garden(np.array([[-v]]),np.array([[u]]))[0,0])
# ---- pines
PINES=[(-24.3,12.9,'a',10,1.,0),(-9.3,-14.6,'b',60,.94,0),(-11.2,-13.4,'c',150,.88,1),(-6.1,-15.6,'a',140,1.06,1)]
for u,v,k,t,s,mid in PINES: z=gar(u,v) if -13.3<u<-7.3 and -14.5<v<-4.8 else None; put('pine_%s%s'%(k,'_mid' if mid else ''),spot(u,v,(z if z is not None else gz(u,v))-.04,t,s))
for u,v,k,t,s,mid in PINES:      # bamboo frame under the long limb
    f=GEO+'/approach/pine_%s%s.json'%(k,'_mid' if mid else ''); q=json.load(open(f)).get('prop') if os.path.exists(f) else None
    if q: M=np.r_[np.array([e['m'] for e in P if e['geo'].startswith('approach/pine_'+k)][-1]).reshape(3,4),[[0,0,0,1]]]; w=M@A(*q[:3],1); uu,vv=[float(x[0]) for x in uv(w[:2])]; g0=gar(uu,vv) if -13.3<uu<-7.3 and -14.5<vv<-4.8 else gz(uu,vv); d=M[:2,:2]@A(math.cos(q[3]),math.sin(q[3])); P.append(dict(geo='approach/pine_support',m=(place((w[0],w[1],g0-.02),math.atan2(d[1],d[0])+math.pi/2)@np.diag([1,1,(w[2]-.045-g0)/1.77,1]))[:3].round(5).ravel().tolist())); print('support',round(uu,1),round(vv,1),'limb over the ground',round(w[2]-g0,2))
def lie(u,v,up=0.,turnz=0.,s=1.,zf=None):
    """frame on the ground with its slope"""
    zf=zf or gz; q=hall(u,v); e=.5; tx=A(*E_,zf(u+e,v)-zf(u-e,v)); ty=A(*N_,zf(u,v+e)-zf(u,v-e)); tx/=np.linalg.norm(tx); tz=unit(np.cross(tx,ty)); return frame(A(*q,zf(u,v)+up),tx,np.cross(tz,tx),tz)@turn('z',turnz)@np.diag([s,s,1,1])
for u,v,k,t,s,mid in PINES: inside=-13.0<u<-7.8 and -14.2<v<-5.2; put('pine_litter',lie(u,v,.05 if inside else .012,R.uniform(0,360),1. if inside else .62,(lambda a,b:gar(min(max(a,-13.4),-7.35),b)) if inside else None))
put('pine_ring',lie(-24.3,12.9,.016))
# ---- the tall hedge beside the second torii, its low bush, the hedge on the other side of the way to the storehouse
row('hedge_tall',(-21.6,-6.9),(-29.3,-6.9),end='both'); row('hedge_low',(-29.3,-7.75),(-31.3,-7.75),end='both',zs=1.5)
row('hedge_tall',(-19.6,-15.7),(-31.6,-15.7),end='both'); row('hedge_low',(-16.9,-10.9),(-16.9,-13.9),end='both'); row('hedge_box',(-33.5,-13.0),(-58.,-12.6),end='both')
# ---- lamps, bollards, drain, covers, boards
def along(s,d,dz=0.,turnz=0.): p,t=SANDO.at(s,d); q=p[0]; f=.5; g=(ground([q+t[0]*f])-ground([q-t[0]*f]))[0]/(2*f); return place((*q,float(ground([q])[0])+dz),math.atan2(t[0,1],t[0,0])-math.pi/2+math.radians(turnz)),g
LN=SANDO.len; sx=lambda x:float(SANDO.sd([(x,-3.)])[0][0])
for s,d in ((sx(-28.7),10.9),(sx(-32.2),-10.9),(sx(-52.),9.2)): M,_=along(s,d,turnz=22.5); put('lamp_off',M,lit='approach/lamp_on')
for s in np.arange(sx(-104),sx(-54),9.6):
    for d in (-6.2,6.2): put('light_off',along(s,d)[0],lit='approach/light_on')
for i in range(8): put('bollard',spot(-31.9-1.62*i,-7.75,turnz=R.normal(0,2)))
for s in np.arange(sx(-50)+.5,LN-3.5,1.): M,g=along(s,9.3,.010); P.append(dict(geo='approach/drain',m=(M@turn('x',math.degrees(math.atan(g)))@turn('z',90))[:3].round(5).ravel().tolist()))
for i in range(3): M,g=along(sx(-30.6),-5.95-.16*i,.012); P.append(dict(geo='props/grate',m=(M@turn('x',math.degrees(math.atan(g)))@turn('z',90))[:3].round(5).ravel().tolist()))
for x,d in ((-27.,4.4),(-21.,-5.2),(-44.,-4.3)): M,g=along(sx(x),d,.010,20); put('manhole',M)
put('board_gate',GATE@move(4.87,-9.5,-1.43)@np.diag([.92,1,1,1]));  put('way_board',spot(-30.6,-10.7,turnz=-14)); [put('barrels',GATE@move(x,-5.55,-.03)) for x in (-13.7,-10.4,-7.2,8.4,11.7)]
for k in range(15): u=-34.2-1.8*k; M=spot(u,-16.9,turnz=180); put('fence_bamboo',M)
for k in range(9): u=-34.5+1.8*k; M=spot(u,-16.9,turnz=180) if u<-18 else None; M is not None and put('fence_bamboo',M)
for k in range(12): M=spot(-34.6,13.2+1.8*k,turnz=0) if k<7 else None; M is not None and put('fence_bamboo',M)
# ---- rope round the place where cars are blessed
RP=[(-28.4,-8.9),(-24.9,-8.8),(-21.4,-8.9),(-21.3,-11.8),(-24.8,-12.2),(-28.3,-12.3)]
for u,v in RP: put('rope_post',spot(u,v,turnz=R.uniform(0,360)))
for (a,b),(c,d) in zip(RP[:-1],RP[1:]): L=math.hypot(c-a,d-b); pa,pb=hall(a,b),hall(c,d); za,zb=gz(a,b),gz(c,d); M=place((*(pa+pb)/2,(za+zb)/2),math.atan2(*(pb-pa)[::-1])); put('rope_span',M@turn('y',-math.degrees(math.atan2(zb-za,L)))@np.diag([L/2.6,1,1,1]))
# ---- paving beyond the setts of the approach: same pieces, made by stone/paths.py
for d0,d1,u0,u1 in ((-16.2,-12.6,-35.,-5.5),(12.6,19.3,-26.4,-14.6)):
    for d in np.arange(d0,d1+.01,1.2):
        for s in np.arange(.6,LN+8,1.2):
            if s>LN-12.75+.5 and not d>15.6: continue      # front.py
            if s>LN-.1: q=hall(-13.55+(s-LN),d); dr=E_
            else: p_,t_=SANDO.at(s,d); q=p_[0]; dr=t_[0]
            nn=A(-dr[1],dr[0]); hh=ground([q+dr*.5,q-dr*.5,q+nn*.5,q-nn*.5]); tx=A(*dr,hh[0]-hh[1]); tx/=np.linalg.norm(tx); tz=unit(np.cross(tx,A(*nn,hh[2]-hh[3]))); M=frame(A(*q,hh.mean()),tx,np.cross(tz,tx),tz)
            u=float(uv(q)[0][0])
            if u0<u<u1 and not (-14.3<u<-6.8 and -15.2<float(uv(q)[1][0])<-12): P.append(dict(geo='stone/sett%d'%R.integers(5),m=(M@turn('z',90+180*int(R.integers(2))))[:3].round(5).ravel().tolist()))
def kerbs(a,b):
    a,b=A(*a),A(*b); L=np.linalg.norm(b-a); n=max(1,round(L/3.6))
    for i in range(n): c0,c1=a+(b-a)*i/n,a+(b-a)*(i+1)/n; p0,p1=hall(*c0),hall(*c1); z0,z1=gz(*c0),gz(*c1); d=A(*(p1-p0),z1-z0); l=np.linalg.norm(d); x=d/l; y=unit(A(-d[1],d[0],0)); put('kerb_line',frame(A(*(p0+p1)/2,(z0+z1)/2-.01),x,y,np.cross(x,y))@np.diag([l/3.6,1,1,1]))
kerbs((-36.,12.48),(-26.55,12.42)); kerbs((-26.55,12.5),(-26.55,19.75)); kerbs((-26.5,19.78),(-14.4,19.78))
# ---- buildings
put('storehouse',spot(-14.65,-18.55,39.95)); put('base_south',FRONT)
for k in range(3): put('garden_wall',place((*hall(-10.5+3.6*k,-16.42),39.93),AX+math.pi))
for k in range(6): put('garden_wall',spot(-16.55,-23.1-3.6*k,39.93))
for k,n in enumerate(('d','a','b','c')):
    if n=='d': continue      # a photograph shows the tiled house of place_gateside.json here
    x,y,z=((-7.6,32.7,.35),(2.0,32.8,.25),(9.9,33.9,.15),(20.8,33.7,.10))[k]; put('shop_'+n,place((x,y,float(max(ground([(x+e,y-3.9)])[0] for e in (-4,0,4)))-.05),math.radians(4.5)))
put('shop_e',place((-35.5,18.2,36.62),math.radians(10)))
for s in np.arange(sx(-101),sx(-51),3.6): M,g=along(s,8.6); put('wall_white',M@turn('z',90)@turn('y',-math.degrees(math.atan(g))*0)); M,g=along(s-8,-8.6); put('wall_white',M@turn('z',-90))
for n,o in (('town_west',(-205.,0.)),('town_north',(0,0)),('town_south',(0,0))): put(n,place((*o,BASE),0))
put('parking',FRONT)
# ---- moss in the joints of the walls and along the copings: cushions made by nature/
RM=RNG(77)
for n,k in (('base_south',.5),):
    f=GEO+'/approach/%s_spots.json'%n
    for q in (json.load(open(f)) if os.path.exists(f) else []):
        if RM.random()>k: continue
        s=RM.uniform(.45,1.05); P.append(dict(geo='plants/moss_'+'aaab'[int(RM.integers(4))],m=(FRONT@A(*q)@np.diag([s*RM.uniform(1.,1.7),s*RM.uniform(.5,.9),s*.75,1])@turn('z',RM.choice([0,180])))[:3].round(5).ravel().tolist()))
import front as FR
def moss(M,k='abbc',lo=.5,hi=1.1): P.append(dict(geo='plants/moss_'+k[int(RM.integers(len(k)))],m=(GATE@M@np.diag([*(RM.uniform(lo,hi)*A(1,1,.8)),1]))[:3].round(5).ravel().tolist()))
for x0,x1,y,z in ((-14.8,-4.9,-9.0,-1.145),(-14.8,-4.8,-7.68,-.05),(4.9,16.,-7.38,-.09)):      # along the cover stones
    for x in np.arange(x0,x1,.42):
        if RM.random()<.45: moss(move(x+RM.uniform(-.2,.2),y+RM.uniform(.02,.3),z)@turn('z',RM.uniform(0,360)))
for _ in range(95):      # in the joints of the rough stones on the right, more where it drips
    x=4.8+11*RM.random()**1.5; moss(frame((x,-7.335,RM.uniform(-1.55,-.58)),(1,0,0),(0,0,1),(0,-1,0))@turn('z',RM.uniform(0,360)),'aaab',.35,.9)
for _ in range(75):      # on the ground of the garden, in groups
    x,y=RM.uniform(4.9,14.4),RM.uniform(-12.7,-7.5)
    if min(math.hypot(x-a[0],y-a[1]) for a in FR.AZ)<.5: continue
    for _ in range(int(RM.integers(1,4))): a,b=x+RM.normal(0,.28),y+RM.normal(0,.28); moss(move(a,b,float(FR.garden_z(a,b))+.005)@turn('z',RM.uniform(0,360)),'bccd',.6,1.1)
if __name__=='__main__':
    for g,x,y,z,t in (('a',12.0,17.,-6.9,40),('a',13.6,18.5,-6.9,170),('a',10.6,19.,-7.1,280),('a',12.8,20.5,-6.5,95),('a',11.2,22.,-6.5,220),('a',14.6,22.,-6.4,330),('b',7.4,18.5,-7.8,10),('b',6.4,20.,-7.5,100),('b',8.2,22.,-7.1,200),('b',5.2,23.,-6.9,300),('b',20.5,28.,-8.3,150),('b',21.5,30.,-8.0,20)): P.append(dict(geo='plants/kusu_new_%s_near'%g,m=(GATE@move(x,y,z)@turn('z',t))[:3].round(5).ravel().tolist()))      # evergreen crowns behind the corridor, in young leaves
    json.dump([p for p in P if os.path.exists(GEO+'/%s.npz'%p['geo'])],open(OUT+'/place_approach.json','w')); print(len(P),'placed; missing',sorted({p['geo'] for p in P if not os.path.exists(GEO+'/%s.npz'%p['geo'])}))
