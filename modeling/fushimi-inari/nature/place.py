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
    for g,px,D,w,le in (('bent_a_near',250,12.5,42,-10),('bent_c_near',177,15.,20,1),('bent_b_near',203,11.5,9,20),('kashi_a_near',612,25.,13,2),('bent_c_near',742,15.,10,-7),('bent_b_near',889,21.,20,-1),('bent_a_near',862,24.,12,0),('bent_c_near',1052,22.,8,5),
        # foliage that crosses before the trunks: slim trees of their own, a little nearer
        ('kashi_a_near',300,11.2,17,5),('kashi_a_near',222,10.8,17,-5),('kashi_a_near',150,12.8,15,0),('kashi_a_near',778,13.8,15,4),('kashi_a_near',668,21.,13,0),('kashi_a_near',632,31.,10,0),('shii_a_near',735,28.,13,0),('kashi_a_near',585,33.,10,0),('kashi_a_near',905,17.,9,2),
        ('shii_a_near',470,24.,16,0),('kashi_a_near',462,20.,11,3),('kashi_a_near',360,22.,12,0),('kashi_a_near',545,24.,9,4),('shii_b_near',700,36.,12,0),('kashi_a_near',820,38.,10,0),('shii_a_near',1020,37.,11,0),('kashi_a_near',1135,34.,9,0),('kashi_a_near',950,36.,9,-4),('shii_a_near',1090,42.,10,0)):
        r0=dict(sugi_a=.23,bent_a=.30,bent_b=.22,bent_c=.20,hinoki_a=.15,kashi_a=.20,shii_a=.36,shii_b=.36)[g[:-5]]; s=w/851*D/2/r0; h=382/851*D+1.1-.065*D; x=(px-640)/851*D-h*math.tan(math.radians(le))
        while min(abs(float(F.near(F.way(n_),x,D)[1])) for n_ in('LEFT','RIGHT'))<2.3: s*=(D+.5)/D; D+=.5; h=382/851*D+1.1-.065*D; x=(px-640)/851*D-h*math.tan(math.radians(le))      # never in a tunnel: further back in the same line of sight
        M=F.W@move(x,D,0)@turn('y',le)@turn('z',R.uniform(0,360))@np.diag([s,s,max(s,1. if 'bent' in g else .8)*R.uniform(.95,1.08),1.]); M[2,3]=Z((x,D))-.05; put(T_,g,0,0,yaw=0.,M=M)
    for k,(g,x,y) in enumerate((('full',-.22,3.80),('full',.20,3.84),('full',.02,4.25),('full',-.14,4.55),('full',.12,5.15),('mid',-.22,5.35),('full',-.03,4.95),('full',-.08,5.6),('mid',-.12,6.5),('mid',-.1,7.5),('full',-2.75,3.9),('full',-2.95,5.1),('full',-3.2,6.4),('full',2.75,3.6),('full',3.2,4.8),('full',3.75,6.1))):      # dry leaves round the marker stone, in the corners beside the slabs and outside the rows
        M=F.W@move(x,y,0)@turn('z',R.uniform(0,360)); M[2,3]=Z((x,y))+.006; put(L_,'floor_%s_%s'%(g,'abc'[k%3]),0,0,yaw=0.,M=M)
    print('fork: %d trees taken out of the openings, %d set by the photograph'%(out.sum(),len(T_)-n0))
GATESIDE=[(-13.4, 17.6), (-39.6, 118.6), (57.9, 101.6), (1.0, 15.1)]
if __name__=='__main__':
    M_=[]; [put(M_,'%s_%s_near'%(k,v),x,y,s=s_,sink=.08) for x,y,k,v,s_ in FORK]; json.dump(M_,open(OUT+'/place_maple.json','w'))
    P,K,S=trees(); under(P,K); leaves(P,K)
    FREE=shapely.Polygon(rect(-15.,1.,-25.,-13.)); T_[:]=[e for e in T_ if not FREE.contains(shapely.Point(e['m'][3],e['m'][7]))]      # right of the gate stand only the pines of approach/front.py: photographs show open sky there
    T_[:]=sight(T_)
    BACK=shapely.Polygon(GATESIDE); T_[:]=[e for e in T_ if not BACK.contains(shapely.Point(e['m'][3],e['m'][7]))]      # behind the north fox stand the camphor, the lighter tree and the tiled house of place_gateside.json (match/kitsune_set.py), no wood: photograph of the fox with the key
    fork_forest()
    sys.path.insert(0,HERE+'/match'); import night_stretch; night_stretch.leaves(L_,U_,T_)
    for n,L in (('trees',T_),('under',U_),('leaves',L_)): f=OUT+'/place_%s.json'%n; json.dump(L,open(f+'.t','w'),separators=(',',':')); os.replace(f+'.t',f); print(n,len(L),'%.1f MB'%(os.path.getsize(f)/1e6))
    miss={e['geo'] for L in (T_,U_,L_) for e in L if not os.path.exists(GEO+'/%s.npz'%e['geo'])}; print('missing',miss)
    if len(sys.argv)>1: picture(sys.argv[1],P,K)
