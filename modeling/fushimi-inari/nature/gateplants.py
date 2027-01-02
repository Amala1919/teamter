"""Plants round the tower gate: clipped hedges on the walls, round azaleas, the old black pine, evergreen crowns behind the corridor -> geo/plants/gate_*, out/place_gateplants.json.
Places were read from a photograph with match/romon.on() and are kept in the frame of the gate. python3 gateplants.py [hedge azalea pine crown]"""
from crowns import *; import romon as P; sys.path.insert(0,HERE+'/approach'); on=P.on; G=P.G
MAT=dict(clip_dark=((.074,.080,.012),.72,.28),clip_mid=((.150,.152,.014),.70,.32),clip_tip=((.300,.285,.020),.68,.38),clip_lime=((.360,.400,.014),.68,.38),clip_rust=((.360,.150,.014),.70,.32),clip_core=((.017,.018,.006),.95,.0),needle=((.074,.104,.046),.60,.22),needle_new=((.165,.195,.050),.58,.26),candle=((.50,.28,.10),.6,.2))
def mats(): leaves_json({k:dict(color=c,rough=r,trans=t,through=(1.45,1.5,.5),vary=.30) for k,(c,r,t) in MAT.items()})
FINE=[rhomb(w,m,d,f) for w,m,d,f in ((.72,.50,.2,.14),(.84,.54,.4,.10),(.66,.47,.1,.18))]
def coat(m,rs,Q,N,size,share,depth=.016,out=.55,top=None,dim=0.,clump=(.06,.02,.3),lit=1.):
    """small leaves of a clipped plant: on and just under the surface points Q with normals N; top = (material, strength) of the shoots that look up"""
    n=len(Q); cs,cd,cv=clump; C=Q[rs.choice(n,max(8,int(n*.0075*(.06/cs)**2)),replace=False)]; dd,ci=cKDTree(C).query(Q); u=np.clip(1-(dd/cs)**2,0,1); f=rs.random(len(C))[ci]; q=Q-N*(np.abs(rs.normal(0,depth,n))+cd*(1.1-u)*(.5+f))[:,None];      # every clipped plant is made of heads with dark seams between them
    t=unit(np.cross(N,ball(rs,n))); d=unit(t+N*(out+rs.normal(0,.35,n))[:,None]+UP*.25); nn=unit(N*.7+UP*.35+ball(rs,n)*.55); sz=size*rs.uniform(.65,1.25,n); up=np.clip(N[:,2],0,1); ti=lit*tone(rs,n,.38,.07)*((1-dim*(1-up**.8))*(1-cv+1.5*cv*u)*np.exp(rs.normal(0,.5*cv,len(C)))[ci])[:,None]; c=rs.random(n); F=Foliage(); who=np.full(n,-1)
    if top: who[c<top[1]*up**1.4]=99
    c2=rs.random(n); cum=0
    for i,(mt,sh) in enumerate(share): who[(who<0)&(c2>=cum)&(c2<cum+sh)]=i; cum+=sh
    for i,mt in [(i,a) for i,(a,_) in enumerate(share)]+([(99,top[0])] if top else []): g=who==i; F.add(mt,FINE,q[g],d[g],nn[g],sz[g],ti[g])
    F.build(m,rs)
def sprigs(m,rs,Q,N,n,L,leaf,mat,num=7):
    """shoots that have grown out since the last cut"""
    i=rs.choice(len(Q),n,p=(.15+np.clip(N[:,2],0,1))/(.15+np.clip(N[:,2],0,1)).sum()); o=Q[i]-N[i]*.02; d=unit(N[i]*.5+UP*.8+ball(rs,n)*.45); l=L*rs.uniform(.4,1.3,n); k,p,q,t=along(rs,o,d,l,num,.0,t0=.3,ang=50); F=Foliage(); F.add(mat,FINE,p,q,unit(UP+ball(rs,len(p))*.5),leaf*rs.uniform(.6,1.15,len(p)),tone(rs,len(p),.12,.05)); F.build(m,rs)
def hedge(v,w,h,kind,lit=1.):
    """one bush of a clipped row, 1.2 m long with rounded ends that grow into the next one; kind loose (azalea, soft outline) or flat (sheared level)"""
    rs=RNG(1900+v); m=Mesh(); loose=kind=='loose'; pw=2.3 if loose else 4.; sx=rs.uniform(0,6.28,8); HX=.64
    def surf(x,a):      # a 0..1 from the front foot over the top to the back
        th=np.pi*(1-a); c,s=np.cos(th),np.sin(th); r=(np.abs(c)**pw+np.abs(s)**pw)**(-1/pw); lump=(.085 if loose else .034)*(np.sin(7*x+sx[0])*np.sin(9*a+sx[1])+.9*np.sin(15*x+sx[2]+a*5)+.7*np.sin(29*x+sx[3])*np.cos(a*13+sx[4]))+(.040 if loose else .022)*np.sin(47*x+a*31+sx[5]); q=(1+lump)*np.maximum(1-np.abs(x/HX)**4,0)**.25; return np.stack([x,c*r*w/2*q,np.maximum(s*r*h*q,0)],-1)
    n=26000 if loose else 26000; x,a=rs.uniform(-HX,HX,n)*.985,rs.uniform(0,1,n); a=np.where(rs.random(n)<.66,a*.64,a); e=.004; Q=surf(x,a); N=unit(np.cross(surf(x+e,a)-surf(x-e,a),surf(x,a+e)-surf(x,a-e))); N*=np.sign((N*A(.3,1,1)*(Q-A(0,0,h*.3))).sum(1))[:,None]; foot=Q[:,2]>.015+.03*rs.random(n); Q,N=Q[foot],N[foot]
    share=[('clip_dark',.44),('clip_mid',.48),('clip_rust',.08)] if not loose else [('clip_dark',.30),('clip_mid',.50),('clip_tip',.10),('clip_rust',.10)]; coat(m,rs,Q,N,.0235 if loose else .0205,share,.045 if loose else .032,out=.75,top=('clip_tip',.50 if loose else .62),dim=-.30 if loose else -.30,clump=(.085,.060,.62) if loose else (.080,.040,.58),lit=lit); loose and sprigs(m,rs,Q,N,330,.085,.026,'clip_mid'); sprigs(m,rs,Q,N,190,.065,.024,'clip_tip')      # leaves as large as they are, heads with gaps between them, shoots that break the outline
    X,A_=np.meshgrid(np.linspace(-.52,.52,20),np.linspace(.04,.96,16)); C=surf(X,A_)*A(.96,.60,.72); skin(m,C,'clip_core',bucket='leaf',uv=np.stack([X,A_],-1)); rods(m,[(np.array([(q,y,-.05),(q+dx,y*.9,.12),(q+dx*2,y*.8,.26)]),A(.007,.005,.003)) for q,y,dx in zip(rs.uniform(-.5,.5,14),rs.uniform(-.2,.2,14),rs.normal(0,.03,14))],'bark_shii',4,(.5,.45,.38)); name='gate_hedge_%s%d'%(kind,v); keep(name,m); return name
def azalea(v,kind):
    """a round bush cut by hand once a year: radius about 0.5 m, height 0.5 m; scale it"""
    rs=RNG(2000+v); m=Mesh(); k=rs.uniform(0,6.28,8); two=.10 if v%3==2 else 0.
    def surf(u):
        rho=np.hypot(u[:,0],u[:,1]); z=np.maximum(1-np.clip(rho,0,1)**3.1,0)**(1/3.1); a=np.arctan2(u[:,1],u[:,0]); q=1+.045*np.sin(2*a+k[0])+.038*np.sin(3*a+k[1]+z*2)+.026*np.sin(7*a+k[2]+z*5)+.022*np.sin(z*14+5*a+k[3])+.014*np.sin(13*a+z*23+k[5])-two*np.exp(-((np.abs(np.sin(a/2+k[4])))/.22)**2)*(1-.4*z); q2=q*(1-.16*np.maximum(1-z/.55,0)**2); return np.c_[u[:,0]*.5*q2,u[:,1]*.5*q2,.50*z*(1+.5*(q-1))]
    n=31000; a=rs.uniform(0,6.283,n); side=rs.random(n)<.55; zz=rs.uniform(.06,.93,n); rr=np.where(side,(1-zz**3.1)**(1/3.1),np.sqrt(rs.uniform(0,1,n))*.97); u=np.c_[rr*np.cos(a),rr*np.sin(a)]; Q=surf(u); cn=unit(np.c_[Q[:,:2]/.25*(rr[:,None]**.7),Q[:,2:]/.25*(Q[:,2:]/.5)**.7+.02]); N=cn; g=Q[:,2]>.035; Q,N=Q[g],N[g]
    share=dict(lime=[('clip_mid',.56),('clip_dark',.28),('clip_lime',.16)],olive=[('clip_mid',.58),('clip_dark',.30),('clip_tip',.08),('clip_rust',.04)],rust=[('clip_mid',.42),('clip_dark',.20),('clip_rust',.28),('clip_tip',.10)])[kind]; coat(m,rs,Q,N,.0180,share,.014,out=.62,top=(('clip_lime',.90) if kind=='lime' else ('clip_tip',.72)),dim=-.04,clump=(.055,.024,.52)); sprigs(m,rs,Q,N,60,.038,.0165,'clip_tip',6); sprigs(m,rs,Q,N,40,.036,.0165,'clip_mid',5)
    t=np.linspace(0,2*np.pi,25); r=np.linspace(.0,1,9); Rr,T=np.meshgrid(r,t); C=surf(np.c_[(Rr*np.cos(T)).ravel(),(Rr*np.sin(T)).ravel()]).reshape(25,9,3)*A(.85,.85,.85); skin(m,C,'clip_core',bucket='leaf',uv=np.stack([Rr,T],-1)); name='gate_azalea_%s%d'%(kind,v); keep(name,m); return name
# azaleas in the picture: left, top, right, foot (pixels), kind
AZ=[(1074,657.5,1142,702,'olive'),(1058,679,1119,714,'olive'),(1147.6,660,1200,690,'lime'),(1155.7,678.6,1200,708,'olive'),(1135,685.5,1193.5,715,'lime'),(1207.6,658,1270.5,699,'lime'),(1222,685,1278,707,'olive'),(1211.6,703.5,1281,745.5,'olive'),(1037.6,718,1101,752.5,'rust'),(1070,711.5,1118,743,'olive'),(1112,711,1173,750.5,'rust'),(1164,704,1207,737,'olive'),(1166,722,1200,746,'rust'),(1269,660,1322,690,'lime'),(1271,677,1324,707,'rust')]
def garden_z(x,y): t=np.clip((y+12.8)/5.4,0,1); return -2.02+.024*(x-5)+.62*t**1.1
def azaleas():
    g={k:[azalea(i+10*j,k) for i in range(3 if k!='rust' else 2)] for j,k in enumerate(('olive','lime','rust'))}; rs=RNG(5); L=[]
    for x0,y0,x1,y1,k in AZ:
        uc=(x0+x1)/2; ys=np.linspace(-13.,-7.3,400); e=[on(uc,y1,1,y)[2]-garden_z(on(uc,y1,1,y)[0],y) for y in ys]; i=int(np.argmin(np.abs(e))); y=ys[i]; w=(x1-x0)*(y-P.EYE[1])/P.FPX; c=on(uc,y1,1,y+.0); y2=y+w*.42; h=on(uc,y0,1,y2-w*.10)[2]-c[2]; M=place((c[0]*(y2-P.EYE[1])/(y-P.EYE[1]),y2,c[2]-.015),rs.uniform(0,6.28))@np.diag([w,w*rs.uniform(.92,1.05),h/.5*1.02,1.]); L.append((g[k][int(rs.integers(len(g[k])))],M))
    return L
def hedges():
    lo=[hedge(i,.62,.44,'loose') for i in range(4)]; fl=[hedge(i+5,.60,.46,'flat',1.45) for i in range(3)]; lw=[hedge(i+10,.62,.44,'loose',2.3) for i in range(4)]; rs=RNG(6); L=[]      # the rows beside the basin house stand in its shade and have paler leaves
    def row(x0,x1,y,z,g,hs=1.,tilt=None):
        n=int(round((x1-x0-.3)/.86)); s=(x1-x0)/(n+.36); last=''
        for i in range(n): k=rs.choice([a for a in g if a!=last] or g); last=k; f=rs.random()<.5; M=place((x0+(i+.68)*s,y+rs.normal(0,.02),z),0.)@np.diag([s/.86*rs.uniform(.95,1.08),1,hs*(rs.uniform(.90,1.10) if 'loose' in k else rs.uniform(.97,1.03)),1.]); L.append((k,(M if tilt is None else tilt@M)@(turn('z',180) if f else np.eye(4))))
    row(-16,-4.72,-7.42,-.05,lw,.92); row(4.28,8.28,-7.12,-.14,lo,.98); row(8.28,16.3,-7.12,-.14,lo,1.10); row(-16,-5.05,-8.72,-1.16,fl,1.12); t=math.atan2(-1.05+2.02,3.7); F=frame((-5.03,-10.30,-1.46),(0,math.cos(t),math.sin(t)),(-1,0,0),(0,-math.sin(t),math.cos(t)))@move(0,0,-.12); row(-2.1,2.1,0.,0.,fl,1.0,F@np.diag([1,.60,1,1])); return L
# ---- the pine: trunk and pads in the picture (pixels); pads: middle, half width, half height
c_=lambda x,y:(1090+x/1.9,165+y/1.9)
STEM=[(298,945),(285,870),(272,790),(266,715),(263,640),(265,560),(263,490),(272,410),(267,335),(272,262),(263,196),(259,142),(282,92)]
WID=[27,22,19,17,16,15,14,12.5,11,9.5,8.,6.,3.5]
PADS=[(150,72,26,14),(198,58,36,16),(240,74,34,16),(226,96,30,12),(284,72,30,15),(318,38,34,18),(345,70,20,16),(336,110,30,16),(128,164,28,11),(165,176,36,13),(205,186,32,13),(178,206,30,9),(318,160,34,15),(345,176,26,15),(300,196,26,11),(150,232,24,8),(185,246,30,11),(214,262,24,12),(150,288,36,10),(190,292,28,9),(226,302,20,8),(330,232,32,16),(350,256,20,14),(310,286,30,10),(345,300,20,12),(118,362,24,8),(150,356,24,9),(205,344,28,10),(238,340,24,11),(190,372,36,10),(150,390,30,9),(88,404,28,9),(122,416,30,10),(165,420,36,12),(210,410,32,12),(246,424,24,11),(318,352,30,13),(346,366,22,14),(310,392,26,11),(330,428,34,15),(110,462,30,10),(145,474,36,12),(192,460,36,13),(232,470,28,12),(122,500,34,10),(168,500,36,11),(214,500,30,11),(318,462,28,12),(345,478,22,14),(300,500,26,10)]
LOW=[(178,530,40,13),(226,524,40,14),(262,548,30,12),(312,530,36,14),(342,548,24,15),(150,566,34,11),(196,566,40,13),(290,572,38,13),(104,604,34,10),(144,600,36,12),(190,610,40,13),(240,596,38,14),(300,606,40,14),(340,596,24,15),(112,656,30,9),(150,668,38,11),(206,660,40,12),(256,652,36,13),(314,646,38,14),(345,660,22,14),(66,694,32,7),(36,716,20,7),(170,732,34,8),(214,724,34,10),(300,694,40,13),(338,716,26,14),(180,776,38,11),(160,790,24,9),(214,842,42,12),(180,862,26,9),(250,856,26,10),(322,838,36,13),(346,856,20,12)]
def needles(m,rs,O,D,num,l,w,mat,ti):
    """tufts of a pine: fine needles that fan out and bend up"""
    n=len(O); k=np.repeat(np.arange(n),num); q=len(k); a=unit(D[k]); r=ball(rs,q); r=unit(r-a*(r*a).sum(1)[:,None]); th=np.radians(rs.uniform(8,82,q)); d=unit(a*np.cos(th)[:,None]+r*np.sin(th)[:,None]+UP*.22); o=O[k]-a*rs.uniform(0,.055,q)[:,None]; L=l*rs.uniform(.7,1.15,q); x=unit(np.cross(d,ball(rs,q)))*w; e=o+d*L[:,None]+UP*(L*.08)[:,None]; P_=np.stack([o-x,o+x,e],1).reshape(-1,3); T=np.arange(3*q).reshape(-1,3); N=unit(np.cross(P_[1::3]-P_[::3],P_[2::3]-P_[::3])); N=np.where((N*(a*.6+UP)).sum(1)[:,None]<0,-N,N); f=(np.cross(P_[1::3]-P_[::3],P_[2::3]-P_[::3])*N).sum(1)<0; T[f]=T[f][:,::-1]; N=unit(N*.6+a*.35+UP*.35); tt=(ti[k]*np.exp(rs.normal(0,.12,q))[:,None]); m.add('leaf',P_,T,np.tile([(0,0),(1,0),(.5,1)],(q,1)),mat,nrm=np.repeat(N,3,0),tint=np.repeat(tt,3,0)*np.tile([.8,.8,1.2],q)[:,None])
def pine():
    import pine as PN; rs=RNG(2100); Y0=-8.9; k=lambda y:(y-P.EYE[1])/P.FPX; from scipy.interpolate import CubicSpline as CS
    T=np.array([on(*c_(*q),1,Y0) for q in STEM]); T[:,1]+=.09*np.sin(np.linspace(0,9,len(T))+.6); foot=T[0]*A(1,1,0)+A(0,0,garden_z(T[0,0],Y0)-.05); T=T-foot; T[0]=(0,0,-.3); u=np.linspace(0,len(T)-1,90); Tr=CS(np.arange(len(T)),T)(u); W=np.interp(u,np.arange(len(WID)),WID)*k(Y0)/2; s=Skel(); tr=s.path(Tr); C=[];H=[]
    for L_,dy0,sg in ((PADS,0.,.50),(LOW,-.85,.45)):
        for x,y,a,b in L_:
            dy=dy0+rs.normal(0,sg); p=on(*c_(x+rs.normal(0,5),y+rs.normal(0,6)),1,Y0+dy)-foot; f=k(Y0+dy)/1.9; C.append(p); r_=rs.uniform(.80,1.34); H.append((a*f*(1.45 if L_ is LOW else 1.34)*r_,b*f*(1.75 if L_ is LOW else 1.6)*rs.uniform(.95,2.1)/r_**.3,L_ is LOW))      # no two clouds alike
    for x,y,a,b in PADS: 
        if rs.random()<.55: dy=rs.uniform(.6,1.3); f=k(Y0+dy)/1.9; C.append(on(*c_(x+rs.normal(0,14),y+rs.normal(0,6)),1,Y0+dy)-foot); H.append((a*f,b*f,False))      # the far side
    for x,y,a,b in LOW+LOW+PADS+PADS[22:]:      # a second layer, so that the clouds close
        lw=y>505
        if rs.random()<.95: dy=rs.normal(-.45 if lw else .1,.5); f=k(Y0+dy)/1.9; C.append(on(*c_(x+(0 if lw else .30*(266-x))+rs.normal(0,18),y+rs.normal(0,22 if lw else 12)),1,Y0+dy)-foot); H.append((a*f*1.2,b*f*1.5,lw))
    nf=len(C)
    for x,y in ((236,112),(268,104),(236,150),(292,206),(240,262),(298,318),(236,352),(292,404),(248,452),(286,500)): dy=-rs.uniform(.3,.6); f=k(Y0+dy)/1.9; C.append(on(*c_(x+rs.normal(0,8),y+rs.normal(0,6)),1,Y0+dy)-foot); H.append((rs.uniform(20,32)*f,rs.uniform(9,16)*f,False))      # short limbs towards the viewer: the stem is seen only in places
    C=np.array(C); B=C-UP*np.array([h[1] for h in H])[:,None]*.7; At=[]; top=Tr[-1,2]
    for j in np.argsort([np.hypot(*(b[:2]-Tr[int(np.argmin(np.abs(Tr[:,2]-b[2])))][:2])) for b in B]):
        t_=B[j]; Pn=np.array(s.p); q=Pn-t_; hd=np.hypot(q[:,0],q[:,1]); dz=q[:,2]+.10*hd; isT=np.arange(len(Pn))<len(tr); i=int(np.argmin(np.linalg.norm(q,axis=1)+3.2*np.abs(dz)+np.where(isT,.0,.12)+9*(Pn[:,2]<.9))); a_=Pn[i]; L=np.linalg.norm(t_-a_); n=max(3,int(L/.09)); v=np.linspace(0,1,n+1)[1:,None]; kk=max(2,int(L/.30)); kn=np.r_[[np.zeros(3)],rs.normal(0,.080*min(L,1.2)**.6,(kk,3))*A(1,1,.8),[np.zeros(3)]]; w=CS(np.linspace(0,1,kk+2),kn)(v[:,0]); s.path(a_+(t_-a_)*v-UP*(.05*L*np.sin(np.pi*v))+w*np.sin(np.pi*v)**.5,i)
    for jj,(c,(a,b,_)) in enumerate(zip(C,H)):
        if jj>=nf: continue
        n=int(np.pi*a*a*.8*250)+10; r=a*np.sqrt(rs.random(n)); f=rs.uniform(0,6.28,n); At.append(c+np.c_[r*np.cos(f),r*np.sin(f)*.85,b*(.9*(1-(r/a)**2)-.55+rs.normal(0,.16,n))])
    n0=s.grow(rs,np.concatenate(At),.06,.6,.066,up=.05,keepdir=.35,wob=.22,iters=90,low=.4); s.finish(W[1],.0042,smooth=1); s.R[tr]=W
    for c in s.ch[1:]: r=s.R[c]; s.R[c[1:]]=np.minimum(r[1:]*.80,.30*np.interp(s.P[c[0]][2],Tr[:,2],W)+.003)      # old limbs are thick for their length
    m=Mesh(); timber(m,s,'q_pine',rs,'matsu',tint=(1.,1.,1.),flare=(.8,.35,6),moss=.2,q=1.,nmax=72,thick=.022); end=np.array([i for i in range(n0,len(s.P)) if s.main[i]<0 or (s.cnt[i]<=4 and rs.random()<.8)]); O=s.P[end]; D=unit(s.dir[end]*.45+UP*.95+rs.normal(0,.25,(len(end),3))); j=np.argmin(np.linalg.norm((O[:,None]-C[None])*A(1,1,1.6),axis=2),1); low=np.array([h[2] for h in H])[j]; X_=[]; XD=[]
    for c,(a,b,_) in zip(C,H): q=int(20+150*a*a); v=ball(rs,q*3); v=v[v[:,2]>-.25][:q]; X_.append(c+v*(rs.uniform(.45,1,len(v))[:,None]**.5)*A(a,a*.85,b*.85)); XD.append(unit(v*A(.8,.8,.3)+UP*.8+rs.normal(0,.2,(len(v),3))))
    O=np.r_[O,np.concatenate(X_)]; D=np.r_[D,np.concatenate(XD)]; j=np.r_[j,np.repeat(np.arange(len(C)),[len(x) for x in X_])]; low=np.array([h[2] for h in H])[j]      # needles fill the pads
    up=np.clip((O-C[j])[:,2]/np.array([h[1] for h in H])[j],-1,1); ti=np.exp(rs.normal(0,.20,len(O))+rs.normal(0,.24,len(C))[j])*(1+.42*up); ti=ti[:,None]*np.c_[1+rs.normal(0,.06,len(O)),np.ones(len(O)),1+rs.normal(0,.06,len(O))]; new=rs.random(len(O))<np.where(low,.52+.25*up,.10+.10*up)
    needles(m,rs,O[~new],D[~new],26,.088,.0019,'needle',ti[~new]); needles(m,rs,O[new],D[new],26,.082,.0019,'needle_new',ti[new]); i=np.nonzero(low&(up>.05)&(rs.random(len(O))<.16))[0]; rods(m,[(np.array([p,p+unit(d*.25+UP)*l]),A(.007,.004)) for p,d,l in zip(O[i],D[i],rs.uniform(.04,.11,len(i)))],'candle',4,bucket='leaf'); keep('gate_pine',m); print('tufts',len(O)); return [('gate_pine',place(foot))]
def crown():
    colours(); S={}; rs=RNG(2200); Y1=25.; w=(Y1-P.EYE[1])/P.FPX
    for kd,mt in dict(g=[('crown_g',.80),('crown_a',.20)],o=[('crown_o',.70),('crown_g',.12),('crown_b',.18)],s=[('crown_s',1.)]).items(): S[kd]=[]; [(keep('gate_crown_%s%d'%(kd,i),head(400+i+7*ord(kd),mt,nt=(30,36,26)[i],loose=.12)),S[kd].append('gate_crown_%s%d'%(kd,i))) for i in range(3)]
    Q=[(906,415,15,2.5,'o'),(892,421,13,3.,'o'),(922,411,12,3.,'o'),(914,426,14,1.5,'o'),(934,421,15,0.,'g'),(924,429,13,-.5,'g'),(945,430,13,0.,'g'),(962,423,13,1.,'g'),(970,414,14,0.,'g'),(984,411,15,.5,'g'),(998,413,15,0.,'g'),(1010,419,14,0.,'g'),(990,425,16,-1.,'g'),(1019,428,12,.5,'g'),(1002,430,15,-1.,'g'),(972,430,14,-.6,'g'),(1031,430,10,1.,'g'),(1042,431,9,1.,'g'),(1052,433,7,1.,'g')]+[(x,446,18,0.,'g') for x in range(900,1050,22)]      # the small crown further right is a tree of its own (place.py)
    parts=[(on(x,y,1,Y1+dy),r*w*1.04,.92,[(k,1)],-.5) for x,y,r,dy,k in Q]; s,H=tree(rs,parts,on(985,480,1,Y1)*A(1,1,0)+A(0,0,-1.5),on(985,470,1,Y1),.35,.008,.46,S); m=Mesh(); timber(m,s,'bark_kusu',RNG(3),'kusu',(.45,.42,.35),None,q=.5,nmax=24,cut=.008); keep('gate_crown_wood',m); print('heads',len(H)); return [('gate_crown_wood',np.eye(4))]+H
if __name__=='__main__':
    mats(); W_=sys.argv[1:] or ['hedge','azalea','pine','crown']; f=OUT+'/place_gateplants.json'; old=json.load(open(f)) if os.path.exists(f) else []; L=[e for e in old if not any(e['geo'].startswith('plants/gate_'+w) for w in W_)]
    for w in W_: L+=[dict(geo='plants/'+n,m=[round(float(v),5) for v in (G@M)[:3].ravel()]) for n,M in dict(hedge=hedges,azalea=azaleas,pine=pine,crown=crown)[w]()]
    json.dump(L,open(f+'.t','w'),separators=(',',':')); os.replace(f+'.t',f); print(len(L),'placed')
