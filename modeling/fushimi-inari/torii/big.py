"""The thick torii of the hill way (HILL from the first bend to the fork): 32 shapes, no shape twice within twenty, 30 inscriptions of their own (sheet donor_big), uneven distances. Measured by eye on refs/torii 08, 11, 43: posts 24 to 33 cm, black can with a lid of 4.5 cm, rivets under its edge, every fourth lid of copper, ring of cast stone half sunk in the earth. Called by tunnels.py; the twelve of photograph 18 are put in afterwards by match/night_stretch.py"""
from torii import *; from plan import *; import wear
PAINT=(('shu_new',.38),('shu_mid',.26),('shu_rose',.12),('shu_pink',.07),('shu_old',.10),('shu_worn',.04),('shu_ring',.03)); N=32
def feet(r,sl,ring,R):
    """can, lid, rivets of both posts"""
    def f(m,s,px,z0):
        n=40; a=r*R.uniform(1.19,1.27); t=np.linspace(0,2*np.pi,n+1); zs=np.r_[z0,np.linspace(z0+.05,sl-.040,7)]; u=.0022*np.sin(2*t+R.uniform(0,6))+.0014*np.sin(3*t+R.uniform(0,6)); dent=R.uniform(0,6.28),R.uniform(.15,.32),R.uniform(0,.006)
        rr=lambda z:a*(1+u)-dent[2]*np.exp(-((np.angle(np.exp(1j*(t-dent[0]))))/.35)**2-((z-dent[1])/.07)**2); P=np.stack([np.stack([s*px(z)+rr(z)*np.cos(t),rr(z)*np.sin(t),np.full(n+1,z)],-1) for z in zs]); P[:,-1]=P[:,0]; g=R.uniform(.75,1.5)*A(1,R.uniform(.95,1.12),R.uniform(.85,1.0)); skin(m,P,'sumi_foot',uv=np.stack([np.broadcast_to(t*a,(len(zs),n+1)),np.broadcast_to(zs[:,None]+R.uniform(0,.1),(len(zs),n+1))],-1),size=(R.uniform(.5,1.9),1.2),tint=tuple(g))
        q=R.random(); mt='copper_brown' if q<.20 else 'copper_green' if q<.28 else 'sumi'; b=a+.0065; lathe(m,[(a*.985,sl-.050),(b-.002,sl-.049),(b,sl-.046),(b,sl-.005),(b-.0035,sl-.0005),(r*1.0,sl+R.uniform(.008,.020))],mt,at=(s*px(sl),0,0),n=n,size=(R.uniform(.4,1.6),1.2),tint=(.9,.9,.9) if mt=='sumi' else (.75,.75,.75))
        k=int(R.integers(5,8)); w0=R.uniform(0,6.28)
        for v in range(k): w=w0+v*2*np.pi/k; lathe(m,[(.0085,0),(.0075,.0035),(.004,.0060),(0,.0068)],'sumi',M=move(s*px(sl-.07)+(a+.0005)*np.cos(w),(a+.0005)*np.sin(w),sl-.070)@frame((0,0,0),(-np.sin(w),np.cos(w),0),(0,0,1),(np.cos(w),np.sin(w),0)),n=8)
    return f
def shapes():
    cum=np.cumsum([w for _,w in PAINT]); L=[]
    for i in range(N):
        R=np.random.default_rng(3100+i); p=PAINT[int(np.searchsorted(cum,((i*13)%N+.5)/N))][0]; r=float(R.choice((.120,.135,.135,.150,.165),p=(.18,.30,.22,.20,.10)))*R.uniform(.98,1.03); W=2.56+R.normal(0,.06)+(r-.135)*1.2; H=3.10+R.normal(0,.07)+(r-.135)*4; sl=float(np.clip(R.normal(.50,.055),.40,.64)); ring=R.uniform(.095,.165); t=1+R.normal(0,.05); bm=wear.some_beam(R,p)
        m=torii(r=r,W=W,H=H,lean=.020,sleeve=sl,nuki=.48+R.normal(0,.03),ring=ring,over=.55+R.normal(0,.05),rise=.085,paint=p,beam=bm,ho=i,seed=3100+i,plaque=True,tint=(t*R.uniform(.97,1.03),t*R.uniform(.92,1.06),t),moss=R.uniform(.7,2.0),big=True,nz=20,feet=feet(r,sl,ring,R),sheet='donor_big',wide=3.5,pq=(R.uniform(.46,.78),R.uniform(.26,.42),str(R.choice((p,bm,'shu_old'),p=(.60,.25,.15))))); wear.wear(m,p,R,1.1,.62,tall=1.45); wear.shift_beams(m,(bm,),R); wear.lean(m,W,(R.normal(0,.011),R.normal(0,.007)),(R.normal(0,.011),R.normal(0,.007)))
        B=m.b['solid']; k=m.names.index('footing'); g=R.uniform(.27,.66)*A(1,R.uniform(.93,1.),R.uniform(.80,.96))
        for j in range(len(B['pos'])):      # rings: some freshly washed white, some brown and grey with earth, dirt low down
            if int(np.asarray(B['mat'][j]).ravel()[0])==k: z=np.asarray(B['pos'][j])[:,2]; d=1-.58*np.clip(1-z/ring,0,1)**.8; B['tint'][j]=(np.asarray(B['tint'][j])*g*d[:,None]).astype('f4')
        check(m,'b%d'%i) if i<2 else None; save('torii/b%d'%i,m); L.append(r)
    return L
def rows(O_,s0,s1):
    L=shapes(); R=np.random.default_rng(3300); used=[]; ins=[int(x) for _ in range(4) for x in R.permutation(30)]; s=s0; d=0.; k=0
    while s<s1:
        while True:
            j=int(R.integers(N))
            if j not in used[-20:]: break
        used.append(j); d=.72*d+R.normal(0,.030); p,t=HILL.at(s,d+R.normal(0,.018)); z=float(ground(p)[0]); M=place((*p[0],z-.035-R.uniform(0,.045)),math.atan2(t[0,1],t[0,0])-math.pi/2+R.normal(0,.024))@turn('x',R.normal(0,.55))@turn('y',R.normal(0,.40)); O_.append(dict(geo='torii/b%d'%j,m=M[:3].round(5).ravel().tolist(),ins=ins[k],line='b',s=round(s,2))); k+=1; s+=2*L[j]+float(np.clip(R.gamma(5.5,.145),.34,1.55))
    print('thick torii',k,'over %.1f m'%(s1-s0),flush=True)
