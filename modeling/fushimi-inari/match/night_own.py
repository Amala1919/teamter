"""What photograph 33 shows, built: 90 torii one by one (place, turn, leans, feet, beams from night33.json), the paving with its own joints, beds of pebbles, one lantern -> geo/torii/n33_*, geo/stone/n33, geo/plants/strip_n33_*, out/place_night33.json. Used by match/night_shot.py only: the stretch s 16 to 26 of LEFT belongs to photograph 04 in the shared model.
night_own.py [torii] [paving] [strips] [sheet] [list]"""
from night_rows import *; sys.path[:0]=[H+'/../torii',H+'/../stone',H+'/../halls',H+'/../nature']; from kit import *
import wood
def feet(m,W,sl,r,R_,seed,dust):
    """the black feet with what the rain throws up: pale grey dirt in the lower part, ragged upper border, runs. dust 0..1"""
    B=m.b['solid']; ib=m.names.index('sumi_foot'); k=[j for j in range(len(B['pos'])) if int(np.asarray(B['mat'][j]).ravel()[0])==ib]
    for i,j in enumerate(k): B['pos'][j]=B['pos'][j].copy()
    for key in list(B): B[key]=[x for j,x in enumerate(B[key]) if j not in k]
    for sd in (-1,1):
        h=sl[sd]; n=40; zs=np.r_[-.25,np.linspace(-.03,h,46)]; t=np.linspace(0,2*np.pi,n+1); T,Z=np.meshgrid(t,zs); rr=(r+.0012)*(1-.07*np.maximum(Z,0)/2.1); P=np.stack([sd*(W/2-LEAN*Z)+rr*np.cos(T),rr*np.sin(T),Z+(Z==h)*(.0010*np.sin(2*T+seed)+.0006*np.sin(5*T))],-1); P[:,-1]=P[:,0]
        g=wear._net(R_,13,22,1.); f=wear._net(R_,40,7,1.); q=wear._net(R_,24,60,1.); d=dust*np.exp(R_.normal(0,.35)); top=h*(.46+.13*g(T,Z)+.10*f(T,Z*0+.3)); u=np.clip((top-Z)/.16+.25*q(T,Z),0,1); u=u*u*(3-2*u)*np.clip(d*(1+.35*f(T,Z)+.22*q(T,Z)),0,1.3); c=1+u[...,None]*np.array([6.2,5.8,5.2]); c*=np.exp(.10*g(T,Z)+.06*q(T,Z))[...,None]
        skin(m,P,'sumi_foot',uv=np.stack([T*r+R_.uniform(0,1),Z],-1),tint=c.reshape(-1,3),size=(0,0))
import wear
def tilt(m,dz):
    for B in m.b.values():
        for j,p in enumerate(B['pos']): q=np.asarray(p,float).copy(); k=np.clip((q[:,2]-1.25)/.4,0,1); q[:,2]+=k*dz*q[:,0]/1.6; B['pos'][j]=q.astype('f4')
def build_torii(c,T):
    from torii import torii; O=[]; R_=np.random.default_rng(3303); ins=list(R_.permutation(60)); P0=c.C.p
    for i,(r,l,zR,zL,k) in enumerate(T):
        a,b=c.at(r['s'],r['d'])[0],c.at(l['s'],l['d'])[0]; v=b-a; half=np.hypot(*v[:2]); W=half+2*LEAN*.62; zm=(zR+zL)/2; D=np.hypot(*((a+b)/2-P0)[:2])
        u=R_.random(); p='shu_new' if u<.45 else 'shu_mid' if u<.88 else 'shu_old'; c_=np.ones(3)*np.exp(R_.normal(0,.10))*np.array([1,R_.uniform(.95,1.06),1]); bm=('shu_beam','shu_mid','shu_new','shu_beam','shu_old','shu_flame')[int(R_.integers(6))]; bm='shu_beam' if bm==p else bm; bt=np.ones(3)*np.exp(R_.normal(0,.16)); g='n33_%d'%i
        m=torii(r=.0755,W=W,H=zm+.335,sleeve=.52,nuki=.335,ring=0.,lean=LEAN,over=.36,rise=.06,paint=p,ho=i,seed=3300+i,plaque=True,tint=tuple(c_),beam=bm,moss=0.,nz=36); ib=m.names.index(bm); B=m.b['solid']
        for j in range(len(B['tint'])): B['tint'][j]=np.where(np.asarray(B['mat'][j]).reshape(-1,1)==ib,np.asarray(B['tint'][j])*bt,B['tint'][j])
        ip=m.names.index(p)      # the paint starts where the black ends, on each post for itself
        for j in range(len(B['pos'])):
            q=B['pos'][j]
            if int(np.asarray(B['mat'][j]).ravel()[0])==ip and np.ptp(q[:,2])>1.2: sd=np.sign(q[:,0].mean()); lo=q[:,2]<.56; q=np.asarray(q,float).copy(); z0=(r if sd<0 else l)['foot']-.004; q[lo,0]+=sd*LEAN*(q[lo,2]-z0); q[lo,2]=z0; B['pos'][j]=q.astype('f4')
        feet(m,W,{-1:r['foot'],1:l['foot']},.0755,R_,i,float(np.clip(R_.normal(.55,.25),.1,1.))*(.45 if D<9 else 1.)); wear.wear(m,p,R_,.6,.12,.0755,W,LEAN); wear.shift_beams(m,(bm,),R_); tilt(m,zL-zR); wear.lean(m,W,(r['a'],-r['b']),(-l['a'],-l['b'])); save('torii/'+g,m)
        mid=(a+b)/2; O.append(dict(geo='torii/'+g,m=place((*mid[:2],mid[2]),math.atan2(v[1],v[0]))[:3].round(5).ravel().tolist(),ins=int(ins[i%60])))
    return O
# ---- paving
def s_row(c,x,y,d): S=np.arange(.5,18,.005); P=c.see(c.at(S,d))[0]; return float(S[np.argmin(np.hypot((P[:,0]-x)*.2,P[:,1]-y))])
def s_px(c,x,y):
    """place on the paving under a pixel"""
    S,D=np.meshgrid(np.arange(.5,18,.01),np.arange(-.56,.561,.01),indexing='ij'); P,w=c.see(c.at(S.ravel(),D.ravel())); i=np.hypot(P[:,0]-x,P[:,1]-y).argmin(); return float(S.ravel()[i])
def cuts(c,key,rows,seed,ends=(-1.45,19.6)):
    R=np.random.default_rng(seed); K=sorted(s_px(c,x,y) for x,y in q33.CROSS[key]); out=[ends[0]]
    for e in K+[ends[1]]:
        while e-out[-1]>rows[1]*1.3: out.append(min(out[-1]+R.uniform(*rows),e-rows[0]*.8))
        if e-out[-1]>.06: out.append(e)
    return np.array(out)
def paving(c):
    from slabs import slabs; from scipy.ndimage import gaussian_filter1d as gf; m=Mesh(); e=c.e; k=dict(joint=.0060,round_=.0062,bump=.0017,step=.0016,tilt=.0022,corner=0.,tint=(.80,1.16),hue=.02,inner=7); J=dict(c=(.385+e[1]-.0035,-.385+e[2]+.0035,(.27,.48),70),l=(.555+e[0],.385+e[1]+.0055,(.60,.92),71),r=(-.385+e[2]-.0055,-.555+e[3],(.60,.92),72))
    for key,(d0,d1,rows,seed) in J.items():
        s=cuts(c,key,rows,seed); R_=np.random.default_rng(seed+9); w0=gf(R_.normal(0,1,len(s)),.01)*.004; f=lambda x,d:c.at(x,d); Q=np.array([[f(a,d0+(u if key!='c' else 0))[0],f(a,d1+(u if key=='r' else 0))[0],f(b,d1+(u if key=='r' else 0))[0],f(b,d0+(u if key=='l' else 0))[0]] for a,b,u in zip(s[:-1],s[1:],w0)]); g,h=Q[:,1]-Q[:,0],Q[:,3]-Q[:,0]; Q=np.where((g[:,0]*h[:,1]-g[:,1]*h[:,0]>0)[:,None,None],Q,Q[:,::-1]); slabs(m,Q[...,:2],Q[...,2],seed=seed,**k)
        for x in s[1:-1]:      # dirt deep in the cross joints, a broken edge here and there
            d=np.linspace(d0,d1,60); w=.0055+.0030*np.abs(R_.normal(0,1,60))*(R_.random(60)<.35); P=np.stack([f(x+q*w,d)-(0,0,.0052) for q in (-1,1)],1); P=P if np.cross(P[0,1]-P[0,0],P[1,0]-P[0,0])[2]>0 else P[:,::-1]; skin(m,P,'soil',tint=(.42,.42,.44),size=(0,0))
    S=np.arange(-1.45,19.6,.012)
    for sd,dj in ((1,.3895+e[1]),(-1,-.3895+e[2])):      # sand in the long joints, light and worn, a dark crack at one side
        R_=np.random.default_rng(90+sd); n=lambda w:(lambda q:q/q.std())(gf(R_.normal(0,1,len(S)),w/.012)); wd=.0085+.0022*np.clip(.7*n(.3)+.5*n(.05),-1.6,2.); z=-.0030+.0016*np.clip(.6*n(.25)+.6*n(.05),-1.8,1.5); ds=-sd*.0015+.0015*n(.2); P=np.stack([c.at(S,dj+ds+q*wd)+np.c_[0*S,0*S,z-.004*(abs(q)>.9)] for q in (-1.,-.6,0,.6,1.)],1); P=P if np.cross(P[0,1]-P[0,0],P[1,0]-P[0,0])[2]>0 else P[:,::-1]; t=np.clip(1.5+.25*n(.3)+.25*n(.04)+.15*n(.015),.6,2.4); skin(m,P,'soil',tint=np.repeat(np.c_[t,t,t],5,0),size=(0,0))
    wood.heal(m); check(m,'n33'); save('stone/n33',m)
# ---- pebbles
def strips():
    import strips as S; from strips import Bed,RNG,leaf_kinds,EX,PAVE; import own_strips as OS
    for v in range(6):      # a b c: right side, heaped up to the edge; d e f: left side, a hollow along the kerb
        rs=RNG(3350+v); b=Bed(rs); LF,LC=leaf_kinds(True),leaf_kinds(False); lo=v>2; b.soil(-.040 if lo else -.030)
        b.pebbles(520,PAVE+(.026 if lo else .012),.16,mean=.040,level=-.010 if lo else .002); b.pebbles(620,PAVE+(.020 if lo else .010),.17,mean=.027,level=-.014 if lo else -.002); b.pebbles(260,PAVE+.010,.17,mean=.016,level=-.022 if lo else -.010)
        U=lambda k:np.c_[rs.uniform(-EX,EX,k),rs.uniform(PAVE,.14,k)]; b.crumbs(30,U); n=(5,2,8,3,6,2)[v]; b.leaves(n,U,LF,size=(.030,.060),press=.72,share=[('dry_pale',.25),('dry_tan',.4),('dry_grey',.35)]); b.twig((1,0,2,1,0,2)[v],U); nm=b.m.names.index('pebble'); OS.tone(b.m,nm,rs,(.9,.9,.9)); wood.heal(b.m); b.done('strip_n33_'+'abcdef'[v],damp=.92,leaves=n)
def beds(c):
    O=[]; rs=np.random.default_rng(3360)
    for sd,V in ((-1,'abc'),(1,'def')):
        S=np.arange(-1.44,19.5,.02); p=c.at(S,sd*.785); u=np.r_[0,np.cumsum(np.hypot(*np.diff(p[:,:2],axis=0).T))]; last=''
        for s in np.interp(np.arange(.1,u[-1]-.1,.49),u,S):
            v=rs.choice([x for x in V if x!=last]); last=v; q=c.at(np.array([s-.25,s,s+.25]),0.); h=c.head(s); e=(q[2,2]-q[0,2])/.5; out=c.at(s,sd*.785+sd*.01)[0]-c.at(s,sd*.785)[0]; y=unit(np.r_[out[:2],0]); x=np.r_[y[1],-y[0],0]; w=np.r_[math.cos(h),math.sin(h)]; x[2]=e*(x[:2]@w); x=unit(x); z=np.cross(x,y); pos=c.at(s,sd*.785+(-.008 if sd<0 else .008))[0]; pos[2]=q[1,2]; O.append(dict(geo='plants/strip_n33_'+v,m=np.c_[x,y,z,pos].round(5).ravel().tolist()))
        last=''
    return O
# ---- the lantern
def lantern(c,T,x=757.5,yfeet=325.5,scale=.91,yaw=25.5):
    b=next(t for t in T if t[4]==31); s=(b[0]['s']+b[1]['s'])/2; D=np.arange(-.75,.1,.002); d=float(np.interp(x,c.see(c.at(np.full(len(D),s),D)+(0,0,1.5))[0][:,0][::-1],D[::-1])); z=np.linspace(1.,1.7,141); P=np.repeat(c.at(s,d),141,0); P[:,2]+=z; h=float(np.interp(-yfeet,-c.see(P)[0][:,1],z)); p=c.at(s,d)[0]+(0,0,h+.352*scale); to=c.C.p[:2]-p[:2]; M=place(tuple(p),math.atan2(to[1],to[0])+math.radians(45-yaw+0.)); M[:3,:3]*=scale; print('lantern s %.2f d %.2f, feet %.2f m above the way, hook %.2f, beam %.2f'%(s,d,h,h+.352*scale,b[2])); return M
SHEET=('平成',dict(seed=3333))
def sheet():
    """own sheet with lettering: dates of the years 11 to 25, invented givers, no line in common with the other sheets"""
    import letters as L; from PIL import Image; nc,nr=12,5; w,h=192,1344; U1,U2=set(),set(); [L.dates(60,90+a,b,U1) for a,b in L.SHEETS.values()]; [L.givers(60,500+a,U2) for a,b in L.SHEETS.values()]; r=np.random.default_rng(3333); Y='十一 十二 十三 十四 十五 十六 十七 十八 十九 二十 二十一 二十二 二十三 二十四 二十五'.split(); D_=[]
    while len(D_)<60:
        q='平成'+str(r.choice(Y))+'年'+str(r.choice(L.MON,p=[.075]*12+[.10])); 
        if q not in D_ and q not in U1: D_.append(q)
    G=L.givers(60,3333,U2); S,NM,RO=np.zeros((nr*h,nc*2*w,4),'u1'),np.full((nr*h,nc*2*w,3),(128,128,255),'u1'),np.full((nr*h,nc*2*w),50,'u1')
    for k in range(60):
        cc,rw=k%nc,k//nc; y=(nr-1-rw)*h; L.FONT=L.FONTS[int(r.choice(3,p=(.45,.40,.15)))]; a,pa=L.column(D_[k]+('吉日' if '初午' not in D_[k] else '')+'|'*int(r.random()<.3)+'建之',w,h*r.uniform(.76,.92),12,w*r.uniform(.60,.74),seed=33000+k); b,pb=L.column(G[k],w,h,12,w*r.uniform(.56,.92),seed=34000+k); age=float(r.beta(.6,3.))
        for x,(im,p) in enumerate(((a,pa),(b,pb))): C,M_,Q=L.carve(im,.14/w,33100+2*k+x,p*.14/w,.006,age); v=np.s_[y:y+C.shape[0],(2*cc+x)*w:(2*cc+x+1)*w]; S[v],NM[v],RO[v]=C,M_,Q
    for n,a in (('',S),('_n',NM),('_r',RO)): Image.fromarray(a).save(TEX+'/sign_donor_33%s.png'%n,compress_level=4)
    print(D_[:5],G[:5])
SIGN=dict(file='sign_donor_33.png',n='sign_donor_33_n.png',r='sign_donor_33_r.png',sdf=1,px=[4608,6720],alpha=True,strips=[12,5],rough=.2)
if __name__=='__main__':
    w=sys.argv[1:] or ['sheet','strips','paving','torii','list']; c,T=table(); f=OUT+'/place_night33.json'
    if 'sheet' in w: sheet()
    if 'strips' in w: strips()
    if 'paving' in w: paving(c)
    if 'torii' in w: json.dump(build_torii(c,T),open(OUT+'/place_night33_torii.json','w'))
    if 'list' in w: M=lantern(c,T); O=json.load(open(OUT+'/place_night33_torii.json')); json.dump(dict(torii=O,strip=beds(c),lantern=M.round(5).ravel().tolist(),cam=record(c.C,(1280,1280))),open(f,'w')); print('torii',len(O))
