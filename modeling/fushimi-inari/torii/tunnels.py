"""All torii of the way: shapes -> geo/torii/, places -> out/place_torii.json. python3 tunnels.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from torii import *; from plan import *; import wear
PAINT=(('shu_new',.30),('shu_mid',.30),('shu_rose',.12),('shu_old',.15),('shu_pink',.02),('shu_worn',.11))
def shapes(name,n,seed,**k):
    R=np.random.default_rng(seed); L=[]
    for i in range(n):
        p=[q for q,_ in PAINT][np.searchsorted(np.cumsum([w for _,w in PAINT]),(i+.5)/n)]; r=k['r']*(R.uniform(.96,1.05) if i%9 else 1.14); t=1+R.normal(0,.045); m=torii(r=r,W=k['W']+R.normal(0,.03),H=k['H']+R.normal(0,.035),sleeve=k['sleeve']+R.normal(0,.025),nuki=k['nuki']+R.normal(0,.01),ring=k.get('ring',0.),lean=k['lean'],big=k.get('big',False),over=k['over'],rise=k['rise'],paint=p,beam=wear.some_beam(np.random.default_rng(seed*3+i),p),ho=i,seed=seed+i,plaque=True,tint=(t*R.uniform(.97,1.03),t*R.uniform(.92,1.08),t),moss=k.get('moss',1.),nz=6 if k.get('big') else 24)
        if not k.get('big'): Q=np.random.default_rng(seed*7+i); wear.wear(m,p,Q,1.1,.85); wear.shift_beams(m,(*wear.BOARDS,p),Q); wear.lean(m,k['W'],(Q.normal(0,.020),Q.normal(0,.008)),(Q.normal(0,.020),Q.normal(0,.008)))
        check(m,name+str(i)) if i==0 else None; save('torii/%s%d'%(name,i),m); L.append((r,p))
    return L
def row(out,name,shp,line,s0,s1,gap,seed,jit=1.,known=(),half=0.,thick=(),rhythm=None):
    """one behind the other along a line; they face the one who arrives. In bends the posts on the inner side just clear each other. known: measured places (match/posts.json), nothing is invented between them. rhythm: another line with the same s whose bends set the distances"""
    R=np.random.default_rng(seed); last=-1; k=0; K=sorted((t[0],t[1],t[2],b['mid']) for b in known for t in b['T']); spans=[(min(t[0] for t in b['T'])-.10,max(t[0] for t in b['T'])+.17) for b in known]; todo=[(s,t,r,mid) for s,t,r,mid in K]; s=s0
    l_=rhythm or line; h=np.unwrap(np.arctan2(l_.dir[:,1],l_.dir[:,0])); bend=np.abs(np.gradient(h,line.t))
    while s<s1:
        w=next((b for a,b in spans if a<s<b),None)
        if w: s=w+.02; continue
        todo.append((s,0.,None,0.)); f=max(.35,1-float(np.interp(s,line.t,bend))*half); s+=max(.151+(R.uniform(*gap)*(.5 if f<.9 else 1) if R.random()>.05 or gap[1]>.2 or f<.9 else R.uniform(.13,.23)),.135/f) if half else 2*shp[0][0]+R.uniform(*gap)
    ins=list(R.permutation(60)) if half else [0]; G=np.random.default_rng(900+seed); used=[]
    def pick(fat):      # which of the shapes: a generator of its own, so that more shapes do not move a single torii; none comes again within twenty
        for n_ in range(60):
            j=int(G.integers((len(shp)-1)//9+1))*9 if fat else int(G.integers(len(shp)))
            if j not in used[-(3 if fat else 20):]: break
        used.append(j); return j
    for s,t,r,mid in sorted(todo):
        i=int(R.choice(thick)) if r and r>.08 and len(thick) else int(R.integers(16 if half else len(shp))); i=(i+1)%(16 if half else len(shp)) if i==last else i; last=i; meas=r is not None; p,d=line.at(s,-mid+R.normal(0,.018*jit*(.3 if meas else 1))); yaw=math.atan2(d[0,1],d[0,0])-math.pi/2+math.radians(t)+R.normal(0,.022*jit*(.3 if meas else 1)); odd=3. if R.random()<.033 and not meas else 1.; z=float(ground(p)[0]); M=place((*p[0],z-.03),yaw)@turn('x',R.normal(0,.75*jit*odd))@turn('y',R.normal(0,.45*jit*odd)); j=i if not half else pick(r is not None and r>.08); out.append(dict(geo='torii/%s%d'%(name,j),m=M[:3].round(5).ravel().tolist(),ins=int(ins[k%len(ins)]),line=name,s=round(s,2))); k+=1
    print(name,k,'over %.1f m'%(s1-s0),flush=True)
if __name__=='__main__':
    small=shapes('s',48,100,r=.0755,W=1.61,H=2.125,sleeve=.545,nuki=.335,lean=.018,over=.36,rise=.06); O_=[]
    a=float(HILL.sd([(119.2,12.5)])[0][0]); __import__('big').rows(O_,a,HILL.len-4.3)
    B=json.load(open(HERE+'/match/posts.json')); thick=[i for i in range(16) if i%9==0]; import fork_rows; SF=fork_rows.SF; O_+=fork_rows.rows(); row(O_,'s',small,RIGHT,SF.OWN['RIGHT']+.1,RIGHT.len-.2,(.035,.080),2,known=[B['bend']],half=.80,thick=thick); row(O_,'s',small,LEFT,SF.OWN['LEFT']+.1,79.83,(.035,.080),3,known=[B['night'],B['long']],half=.80,thick=thick,rhythm=LEFT0)
    sys.path.insert(0,HERE+'/match'); import own; own.build(O_); json.dump([[e['m'][3],e['m'][7]] for e in O_],open(OUT+'/rows_plain.json','w')); import night_stretch; night_stretch.torii(O_)      # the torii of photographs 31, 03, 33 and 18, each with a shape of its own; the left row ends where photograph 03 was taken, the paving runs on
    for n,s,g in (('one',SANDO.sd([(-139,-9.6)])[0][0],None),('two',SANDO.sd([(-31.7,-2.9)])[0][0],None)):      # the two great torii of the approach
        m=torii(r=.53,W=8.34,H=8.45,lean=.041,sleeve=1.07,ring=0.,nuki=1.55,taper=.01,size=(.66,.44,.40,.52),bow=4.,can=1.36,reach=6.88,band=.73,paint='shu_new' if n=='two' else 'shu_mid',top='sumi_old',rise=.24,over=2.88,seed=5,front=False,plaque=True,big=True,moss=.5,hand=0.,slots=False); check(m,n); save('torii/great_'+n,m); p,d=SANDO.at(s); O_.append(dict(geo='torii/great_'+n,m=place((*p[0],float(ground(p)[0])-.03),math.atan2(d[0,1],d[0,0])-math.pi/2)[:3].round(5).ravel().tolist(),line='sando',s=float(s)))
    import ages; ages.match(O_); json.dump(O_,open(OUT+'/place_torii.json','w')); print(len(O_))
