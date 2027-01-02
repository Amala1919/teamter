"""Photographs 33 and 18 in the shared model. Each function takes the finished list (or mesh) of a shared generator and replaces only what stands in its own metres, without drawing from anybody's random numbers:
  torii(O_)    called by torii/tunnels.py after own.build()       33: LEFT s 18.2 to 36.5, every torii a shape of its own; 18: three thick posts with their neighbours, HILL s 101.7 to 114.8
  paving(m)    called by stone/joints.py for the left tunnel      cuts the stones between two joints out of geo/stone/left and lays geo/stone/left33
  strips(L)    called by nature/strips.py place()                 beds of pebbles and the litter on the stone
  props(P)     called by props/place.py                           the lantern of photograph 33, the next one behind the bend
  leaves(L)    called by nature/place.py                          nothing of the forest's litter on the new course; dry leaves on the bank beside the posts of 18
Shapes, lettering, surfaces: match/night_own.py (33), match/night_post.py and below (18). Line and heights: match/night_course.py, night_rows.slope33()."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from night_own import *; import night_own as NO
QA,QB=-.9,17.35      # metres before the camera of 33 for which there are own torii
def of(e,line=None): s,d=(line or LEFT).sd([(e['m'][3],e['m'][7])]); return float(s[0]),float(d[0])
# ---- 33
def torii(O_):
    c,T=table(); T=[t for t in T if QA<(t[0]['s']+t[1]['s'])/2<QB]; lo,hi=c.sc-max(max(t[0]['s'],t[1]['s']) for t in T),c.sc-min(min(t[0]['s'],t[1]['s']) for t in T); n=len(O_); O_[:]=[e for e in O_ if not (e['geo'].startswith(('torii/s','torii/o','torii/t33')) and (lambda s,d:abs(d)<.7 and lo-.157<s<hi+.157)(*of(e)))]; N=build_torii(c,T)
    for e in N: e.update(line='s',s=round(of(e)[0],2))
    O_+=N; print('photograph 33: own torii %d from s %.2f to %.2f, shared ones taken out %d'%(len(N),lo,hi,n-len(O_)+len(N))); posts18(O_); return O_
def paving(m,joints):
    """joints = function(key) -> s of all cross joints of the left tunnel in the columns c, r, l (right and left for who comes down, as in joints.py; on LEFT itself d counts to the left of who goes up, so the column r lies at d > 0)"""
    c=load(); hi,lo=c.sc-.1,c.sc-17.5; E={}
    for k in 'crl': J=np.asarray(joints(k)); a,b=J[J<lo].max(),J[J>hi].min(); E[k]=(a,b)
    NO.ENDS.update({k:(c.sc-v[1],c.sc-v[0]) for k,v in E.items()})
    n0=n1=0
    for B in m.b.values():
        a={x:np.concatenate(v) for x,v in B.items() if x!='n' and len(v)}
        if not len(a.get('tri',())): continue
        q=a['pos'].astype(float)[a['tri']].mean(1); s,d=LEFT.sd(q[:,:2]); out=np.zeros(len(q),bool)
        for k,w in (('c',np.abs(d)<=.3855),('r',d>.3855),('l',d<-.3855)): u,v=E[k]; out|=w&(s>u)&(s<v)
        n0+=len(q); n1+=int(out.sum()); T=a['tri'][~out]; u=np.unique(T); re=np.zeros(len(a['pos']),int); re[u]=np.arange(len(u)); B.update({x:[v[u]] for x,v in a.items() if x!='tri'},tri=[re[T]],n=[len(u)])
    print('paving: %d of %d triangles of the left row give way, joints at'%(n1,n0),{k:tuple(round(float(x),2) for x in v) for k,v in E.items()}); relief(c)
def meet(run=2.5):
    """called at the end of stone/joints.py main(): at both ends the paving of photograph 33 takes on the colour which the neighbouring paving has there, whatever that is, and runs back into its own within a few metres"""
    from PIL import Image; J=json.load(open(TEX+'/materials.json'))
    def col(n): a=np.asarray(Image.open(TEX+'/'+J[n]['a']).convert('RGB').resize((256,256),Image.BOX),float)/255; return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).mean((0,1))
    def parts(f,names): m=Mesh.load(GEO+'/stone/%s.npz'%f); B=m.b['solid']; B.update({k:[np.concatenate(v)] for k,v in B.items() if k not in('tri','n') and len(v)}); k=[i for i,n in enumerate(m.names) if n in names]; s,d=LEFT.sd(B['pos'][0].astype(float)[:,:2]); return m,B,np.isin(B['mat'][0][:,0],k),s,d
    m,B,w,s,d=parts('left33',('n33_stone',)); _,N,wn,sn,dn=parts('left',('granite_pave','granite_dry')); own,nb=col('n33_stone'),col('granite_dry'); lo,hi=s[w].min(),s[w].max(); T=B['tint'][0].astype(float)
    for e,sg in ((lo,1),(hi,-1)):
        a=wn&((sn<e)&(sn>e-.8) if sg>0 else (sn>e)&(sn<e+.8))&(np.abs(dn)<.5); b=w&((s-e)*sg<.5)&(np.abs(d)<.5); r=nb*np.median(N['tint'][0][a],0)/(own*np.median(T[b],0)); t=np.clip(1-(s-e)*sg/run,0,1); t=t*t*(3-2*t); T[w]*=np.exp(t[w,None]*np.log(r)); print('paving meets its neighbour at s %.2f: factor %s'%(e,r.round(2)))
    B['tint'][0]=T.astype('f4'); save('stone/left33',m)
def moved(L,A_,B_,make,keep):
    """pieces of the surveyed line that now belong on the new one"""
    N=[]
    for e in L:
        s,d=of(e,LEFT0)
        if abs(d)>1.0 or not 15.9<s<44.1 or not keep(e): N.append(e); continue
        if A_<s<B_: continue
        N.append(make(e,s,d))
    return N
def strips(L):
    c=load(); qa,qb=-.5,17.6; lo,hi=c.sc-qb,c.sc-qa; g=lambda l,s:float(ground(l.at(s)[0])[0])
    def lay(e,s,d):
        M=np.array(e['m']).reshape(3,4); (p,t),(p0,t0)=LEFT.at(s,d),LEFT0.at(s,d); a=math.atan2(t[0,1],t[0,0])-math.atan2(t0[0,1],t0[0,0]); R=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1.]]); M[:,:3]=R@M[:,:3]; r=M[:2,3]-p0[0]; M[:2,3]=p[0]+R[:2,:2]@r; M[2,3]=g(LEFT,s); return dict(e,m=M.round(5).ravel().tolist())
    n=len(L); L[:]=moved(L,lo-.05,hi+.05,lay,lambda e:e['geo'].startswith(('plants/strip_','plants/crumb'))); b=beds(c,qa,qb); o=litter(c); L+=b+[dict(geo='plants/litter_t33',m=np.c_[np.eye(3),o].round(5).ravel().tolist())]; print('beds: %d own pieces, %d before, %d now'%(len(b),n,len(L))); return L
def props(P):
    """takes the lanterns between s 16 and 44 down and hangs up the one of photograph 33 and the next one below it. None between s 25 and 50: in the photograph no second lamp shines on the posts and the floor near the camera"""
    c=load(); P[:]=[e for e in P if not ('lantern_black' in e['geo'] and (lambda s,d:abs(d)<1. and 16<s<44)(*of(e)))]; L=[lantern(c)]; s=16.3; p,t=LEFT.at(s,-.42); q,_=LEFT.at(s); L.append(place((*p[0],float(ground(q)[0])+1.835),math.atan2(t[0,1],t[0,0])+math.radians(48.)))
    for M in L: P.append(dict(geo='props/lantern_black_off',m=np.asarray(M)[:3].round(5).ravel().tolist(),lit='props/lantern_black_on',dry=0))
    return P

# ---- 18
S18,ROW,RING=114.,math.radians(24.),.20      # place of the first post on HILL; the row runs so far to the right of the view; top of the cast ring above the ground
def frame18():
    """camera of photograph 18 in the world: position, axes of the picture frame (right, forward, up as columns), height above the way"""
    import night_post as P; p,d=HILL.at(S18); dn=-d[0]; left=A(-dn[1],dn[0]); a=math.atan2(dn[1],dn[0])+ROW; fy=A(math.cos(a),math.sin(a)); fx=A(fy[1],-fy[0]); q=p[0]+left*1.28-fx*P.POST['p1'][0]-fy*P.POST['p1'][1]; h=RING-P.hit((1122,1556),'p3')[1]; x3=q+fx*P.POST['p3'][0]+fy*P.POST['p3'][1]; z=float(ground(HILL.at(float(HILL.sd([x3])[0][0]))[0])[0]); return np.r_[q,z+h],np.c_[np.r_[fx,0],np.r_[fy,0],[0,0,1.]],h
def collar(m,x,z,seed):
    """cast ring round the foot, a second wider one below it in the soil; no black foot on these posts"""
    from kit import lathe; R_=np.random.default_rng(1870+seed); t=tuple(np.array([.20,.18,.15])*np.exp(R_.normal(0,.12))); k=np.exp(R_.normal(0,.02)); M=move(x,0,z); lathe(m,[(.190*k,-.30),(.189*k,-.05),(.184*k,-.022),(.172*k,-.006),(.155,.001),(.12,.003)],'footing',n=64,M=M,tint=t,size=(1.3,1.5)); lathe(m,[(.25,-.5),(.25,-.19),(.243,-.165),(.225,-.150),(.18,-.146)],'footing',n=64,M=M,tint=t,size=(1.5,1.5))
def face(m,Mi,C0,R3,n,names):
    """painted front of a post: sheets of night_post.py laid round it, in the frame of its torii"""
    import night_post as P; x,y,lx,ly=P.POST[n]
    for k in names:
        z1,z0,_=P.TOP[k]; ph=np.linspace(-math.radians(97),math.radians(97),121); zz=np.linspace(z0,z1,max(20,int((z1-z0)/.012))); PH,Z=np.meshgrid(ph,zz); rr=P.R0*(1-P.TAPER*Z); V=np.stack([x+lx*Z+rr*np.sin(PH),y+ly*Z-rr*np.cos(PH),Z],-1)@R3.T+C0; N=unit(np.stack([np.sin(PH),-np.cos(PH),0*PH+P.TAPER*P.R0],-1))@R3.T; V=V@Mi[:3,:3].T+Mi[:3,3]; N=N@Mi[:3,:3].T; T=grid_tri(len(zz),121); q=V.reshape(-1,3); w=np.cross(q[T[0,1]]-q[T[0,0]],q[T[0,2]]-q[T[0,0]])@N.reshape(-1,3)[T[0,0]]; m.add('solid',q,T if w>0 else T[:,::-1],np.stack([(PH-ph[0])*P.R0,Z-z0],-1).reshape(-1,2),'n18_'+k,nrm=N.reshape(-1,3),size=(0,0))
def posts18(O_):
    import night_post as P; from torii import torii; C0,R3,h=frame18(); p,d=HILL.at(S18); yaw0=math.atan2(d[0,1],d[0,0])-math.pi/2; L=[]; W,Ht=2.56,3.16; F=P.V[0]*1000
    for i,n in enumerate(('p1','p2','p3')): x,y,lx,ly=P.POST[n]; L.append((C0+R3@A(x-lx*h,y-ly*h,-h),n,yaw0+math.radians((0.,-1.5,1.)[i])))
    for i,(on,out) in enumerate(((1.71,.07),(2.73,.10),(3.93,.13),(5.21,.14),(6.65,.15),(8.05,.06),(9.30,0.),(10.45,0.),(11.60,0.))): q,e=HILL.at(S18-on,-1.28-out); L.append((np.r_[q[0],0.],i,math.atan2(e[0,1],e[0,0])-math.pi/2))      # the row goes on as the beams in the photograph show
    lo,hi=S18-11.6-.75,S18+.75; k0=len(O_); O_[:]=[e for e in O_ if not (e['geo'].startswith(('torii/b','torii/t18')) and (lambda s,d:abs(d)<.7 and lo<s<hi)(*of(e,HILL)))]; gone=k0-len(O_)
    for j,(a,n,yaw) in enumerate(L):
        R_=np.random.default_rng(1800+j); xl=A(math.cos(yaw),math.sin(yaw)); c=a[:2]-xl*W/2; z=float(ground(HILL.at(float(HILL.sd([c])[0][0]))[0])[0]); M=place((*c,z),yaw); g='t18_%d'%j
        if isinstance(n,str):      # the three in front: cones that lie just inside the painted faces
            r=P.R0*(1+P.TAPER*h)-.0006; m=torii(r=r,W=W,H=Ht+R_.normal(0,.03),sleeve=0.,nuki=.50,ring=0.,lean=0.,big=True,over=.55,rise=.085,paint='shu_new' if j<2 else 'shu_old',ho=j,seed=1820+j,front=False,plaque=True,tint=(.97,.97,.97),beam='shu_beam',taper=Ht*P.R0*P.TAPER/r,nz=24,hand=0.); x,y,lx,ly=P.POST[n]; l=(M[:3,:3].T@(R3@A(lx,ly,0.)))[:2]; import wear; wear.lean(m,W,(0.,0.),tuple(l),z0=float(C0[2]-z)); face(m,np.linalg.inv(M),C0,R3,n,('p1','p1u') if n=='p1' else (n,)); [collar(m,s*W/2,RING+(0. if s>0 else R_.normal(0,.01)),2*j+(s>0)) for s in (-1,1)]
        else: import big; r_,W_,H_,sl_=.135*R_.uniform(.97,1.05),W+R_.normal(0,.03),Ht+R_.normal(0,.05),.50+R_.normal(0,.02); m=torii(r=r_,W=W_,H=H_,sleeve=sl_,nuki=.50,ring=0.,feet=big.feet(r_,sl_,H_,np.random.default_rng(1900+j)),lean=.020,big=True,over=.55,rise=.085,paint=('shu_mid','shu_new','shu_old')[j%3],ho=j,seed=1820+j,plaque=True,tint=tuple(np.ones(3)*(1+R_.normal(0,.06))),beam='shu_beam' if j%2 else ('shu_mid','shu_new','shu_old')[j%3],moss=1.2,sheet='donor_big',wide=3.5)
        if not isinstance(n,str):      # old cement, dark with algae like the collars in front
            for B in m.b.values():
                for q in range(len(B['pos'])): k=np.asarray(B['mat'][q])[:,0]==(m.names.index('footing') if 'footing' in m.names else -1); B['tint'][q]=np.where(k[:,None],np.asarray(B['tint'][q])*.40,B['tint'][q])
        check(m,g); save('torii/'+g,m); O_.append(dict(geo='torii/'+g,m=M[:3].round(5).ravel().tolist(),ins=j,line='b',s=round(of(dict(m=M[:3].ravel()),HILL)[0],2)))
    print('photograph 18: %d own thick torii from s %.1f to %.1f on HILL, shared ones taken out %d; camera %.2f m above the way'%(len(L),lo,hi,gone,h))
def dry():
    """a square metre of dry leaves, as they lie on the bank in late autumn: the shared pieces, twice as light"""
    for q in 'abc': m=Mesh.load(GEO+'/plants/floor_full_%s.npz'%q); m.b={b:B for b,B in m.b.items() if B['n'][0]}; [B.__setitem__('tint',[np.asarray(t)*1.9 for t in B['tint']]) for B in m.b.values()]; save('plants/floor_dry_'+q,m)
def leaves(L,U,T):
    """called last by nature/place.py, which has drawn everything on the plain ground: sets it on the finished one, clears the new course, lays dry leaves on the bank beside the posts of 18"""
    import fi; old=dict(fi._G); fi._G.clear(); k=0
    for W in (L,U,T):
        q=np.array([(e['m'][3],e['m'][7]) for e in W]); z1=ground(q); new=dict(fi._G); fi._G.clear(); fi._G.update(old); z0=ground(q); fi._G.clear(); fi._G.update(new)
        for e,dz in zip(W,z1-z0):
            if abs(dz)>1e-5: m=list(e['m']); m[11]=round(m[11]+float(dz),4); e['m']=m; k+=1
    print('set to the finished ground: %d pieces'%k)
    n=len(L); near=lambda e:(lambda s,d:16.<s<44. and abs(d)<1.2)(*of(e)); L[:]=[e for e in L if not near(e)]; k=len(U); U[:]=[e for e in U if not (lambda s,d:16.<s<44. and abs(d)<1.25)(*of(e))]; print('on the new course: %d leaves and %d plants taken away'%(n-len(L),k-len(U)))
    C0,R3,_=frame18(); k=len(U); U[:]=[e for e in U if not ((lambda q:.2<q[1]<2.9 and abs(q[0])<2.2)(R3.T@(np.array([e['m'][3],e['m'][7],0.])-C0*(1,1,0))))]; print('no plants within three metres of the thick posts on the bank: %d taken away'%(k-len(U)))
    dry(); R_=np.random.default_rng(18); n=len(L)
    for y in np.arange(.5,8.,.60):
        for x in np.arange(-5.,.6,.60):
            p=C0+R3@A(x+R_.uniform(-.15,.15),y+R_.uniform(-.15,.15),0.); s,d=HILL.sd([p[:2]]); g=int(R_.integers(3)); a=R_.uniform(0,6.28)
            if -d[0]<1.62: continue
            e=.3; q=ground([(p[0]+e,p[1]),(p[0]-e,p[1]),(p[0],p[1]+e),(p[0],p[1]-e)]); nn=unit(A(-(q[0]-q[1])/(2*e),-(q[2]-q[3])/(2*e),1.)); t=A(math.cos(a),math.sin(a),0.); t=unit(t-nn*(t@nn)); M=np.c_[t,np.cross(nn,t),nn,A(p[0],p[1],float(q.mean())+.004)]; L.append(dict(geo='plants/floor_dry_'+'abc'[g],m=M.round(4).ravel().tolist()))
    print('dry leaves on the bank beside the thick posts: %d pieces'%(len(L)-n)); return L
