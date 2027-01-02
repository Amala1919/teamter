"""Plants the hill: trees, undergrowth and fallen leaves -> out/place_trees.json, place_under.json, place_leaves.json
Takes ground(), out/keep.json, site/plan.py, the aerial photo (where there is a wood at all). python3 place.py [out picture]"""
import sys; from veg import *; from plan import *; import shapely; import fi,plan as _pl; LEFT=_pl.LEFT=LEFT0; fi._G.clear(); fi._G.update({k:v for k,v in np.load(OUT+'/ground_plain.npz').items()})      # the wood was drawn along the surveyed left row and on its ground, and stays where it is; night_stretch.leaves() sets every piece to the height of the finished ground
from scipy.ndimage import gaussian_filter,map_coordinates
rs=RNG(20271126); KP=json.load(open(OUT+'/keep.json')) if os.path.exists(OUT+'/keep.json') else dict(clear=[],lines=[])
X0,X1,Y0,Y1=-196.,436.,-146.,146.
# ---------------------------------------------------------------- where: distances and densities
LN=[(np.array([Line(l['pts']).at(s)[0][0] for s in np.arange(0,Line(l['pts']).len,.5)]),l['half']) for l in KP['lines']]
TUN=[(cKDTree(l.p),l) for l in (LEFT,RIGHT)]; WALK=cKDTree(np.concatenate([p for p,_ in LN])); BLD=shapely.union_all([shapely.Polygon(p) for p in KP['clear']]+[shapely.Polygon([tuple((place((*h['at'],0),h['yaw'])@A(sx*(h['eaves'][0]/2+1.5),sy*(h['eaves'][1]/2+1.5),0,1))[:2]) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))]) for h in HALLS.values()])
def d_path(q): return np.min([cKDTree(p).query(q)[0]-h for p,h in LN],0)      # free distance to the edge of what must stay clear
def d_walk(q): return WALK.query(q)[0]
def d_tun(q): return np.min([t.query(q)[0] for t,_ in TUN],0)
def d_bld(q): return shapely.distance(shapely.points(np.atleast_2d(q)),BLD)
def things():
    P=[]
    for n in ('torii','stone','props'):
        f=OUT+'/place_%s.json'%n
        g={'torii':'rows','props':'props'}.get(n); q=OUT+'/%s_plain.json'%g
        if g and os.path.exists(q): P+=[(x[0],x[1]) for x in json.load(open(q)) if len(x)<3 or not any(w in x[2] for w in ('peb','sett','pave'))]; continue      # the state before the stretches of photographs 33 and 18 were built in: the wood was drawn round it
        if os.path.exists(f): P+=[(e['m'][3],e['m'][7]) for e in json.load(open(f)) if 'peb' not in e['geo'] and 'sett' not in e['geo'] and 'pave' not in e['geo']]
    return cKDTree(np.array(P)) if P else None
OBJ=things()
def noise(q,size,seed):
    """soft noise 0..1 with patches of `size` metres"""
    g=RNG(seed).uniform(0,1,(64,64)); q=np.atleast_2d(q)/size; v=map_coordinates(g,[np.mod(q[:,1]+7.3,64),np.mod(q[:,0]+3.1,64)],order=3,mode='grid-wrap'); return np.clip((v-.5)*1.35+.5,0,1)
def photo():
    """share of green crowns and how yellow they are, on a 1 m grid, from the aerial photo"""
    from PIL import Image
    from geo import KX,KY,LAT0,LON0
    P=np.array(Image.open(DATA+'/photo18.png').convert('RGB')).astype(float); x=np.arange(X0,X1,1.); y=np.arange(Y0,Y1,1.); n=2**18*256; px=((x/KX+LON0)+180)/360*n-229937*256; la=np.radians(y/KY+LAT0); py=(1-np.arcsinh(np.tan(la))/np.pi)/2*n-103862*256; V,U=np.meshgrid(py,px,indexing='ij'); im=np.stack([map_coordinates(gaussian_filter(P[...,c],1.2),[V,U],order=1,mode='constant',cval=-1) for c in range(3)],-1); out=im[...,0]<0; s=im.sum(-1)+1; gr=(im[...,1]/s>.338)&(s<400)|(s<165); W=gaussian_filter(gr.astype(float),2.2); W[out]=1.; ye=gaussian_filter(((im[...,0]+im[...,1])/2-im[...,2])/s*3,3); ye[out]=0; dk=gaussian_filter(np.where(out,300.,s),2.5); return x,y,W,ye,dk
PX,PY,WOOD,YEL,DARK=photo()
def pick(G,q): q=np.atleast_2d(q); return G[np.clip((q[:,1]-Y0).astype(int),0,G.shape[0]-1),np.clip((q[:,0]-X0).astype(int),0,G.shape[1]-1)]
def slope(q): e=.6; return np.hypot(ground(q+A(e,0))-ground(q-A(e,0)),ground(q+A(0,e))-ground(q-A(0,e)))/(2*e)
POOL=dict(sugi='a',hinoki='a',kusu='a',shii='ab',kashi='a',bamboo='a',momiji_red='c',momiji_orange='a',young='ab')      # shapes used in the fine version: memory (0.65 GB for a million triangles) forbids more in one picture; all together below 3.5 million
T_,U_,L_=[],[],[]
def put(L,geo,x,y,yaw=None,s=1.,sink=0.,M=None,**k):
    yaw=rs.uniform(0,6.283) if yaw is None else yaw; z=float(ground([(x,y)])[0])-sink; m=place((x,y,z),yaw,s) if M is None else M; L.append(dict(geo='plants/'+geo,m=[round(float(v),4) for v in m[:3].ravel()],**k))
def lying(x,y,yaw,s=1.,up=0.,e=.35,flip=False):
    """frame that follows the ground: for litter"""
    a=ground([(x+e,y),(x-e,y),(x,y+e),(x,y-e)]); n=unit(A(-(a[0]-a[1])/(2*e),-(a[2]-a[3])/(2*e),1)); t=A(np.cos(yaw),np.sin(yaw),0); t=unit(t-n*(t@n)); b=np.cross(n,t); M=np.eye(4); M[:3,0],M[:3,1],M[:3,2]=t*s,b*s,n*s; M[:3,3]=(x,y,float(a.mean())+up); return M
_st=[]
def stone_top(x,y):
    """height of the paving itself (geo/stone), or of the ground where there is none"""
    if not _st:
        R=[]
        for n in ('right','left','fork','lane','end','hill0','hill01','hill1','hill2'):
            f=GEO+'/stone/%s.npz'%n
            if os.path.exists(f): B=Mesh.load(f).arrays()['solid']; p=B['pos'].astype(float)[B['tri']]; c=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); R.append(p[c[:,2]>.9*np.linalg.norm(c,axis=1)+1e-12])
        R=np.concatenate(R) if R else np.zeros((0,3,3)); _st[:]=[shapely.STRtree(shapely.polygons(R[:,:,:2])),R]
    g=float(ground([(x,y)])[0]); i=_st[0].query(shapely.Point(x,y),predicate='intersects'); z=[v for v in _st[1][i][:,:,2].mean(1) if abs(v-g)<.06]; return max(z) if z else g
def single(g,x,y): M=lying(x,y,rs.uniform(0,6.28),rs.uniform(.85,1.2),0,.05); M[2,3]=stone_top(x,y)+.0012; put(L_,'fallen_'+g,x,y,M=M)
# ---------------------------------------------------------------- trees
CROWN=dict(sugi=(.55,1.,2.6,23.),hinoki=(.45,1.,2.3,18.),kusu=(.28,1.,7.2,18.),shii=(.45,1.,4.4,15.5),kashi=(.45,1.,4.1,14.7),momiji=(.25,1.,3.8,7.2),bamboo=(.45,1.,2.4,16.),young=(.2,1.,2.,7.))
HERO=[      # set by hand: x, y, kind, shape, size, lanes of light to keep open (compass, height, width, length)
 (112.5,27.0,'momiji_red','c',1.05,[(228,19,4.,40)]),(108.5,15.6,'momiji_orange','a',1.,[(228,19,3.,30)]),(126.5,9.8,'momiji_red','c',1.,[]),(-41.5,-12.5,'kusu','a',1.12,[]),(-33.5,9.6,'momiji_red','c',1.,[]),(-62.,-17.5,'momiji_orange','a',1.,[])]
FORK=[(203.2,-14.6,'momiji_red','c',1.0),(210.6,-32.6,'momiji_orange','a',.92),(198.6,-6.5,'momiji_orange','a',1.0),(201.,-33.5,'momiji_red','c',.95)]      # only for pictures that want red at the fork: out/place_maple.json
def trees():
    N=[]; grid={}; cell=8.
    def near(x,y,r):
        i,j=int(x//cell),int(y//cell)
        for a in (-1,0,1):
            for b in (-1,0,1):
                for (u,v,w) in grid.get((i+a,j+b),()):
                    if (u-x)**2+(v-y)**2<((r+w)/2)**2: return True
        return False
    def add(x,y,r,k,v,s): grid.setdefault((int(x//cell),int(y//cell)),[]).append((x,y,r)); N.append((x,y,k,v,s))
    lanes=[]
    for x,y,k,v,s,ln in HERO:
        if d_bld(A(x,y))[0]<1 or d_path(A(x,y)[None])[0]<.4: print('hand-set tree stands in a clear area',x,y,k); continue
        add(x,y,4.2 if k!='kusu' else 13.,k,v,s)
        for az,el,w,l in ln: a=np.radians(az); lanes.append((x,y,float(ground([(x,y)])[0])+4.2*s,np.sin(a),np.cos(a),np.tan(np.radians(el)),w,l))
    lanes=np.array(lanes)
    n=52000; Q=np.c_[rs.uniform(X0,X1,n),rs.uniform(Y0,Y1,n)]; kd=ground(Q,'kind'); ok=((kd==0)|(kd==5))&(pick(WOOD,Q)>.5)&(d_bld(Q)>1.2); Q=Q[ok]; dp,dt,dw=d_path(Q),d_tun(Q),d_walk(Q); gap=noise(Q,13,1); con=noise(Q,26,2)*.75+noise(Q,9,3)*.25; dens=noise(Q,11,4); ob=OBJ.query(Q)[0] if OBJ is not None else np.full(len(Q),9.); z=ground(Q); dk=pick(DARK,Q); ye=pick(YEL,Q); c=rs.random(len(Q)); g=rs.random(len(Q)); big=rs.random(len(Q))
    thick=Q[:,0]>84; bam=(Q[:,0]>306+noise(Q,17,10)*46)&(noise(Q,30,9)*.8+(ye>.47)*.25>.56)      # bamboo only far up in the east
    for i,(x,y) in enumerate(Q):
        if gap[i]<.13 or ob[i]<.75: continue
        if bam[i]:
            if dp[i]>2.6 and not near(x,y,2.9): add(x,y,2.9,'bamboo','abc'[int(c[i]*3)],rs.uniform(.85,1.08))
            continue
        close=dt[i]<5.5; cf=(.13+.30*(con[i]-.5)*2 if dt[i]<45 else .27+.45*(con[i]-.5)*2)-.0006*(dk[i]-250)
        if g[i]<cf: k='sugi' if c[i]<(.58 if con[i]>.5 else .40) else 'hinoki'; r=(2.9 if k=='sugi' else 2.5)*(.80+.55*dens[i]); m=.35
        elif c[i]<(.20 if dt[i]>45 else .10): k='kusu'; r=6.6*(.85+.4*dens[i]); m=.75
        else: k='shii' if c[i]<.60 else 'kashi'; r=4.6*(.76+.62*dens[i]); m=.45
        young=big[i]<.16; s=rs.uniform(.50,.74) if young else np.clip(np.exp(rs.normal(0,.10)),.80,1.22); r*=.6 if young else 1.
        if dp[i]<m*s+(.25 if dt[i]<9 else .5)+(1.2 if young and dt[i]<6 and k in('shii','kashi') else 0): continue
        if close and k in('shii','kashi') and dp[i]<.9: continue
        if near(x,y,r): continue
        lo,_,cr,H=CROWN[k]; H*=s
        if len(lanes):      # does this crown stand in a lane of light?
            ux,uy=x-lanes[:,0],y-lanes[:,1]; t=ux*lanes[:,3]+uy*lanes[:,4]; lat=np.abs(-ux*lanes[:,4]+uy*lanes[:,3]); h=lanes[:,2]+t*lanes[:,5]-z[i]
            if ((t>1)&(t<lanes[:,7])&(lat<lanes[:,6]*.55+cr*s*.55)&(h>lo*H*.85)&(h<H*1.02)).any(): continue
        add(x,y,r,k,'abc'[rs.integers(0,3)],s)
        if k in('shii','sugi','hinoki') and rs.random()<.35:      # group: one or two close neighbours
            for _ in range(rs.integers(1,3)):
                a=rs.uniform(0,6.28); q=A(x+np.cos(a)*r*.62,y+np.sin(a)*r*.62); 
                if d_path(q[None])[0]>.8 and d_bld(q)[0]>1.5 and ground([q],'kind')[0]==0 and not near(*q,1.3) and not len(lanes): add(*q,1.3,k,'abc'[rs.integers(0,3)],s*rs.uniform(.7,.95))
    Y=[]; G=cKDTree(np.array([(a[0],a[1]) for a in N])); yd=noise(Q,8,51); pr=dict(zip(range(len(Q)),G.query(Q)[0]))
    for i,(x,y) in enumerate(Q):      # young evergreens: a green wall at 4 to 14 m from the way, loose, with openings
        w=dt[i] if x>190 else dw[i]; lim=(.95 if w<15 else .45)*(yd[i]>.24)*(w>3.2)*(w<34)
        if rs.random()>lim or dp[i]<1.5 or ob[i]<1.2 or pr[i]<.9 or kd[ok][i]!=0: continue
        if any((a[0]-x)**2+(a[1]-y)**2<(2.6+1.8*(1-yd[i]))**2 for a in Y): continue
        if len(lanes) and ((lambda t,l:(t>1)&(t<12)&(l<1.5))((x-lanes[:,0])*lanes[:,3]+(y-lanes[:,1])*lanes[:,4],np.abs(-(x-lanes[:,0])*lanes[:,4]+(y-lanes[:,1])*lanes[:,3]))).any(): continue
        Y.append((x,y)); N.append((x,y,'young','ab'[int(rs.random()<.45)],rs.uniform(.70,1.15)))
    P=np.array([(a[0],a[1]) for a in N]); dw=d_walk(P); sl=slope(P); cnt={}
    for (x,y,k,v,s),w,q in zip(N,dw,sl):
        lv='near' if w<(25 if k!='bamboo' else 12) else 'mid' if w<70 else 'far'; v=POOL[k][int(x*7+y*3)%len(POOL[k])] if lv=='near' else 'ab'[int(x*5+y*3)%2] if lv=='mid' and k!='bamboo' else 'a' if lv=='mid' else v; cnt[(k,lv)]=cnt.get((k,lv),0)+1; r=.06 if k=='young' else .5 if k=='kusu' else .3 if k in('sugi','hinoki','shii') else .15; put(T_,'%s_%s_%s'%(k,v,lv),x,y,s=s,sink=.06+min(q,.8)*r*s*.8)
    print('trees',len(N),cnt); return P,[a[2] for a in N],np.array([a[4] for a in N])
# ---------------------------------------------------------------- undergrowth
def under(P,K):
    tr=cKDTree(P); n=46000; q=np.concatenate([p[rs.integers(0,len(p),n//len(LN))]+rs.normal(0,1,(n//len(LN),2))*rs.choice([3.,7.,14.],(n//len(LN),1)) for p,h in LN]); q=q[(q[:,0]>X0)&(q[:,0]<X1)&(q[:,1]>Y0)&(q[:,1]<Y1)]; kd=ground(q,'kind'); dp,dt=d_path(q),d_tun(q); ob=OBJ.query(q)[0] if OBJ is not None else np.full(len(q),9.); dtr=tr.query(q)[0]; ok=((kd==0)|(kd==5))&(d_bld(q)>.2)&(ob>.22)&(dtr>.35)&(dp>-.35)&((dt>1.22)|(d_walk(q)>3)); ok&=pick(WOOD,q)>.3; q,dp,dt,dtr=[v[ok] for v in (q,dp,dt,dtr)]
    f1,f2,f3=noise(q,6,21),noise(q,9,22),noise(q,4.5,23); c=rs.random(len(q)); sl=slope(q); done={}; cnt={}
    def free(x,y,r,cell=.5):
        i,j=int(x//cell),int(y//cell); R=int(r/cell)+1
        for a in range(-R,R+1):
            for b in range(-R,R+1):
                for u,v,w in done.get((i+a,j+b),()):
                    if (u-x)**2+(v-y)**2<(max(r,w)*.85)**2: return False
        done.setdefault((i,j),[]).append((x,y,r)); return True
    for i,(x,y) in enumerate(q):
        edge=np.exp(-max(dp[i],0)/2.2); foot=np.exp(-dtr[i]/.7); far=dp[i]>9; pf=(f1[i]>.56)*(.05+.26*edge+.24*foot+.30*min(sl[i],.8))*(.25 if 192<x<204 and y>-27 else 1); ps=(f2[i]>.80)*(dt[i]>14)*.45; pu=(f3[i]>.46)*(.05+.07*(dp[i]>1.5)); s=rs.uniform(.75,1.25)
        if c[i]<pf: g,r='fern_'+'abcd'[rs.choice(4,p=(.26,.38,.06,.30))],.50; g+='_mid' if far else ''
        elif c[i]<pf+ps and dp[i]>.3: g,r='sasa_'+'abc'[rs.integers(0,3)],.40
        elif c[i]<pf+ps+pu and dp[i]>.35: g,r='under_%s_%s'%('abc'[rs.choice(3,p=(.45,.25,.30))],'near' if dp[i]<12 else 'mid'),1.0; s=rs.uniform(.55,1.1)
        elif c[i]>.975 and not far: g,r='seedling_'+'abc'[rs.integers(0,3)],.15
        elif c[i]>.93 and dp[i]<1.5: g,r='grass_'+'abc'[rs.integers(0,3)],.12
        elif c[i]>.915 and dp[i]<1.2: g,r='weed_'+'abc'[rs.integers(0,3)],.10
        elif c[i]>.87 and dp[i]<6 and (foot>.3 or sl[i]>.3): g,r='moss_'+'abc'[rs.integers(0,3)],.16
        else: continue
        if dt[i]<2.3 and dp[i]<.8 and r>.5: continue
        if not free(x,y,r): continue
        if g.startswith('moss'): put(U_,g,x,y,M=lying(x,y,rs.uniform(0,6.28),s,-.004))
        else: put(U_,g,x,y,s=s,sink=.015 if r<.9 else .03)
        cnt[g[:5]]=cnt.get(g[:5],0)+1
    # moss and ferns round the feet of the trees beside the path
    for (x,y),k in zip(P,K):
        if d_walk(A(x,y)[None])[0]<14 and 'bam' not in k:
            for _ in range(rs.integers(1,5)):
                a=rs.uniform(0,6.28); r=(.62 if k=='kusu' else .42)*rs.uniform(.85,1.5); u=A(x+np.cos(a)*r,y+np.sin(a)*r)
                if d_path(u[None])[0]>.1 and ground([u],'kind')[0]==0: put(U_,*(('moss_'+'abc'[rs.integers(0,3)],u[0],u[1]) if rs.random()<.6 else ('fern_'+'bd'[rs.integers(0,2)],u[0],u[1])),s=rs.uniform(.7,1.15),sink=.01)
    # set by hand: the bare-stemmed shrub and ferns between the two tunnels at the fork
    for g,s_,d,s,a in (('shrub_a_near',1.15,0.,1.,.4),('seedling_b',1.9,.1,1.2,0.),('fern_b',3.0,-.1,.9,1.),('fern_d',2.3,.35,1.,2.),('grass_b',4.3,.25,1.3,2.),('fern_d',4.6,.0,1.1,.5),('fern_d',5.9,-.2,1.2,.6),('seedling_a',3.6,.4,1.3,1.),('fern_b',7.4,.1,1.2,4.),('under_c_near',9.2,-.5,.8,2.5),('under_a_near',11.,.6,.75,3.),('fern_b',8.3,.8,.9,.2)):      # s_ metres up between the two rows, d to the left of their middle
        p=(LEFT.at(s_)[0][0]+RIGHT.at(s_)[0][0])/2; n=LEFT.at(s_)[0][0]-RIGHT.at(s_)[0][0]; q_=p+unit(n)*d; put(U_,g,q_[0],q_[1],a,s,.01)
    print('under',len(U_),cnt)
# ---------------------------------------------------------------- fallen leaves
def leaves(P,K):
    mp=np.array([p for p,k in zip(P,K) if 'momiji' in k]); mk=[k.split('_')[1] for k in K if 'momiji' in k]; MT=cKDTree(mp); cnt=0
    def mix(x,y):
        d,i=MT.query((x,y)); p=np.exp(-(d/3.6)**2); return ('gold' if mk[i] in('gold','green') else 'maple') if rs.random()<p else 'forest'
    for l in (LEFT,RIGHT):      # what lies between paving and posts is made by strips.py (place_strip.json)
        for s in rs.uniform(0,l.len,int(l.len*1.2)):      # single ones on the stone, mostly along its edges
            d=rs.choice([-1,1])*(.53-min(abs(rs.normal(0,.10 if rs.random()<.72 else .34)),.5)); p,_=l.at(s,d); x,y=p[0]; m=mix(x,y); g=['long_a','long_b','long_c','long_d','long_e','long_f','oak','camphor'] if m=='forest' or rs.random()<.5 else ['maple_red','maple_orange','maple_wine']; single(g[rs.integers(0,len(g))],x,y)
    for s in rs.uniform(55,HILL.len,150): d=rs.choice([-1,1])*(1.15-abs(rs.normal(0,.35))); p,_=HILL.at(s,d); x,y=p[0]; g=['long_a','long_b','long_d','oak','camphor','maple_red'] if mix(x,y)=='forest' else ['maple_red','maple_orange','maple_gold','maple_wine']; single(g[rs.integers(0,len(g))],x,y)
    n=30000; q=np.concatenate([p[rs.integers(0,len(p),n//len(LN))]+rs.uniform(-9,9,(n//len(LN),2)) for p,h in LN]); kd=ground(q,'kind'); dp,dt=d_path(q),d_tun(q); dh=cKDTree(HILL.p).query(q)[0]; fr=np.max([l.sd(q)[0]<-.25 for l in (LEFT,RIGHT)],0); ok=((kd==0)|(kd==5))&(d_bld(q)>.3)&((dt>1.17)|fr&(dh>1.45))&((dt<9)|(dp>.3)|(dh>1.45)); q,dt,dh=q[ok],dt[ok],dh[ok]; f=noise(q,3.2,41); w=np.minimum(dt,dh); c=rs.random(len(q)); g=set()
    for i,(x,y) in enumerate(q):      # pieces of a square metre, close together near the ways, sorted into thick and thin by a slow noise
        near_=dt[i]<1.62 or dh[i]<1.9 and dt[i]<4; st=.42 if near_ else .72 if w[i]<3.6 else .95; cell=(int(x/st),int(y/st),st)
        if cell in g or c[i]>np.exp(-max(w[i]-4.5,0)/3.5): continue
        g.add(cell); m=mix(x,y); v=f[i]+rs.normal(0,.10)+(.10 if dt[i]<4 else 0)-(.28 if dh[i]<2.1 and dt[i]>6 else .10 if dh[i]<2.1 else 0); k='floor_'+('full' if v>.50 else 'mid' if v>.30 else 'thin')+'_'+'abc'[rs.integers(0,3)] if m=='forest' or rs.random()<.35 else 'litter_%s_%s'%(m,'ab'[int(rs.random()<.6)]); k='floor_small_'+'abc'[rs.integers(0,3)] if near_ else k; put(L_,k,x,y,M=lying(x,y,rs.uniform(0,6.28),rs.uniform(.9,1.1),.004))
    for n in ('hill','back1','back2','inner'):      # blown together on the steps, in the corners against the next riser
        q=STAIRS[n]; p,e=np.array(q['foot'][0],float),np.array(q['foot'][1],float); r=unit(e-p); g=A(-r[1],r[0]); W=np.linalg.norm(e-p); rise=(q['z1']-q['z0'])/q['n']; yaw=np.arctan2(-g[0],g[1])
        for k in range(1,q['n']):
            for sd in (0,1):
                if rs.random()>(.55 if n=='hill' else .22): continue
                s=min(rs.uniform(.55,.95),q['tread']/.34*.72); f=(.30*s+rs.exponential(.10)) if sd==0 else W-.30*s-rs.exponential(.10); c=p+r*f+g*(k*q['tread']-.012); M=place((*c,q['z0']+rise*k+.002),yaw,s); d,i=MT.query(c); put(L_,'drift_%s_a'%('maple' if d<6 and rs.random()<.6 else 'forest'),*c,M=M)
    print('leaves',len(L_))
def picture(f,P,K):
    from PIL import Image,ImageDraw
    k=4; im=Image.fromarray((np.clip(WOOD,0,1)[::-1]*90+150).astype('u1')).resize((int((X1-X0)*k),int((Y1-Y0)*k))).convert('RGB'); d=ImageDraw.Draw(im); C=dict(sugi=(20,60,40),hinoki=(40,90,60),kusu=(60,120,30),shii=(110,130,30),kashi=(80,140,60),bamboo=(170,200,60),momiji=(210,40,20),young=(0,160,90)); R=dict(young=1.4,sugi=2.6,hinoki=2.3,kusu=7,shii=4.3,kashi=4.2,bamboo=2.,momiji=3.8); g=lambda x,y:((x-X0)*k,(Y1-y)*k)
    for (x,y),n in sorted(zip(map(tuple,P),K),key=lambda a:-R[a[1].split('_')[0]]): n=n.split('_')[0]; a,b=g(x,y); r=R[n]*k; d.ellipse((a-r,b-r,a+r,b+r),outline=C[n],fill=None); d.ellipse((a-2,b-2,a+2,b+2),fill=C[n])
    for p,_ in LN: d.line([g(*q) for q in p],fill=(255,80,0),width=3)
    im.save(f)
def sight(L):
    """a photograph from the foot of the stairs shows where the sky is open behind the gate: trees that would stand there are made smaller, or left out"""
    sys.path.insert(0,HERE+'/match'); import romon; Gi=np.linalg.inv(romon.G); N=[]
    for e in L:
        M=np.array(e['m'],float).reshape(3,4); p=Gi@np.r_[M[:,3],1.]; n=e['geo'].split('/')[1]; k=n.rsplit('_',2)[0]; c=CROWN.get(k) or CROWN.get(k.split('_')[0]); s=np.linalg.norm(M[:,0])
        if c is None or p[1]<-5: N.append(e); continue
        u=romon.see([[p[0]-c[2]*s*.8,p[1],p[2]+c[3]*s],[p[0]+c[2]*s*.8,p[1],p[2]+c[3]*s]])
        if u[1,0]<0 or u[0,0]>1300: N.append(e); continue
        lim=440. if u[1,0]<870 or u[0,0]>1050 else 418.; z=romon.on(u[:,0].mean(),lim,1,p[1])[2]; r=(z-p[2])/(c[3]*s)
        if r<.45: continue
        if r<1: M[:,:3]*=r; e=dict(e,m=[round(float(v),4) for v in M.ravel()])
        N.append(e)
    print('sight',len(L),len(N)); return N
def fork_forest():
    """the wood round the fork as photograph 07 shows it: trunks where it shows them (pixel column, metres away, size, lean), open sky between the two rows, beside them and over the place before them. Runs last and with its own chance, so that no other tree changes"""
    import importlib.util as iu; sp=iu.spec_from_file_location('sitefork',H+'/site/fork.py' if 'H' in globals() and os.path.isdir(str(H)) else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/site/fork.py'); F=iu.module_from_spec(sp); sp.loader.exec_module(F)
    q=F.to_frame(np.array([(e['m'][3],e['m'][7]) for e in T_])); x,y=q.T; sl,dl,_=F.near(F.way('LEFT'),x,y); sr,dr,_=F.near(F.way('RIGHT'),x,y); young=np.array(['young' in e['geo'] for e in T_])
    before=(y>-17)&(y<3.4)&(np.abs(x)<np.where(young,5.5,8.5)); between=(y>=3.4)&(dl<1.)&(dr>-1.)&(sl<24); left=(y>=3.4)&(dl>=0)&(dl<np.where(young,2.6,4.6))&(sl<16); right=(y>=2.)&(dr<=0)&(-dr<np.where(y<14,7.,np.where(young,3.,4.6)))&(sr<27); out=before|between|left|right; T_[:]=[e for e,o in zip(T_,out) if not o]
    u=F.to_frame(np.array([(e['m'][3],e['m'][7]) for e in U_])); su,du,_=F.near(F.way('LEFT'),*u.T); sv,dv,_=F.near(F.way('RIGHT'),*u.T); U_[:]=[e for e,o in zip(U_,((np.abs(du)<1.3)&(su<14)|(np.abs(dv)<1.3)&(sv<28))&(u[:,1]>2.5)) if not o]      # nothing green among the pebbles there
    R=RNG(4107); q=F.to_frame(np.array([(e['m'][3],e['m'][7]) for e in T_])); D=np.hypot(*q.T); az=np.degrees(np.arctan2(q[:,0],q[:,1])); wedge=(D>6)&(D<60)&(np.abs(az)<43); thin=wedge&(R.random(len(T_))<np.where(az>12,np.where(D<25,1.,.45),np.where(az>-6,np.where(D<15.5,1.,.15),np.where(D<16,1.,.35)))); big=wedge&((D<16)&np.array(['young_a' in e['geo'] for e in T_])|(D<34)&np.array(['hinoki' in e['geo'] for e in T_])); T_[:]=[e for e,o in zip(T_,thin|big) if not o]; n0=len(T_); Z=lambda p:float(ground([F.to_world(np.array(p))])[0])      # the sky shows through this wood everywhere
    # trunks at the height where they stand above the roofs: kind, pixel column there, metres away, thickness in pixels, lean to the right in degrees
    TR=(('bent_a_near',250,12.5,46,-10,.20),('bent_c_near',176,15.,24,1,.25),('bent_b_near',203,11.5,11,20,.55),('bent_c_near',742,13.,13,-7,.50),('bent_b_near',889,16.,24,-1,.30),('bent_a_near',856,17.5,20,1,.40),
        ('kashi_a_near',606,21.,15,4,.15),('kashi_a_near',540,23.,12,-3,.12),('kashi_a_near',368,16.,15,2,.10),('shii_a_near',470,22.,15,0,.10),('kashi_a_near',300,20.,12,5,.18),('kashi_a_near',150,17.,13,0,.80),
        ('shii_a_near',660,25.,13,0,.22),('kashi_a_near',713,24.,8,1,.30),('shii_a_near',800,27.,12,0,.28),('kashi_a_near',632,32.,10,0,.25),('shii_a_near',735,34.,11,0,.25),('kashi_a_near',585,33.,10,0,.30),('shii_a_near',430,32.,11,0,.10),('kashi_a_near',835,35.,10,0,.30),
        # to the right paler and bluer: cypresses further back, a few slim oaks before them
        ('hinoki_a_near',1055,20.,14,5,.0),('hinoki_a_near',922,25.,9,1,.0),('hinoki_a_near',1137,29.,6,0,.0),('hinoki_a_near',1005,28.,10,0,.0),('hinoki_a_near',965,33.,9,0,.0),('hinoki_a_near',1095,33.,9,-1,.0),('hinoki_a_near',1030,38.,8,0,.0),('hinoki_a_near',1165,24.,11,2,.0),('hinoki_a_near',885,36.,8,0,.0),('hinoki_a_near',1120,40.,8,0,.0),('sugi_a_near',968,54.,9,0,.0),('sugi_a_near',993,50.,8,0,.0),('sugi_a_near',1018,53.,8,1,.0),('hinoki_a_near',1042,46.,7,0,.0),('kashi_a_near',940,21.,9,-4,.50),('kashi_a_near',1085,25.,9,3,.55),('dead_a_near',1058,19.,9,4,.1))
    for g,px,D,w,le,th in TR:
        r0=dict(dead_a=.13,sugi_a=.30,bent_a=.30,bent_b=.22,bent_c=.20,hinoki_a=.20,kashi_a=.20,shii_a=.24)[g[:-5]]; spot=None
        for dp_,dD in sorted(((p_,q_) for p_ in range(-36,37,6) for q_ in np.arange(-.25*D,.35*D,.5)),key=lambda t:abs(t[0])*.12+abs(t[1])):      # as near as possible to where the photograph shows it, but never in a tunnel
            D_=D+dD; h=382/851*D_+1.1-.065*D_; x=(px+dp_-640)/851*D_-h*math.tan(math.radians(le))
            if min(abs(float(F.near(F.way(n_),x,D_)[1])) for n_ in('LEFT','RIGHT'))>1.9: spot=(x,D_); break
        if spot is None: print('no place for',g,px); continue
        x,D=spot; s=w/851*D/2/r0
        M=F.W@move(x,D,0)@turn('y',le)@turn('z',R.uniform(0,360))@np.diag([s,s,min(1.4,max(s,1. if 'bent' in g else .8,(.47*D+1.)/dict(sugi=22.,hinoki=17.8,kashi=14.2,shii=15.,bent=12.,dead=10.)[g.split('_')[0]] if D>26 else 0))*R.uniform(.95,1.08),1.]); M[2,3]=Z((x,D))-.05; put(T_,g,0,0,yaw=0.,M=M,thin=th); os.environ.get('SAY') and print('   ',g,px,'%.1f m, trunk %.2f m, size %.2f, x %.1f'%(D,2*s*r0,s,x))
    # sprays that hang into the picture before the trunks: column, row, metres away, direction to the right, up, size
    for kd,px,py,D,dx,dz,sc in (('kashi',292,8,9.8,1.,-.05,.95),('kashi',300,62,9.0,.9,-.20,.85),('kashi',345,28,9.4,1.,-.15,1.0),('kashi',372,72,8.8,.9,-.22,.80),('kashi',395,5,9.9,.8,-.10,1.0),('kashi',418,46,9.2,1.,-.20,.95),('kashi',455,12,9.6,1.,-.12,.90),('kashi',440,84,8.9,.9,-.15,.62),
        ('twig',560,20,13.,-.6,.25,.9),('twig',655,30,14.,.5,.35,1.),('twig',682,62,15.,-.8,.10,1.),('twig',622,70,12.5,.7,.20,.8),('twig',960,30,16.,.9,.25,1.1),('twig',1020,48,18.,-.9,.15,1.1),('fresh',808,70,11.5,.8,-.10,.75),('fresh',842,40,11.8,-.7,-.12,.70),('fresh',862,86,11.2,.6,-.18,.60),('fresh',905,66,13.,.9,-.15,.85),('fresh',888,92,12.5,.8,-.10,.70),('fresh',925,30,14.,.9,-.05,.80),('fresh',340,90,9.,.9,-.15,.70),('hinoki',968,14,20.,.9,-.10,1.1),('hinoki',1010,40,21.,-.9,-.15,1.15),('hinoki',975,62,19.,.8,-.20,1.0),('kashi',1000,8,18.,-.9,-.10,1.05),('kashi',984,84,18.,.9,-.10,.9),('twig',990,50,17.,.9,.1,1.1)):
        x=(px-640)/851*D; h=(427-py)/851*D+1.1-.065*D; d=F.W[:3,:3]@unit(A(dx,R.uniform(-.55,.15),dz)); u=unit(np.cross(d,UP)); n=np.cross(u,d); p=(F.W@A(x-dx*.55*sc,D,h,1.))[:3]; M=np.eye(4); M[:3,:3]=np.stack([u*sc,d*sc,n*sc],1); M[:3,3]=p; put(T_,'%s_bough%d'%(kd,R.integers(dict(kashi=12,hinoki=9,fresh=6).get(kd,8))),0,0,yaw=0.,M=M)
    for k,(g,x,y) in enumerate((('full',-.22,3.80),('full',.20,3.84),('full',.02,4.25),('full',-.14,4.55),('full',.12,5.15),('mid',-.22,5.35),('full',-.03,4.95),('full',-.08,5.6),('mid',-.12,6.5),('mid',-.1,7.5),('full',-2.75,3.9),('full',-2.95,5.1),('full',-3.2,6.4),('full',2.75,3.6),('full',3.2,4.8),('full',3.75,6.1))):      # dry leaves round the marker stone, in the corners beside the slabs and outside the rows
        M=F.W@move(x,y,0)@turn('z',R.uniform(0,360)); M[2,3]=Z((x,y))+.006; put(L_,'floor_%s_%s'%(g,'abc'[k%3]),0,0,yaw=0.,M=M)
    print('fork: %d trees taken out of the openings, %d set by the photograph'%(out.sum(),len(T_)-n0))
def over_the_way():
    """crowns that close over the upper way: photograph 18 is dark between the torii there. Oaks and chinquapins stand close behind the posts on both sides, their branches meet above the beams"""
    R=RNG(4207); W=cKDTree(np.array([(e['m'][3],e['m'][7]) for e in T_ if 'young' not in e['geo'] and '_bough' not in e['geo']])); n=0
    for s in np.arange(79.,107.,3.6):
        for sd in (-1,1):
            q=s+R.uniform(-1.1,1.1)+(1.8 if sd>0 else 0); d=sd*R.uniform(3.1,4.0); p=HILL.at(q,d)[0][0]
            if ground([p],'kind')[0] not in(0,5) or W.query(p)[0]<1.5 or OBJ is not None and OBJ.query(p)[0]<.8: continue
            put(T_,'%s_a_near'%('kashi' if R.random()<.5 else 'shii'),*p,s=R.uniform(.92,1.12),sink=.1,thin=.10); n+=1
    put(T_,'kashi_a_near',34.3,-24.2,s=.84,sink=.1,thin=.05)      # the small crown right of the tower gate in the photograph from the foot of the stairs
    for x,y,k,s_ in ((133.8,-15.6,'shii',1.1),(129.6,-12.6,'kashi',1.15),(126.4,-15.0,'shii',1.1)):      # further back on the slope to the left, so that only small gaps of sky are left
        if W.query((x,y))[0]>.9: put(T_,k+'_a_near',x,y,s=s_,sink=.1,thin=.03); n+=1
    print('trees whose crowns close over the upper way:',n)
    u=A(math.sin(math.radians(241)),math.cos(math.radians(241)))      # slim young trees close behind the row on the sunny side of the bend: their twigs cut the stripes of sun on the floor into pieces
    for s,d,s_ in ((61.6,2.9,.50),(63.2,3.6,.58),(64.6,2.8,.46),(66.0,3.4,.55),(67.3,2.9,.50),(68.6,3.7,.60)):
        q,t=RIGHT.at(s,0.); nn=A(-t[0,1],t[0,0]); x,y=q[0]+nn*(d if nn@u>0 else -d)
        if min(LEFT.sd([(x,y)])[1][0].__abs__(),9)>1.7: put(T_,'young_a_near',x,y,s=s_,sink=.05,thin=.35)
def outlines():
    """all houses of the survey, whether they are built in the model yet or not: no tree, bush or stem stands in them"""
    import glob,pickle; P=[]
    for g in sorted(glob.glob(DATA+'/5235*.pkl')):
        for o in pickle.load(open(g,'rb'))['objs']:
            r=max((a for a in o['polys'] if np.ptp(a[3][:,2])<.1),key=lambda a:-a[3][:,2].mean(),default=None)
            if r is None: continue
            q=r[3][:,:2]; c=q.mean(0)
            if X0-20<c[0]<X1+20 and Y0-20<c[1]<Y1+20 and len(q)>2: a=shapely.Polygon(q).buffer(0); P.append(a)
    return shapely.union_all(P)
HOUSE=outlines(); shapely.prepare(HOUSE); PARK=shapely.Polygon([(-158,-15.5),(-144,-15.5),(-144,-18.5),(-124,-18.5),(-124,-15.5),(-50,-15.5),(-50,-21.),(-34,-21.),(-34,-15.5),(-20,-15.5),(-20,-52),(-158,-52)])      # the car park south of the approach: asphalt, no wood
try:
    sys.path.insert(0,os.path.dirname(HERE_0:=os.path.dirname(os.path.abspath(__file__)))+'/site'); import zones as Z_; FIRM=shapely.union_all([g for n,g in Z_.zones().items() if n not in('soil','yard')]); shapely.prepare(FIRM)
except ImportError: FIRM=shapely.Polygon()
def kept():
    """what the builders of walls, steps and huts keep clear: the inner square (place_precinct.json) and out/keep_built.json [{name, pts, margin}]"""
    P=[shapely.Polygon([(256.9,-60.6),(257.2,-59.2),(277.6,-59.4),(277.8,-79),(275.7,-88.7),(259,-88.3),(250.2,-76.3),(249.6,-61),(252.8,-60.4),(252.4,-49),(256.9,-49)]).buffer(.35)]; f=OUT+'/keep_built.json'
    if os.path.exists(f): P+=[shapely.Polygon(k['pts']).buffer(float(k.get('margin',.3))) for k in json.load(open(f))]
    return shapely.union_all(P)
KEPT=kept(); shapely.prepare(KEPT)
def built(q):
    q=np.atleast_2d(q)
    if len(q)>100000: return np.concatenate([built(a) for a in np.array_split(q,len(q)//80000+1)])
    g=shapely.points(q); return (shapely.distance(g,HOUSE)<.9)|shapely.contains_xy(PARK,q[:,0],q[:,1])|shapely.contains(FIRM,g)|shapely.contains(KEPT,g)
def singles():
    """trees and bushes outside the wood where the aerial photograph has green crowns: wide patches one or several trees, narrow ones bushes and hedges"""
    from PIL import Image; from geo import KX,KY,LAT0,LON0; from scipy.ndimage import distance_transform_edt
    st=.5; x=np.arange(X0,X1,st); y=np.arange(Y0,Y1,st); P=np.array(Image.open(DATA+'/photo18.png').convert('RGB')).astype(float); n=2**18*256; px=((x/KX+LON0)+180)/360*n-229937*256; la=np.radians(y/KY+LAT0); py=(1-np.arcsinh(np.tan(la))/np.pi)/2*n-103862*256; V,U=np.meshgrid(py,px,indexing='ij'); im=np.stack([map_coordinates(gaussian_filter(P[...,c],.8),[V,U],order=1,mode='constant',cval=-1) for c in range(3)],-1)
    s=im.sum(-1)+1; green=(im[...,1]/s>.340)&(im[...,1]>im[...,0]*1.015)&(s<440)&(im[...,0]>=0); G=gaussian_filter(green.astype(float),.9/st)>.5; YY,XX=np.meshgrid(y,x,indexing='ij'); q=np.c_[XX.ravel(),YY.ravel()]; W=np.array([(e['m'][3],e['m'][7]) for e in T_ if '_bough' not in e['geo']]); old=cKDTree(W).query(q)[0].reshape(G.shape); G&=(old>3.2)&~built(q).reshape(G.shape); D=distance_transform_edt(G)*st; R=RNG(4607); nt=nb=0; done=[]; order=np.argsort(-D.ravel(),kind='stable')
    F=clear_of(q).reshape(G.shape).ravel(); gx=D.ravel()
    use=order[gx[order]>=.75]; taken=np.zeros(G.shape,bool); stone=cKDTree(OBJ.data)
    for i in use:
        j,k_=divmod(int(i),G.shape[1]); r=min(gx[i],6.5)
        if taken[j,k_] or not F[i]: continue
        a=max(r*.9,1.3); n_=int(a/st)+1; yy,xx=np.ogrid[max(0,j-n_):min(j+n_+1,G.shape[0]),max(0,k_-n_):min(k_+n_+1,G.shape[1])]; c_=(yy-j)**2+(xx-k_)**2<(a/st)**2; taken[max(0,j-n_):j+n_+1,max(0,k_-n_):k_+n_+1]|=c_; u,v=x[k_]+R.uniform(-.2,.2),y[j]+R.uniform(-.2,.2); kd=ground([(u,v)],'kind')[0]
        if kd not in(0,5): continue      # a crown may hang over a square, but no stem stands in it
        if d_path(A(u,v)[None])[0]<(.7 if r>2 else .4) or stone.query((u,v))[0]<.8 or BACK_.contains(shapely.Point(u,v)) or FREE_.contains(shapely.Point(u,v)): continue
        if (u+51)**2/64+(v+13)**2/30<1: r=min(r,1.6)      # low growth beside the large camphor, no second tree
        if r>=2.1: k='kusu' if r>4.4 and R.random()<.55 else 'kashi' if R.random()<.6 else 'shii'; sc=float(np.clip(r*1.05/CROWN[k][2],.42,1.15)); put(T_,k+'_a_near',u,v,s=sc,sink=.1); nt+=1
        else: B_.append((u,v,float(np.clip(r*.75,.55,1.35)))); nb+=1
    for u,v in LANE:      # the loose rows on both sides of the lane, only where the ground is earth
        if ground([(u,v)],'kind')[0]!=0 or stone.query((u,v))[0]<.6: continue
        if R.random()<.5: put(T_,'young_a_near',u,v,s=float(R.uniform(.45,.75)),sink=.05); nt+=1
        for _ in range(3): B_.append((u+float(R.normal(0,.8)),v+float(R.normal(0,.35)),float(R.uniform(.5,.9)))); nb+=1
    print('single trees by the aerial photograph:',nt,'bushes',nb)
LANE=[(-91,-2.),(-85,-1.5),(-79,-.5),(-56,.5),(-52,1.),(-48,-.5),(-113,-11.),(-109,-9.4),(-103,-10.7),(-99,-9.9),(-93,-11.1),(-84,-8.6),(-80,-8.6),(-77,-7.6),(-73,-8.),(-69,-6.3),(-65,-11.)]
BACK_=shapely.Polygon([(-13.4,17.6),(-39.6,118.6),(57.9,101.6),(1.0,15.1)]); FREE_=shapely.Polygon(rect(-15.,1.,-25.,-13.))
B_=[]
def clear_of(q):
    """places that photographs show open: right of the gate, behind the north fox, round the fork and between its two rows"""
    if len(q)>40000: return np.concatenate([clear_of(a) for a in np.array_split(q,len(q)//30000+1)])      # in parts: a whole map at once took 4 GB
    import importlib.util as iu; sp=iu.spec_from_file_location('sitefork2',os.path.dirname(HERE_N)+'/site/fork.py'); F=iu.module_from_spec(sp); sp.loader.exec_module(F); ok=np.ones(len(q),bool)
    for g in (shapely.Polygon(rect(-15.,1.,-25.,-13.)),shapely.Polygon(GATESIDE)): ok&=~shapely.contains_xy(g,q[:,0],q[:,1])
    x,y=F.to_frame(q).T; sl,dl,_=F.near(F.way('LEFT'),x,y); sr,dr,_=F.near(F.way('RIGHT'),x,y); return ok&~((y>-17)&(y<3.4)&(np.abs(x)<5.5)|(y>=3.4)&(dl<1.)&(dr>-1.)&(sl<24)|(y>=3.4)&(dl>=0)&(dl<2.6)&(sl<16)|(y>=2.)&(dr<=0)&(-dr<3.4)&(sr<27))
HERE_N=os.path.dirname(os.path.abspath(__file__))
def understorey():
    """what closes the view under the crowns: young trees all through the wood, and bushes (a handful of boughs from one foot) in groups, most of them where the wood ends at a court, a lawn or a road"""
    R=RNG(4307); wd=[(e['m'][3],e['m'][7]) for e in T_]; W=cKDTree(np.array(wd)); n=60000; q=np.c_[R.uniform(X0,X1,n),R.uniform(Y0,Y1,n)]; kd=ground(q,'kind'); ok=(kd==0)&(pick(WOOD,q)>.42)&(d_bld(q)>1.2); q=q[ok]; dp=d_path(q); near=W.query(q)[0]; ob=OBJ.query(q)[0]; den=noise(q,9,71); cl=noise(q,4,72); c=R.random(len(q)); dw=d_walk(q); dt=d_tun(q)
    e_=[2.5,5.]; rim=np.zeros(len(q))      # share of open ground round about: the rim of the wood
    for r in e_:
        for a in np.arange(0,6.28,.785): z=q+r*A(np.cos(a),np.sin(a)); rim+=(~np.isin(ground(z,'kind'),(0,5)))|(pick(WOOD,z)<.35)
    rim/=16; grid=set(); y_=b_=0; keep_=clear_of(q); T0=len(T_)
    for i,(x,y) in enumerate(q):
        if ob[i]<1. or near[i]<.7 or not keep_[i]: continue
        far_=dw[i]>30; g=(int(x/2.3),int(y/2.3)); g2=(int(x/1.25),int(y/1.25),1)
        if far_ and g not in grid and den[i]>.30 and c[i]<.55: grid.add(g); put(T_,'young_a_near',x,y,s=float(np.clip(np.exp(R.normal(-.35,.35)),.35,1.25)),sink=.05); y_+=1; continue
        if g2 in grid or dp[i]<1.1 or dt[i]<3.2: continue
        if c[i]<.9*min(1,rim[i]*2.2)*(cl[i]>.30)+(.13 if cl[i]>.60 else .012)*(dw[i]<30)*(dt[i]>6): grid.add(g2); B_.append((x,y,float(R.uniform(.55,1.15))*(1.25 if rim[i]>.2 else 1.))); b_+=1
    zx,zy=np.meshgrid(np.arange(117.5,128.5,1.3),np.arange(6.,20.,1.3)); z=np.c_[zx.ravel(),zy.ravel()]+R.uniform(-.45,.45,(zx.size,2))      # the small clearing in the bend of the upper way: seen from further up it lay open to the horizon
    for (x,y),f_,o_ in zip(z,d_path(z),OBJ.query(z)[0]):
        if f_<1.1 or o_<1. or ground([(x,y)],'kind')[0]!=0 or (x-122.5)**2+(y-12.)**2>36: continue
        if R.random()<.45: B_.append((x,y,float(R.uniform(.7,1.2)))); b_+=1
        elif R.random()<.40: put(T_,'young_a_near',x,y,s=float(R.uniform(.45,1.0)),sink=.05)
    T_[T0:]=sight(T_[T0:]); print('understorey: young trees',len(T_)-T0,'bushes',b_)
def woodfloor():
    """the floor of the wood up to 42 m from the ways: dead twigs that lie about, seedlings of the oaks, ferns where it is steep; in patches, so that bare earth is left between"""
    R=RNG(4507); n=150000; q=np.c_[R.uniform(X0,X1,n),R.uniform(Y0,Y1,n)]; dw=d_walk(q); q=q[dw<42]; q=q[ground(q,'kind')==0]; q=q[(pick(WOOD,q)>.42)&(d_bld(q)>.8)]; dp=d_path(q); dt=d_tun(q); ob=OBJ.query(q)[0]; kp=clear_of(q); sl=slope(q); a_,b_=noise(q,5,81),noise(q,3.2,82); c=R.random(len(q)); N=collections.Counter(); seen=set()
    for i,(x,y) in enumerate(q):
        cell=(int(x/.8),int(y/.8))
        if dp[i]<.6 or dt[i]<2.3 or ob[i]<.4 or cell in seen: continue
        if c[i]<.10:
            s=R.uniform(.35,1.05); M=lying(x,y,R.uniform(0,6.28),s,.03); put(U_,'twig_bough%d'%R.integers(8),x,y,M=M); k='twig'
        elif c[i]<.10+.28*(a_[i]>.52) and kp[i]:
            a=R.uniform(0,6.28); e=R.uniform(.9,1.45); d=A(math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)); u=unit(np.cross(d,UP)); s=R.uniform(.28,.70); M=np.eye(4); M[:3,:3]=np.stack([u*s,d*s,np.cross(u,d)*s],1); M[:3,3]=(x,y,float(ground([(x,y)])[0])-.02); put(U_,'young_bough%d%s'%(R.integers(10),'' if dp[i]<16 else '_far'),x,y,M=M); k='seedling'
        elif c[i]>1-(.10+.55*min(sl[i],.9))*(b_[i]>.50): put(U_,'fern_%s%s'%('abd'[R.integers(3)],'_mid' if dp[i]>9 else ''),x,y,s=R.uniform(.7,1.25),sink=.015); k='fern'
        else: continue
        seen.add(cell); N[k]+=1
    print('floor of the wood:',dict(N))
def bushes():
    """a bush is one part (forest.py bunch); beyond 24 m from the ways its light version"""
    R=RNG(4407); L=[]; B=np.array(B_); far_=d_walk(B[:,:2])>24; z=ground(B[:,:2])
    for (x,y,s),f,h in zip(B,far_,z): M=place((x,y,h-.04),R.uniform(0,6.28),1.)@np.diag([s,s,s*R.uniform(.85,1.2),1.]); L.append(dict(geo='plants/youngbush_bough%d%s'%(R.integers(14),'_far' if f else ''),m=[round(float(v),4) for v in M[:3].ravel()]))
    return L
def rims():
    """closed edge of the wood: trees with leaves down to the ground along the terrace, the stairs, the upper way and round the square of the inner hall (there three deep), and a light green maple left behind the hall, as the photographs show"""
    R=RNG(4707); W=cKDTree(np.array([(e['m'][3],e['m'][7]) for e in T_ if 'young' not in e['geo']])); n=40000; q=np.c_[R.uniform(70,X1-60,n),R.uniform(-135,70,n)]; dw=d_walk(q); q=q[dw<22]; kd=ground(q,'kind'); q=q[(kd==0)&(d_bld(q)>1.6)&~built(q)]; q=q[clear_of(q)]; dp=d_path(q); dt=d_tun(q); ob=OBJ.query(q)[0]; nt=W.query(q)[0]; op=np.zeros(len(q)); c=R.random(len(q)); G=[]; n_=0
    for r in (3.,6.,9.):
        for a in np.arange(0,6.28,.524): z=q+r*A(np.cos(a),np.sin(a)); op+=~np.isin(ground(z,'kind'),(0,5))
    op/=36; sq=q[:,0]>246
    wall=shapely.distance(shapely.points(q),KEPT); op=np.where(wall<9,np.maximum(op,.25),op)
    for i,(x,y) in enumerate(q):
        m=2.3 if sq[i] else 2.0
        if dp[i]<m or dt[i]<5.5 or ob[i]<(.9 if wall[i]<6 else 1.3) or nt[i]<1. or wall[i]<.8: continue
        if c[i]>(min(1.,op[i]*5+.06) if sq[i] else min(.75,op[i]*3.2+.02)) or any((u-x)**2+(v-y)**2<(w*w) for u,v,w in G): continue
        G.append((x,y,2.9 if sq[i] else 3.6)); put(T_,'youngrim_a_near',x,y,s=float(np.clip(np.exp(R.normal(-.05 if sq[i] else -.30,.24)),.45,1.25)),sink=.08); n_+=1
    print('closed edge of the wood:',n_,'trees')
def hillside():
    """the slope behind and beside the inner hall: crowns that touch from the wall up to the ridge, so that no sky is seen behind the hall up to about 28 degrees (okusha01.jpg); to the south a lower, closed belt"""
    R=RNG(5107); W=[(e['m'][3],e['m'][7]) for e in T_ if 'young_a' not in e['geo']]; near=cKDTree(np.array(W)); n_=0; done=[]
    def belt(x0,x1,y0,y1,st,f):
        nonlocal n_
        for x in np.arange(x0,x1,st):
            for y in np.arange(y0,y1,st):
                u,v=x+R.uniform(-.42,.42)*st,y+R.uniform(-.42,.42)*st; q=A(u,v)[None]; d=shapely.distance(shapely.Point(u,v),KEPT)
                if d<.9 or ground(q,'kind')[0]!=0 or built(q)[0] or d_path(q)[0]<2. or d_tun(q)[0]<5. or d_bld(q)[0]<1.5 or OBJ.query(q)[0][0]<.9 or near.query(q)[0][0]<1.1 or any((a-u)**2+(b-v)**2<5.5 for a,b in done): continue
                done.append((u,v)); k,s=f(u,v,d,R.random()); put(T_,k+'_a_near',u,v,s=s*float(R.uniform(.88,1.12)),sink=.1,thin=.05); n_+=1
    def tall(x,y,d,c):
        """as tall as it takes to close the view from before the inner hall (250,-71) up to 29 degrees, to the south 20"""
        D=math.hypot(x-250,y+71); H_=math.tan(math.radians(29. if y>-84 or x>262 else 20.))*D+61.5-float(ground([(x,y)])[0])
        se=y<-76 and x>262; H_+=3.*se      # the ground falls away there, so the trees must be tall
        if se and H_>20.5 and .25<c<.62: return 'sugi',float(np.clip(H_/22.5,.95,1.25))
        if H_<9.5 or (c<.18 if se else d<5 and c<.6 or c<.30): return 'youngrim',float(np.clip(H_/8.,.85,1.5))
        return ('shii' if c<.70 else 'kashi'),float(np.clip(H_/15.,.72,1.35))
    belt(262,306,-112,-75,2.9,tall)
    belt(256,332,-97,-40,3.5,tall)      # right of the hall, above the tent
    belt(236,262,-122,-88,3.9,lambda x,y,d,c:('youngrim',1.1) if c<.70 else ('shii',.85))
    print('hillside round the inner square:',n_,'trees')
def bankcover():
    """small things on the banks of precinct/ (bank_*), laid on their real surface: crumbs and leaves, cushions of moss, ferns, bamboo grass, ivy, seedlings, twigs, so that no even surface is left"""
    R=RNG(5207); N=collections.Counter(); D_=ground
    for e in json.load(open(OUT+'/place_precinct.json')):
        if '/bank_' not in e['geo'] or not os.path.exists(GEO+'/%s.npz'%e['geo']): continue
        M=np.array(e['m'],float).reshape(3,4); m=Mesh.load(GEO+'/%s.npz'%e['geo']); T=np.concatenate([a['pos'].astype(float)[a['tri']] for a in m.arrays().values()])@M[:,:3].T+M[:,3]; n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=.5*np.linalg.norm(n,axis=1); n=unit(n); n*=np.sign(n[:,2:]+1e-9); k=(ar>1e-6)&(n[:,2]>.25); T,n,ar=T[k],n[k],ar[k]; num=int(ar.sum()*9); i=R.choice(len(T),num,p=ar/ar.sum()); u=np.sqrt(R.random(num)); v=R.random(num); P=T[i,0]*(1-u)[:,None]+T[i,1]*(u*(1-v))[:,None]+T[i,2]*(u*v)[:,None]; nn=n[i]; f=noise(P[:,:2],1.9,101); g=noise(P[:,:2],1.3,102); h=noise(P[:,:2],3.,103); seen=set(); wy=d_path(P[:,:2])
        for p,q,a,b,c,w in zip(P,nn,f,g,h,wy):
            x=R.random(); s=None; lie=True; cell=(int(p[0]/.45),int(p[1]/.45),int(p[2]/.6)); L=U_
            if x<.16: k='floor_%s_%s'%(('humus','twig','thin','mid','deep')[R.choice(5,p=(.34,.12,.24,.18,.12))],'abc'[R.integers(3)]); s=R.uniform(.55,.95); L=L_
            elif cell in seen or w<.35: continue
            elif b>.52 and x<.42: k='cushion_%s'%'abcd'[R.integers(4)]; s=R.uniform(.5,1.15)
            elif a>.50 and x<.66: k='fern_%s'%'abdc'[R.choice(4,p=(.3,.3,.3,.1))]; s=R.uniform(.55,1.1); lie=False
            elif c>.56 and x<.78: k='sasa_%s'%'abc'[R.integers(3)]; s=R.uniform(.5,.95); lie=False
            elif x<.84: k=('ivy_%s','seedling_%s','grass_%s','weed_%s')[R.choice(4,p=(.45,.25,.18,.12))]%'abc'[R.integers(3)]; s=R.uniform(.6,1.1); lie=k[:3]=='ivy'
            elif x<.87: k='twig_bough%d'%R.integers(8); s=R.uniform(.25,.7)
            else: continue
            if L is U_: seen.add(cell)
            z=q if lie else unit(UP+.25*q); yaw=R.uniform(0,6.28); t=A(math.cos(yaw),math.sin(yaw),0.); t=unit(t-z*(t@z)); X=np.eye(4); X[:3,0],X[:3,1],X[:3,2]=t*s,np.cross(z,t)*s,z*s; X[:3,3]=p+q*(.004 if lie else -.015)
            if k[:4]=='fern' and w<6.5: k+='_close'
            put(L,k,*p[:2],M=X); N[k[:4]]+=1
    print('on the banks of precinct/:',dict(N))
LOOKOUT=[('RIGHT',78,180),('RIGHT',78,195),('RIGHT',78,225),('RIGHT',78,255),('RIGHT',24,315),('RIGHT',42,315),('LEFT',24,285),('LEFT',24,300),('LEFT',60,165),('LEFT',42,150),('LEFT',78,195),('LEFT',78,225),('LEFT',78,270),('HILL',52,255),('HILL',52,285),('HILL',68,255),('HILL',36,285)]
def lookouts():
    """directions in which one still saw out between the trunks below 15 degrees (counted with skyscan.py): small trees and bushes there, nearer and further"""
    R=RNG(4907); n_=0; W=cKDTree(np.array([(e['m'][3],e['m'][7]) for e in T_]))
    for w,s,az in LOOKOUT:
        o=globals()[w].at(float(s))[0][0]
        for D in np.arange(8,40,2.2):
            a=math.radians(az+7+R.uniform(-8,8)); x,y=o[0]+D*math.sin(a),o[1]+D*math.cos(a); q=A(x,y)[None]
            if ground(q,'kind')[0]!=0 or d_path(q)[0]<1.5 or d_tun(q)[0]<3.6 or d_bld(q)[0]<1.5 or built(q)[0] or not clear_of(q)[0] or W.query(q)[0][0]<.7 or OBJ.query(q)[0][0]<1.: continue
            n_+=1
            if R.random()<.62: put(T_,'young_a_near',x,y,s=float(R.uniform(.55,1.1)),sink=.05)
            else: B_.append((x,y,float(R.uniform(.8,1.35))))
    print('lookouts closed with',n_,'small trees and bushes')
def banks():
    """the banks beside the three stairs and the edge of the terrace (HILL s 6 to 64): covered with ferns, bamboo grass, ivy and low bushes in patches, leaves between them"""
    R=RNG(5007); n=90000; s=R.uniform(6,64,n); d=R.uniform(1.5,9.,n)*R.choice([-1,1],n); q=np.array([HILL.at(a,b)[0][0] for a,b in zip(s[:26000],d[:26000])]+[A(u,v) for u,v in zip(R.uniform(236,258,9000),R.uniform(-70,-40,9000))]+[A(u,v) for u,v in zip(R.uniform(238,292,22000),R.uniform(-99,-44,22000)) if shapely.distance(shapely.Point(u,v),KEPT)<6.5]); dp=d_path(q);      # and the bank above the round-stone wall left of the mountain way
    q=q[(dp>.45)&(ground(q,'kind')==0)&~built(q)&(OBJ.query(q)[0]>.5)]; q=q[(d_bld(q)>.35)]; f=noise(q,2.6,95); g=noise(q,3.8,96); h=noise(q,5.,97); dp=d_path(q); sl=slope(q); c=R.random(len(q)); N=collections.Counter(); grid=set()
    W=cKDTree(np.array([(e['m'][3],e['m'][7]) for e in U_ if 'twig' not in e['geo']]))
    for i,(x,y) in enumerate(q):
        a=(0,int(x/.95),int(y/.95)); b=(1,int(x/.48),int(y/.48)); w=(2,int(x/1.7),int(y/1.7))
        if a not in grid and c[i]<.55: grid.add(a); put(L_,'floor_%s_%s'%('full' if h[i]>.6 else 'mid' if h[i]>.35 else 'thin','abc'[R.integers(3)]),x,y,M=lying(x,y,R.uniform(0,6.28),R.uniform(.9,1.2),.004,.4)); N['litter']+=1
        if w not in grid and g[i]>.48 and dp[i]>.9 and R.random()<.5: grid.add(w); B_.append((x,y,float(R.uniform(.42,.85)))); N['bush']+=1; continue
        if b in grid: continue
        k=None
        if f[i]>.46 and R.random()<.62: k='fern_%s'%'abd'[R.integers(3)]; z=R.uniform(.65,1.2)
        elif h[i]>.58 and R.random()<.55: k='sasa_%s'%'abc'[R.integers(3)]; z=R.uniform(.6,1.05)
        elif sl[i]>.35 and R.random()<.30: k='ivy_%s'%'abc'[R.integers(3)]; z=R.uniform(.7,1.2)
        elif sl[i]>.2 and h[i]<.45 and R.random()<.16: k='cushion_%s'%'abcd'[R.integers(4)]; z=R.uniform(.6,1.2)
        elif R.random()<.10: k=('grass_%s','weed_%s','seedling_%s')[R.integers(3)]%'abc'[R.integers(3)]; z=R.uniform(.8,1.3)
        if k is None: continue
        grid.add(b); N[k[:4]]+=1
        if k[:3] in('ivy','cus'): put(U_,k,x,y,M=lying(x,y,R.uniform(0,6.28),z,.004 if k[0]=='i' else .0,.3))
        else: put(U_,k,x,y,s=float(z),sink=.015)
    print('banks beside the stairs:',dict(N))
def close_up(L):
    """boughs that come nearer than 4 m to a place where one can stand get leaves with a real outline"""
    import forest; H_=np.concatenate([p for p,_ in LN]+[l.p for l in (LEFT,RIGHT)]+[HILL.at(np.arange(0.,HILL.len,.5))[0]]); H_=H_[H_[:,0]>66]; sq=np.array([(x,y) for x in np.arange(246,292,1.) for y in np.arange(-118,-52,1.)]); sq=sq[np.isin(ground(sq,'kind'),(1,3,4))]; W=np.concatenate([H_,sq]); E=cKDTree(np.c_[W,ground(W)+1.5]); N=[]; c=0
    for e in L:
        g=e['geo']
        if 'bough' in g and g[-4:]!='_far' and E.query((e['m'][3]+.8*e['m'][1],e['m'][7]+.8*e['m'][5],e['m'][11]+.8*e['m'][9]))[0]<(4.3 if 'youngbush' not in g else 4.0): a=forest.nearer(e); c+=a[0] is not e; N+=a
        elif '/fern_' in g and len(g.split('/')[1])==6 and E.query((e['m'][3],e['m'][7],e['m'][11]+1.2))[0]<6.3: N.append(dict(e,geo=g+'_close'))
        else: N.append(e)
    print('boughs with leaves of real outline:',c,'ferns with separate leaflets:',sum('fern_' in e['geo'] and 'close' in e['geo'] for e in N)); return N
def rooted():
    """roots at the feet of the trees beside the ways, litter further into the wood in hollows"""
    R=RNG(4807); n_=0
    for e in list(T_):
        k=e['geo'].split('/')[1].split('_')[0]; x,y=e['m'][3],e['m'][7]
        if k in('shii','kashi','kusu','sugi','hinoki','bent') and x>70 and d_walk(A(x,y)[None])[0]<16:
            s=dict(kusu=2.,shii=1.15,kashi=1.,sugi=1.2,hinoki=.9,bent=1.2)[k]*R.uniform(.8,1.2)
            if d_path(A(x,y)[None])[0]>.7*s and ground([(x,y)],'kind')[0]==0: R.random()<.6 and put(U_,'root_%s'%'abcdef'[R.integers(6)],x,y,M=lying(x,y,R.uniform(0,6.28),s,-.004,.6)); n_+=1
    TW=[(e['m'][3],e['m'][7],e['geo'].split('/')[1].split('_')[0],float(np.linalg.norm(np.array(e['m']).reshape(3,4)[:,0]))) for e in T_ if 'bough' not in e['geo'] and e['m'][3]>70]; TW=[t for t,d in zip(TW,d_walk(np.array([(t[0],t[1]) for t in TW]))) if d<16]; C=collections.Counter(); r0=dict(kusu=.55,shii=.27,kashi=.23,sugi=.34,hinoki=.23,bent=.30,momiji=.16,young=.055,youngrim=.10,dead=.14)
    for x,y,k,s in TW:      # at the trunks: leaves piled up on the upper side, moss between the roots, brown sprays under cedar and cypress
        if k not in r0 or ground([(x,y)],'kind')[0]!=0: continue
        r=r0[k]*s; e=.4; gx=float(ground([(x+e,y)])[0]-ground([(x-e,y)])[0])/(2*e); gy=float(ground([(x,y+e)])[0]-ground([(x,y-e)])[0])/(2*e); sl=math.hypot(gx,gy); up_=math.atan2(gy,gx)
        if k[:5]=='young':      # a thin stem too has leaves heaped round it
            if d_path(A(x,y)[None])[0]>.35: put(L_,'floor_small_%s'%'abc'[R.integers(3)],x+float(R.normal(0,.08)),y+float(R.normal(0,.08)),M=lying(x,y,R.uniform(0,6.28),R.uniform(.7,1.1),.008,.25)); C['round thin stems']+=1
            if sl>.10: u,v=x+math.cos(up_)*(r+.06),y+math.sin(up_)*(r+.06); put(L_,'heap_%s'%'abc'[R.integers(3)],u,v,M=lying(u,v,up_+math.pi/2,R.uniform(.35,.6),.0,.2))
            if R.random()<.35: put(U_,'root_%s'%'abcdef'[R.integers(6)],x,y,M=lying(x,y,R.uniform(0,6.28),.35*s,-.004,.3))
            continue
        if sl>.10 and R.random()<.85: u,v=x+math.cos(up_)*(r+.13),y+math.sin(up_)*(r+.13); put(L_,'heap_%s'%'abc'[R.integers(3)],u,v,M=lying(u,v,up_+math.pi/2,R.uniform(.75,1.1)*(1.25 if k=='kusu' else 1.),.0,.25)); C['heap']+=1
        for _ in range(int(R.integers(0,4))):
            a=up_+math.pi+R.normal(0,1.2); u,v=x+math.cos(a)*(r+.10),y+math.sin(a)*(r+.10)
            if d_path(A(u,v)[None])[0]>.2: put(U_,'cushion_%s'%'abcd'[R.integers(4)],u,v,M=lying(u,v,a+math.pi/2,R.uniform(.45,.95),.0,.25)); C['moss']+=1
        if k in('sugi','hinoki'):
            for _ in range(int(R.integers(4,9))):
                a=R.uniform(0,6.28); d=R.uniform(.4,2.8); u,v=x+math.cos(a)*d,y+math.sin(a)*d
                if d_path(A(u,v)[None])[0]>.5 and d_tun(A(u,v)[None])[0]>1.9 and ground([(u,v)],'kind')[0]==0: put(L_,'floor_needle_%s'%'abc'[R.integers(3)],u,v,M=lying(u,v,R.uniform(0,6.28),R.uniform(.9,1.3),.006,.5)); C['needles']+=1
    n=70000; q=np.c_[R.uniform(70,330,n),R.uniform(-130,75,n)]; q=q[d_walk(q)<17]; q=q[ground(q,'kind')==0]; q=q[(d_bld(q)>.6)&(OBJ.query(q)[0]>.5)&~built(q)]; dp=d_path(q); dt=d_tun(q); h=noise(q,4.5,91)*.65+noise(q,1.7,92)*.35; u_=noise(q,2.4,93); c=R.random(len(q)); G=set(); m_=0; HU=[]
    for i,(x,y) in enumerate(q):      # bare dark earth first: there the leaves are thin
        g=(int(x/1.15),int(y/1.15))
        if g in G or dp[i]<.9 or dt[i]<2.1 or u_[i]<.60 or c[i]>.6: continue
        G.add(g); HU.append((x,y)); put(L_,'floor_humus_%s'%'abc'[R.integers(3)],x,y,M=lying(x,y,R.uniform(0,6.28),R.uniform(.9,1.5),.002,.5)); C['humus']+=1
    SP=[dict(x=round(float(x),2),y=round(float(y),2),r=round(float(R.uniform(.55,1.25)),2),s=round(float(R.uniform(.55,1.)),2),kind='soil') for x,y in HU]+[dict(x=round(e['m'][3],2),y=round(e['m'][7],2),r=round(float(.22+.25*R.random()),2),s=.8,kind='moss') for e in U_ if 'cushion' in e['geo']]; f_=OUT+'/soil_spots.json'; json.dump(SP,open(f_+'.t','w')); os.replace(f_+'.t',f_); print('spots of dark earth and moss for the ground:',len(SP))      # painted into the weights of the ground by site/floor.py
    HT=cKDTree(np.array(HU)); n_l=len(L_); L_[:]=[e for e in L_ if not('/floor_' in e['geo'] and 'humus' not in e['geo'] and 'needle' not in e['geo'] and e['m'][3]>70 and HT.query((e['m'][3],e['m'][7]))[0]<.55)]; C['taken off the earth']=n_l-len(L_); hu=HT.query(q)[0]
    for i,(x,y) in enumerate(q):
        g=(int(x/1.05),int(y/1.05),1)
        if g in G or dp[i]<.8 or dt[i]<2.2 or hu[i]<.75: continue
        far_=dp[i]>4. or dt[i]<4; z=c[i]
        if z<.10: k='twig'
        elif z<.10+.55*max(0,h[i]-.55)*2: k='deep'
        elif far_ and z<(h[i]-.28)*1.9: k='full' if h[i]>.72 else 'mid' if h[i]>.50 else 'thin'
        else: continue
        G.add(g); put(L_,'floor_%s_%s'%(k,'abc'[R.integers(3)]),x,y,M=lying(x,y,R.uniform(0,6.28),R.uniform(.95,1.35),.005,.6)); m_+=1; C[k]+=1
    print('floor in kinds:',dict(C))
    print('roots',n_,'litter further in',m_)
def thin_here(x,y,k):
    """share of missing boughs: the slope left of HILL s 74-98 is dense, only small holes of sky are left"""
    s,d=HILL.sd([(x,y)]); return .03 if 72<s[0]<99 and -24<d[0]<-5 and k in('shii','kashi') else THIN.get(k,.35)
LOD=[]      # the same trees in one piece, for a viewer who is further away: out/place_trees_lod.json; `id` ties them to their pieces in place_trees.json
def woods(L):
    """every tree from the same parts (forest.py): near the ways one trunk piece and its boughs, further off the light far version of such a tree, in one piece"""
    import forest,zlib; W=cKDTree(np.concatenate([LEFT.p,RIGHT.p,HILL.at(np.arange(96.,HILL.len,1.),0.)[0]])); W2=cKDTree(np.concatenate([p for p,_ in LN]+[np.array([hall(u,v) for u in np.arange(-6,78,5.) for v in np.arange(-20,31,5.)])])); N=[]; J=forest.frames(); c=f=0
    for e in L:
        n=e['geo'].split('/')[1]; k=n.split('_')[0]; x,y=e['m'][3],e['m'][7]
        if k not in J or '_bough' in n: N.append({a:b for a,b in e.items() if a!='thin'}); continue
        if k in('kashi','shii') and 'thin' not in e and zlib.crc32(('dead %.1f %.1f'%(x,y)).encode())%40==0: k='dead'; e=dict(e,geo='plants/dead_a_near')
        M=np.r_[np.array(e['m'],float).reshape(3,4),[[0,0,0,1]]]; sd=zlib.crc32(('%.2f %.2f %s'%(x,y,k)).encode())
        if k not in('bent','momiji') and W.query((x,y))[0]>34. and W2.query((x,y))[0]>26.: N.append(dict(geo='plants/%s_tree%d_far'%(k,sd%4),m=e['m'])); f+=1; continue
        a_=forest.assemble(e['geo'],M,sd,thin=e.get('thin',thin_here(x,y,k))); c+=1
        if k!='bent': id_=len(LOD)+1; v=a_[0]['geo'].split('_wood')[1]; LOD.append(dict(id=id_,geo='plants/%s_tree%s_far'%(k,v),m=e['m'])); [b.__setitem__('id',id_) for b in a_]
        N+=a_
    print('put together from boughs:',c,'trees,',len(N)-f,'pieces; far trees in one piece:',f); return N
THIN=dict(youngrim=.30,dead=.1,momiji=.12,kashi=.42,shii=.45,young=.30,kusu=.45,sugi=.05,hinoki=.05,bent=.25)
import collections
GATESIDE=[(-13.4, 17.6), (-39.6, 118.6), (57.9, 101.6), (1.0, 15.1)]
if __name__=='__main__':
    M_=[]; [put(M_,'%s_%s_near'%(k,v),x,y,s=s_,sink=.08) for x,y,k,v,s_ in FORK]; _maples=M_
    P,K,S=trees(); under(P,K)
    q_=np.array([(e['m'][3],e['m'][7]) for e in U_]); f_=(d_tun(q_)<2.)|(q_[:,0]<70)&(d_path(q_)<.8); n_=len(U_); U_[:]=[e for e,o in zip(U_,f_) if o or 'moss_' not in e['geo']]; print('moss cushions in the open taken away:',n_-len(U_))      # they looked like flat green discs on the earth; they stay only beside the two tunnels
    leaves(P,K)
    FREE=shapely.Polygon(rect(-15.,1.,-25.,-13.)); T_[:]=[e for e in T_ if not FREE.contains(shapely.Point(e['m'][3],e['m'][7]))]      # right of the gate stand only the pines of approach/front.py: photographs show open sky there
    T_[:]=sight(T_)
    BACK=shapely.Polygon(GATESIDE); T_[:]=[e for e in T_ if not BACK.contains(shapely.Point(e['m'][3],e['m'][7]))]      # behind the north fox stand the camphor, the lighter tree and the tiled house of place_gateside.json (match/kitsune_set.py), no wood: photograph of the fox with the key
    fork_forest()
    woodfloor(); banks(); rooted(); sys.path.insert(0,HERE+'/match'); import night_stretch; night_stretch.leaves(L_,U_,T_)
    over_the_way(); singles(); rims(); understorey(); lookouts(); hillside(); n_=len(T_); q_=np.array([(e['m'][3],e['m'][7]) for e in T_]); ok_=~built(q_)|(np.hypot(q_[:,0]+41.5,q_[:,1]+12.5)<1.5); T_[:]=[e for e,o in zip(T_,ok_) if o]; print('taken out of houses and the car park:',n_-len(T_)); B_[:]=[b for b,o in zip(B_,~built([(b[0],b[1]) for b in B_])) if o]; _maples=woods(_maples); T_[:]=woods(T_); T_+=bushes()
    import sungaps; sungaps.open_(T_); F_=[dict(e,geo=e['geo'].replace('_wood','_foot')) for e in T_ if '_wood' in e['geo'] and e['m'][3]>66 and e['geo'].split('/')[1].split('_')[0] in('kashi','shii','kusu','sugi','hinoki','momiji','young','youngrim','dead') and d_walk(A(e['m'][3],e['m'][7])[None])[0]<15.]; T_+=F_; print('trunks with bark in relief and root flare:',len(F_)); T_[:]=close_up(T_); U_[:]=close_up(U_)
    q_=np.array([(e['m'][3],e['m'][7]) for e in L_]); z_=shapely.contains_xy(KEPT,*q_.T)|(q_[:,0]>70)&shapely.contains_xy(FIRM,*q_.T); n_=len(L_); L_[:]=[e for e,o in zip(L_,z_) if not(o and any(t in e['geo'] for t in('floor_','heap_','litter_')))]; print('sheets of leaves taken off paved and raked places:',n_-len(L_))
    z_=~shapely.contains_xy(KEPT,*np.array([(e['m'][3],e['m'][7]) for e in U_]).T); n_=len(U_); U_[:]=[e for e,o in zip(U_,z_) if o or 'cushion' in e['geo']]; print('plants taken out of the built places:',n_-len(U_))
    q_=np.array([(e['m'][3],e['m'][7],e['m'][11]) for e in T_]); in_=shapely.contains_xy(KEPT,q_[:,0],q_[:,1]); low_=np.zeros(len(T_),bool); low_[in_]=q_[in_,2]-ground(q_[in_,:2])<2.3; sq_=(q_[:,0]>248)&(shapely.distance(shapely.points(q_[:,:2]),KEPT.boundary)<1.7); low_&=~sq_; n_=len(T_); T_[:]=[e for e,o in zip(T_,low_) if not o]; print('low boughs taken out of courts, terrace and stairs:',n_-len(T_))      # over the walls of the inner square they may hang
    bankcover()
    W_=[]      # no bough comes out of the face of a stone wall: those that start or end beside one below its top go
    for e in json.load(open(OUT+'/place_precinct.json')):
        if e['geo'].split('/')[1] in('wall_square','wall_west','bankwall_back','bankwall_hill') and os.path.exists(GEO+'/%s.npz'%e['geo']): M=np.array(e['m'],float).reshape(3,4); W_.append(np.concatenate([a['pos'] for a in Mesh.load(GEO+'/%s.npz'%e['geo']).arrays().values()])[::4]@M[:,:3].T+M[:,3])
    if W_:
        W_=np.concatenate(W_); c_=np.floor(W_[:,:2]/.35).astype(int); o_=np.lexsort((W_[:,2],c_[:,1],c_[:,0])); c_,t_=c_[o_],W_[o_,2]; l_=np.r_[(np.diff(c_,axis=0)!=0).any(1),True]; K_=cKDTree((c_[l_]+.5)*.35); top=t_[l_]; E_=[i for i,e in enumerate(T_) if 'bough' in e['geo'] and e['m'][3]>70]; q=np.array([T_[i]['m'] for i in E_]).reshape(-1,3,4); bad=np.zeros(len(E_),bool)
        for f_ in (0.,.7,1.3): r_=q[:,:,3]+f_*q[:,:,1]; d,j=K_.query(r_[:,:2]); bad|=(d<.75)&(r_[:,2]<top[j]-.10)
        bad_={E_[i] for i in np.nonzero(bad)[0]}; T_[:]=[e for i,e in enumerate(T_) if i not in bad_]; print('boughs that came out of walls:',len(bad_))
    for n,L in (('trees_lod',LOD),('maple',_maples),('trees',T_),('under',U_),('leaves',L_)): f=OUT+'/place_%s.json'%n; json.dump(L,open(f+'.t','w'),separators=(',',':')); os.replace(f+'.t',f); print(n,len(L),'%.1f MB'%(os.path.getsize(f)/1e6))
    miss={e['geo'] for L in (T_,U_,L_) for e in L if not os.path.exists(GEO+'/%s.npz'%e['geo'])}; print('missing',miss)
    if len(sys.argv)>1: picture(sys.argv[1],P,K)
