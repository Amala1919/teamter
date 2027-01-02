"""Torii of photographs 31, 04 and 03, one by one: place, turn, thickness, height of the black foot and of the tie beam, read from the borders between posts (match/own_data.json). Called by torii/tunnels.py and props/place.py"""
from place import *; from kit import move,turn
D=json.load(open(H+'/own_data.json')); CAM=json.load(open(H+'/own_cams.json')); TINT=json.load(open(H+'/own_tint.json')) if os.path.exists(H+'/own_tint.json') else {}
SHOTS=('qt_31','qt_03')
def cam(n):
    q=CAM[n]; line=dict(RIGHT=RIGHT,LEFT=LEFT)[q['line']]; v=q['v']; W,Hh=q['size']
    if 'cam' in q: c=q['cam']; return C3(c[:3],*c[3:6],c[6],(c[7],c[8])),line,v
    p,d=line.at(v[0],-v[1]); a=math.atan2(-d[0,1],-d[0,0]); return C3((*p[0],float(ground(line.at(v[0])[0])[0])+v[2]),a+v[3],v[4],v[5],q['mm']/36*W,(W/2,Hh/2+100*v[7])),line,v
def edge(C,line,S,d,r,side,z,lean=.018):
    """pixel of the silhouette of a post: axis at side d (left of who walks down), side +1 = its right edge in the picture, -1 = its left edge"""
    dd=d-np.sign(d)*lean*z; Q_=along(line,S,-dd,z); rr=r*(1-.07*z/2.1); e=Q_[:,:2]-C.p[:2]; D_=np.maximum(np.linalg.norm(e,axis=1),rr*1.02); a=np.arctan2(e[:,1],e[:,0])-side*np.arcsin(rr/D_); t=np.sqrt(D_**2-rr**2); Q_[:,0]=C.p[0]+np.cos(a)*t; Q_[:,1]=C.p[1]+np.sin(a)*t; P,w=C.see(Q_); return P[:,0],w      # the ray that just touches the post
def wall(n,d_in,side,X,r=None,z=.62,near=.15,far=26.,inn=None,dd=None):
    """X: borders from near to far (pixel, foot y or None). Returns s, radius, height of the foot"""
    C,line,v=cam(n); r=r or {}; s1=v[0]; T=[]; last=s1-near
    for i,(x,y) in enumerate(X):
        ri=r.get(i,.0755); S=np.arange(last-.02,max(s1-far,.3),-.01); S=S[S<s1-.05]; d=d_in+np.sign(d_in)*(ri+(np.interp(s1-S,*np.array(inn).T) if inn else 0.)+(dd or {}).get(i,0.)); e,w=edge(C,line,S,d,ri,side,z); ok=w>.15; f=np.where(ok,e-x,np.nan); k=[j for j in range(len(S)-1) if f[j]*f[j+1]<=0 and abs(f[j]-f[j+1])<60]
        if not k: T.append(None); continue
        k=k[0]; s=S[k]+(S[k+1]-S[k])*f[k]/(f[k]-f[k+1]) if f[k]!=f[k+1] else S[k]; last=s; h=None
        if y:
            zz=np.linspace(.2,1.1,91); q=along(line,np.full(91,s),-(d_in+np.sign(d_in)*ri*.35),0.); q[:,2]+=zz; Yp=C.see(q)[0][:,1]; h=float(np.interp(-y,-Yp,zz))
        T.append([float(s),ri,h,float(np.interp(s1-s,*np.array(inn).T)) if inn else 0.])
    return T
def beams(n,s,d_in,y,x):
    """height of the lower edge of a tie beam from a corner (x, y) at the inner face of the post"""
    C,line,v=cam(n); zz=np.linspace(1.4,2.3,181); q=along(line,np.full(181,s+.03),-d_in*.985,0.); q[:,2]+=zz; return float(np.interp(-y,-C.see(q)[0][:,1],zz))
RI=.0755*math.sin(.78); RF=.0755*math.cos(.78)
def find(C,line,x,d,z,s1,reach,step=.01,near=.3):
    """place of a letter column: point at side d and height z on pixel x, the nearest one"""
    s=s1-np.arange(near,reach,step); f=C.see(along(line,s,-d,z))[0][:,0]-x; i=np.flatnonzero(f[:-1]*f[1:]<=0); i=[k for k in i if abs(f[k]-f[k+1])<80]; return None if not i else float(s[i[0]]+(s[i[0]+1]-s[i[0]])*f[i[0]]/(f[i[0]]-f[i[0]+1]))
def seen(n):
    C,line,v=cam(n); q=D[n]; dl,dr=.775+v[8],-(.775+v[9]); W=dl-dr+.151; zb=1.85+v[11]; I=lambda k:{int(a):b for a,b in q.get(k,{}).items()}; R_=np.random.default_rng(len(n)+int(n[-2:]))
    if n=='qt_04':
        T=wall(n,dr,-1,q['right'],I('rr'),near=10.6); F=[find(C,line,x,dr-.075+RI,1.25,v[0],9.,near=.3) for x in q['letters']]; F=[s-RF for s in F if s]; L=[dict(s=s,turn=None,r=.0755,foot=None,key='F%d'%i) for i,s in enumerate(F)]+[dict(s=t[0],turn=None,r=t[1],foot=t[2],key='R%d'%i) for i,t in enumerate(T) if t]; med=0.
    else:
        A_=wall(n,dl,1,q['left'],I('rl'),inn=q.get('in'),dd=I('dd')); B_=wall(n,dr,-1,q['right'],I('rr')); off=q.get('off',0.); L=[]; lim=q.get('rmax',99); U=[t for t in B_ if t and v[0]-t[0]<lim]; 
        for i,t in enumerate(A_):
            if not t: continue
            o=min(U,key=lambda u:abs(u[0]-t[0]-off),default=None); o=o if o and abs(o[0]-t[0]-off)<.085 else None
            if o: U.remove(o)
            L.append(dict(s=(t[0]+(o[0] if o else t[0]+off))/2+I('ds').get(i,0.),turn=math.degrees(math.atan2(t[0]-o[0],W)) if o else None,r=max(t[1],o[1] if o else 0),foot=t[2],key='L%d'%i,sR=o and o[0],inn=t[3]+I('dd').get(i,0.)))
        top=max(x['s'] for x in L)
        for j,u in enumerate(U):
            if u[0]>top: L.append(dict(s=u[0]-off/2,turn=None,r=u[1],foot=u[2],key='N%d'%j))
        med=float(np.median([x['turn'] for x in L if x['turn'] is not None] or [0.]))
    L+=[dict(s=s_,turn=None,r=r_,foot=None,key='H%d'%i,inn=inn_) for i,(s_,r_,inn_) in enumerate(q.get('hidden',[]))]
    L.sort(key=lambda x:-x['s']); last=None; K=[]
    for x in L:      # two that seem to touch are kept just apart
        g=.151 if x['r']<.08 else .165
        if last is not None: x['s']=min(x['s'],last-g)
        last=x['s']; x['turn']=med if x['turn'] is None else float(np.clip(x['turn'],med-3.5,med+3.5)); K.append(x)
    f0=float(np.median([x['foot'] for x in K if x['foot'] and .42<x['foot']<.68])); bm={k:beams(n,next(x['s'] for x in K if x['key']==k)+.03,dr if k[0] in 'RF' else dl,y,x_) for k,(x_,y) in q.get('beams',{}).items() if any(x['key']==k for x in K)}; print(n,len(K),'turn %.1f foot %.2f W %.2f'%(med,f0,W),'beams',{a:round(b,2) for a,b in bm.items()}); zm=q.get('nuki') or float(np.median(list(bm.values()) or [zb])); bm.update(q.get('bm',{}))
    if q.get('fill'): # the rows go on behind the last one that can be told apart
        s=K[-1]['s']; i=0
        while s>v[0]-q['fill']: s-=.151+R_.uniform(.01,.06); K.append(dict(s=s,turn=med*0,r=.0755,foot=None,key='X%d'%i)); i+=1
    while K[0]['s']<min(v[0]+2.6,line.len-.15): K.insert(0,dict(s=K[0]['s']+.151+R_.uniform(.02,.07),turn=med,r=.0755,foot=None,key='B%d'%len(K)))
    K=[x for x in K if q['span'][0]<x['s']-v[0]<q['span'][1]]
    for x in K: x['foot']=x['foot'] if x['foot'] and .36<x['foot']<.80 else f0+float(np.clip(R_.normal(0,.030),-.06,.07)); x['nuki']=bm.get(x['key'],zm+abs(R_.normal(0,.012))+.004)
    return K,line,(dl+dr)/2,W,v
def flanks(n,Z=(.57,.85,1.13,1.41,1.69),off=.05):
    """where the eye passes the edge of one left post and meets the next one behind it, from the finished pieces with their lean: {key: [(point on the flank, unit vector to the camera) per height]}"""
    C,line,v=cam(n); K=seen(n)[0]; E={e['geo']:np.array(e['m']).reshape(3,4) for e in json.load(open(OUT+'/place_torii.json')) if e['geo'].startswith('torii/o%s_'%n[-2:])}; edge_={z:-1e9 for z in Z}; R={}
    for i,x in enumerate(K):
        g='torii/o%s_%d'%(n[-2:],i); M=E[g]; P=Mesh.load(GEO+'/%s.npz'%g).arrays()['solid']['pos'].astype(float); W_=P@M[:,:3].T+M[:,3]; side=-np.sign(line.sd((M[:,:3]@A(1,0,0)+M[:,3])[None,:2])[1][0]-line.sd(M[None,:2,3])[1][0]); k0=(np.sign(P[:,0])==side*-1)&(abs(P[:,0])>.5)&(abs(P[:,0])<1.05); d=line.sd(W_[k0][:,:2])[1]; k0=k0 if np.median(d)<0 else (np.sign(P[:,0])==side)&(abs(P[:,0])>.5)&(abs(P[:,0])<1.05); pts=[]
        for z in Z:
            q=W_[k0&(abs(P[:,2]-z)<.09)]; px,w=C.see(q)
            if len(q)<8 or (w<.25).any(): edge_[z]=edge_[z]; continue
            a=(q.max(0)+q.min(0))/2; r=x['r']*.985; lo,hi=px[:,0].min(),px[:,0].max(); b=edge_[z]; edge_[z]=max(edge_[z],hi)
            if b<=lo or b>=hi: b=lo
            vis=hi-b; X=b+off*vis; y=C.see(A(a[0],a[1],M[2,3]+z)[None])[0][0,1]; D_=C.f*C.F+C.r*(X-C.c[0])-C.u*(y-C.c[1]); D_/=np.linalg.norm(D_); o=C.p[:2]-a[:2]; A2=D_[:2]@D_[:2]; B2=o@D_[:2]; c2=o@o-r*r; t=B2*B2-A2*c2
            if vis>1 and t>0: t=(-B2-math.sqrt(t))/A2; pts.append((C.p+D_*t,-D_,float(X),float(vis)))
        if pts: R[x['key']]=pts
    return R
def edges(n,geos,x0,x1,Z=(.62,.88,1.14,1.40,1.66),s_=(5.,11.5)):
    """the same for pieces that hold many torii: looks along the left wall ray by ray and finds where one post hides the next. [[(point, unit vector to the camera, pixel)] per post], from near to far"""
    C,line,v=cam(n); TR=[]
    for e in json.load(open(OUT+'/place_torii.json')):
        if not any(g in e['geo'] for g in geos): continue
        m=Mesh.load(GEO+'/%s.npz'%e['geo']).arrays()['solid']; M=np.array(e['m']).reshape(3,4); W_=m['pos'].astype(float)@M[:,:3].T+M[:,3]; c=W_[m['tri']].mean(1); s,d=line.sd(c[:,:2]); h=c[:,2]-ground(c[:,:2]); k=(d<-.66)&(d>-1.02)&(s>s_[0])&(s<s_[1])&(h>.3)&(h<2.); TR.append(W_[m['tri'][k]])
    T=np.concatenate(TR)-C.p; a=T[:,0]; e1,e2=T[:,1]-a,T[:,2]-a; w=np.cross(-a,e1); we=(w*e2).sum(1); S=v[0]-np.arange(.5,8,.01); P={}
    for z in Z:
        px,dep=C.see(along(line,S,-.80,z)); last=None
        for x in np.arange(x0,x1,2.):
            j=int(np.argmin(abs(px[:,0]-x)+1e6*(dep<.2))); y=px[j,1]; D_=C.f*C.F+C.r*(x-C.c[0])-C.u*(y-C.c[1]); D_/=np.linalg.norm(D_); h=np.cross(D_,e2); det=(e1*h).sum(1); det=np.where(abs(det)<1e-12,1e-12,det); u=-(a*h).sum(1)/det; vv=(w@D_)/det; t=we/det; k=(u>=0)&(vv>=0)&(u+vv<=1)&(t>.2); t=float(t[k].min()) if k.any() else 99.
            if last is not None and t-last>.045 and t<50: P.setdefault(z,[]).append((C.p+D_*t,-D_,float(x)))
            last=t
    out=[]
    for p in P.get(Z[len(Z)//2],[]):      # the same post at the other heights: nearest in the picture
        r=[]
        for z in Z: q=min(P.get(z,[p]),key=lambda b:abs(b[2]-p[2])); r+=[q] if abs(q[2]-p[2])<16 else []
        if len(r)>2: out.append(r)
    return out
def leaning(K,R,given):
    """each post leans by itself: to the side freely, along the way only as far as its neighbours leave room (K runs from near to far, s falls)"""
    last=[None,None]; slow=0.
    for x in K:
        slow=.82*slow+R.normal(0,.010); x['lean']=[]
        for i in (0,1):
            a=float(R.normal(0,.016)+(R.normal(0,.030) if R.random()<.16 else 0)); b=float(slow+R.normal(0,.011))
            if x['key'] in given and i==int(given[x['key']][2] if len(given[x['key']])>2 else 0): a,b=given[x['key']][:2]
            if last[i]: gap=last[i][0]-x['s']-last[i][2]-x['r']; b=max(b,last[i][1]-(gap+.004)/1.45)      # b > 0 leans down the way
            last[i]=(x['s'],b,x['r']); x['lean'].append((a,-b))
def unrest(O_,line,s0,s1,seed):
    """the shared torii seen from afar: whole groups lean together, some on their own"""
    R=np.random.default_rng(seed); E=sorted([e for e in O_ if e['geo'].startswith('torii/s') and abs(line.sd([[e['m'][3],e['m'][7]]])[1][0])<.7 and s0<line.sd([[e['m'][3],e['m'][7]]])[0][0]<s1],key=lambda e:-float(line.sd([[e['m'][3],e['m'][7]]])[0][0])); sl=[0.,0.]; pv=None
    for e in E:
        s=float(line.sd([[e['m'][3],e['m'][7]]])[0][0]); sl=[.86*sl[0]+R.normal(0,.62),.86*sl[1]+R.normal(0,.55)]; ax=sl[0]+R.normal(0,.6); ay=sl[1]+R.normal(0,.9)*(2.6 if R.random()<.12 else 1)
        if pv is not None: room=math.degrees((pv[0]-s-.158)/1.6); ax=max(min(ax,pv[1]+room+1.1),pv[1]-room-1.1)
        pv=(s,ax); M=np.r_[np.array(e['m']).reshape(3,4),[[0,0,0,1]]]@turn('x',ax)@turn('y',ay); e['m']=M[:3].round(5).ravel().tolist()
def build(O_):
    """O_: entries of place_torii.json. Takes out what stands in the measured stretches and puts the own torii there"""
    from torii import torii; import wear
    unrest(O_,LEFT,53.,79.,11); unrest(O_,RIGHT,50.,64.2,12); unrest(O_,LEFT,44.,53.,13); unrest(O_,RIGHT,30.,50.,14); unrest(O_,RIGHT,70.6,RIGHT.len,15)
    for n in SHOTS:
        K,line,mid,W,v=seen(n); leaning(K,np.random.default_rng(5+int(n[-2:])),D[n].get('leans',{})); R_=np.random.default_rng(77+int(n[-2:])); tt=TINT.get(n,{}); lo,hi=min(x['s'] for x in K)-.13,max(x['s'] for x in K)+.13; keep=[]; gone=0
        for e in O_:
            if e['geo'].startswith('torii/s'):
                s,d=line.sd([[e['m'][3],e['m'][7]]])
                if abs(d[0])<.7 and lo<s[0]<hi: gone+=1; continue
            keep.append(e)
        O_[:]=keep; ins=R_.permutation(60)
        bl=D[n].get('blend')      # [own up to (distance), theirs from, W, mid]: the rows of the neighbours stand a little further in
        for i,x in enumerate(K):
            w_=0. if not bl else float(np.clip((v[0]-x['s']-bl[0])/(bl[1]-bl[0]),0,1)); WW,md=(W+(bl[2]-W)*w_ if bl else W)+x.get('inn',0.),(mid+(bl[3]-mid)*w_ if bl else mid)+x.get('inn',0.)/2
            pick=lambda d: list(d)[int(np.searchsorted(np.cumsum(list(d.values()))/sum(d.values()),R_.random()))]; hue=D[n].get('hue',1.); t=tt.get(x['key'],{}); p=t.get('paint') or pick(D[n]['paints']); c=t.get('tint') or (np.ones(3)*(1+R_.normal(0,.03))*np.array([1,1+R_.uniform(-.05,.06)*hue,1])*np.array(D[n].get('tone',(1,1,1)))).tolist(); bm=t.get('bm') or pick({k:v for k,v in D[n]['beams_'].items() if k!=p}); bt=t.get('beam') or (np.ones(3)*(1+R_.normal(0,.07))*np.array([1,1+R_.uniform(-.10,.10)*hue,1+R_.uniform(-.08,.08)])).tolist(); g='o%s_%d'%(n[-2:],i)
            m=torii(r=x['r'],W=WW+(x['r']-.0755)*2,H=x['nuki']+.335+R_.normal(0,.006),sleeve=x['foot']+.03,nuki=.335,ring=0.,lean=.018,over=.36,rise=.06,paint=p,ho=i,seed=900+i+10*int(n[-2:]),plaque=True,tint=tuple(c),beam=bm,moss=.5,nz=30); ib=m.names.index(bm); B_=m.b['solid']; [B_['tint'].__setitem__(j,np.where(np.asarray(B_['mat'][j]).reshape(-1,1)==ib,np.asarray(B_['tint'][j])*np.array(bt),B_['tint'][j])) for j in range(len(B_['tint']))]
            m.names=[{'donor':'donor_'+n[-2:]}.get(x_,x_) for x_ in m.names]; wear.wear(m,p,R_,D[n].get('level',1.),hue); wear.shift_beams(m,(bm,),R_); wear.lean(m,WW,x['lean'][0],x['lean'][1]); save('torii/'+g,m)
            q,d=line.at(x['s'],-md+R_.normal(0,.004)); z=float(ground(line.at(x['s'])[0])[0]); M=place((*q[0],z-.03),math.atan2(d[0,1],d[0,0])-math.pi/2+math.radians(x['turn']))@turn('x',R_.normal(0,.25))@turn('y',R_.normal(0,.18)); O_.append(dict(geo='torii/'+g,m=M[:3].round(5).ravel().tolist(),ins=int(ins[i%60]),line='s',s=round(x['s'],2)))
        print(n,'own torii',len(K),'from %.2f to %.2f'%(hi-.13,lo+.13),'taken out',gone,flush=True)
    return O_
