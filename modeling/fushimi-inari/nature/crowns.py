"""Big crowns for the middle distance, built as real ones grow: limbs, round partial crowns, leafy heads on them (a few head shapes, placed many times).
Camphor and its lighter neighbour behind the north fox of the gate -> geo/plants/foxtree_*, out/place_foxtree.json. python3 crowns.py"""
from veg import *; sys.path.insert(0,HERE+'/match'); sys.path.insert(0,HERE+'/site')
COL=dict(crown_a=((.235,.285,.122),.72,.36),crown_b=((.120,.170,.080),.72,.34),crown_c=((.088,.126,.064),.74,.34),crown_l=((.110,.176,.042),.58,.42),crown_g=((.300,.295,.036),.58,.40),crown_o=((.205,.155,.040),.60,.32),crown_s=((.170,.170,.110),.64,.30))
def colours(): leaves_json({k:dict(color=c,rough=r,trans=t,through=(1.5,1.55,.5),vary=1.3) for k,(c,r,t) in COL.items()})
LF=[rhomb(w,m,d,f) for w,m,d,f in ((.50,.45,.25,.16),(.46,.50,.50,.10),(.54,.40,.10,.22),(.48,.46,.70,.14))]
def head(seed,mats,r=.42,nt=32,nl=18,leaf=.092,flat=1.,lo=-.25,loose=.22):
    """one leafy head: shoots that fan out from a branch end, leaves on their outer half; +z points out of the crown"""
    rs=RNG(seed); z=np.linspace(1,lo,nt)+rs.uniform(-.06,.06,nt); z=np.clip(z,-1,1); a=np.arange(nt)*2.39996+rs.uniform(0,6.28); q=np.sqrt(1-z*z); D=np.c_[q*np.cos(a),q*np.sin(a),z]; D=unit(D+rs.normal(0,.16,(nt,3))); L=r*rs.uniform(.68,1.0,nt); up=rs.random(nt)<loose; L[up]*=rs.uniform(1.12,1.45,up.sum()); o=np.tile(A(0,0,-.30*r),(nt,1)); e=(o+D*L[:,None])*A(1,1,flat); d=unit(e-o*A(1,1,flat)); l=np.linalg.norm(e-o*A(1,1,flat),axis=1); o=o*A(1,1,flat)
    k,p,d2,t=along(rs,o,d,l,nl,sag=.10,t0=.42,ang=62,jit=.35); n=unit(UP*.9+d[k]*.5+ball(rs,len(p))*.55); sz=leaf*rs.uniform(.65,1.2,len(p))*(1.1-.25*t); ti=tone(rs,len(p),.16,.05)*np.exp(rs.normal(0,.14,nt))[k][:,None]; m=Mesh(); F=Foliage(); c=rs.random(nt)[k]*.6+rs.random(len(p))*.4; cum=0
    for mt,sh in mats: g=(c>=cum)&(c<cum+sh); cum+=sh; F.add(mt,LF,p[g],unit(d2[g]-UP*.25),n[g],sz[g],ti[g])
    F.build(m,rs); rods(m,[(np.array([a_,b_]),A(.007,.0025)) for a_,b_ in zip(o,e)],'bark_kusu',3,(.42,.40,.34)); return m
def on_ball(rs,c,r,gap,lo,sq,wob=.10):
    """places on the skin of a partial crown, about `gap` apart, uneven"""
    n=int(4*np.pi*r*r/(gap*gap)*9); u=ball(rs,n); u=u[u[:,2]>lo]; k=rs.uniform(0,6,3); R=r*(1+wob*np.sin(u[:,0]*4+k[0])*np.sin(u[:,1]*4+k[1])+wob*.7*np.sin(u[:,2]*6+k[2]+u[:,0]*3)); P=u*R[:,None]*A(1,1,sq); keep_=[]; T=[]
    for i in range(len(P)):
        g=gap*(.72+.55*((i*7919)%97)/97)
        if all((P[i]-P[j])@(P[i]-P[j])<1e9 and np.dot(P[i]-P[j],P[i]-P[j])>g*g for j in keep_): keep_.append(i)
    return P[keep_]+c,unit(u[keep_]*A(1,1,1/sq))
def tree(rs,parts,foot,fork,r0,tip,gap,names,limbs=()):
    """parts: [(centre, radius, squash, [(kind, share), ...], lo)], returns wood (Skel) and heads [(name, 4x4)]. names: kind -> shapes"""
    s=Skel(); z=np.linspace(-.4,1,10)[:,None]; s.path(foot+(fork-foot)*z+np.c_[.25*np.sin(z*3),.2*np.sin(z*4+1),0*z]); C=np.array([p[0] for p in parts]); R=np.array([p[1] for p in parts]); s.link(rs,[c-UP*r*.45 for c,r in zip(C,R)],bal=.30,step=.6,wob=.07,low=fork[2]*.9+foot[2]*.1); H=[]; At=[]
    for i,(c,r,sq,kinds,lo) in enumerate(parts):
        P,N=on_ball(rs,c,r,gap,lo,sq); inside=np.zeros(len(P),bool)
        for j,(c2,r2,sq2,_,_) in enumerate(parts):
            if j!=i: inside|=np.linalg.norm((P-c2)/A(1,1,sq2),axis=1)<r2*.80
        P,N=P[~inside],N[~inside]; K=rs.choice([a for a,_ in kinds],len(P),p=np.array([b for _,b in kinds])/sum(b for _,b in kinds))
        for p,n,k in zip(P,N,K):
            z_=unit(n*.75+UP*.55+rs.normal(0,.18,3)); x=unit(np.cross(A(np.cos(p[0]*9),np.sin(p[0]*9),.1),z_)); sc=gap/.60*rs.uniform(.78,1.28); M=frame(p-n*sc*.16,x*sc,np.cross(z_,x)*sc,z_*sc*rs.uniform(.85,1.15)); H.append((names[k][int(rs.integers(len(names[k])))],M))
        At.append(P-N*gap*.30)
    s.grow(rs,np.concatenate(At),.42*gap/.6,3.5,.55*gap/.6,up=.02,keepdir=.5,wob=.14,iters=70,low=fork[2]); s.finish(r0,tip); return s,H
def write(wood,H,O,f):
    L=[dict(geo='plants/'+wood,m=[round(float(v),4) for v in place(O)[:3].ravel()])]+[dict(geo='plants/'+n,m=[round(float(v),4) for v in (place(O)@M)[:3].ravel()]) for n,M in H]; return L
def fox():
    import kitsune as K; colours(); u=1.24; rs=RNG(41); W=lambda x,y,d:K.world(K.ray(x,y,d)); px=lambda d:d*u/K.FPX
    shapes={}
    for kd,mats in dict(a=[('crown_a',.80),('crown_b',.20)],b=[('crown_b',.72),('crown_a',.12),('crown_c',.16)],c=[('crown_c',.75),('crown_b',.25)]).items():
        for i in range(3): n='foxtree_%s%d'%(kd,i); keep(n,head(300+i+10*ord(kd),mats,nt=(30,36,26)[i])); shapes.setdefault(kd,[]).append(n)
    for i in range(3): n='foxtree_l%d'%i; keep(n,head(370+i,[('crown_l',.9),('crown_a',.1)],r=.46,nt=40,nl=22,leaf=.060,flat=.55,loose=.35)); shapes.setdefault('l',[]).append(n)
    g0=W(300,1500,57.); O=A(g0[0],g0[1],float(ground([g0[:2]])[0])); L=[]
    # partial crowns read from the photograph: pixel, radius in pixels, distance, colours
    P=[(144,1094,58,58.,[('a',.88),('b',.12)]),(50,1146,52,58.5,[('a',.85),('b',.15)]),(232,1086,56,56.5,[('b',.55),('a',.45)]),(318,1080,62,55.,[('b',.75),('c',.25)]),(392,1098,58,55.5,[('b',.8),('a',.2)]),(452,1126,54,57.,[('b',.55),('a',.45)]),(526,1180,44,57.,[('b',.7),('a',.3)]),(196,1160,54,57.,[('b',.7),('c',.3)]),(398,1176,56,54.,[('b',.75),('c',.25)]),(474,1216,56,55.,[('b',.7),('c',.3)]),(345,1232,44,58.5,[('c',.8),('b',.2)]),(110,1170,50,60.,[('b',.7),('c',.3)]),(420,1270,60,54.,[('b',.55),('c',.45)]),(560,1260,60,57.,[('b',.6),('c',.4)])]
    c_,bc=[('c',.85),('b',.15)],[('b',.55),('c',.45)]; P+=[(262,1142,58,57.,bc),(330,1146,60,57.5,bc),(300,1204,52,60.,c_),(250,1206,42,60.,c_),(176,1214,46,60.,c_),(460,1170,56,56.5,[('b',.8),('a',.2)]),(124,1226,46,61.,c_),(376,1290,54,56.,c_),(300,1282,40,58.,c_),(500,1290,60,57.,bc),(440,1326,54,54.5,bc),(600,1200,40,58.,bc)]+[(172,1296,30,57.,c_),(252,1290,34,57.,c_),(226,1318,26,57.,c_),(196,1246,28,59.,c_),(246,1250,26,59.,c_),(150,1262,34,59.,c_),(216,1286,34,58.5,c_),(180,1270,36,60.,c_),(270,1330,34,57.,bc),(540,1310,56,56.,bc),(590,1290,50,57.,bc),(310,1160,50,55.6,bc),(350,1190,46,55.4,bc),(270,1180,44,56.,c_)]+[(x,y,38,60.,c_) for x,y in ((60,1150),(140,1098),(196,1086),(250,1070),(320,1072),(390,1092),(450,1120),(520,1180),(285,1232))]+[(x,y,56,62.5,c_) for x,y in ((190,1122),(280,1114),(360,1122),(440,1168),(506,1226),(340,1186),(424,1250),(352,1262),(390,1330),(232,1172),(480,1330),(110,1160))]
    parts=[(W(x,y,d)-O,r*px(d)*1.07,.94,k,-.62) for x,y,r,d,k in P]; s,H=tree(rs,parts,A(0,0,0.),W(312,1330,56.5)-O,.55,.009,.54,shapes); m=Mesh(); timber(m,s,'bark_kusu',RNG(7),'kusu',(.50,.47,.40),(.9,.5,6),q=.6,nmax=40,cut=.012); keep('foxtree_wood',m); L+=write('foxtree_wood',H,O,0); print('camphor heads',len(H))
    bd=[('c',.72),('b',.28)]
    P=[(300,1346,66,51.,bd),(215,1362,56,51.5,bd),(398,1350,62,52.,bd),(476,1356,62,53.,bd),(140,1380,52,52.,bd),(345,1400,70,51.,bd),(250,1410,60,51.,[('c',.5),('b',.5)]),(560,1380,60,53.,bd),(60,1400,46,53.,[('c',.6),('b',.4)]),(16,1392,50,52.,bd),(92,1352,42,53.,bd),(0,1446,54,50.,bd),(160,1332,36,53.,bd),(50,1470,50,49.,c_),(290,1380,50,54.,c_),(420,1410,56,52.,bd),(180,1420,56,51.,c_),(520,1404,56,51.,bd),(600,1400,56,51.,bd),(190,1336,34,52.,bd),(-10,1400,50,47.,bd),(40,1420,40,46.,c_),(20,1480,50,45.,c_),(-20,1540,50,44.,c_)]+[(x,1396,42,55.,c_) for x in range(120,640,56)]      # bushes between the tree and the tiled house
    parts=[(W(x,y,d)-O,r*px(d),.9,k,-.3) for x,y,r,d,k in P]; s,H=tree(RNG(42),parts,W(300,1500,52.)*A(1,1,0)-O*A(1,1,0),W(300,1420,52.)-O,.20,.008,.50,shapes); m=Mesh(); timber(m,s,'bark_shii',RNG(8),'shii',(.34,.32,.26),None,q=.5,nmax=24,cut=.012); keep('foxtree_bush',m); L+=write('foxtree_bush',H,O,0); print('bush heads',len(H))
    g1=W(60,1500,38.); O=A(g1[0],g1[1],float(ground([g1[:2]])[0])); P=[(20,1214,52,38.,[('l',1)]),(92,1212,48,37.5,[('l',1)]),(150,1246,46,37.8,[('l',1)]),(60,1262,56,37.,[('l',1)]),(-30,1250,60,38.,[('l',1)]),(118,1290,40,37.5,[('l',1)]),(10,1306,46,38.,[('l',1)]),(-50,1320,50,38.,[('l',.8),('b',.2)]),(64,1222,54,39.,[('l',1)]),(120,1256,46,38.6,[('l',1)]),(20,1284,54,39.,[('l',.85),('b',.15)]),(168,1226,30,38.,[('l',1)]),(84,1300,40,39.5,[('l',.8),('b',.2)])]
    parts=[(W(x,y,d)-O,r*px(d),.72,k,-.5) for x,y,r,d,k in P]; s,H=tree(RNG(43),parts,A(0,0,0.),W(40,1390,38.)-O,.13,.005,.36,shapes); m=Mesh(); timber(m,s,'bark_momiji',RNG(9),'momiji',(.5,.46,.40),(.5,.2,5),q=.6,nmax=30,cut=.006); keep('foxtree_light',m); L+=write('foxtree_light',H,O,0); print('light heads',len(H))
    f=OUT+'/place_foxtree.json'; json.dump(L,open(f+'.t','w'),separators=(',',':')); os.replace(f+'.t',f); print(len(L),'placed')
if __name__=='__main__': fox()
