"""The coat of the halls in front: vermilion after ten years, old gilding, green, bark, copper; small corrections of height read from photographs. Reads the plain models (*_raw) and writes the ones that are placed. coat.py [names]"""
import sys,os; HERE_=os.path.dirname(os.path.abspath(__file__)); UP_=os.path.dirname(HERE_); sys.path[:0]=[p for p in (UP_,UP_+'/approach',UP_+'/match',UP_+'/site',HERE_) if p not in sys.path]
from front import *
RAW=lambda n:(os.path.exists(GEO+"/%s_raw.npz"%n) or os.rename(GEO+"/%s.npz"%n,GEO+"/%s_raw.npz"%n)) and n+"_raw" or n+"_raw"
def variant(src,out,mats={},tint={},bend=None,drop=(),size={},swap=()):
    """copy of a stored mesh: mats old -> new surface (the tint the halls lay on the paint is taken off again), tint new surface -> factor or f(P,N,tint), bend = f(points)"""
    from halls.wood import PAINT
    m=Mesh.load(GEO+'/%s.npz'%RAW(src)); q=Mesh()
    for b,B in m.arrays().items():
        for k,n in enumerate(m.names):
            z=B['mat'][:,0]==k
            if not z.any() or n in drop: continue
            T=B['tri'][z[B['tri'][:,0]]]; re=np.cumsum(z)-1; ti=B['tint'][z].astype(float); N=mats.get(n,n); P=B['pos'][z].astype(float); nr=B['nrm'][z].astype(float); sz=B['size'][z].astype(float)
            if N!=n and n in PAINT and src.startswith('halls/'): ti=ti/np.array(PAINT[n])
            for a_,f_,b_ in swap:      # a place where another paint belongs: whole faces
                if n==a_:
                    w_=f_(P)
                    if w_.any(): T2=re[T][w_[re[T]].all(1)]; q.add(b,bend(P) if bend is not None else P,T2,B['uv'][z],b_[0],nrm=nr,tint=b_[1],size=sz); T=T[~w_[re[T]].all(1)]
            f=tint.get(N); ti=ti if f is None else f(P,nr,ti) if callable(f) else ti*np.array(f)
            if N in size: sz=sz*0+np.array(size[N])
            if bend is not None: P=bend(P)
            q.add(b,P,re[T],B['uv'][z],N,nrm=nr,tint=ti,glow=B['glow'][z],size=sz)
    save(out,q); return q
def gate_z(P):
    """small corrections read from the picture: the whole 2 % taller, a few floors shifted by centimetres"""
    Q=P.copy(); z=P[:,2]; Q[:,2]=z*1.019+np.interp(z,[0,1.6,4.3,5.7,6.9,7.7,8.6,9.6,13.,14.5],[0,0,.075,.05,.03,-.07,-.03,.02,-.06,-.08]); return Q
GN=Wave(81,.5,3.); GB=Wave(83,1.2,4.); GF=Wave(82,.08,.5)
def paint_low(P,N,t): v=1+.030*GN(P)+.045*GB(P)+.012*GF(P*A(1,1,.25))*.4; foot=np.clip(1-P[:,2]/2.2,0,1)*np.clip(.5+.6*GN(P*1.7),0,1); beam=((P[:,2]>3.25)&(P[:,2]<4.5)&(N[:,1]<-.6)&(np.abs(P[:,0])<4.6))[:,None]; return (1+(t-1)*.5)*g3(v)*(1+foot[:,None]*A(.10,.45,.60))*np.where(beam,A(1.40,1.75,2.2),1.)
def guards(P):
    """the two figures sit higher than built: heads behind the blinds, sleeves and white trousers above the pickets"""
    Q=P.copy(); sx=np.sign(P[:,0]); L=(np.abs(np.abs(P[:,0])-2.35)<.42)&(P[:,1]<-2.875)&(P[:,1]>-3.5)&(P[:,2]<3.72)&(P[:,2]>2.44)
    Q[L]=np.stack([sx[L]*2.35+(P[L,0]-sx[L]*2.35)*1.10,-2.875+(P[L,1]+2.875)*1.10,3.60+(P[L,2]-3.68)*1.06-.02],-1)
    return Q
def comb(q):
    """takes the upright pickets out of the red fence: this picture shows rails only"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as CC
    k=q.names.index('q_shu'); B=q.b['solid']
    for i,(P,T,mt) in enumerate(zip(B['pos'],B['tri'],B['mat'])):
        o=sum(B['n'][:i]); T=T-o; z=(mt[:,0]==k)&(np.abs(P[:,1]+5.575)<.14)&(np.abs(P[:,0])<4)
        if not z.any(): continue
        _,w=np.unique(np.round(P*2000).astype(int),axis=0,return_inverse=True); w=w.ravel(); n=w.max()+1; E=np.r_[w[T[:,:2]],w[T[:,1:]]]; _,c=CC(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)),False); c=c[w]; m_=c.max()+1
        lo=np.full((m_,3),1e9); hi=-lo
        for a in range(3): np.minimum.at(lo[:,a],c,P[:,a]); np.maximum.at(hi[:,a],c,P[:,a])
        h=hi-lo; out=(h[:,2]>.35)&(h[:,0]<.10)&(np.abs((lo+hi)[:,1]/2+5.575)<.12); B['tri'][i]=(T[~out[c[T[:,0]]]]+o); print('pickets',int(out.sum()))
def beyond(q):
    """what is seen through the passage under the blinds: a second row of them in the light of the next court, a rail with a pale cloth, dark slats below. Read from the picture, placed in the frame of the gate, kept in the frame of the hall"""
    from halls.wood import bar
    m=Mesh(); R=RNG(5); y=16.4; X=lambda u,v:on(u,v,1,y); k=dict(glow=4.6)
    def pane(u0,u1,v0,v1,c,dy=0.): a,b=X(u0,v1),X(u1,v0); m.quad('solid',[(a[0],y+dy,a[2]),(b[0],y+dy,a[2]),(b[0],y+dy,b[2]),(a[0],y+dy,b[2])],'paper',tint=tuple(c),**k)
    for i,u in enumerate(np.arange(562,732,12.3)):
        side=abs(u+6-641)>38
        if not side:
            for j in range(5): pane(u+.9,u+11.4,556+6.2*j,562.3+6.2*j,A(.135,.046,.012)*R.uniform(.9,1.1)*(1-.13*j))
        else:      # daylight and leaves of the court between two slats
            for a in range(6):
                for j in range(12): v=R.random(); pane(u+.9+1.75*a,u+2.66+1.75*a,556+2.6*j,558.7+2.6*j,(A(.13,.105,.022) if v<.30 else A(.060,.035,.012) if v<.75 else A(.14,.060,.016))*R.uniform(.5,1.2)*(1-.05*j))
        pane(u-.9,u+.9,552,587,(.014,.013,.020),-.02)
    [pane(u,u+R.uniform(4.,6.),587+R.uniform(-.4,.4),591.5,A(.17,.125,.12)*R.uniform(.25,1.15),-.03) for u in np.arange(560,735,6.1)]; pane(560,735,586.2,587,(.03,.02,.02),-.04); pane(560,735,591.5,622,(.016,.012,.012),.02)
    for u in np.arange(563,732,6.1): pane(u,u+.9,592,620,A(.055,.040,.038)*R.uniform(.5,1.2),0.)
    for u0,u1 in ((569.,601.5),(681.5,718.)):      # white panel and lintel over the side bays
        a,b=on(u0,538.8,1,13.05),on(u1,529.,1,13.05); m.quad('solid',[(a[0],13.05,a[2]),(b[0],13.05,a[2]),(b[0],13.05,b[2]),(a[0],13.05,b[2])],'q_plain',tint=(1.1,1.08,1.1)); a,b=on(u0,545.,1,12.98),on(u1,538.8,1,12.98); bar(m,(a[0],13.02,a[2]),(b[0],13.02,a[2]),.10,b[2]-a[2],'q_shu',b=.006)
    q.join(m,np.linalg.inv(plan.at('outer'))@G)
def outer():
    """the hall behind the passage: ochre blinds, red rails, dark beyond"""
    q=variant('halls/outer','halls/outer',dict(shu_new='q_shu',gold='q_gold'),{'wood_hinoki':lambda P,N,t:t*A(1.32,1.06,.56)*(1+.10*GN(P*A(6,1,.1)))[:,None]*np.clip(.55+(3.2-P[:,2])*.0+.45,0,1)[:,None],'q_gold':GOLD,'q_shu':(1.05,1.05,1.05)}); comb(q); beyond(q)
    for a_,b_ in ((-1.93,-1.17),(-1.10,-.45),(.37,.97),(1.04,1.77)): n_=max(2,int(round((b_-a_)/.155))); plate(q,rect(0,0,b_-a_,.30).difference(unary_union([Point((i_+.5)*(b_-a_)/n_,.165).buffer(.045,8) for i_ in range(n_)])),.03,'q_shu',.004,1,frame((a_,-5.60,.13),(1,0,0),(0,0,1),(0,-1,0)),tint=(1.1,1.1,1.1))      # low board with round holes between the posts of the fence
    save('halls/outer',q)
def board(): variant('approach/board_gate','approach/board_gate',{},bend=lambda P:np.where(((P[:,2]<1.72)&(np.abs(P[:,0])<.09))[:,None],P*A(1.75,1,1),P),tint={'wood_old':(.55,.58,.70),'wood_hinoki':(1.22,1.55,2.1),'approach':(1.12,1.3,1.6)})
def gate():
    up=dict(shu_new='q_shu',shu_mid='q_shu_low',hiwada='q_bark',hiwada_cut='q_cut',copper_green='q_patina',green='q_green',gold='q_gold',gate_cloth='q_cloth',plaster='q_plain',sumi_old='sumi_old'); inp=lambda P:np.zeros(len(P),bool)
    tn={'q_shu':paint_low,'q_shu_low':paint_low,'q_gold':lambda P,N,t:np.where(((P[:,2]>8.0)&(P[:,2]<9.1))[:,None],A(.60,.45,.24),A(*GOLD)),'q_plain':lambda P,N,t:np.where(inp(P)[:,None],t*.35,A(1.20,1.19,1.27))*np.where(((np.abs(P[:,0])>2.3)&(np.abs(P[:,0])<4.9)&(P[:,1]>-2.2)&(P[:,1]<.1)&(P[:,2]<3.3))[:,None],A(.98,.94,.95),1.),'q_green':lambda P,N,t:np.where(inp(P)[:,None],A(.55,.50,.70),(1+(t-1)*.3)*A(.95,1.10,1.10)*np.where((P[:,2]>5.5)[:,None],.55,1.)),'q_patina':(.72,.95,1.0),'copper_brown':(.90,1.05,1.40),'sumi':lambda P,N,t:np.where(inp(P)[:,None],t*A(1.3,1.4,1.7),t),'iron':(2.5,2.4,2.3),'q_bark':lambda P,N,t:t*np.where((P[:,2]<6.)[:,None],A(.58,.49,.42),A(.90,.72,.62))*(1+A(.38,.02,-.20)*np.clip((P[:,2]-11.9)/.8+.35*GN(P*1.3),0,1)[:,None]*(P[:,2]>8)[:,None]),'q_cut':(.90,.66,.60),'sumi_old':lambda P,N,t:np.where(((P[:,2]>12.35)|(np.abs(P[:,0])>7.6)&(P[:,2]>4.25))[:,None],t*A(1.7,1.35,1.35),t),'cloth_white':(1.05,1.04,1.03),'paper':(1.12,1.06,.72),
        'gate':lambda P,N,t:np.where((P[:,2]>3.18)[:,None],t*A(1.,1.,1.05),t*A(.88,.72,.42)),'q_cloth':(1.42,1.38,1.27)}
    q=variant('halls/gate','halls/gate',up,tn,guards,swap=[('sumi_old',lambda P:(np.abs(np.abs(P[:,0])-2.35)<.45)&(np.abs(P[:,1])>2.84)&(np.abs(P[:,1])<3.55)&(P[:,2]>2.4)&(P[:,2]<3.8),('q_shu_low',(1.15,2.1,2.9)))],size=dict(q_plain=(0,0),q_shu=(.1,.1),q_shu_low=(.1,.2)))
    ks=[q.names.index('q_patina'),q.names.index('iron')]
    for B in q.b.values():      # the side gutters with their stays sit a little higher and closer to the eave
        for i,(p,mt,ti) in enumerate(zip(B['pos'],B['mat'],B['tint'])):
            p=p.astype(float); g_=np.isin(mt[:,0],ks)&(np.abs(p[:,0])>7.55)&(np.abs(p[:,1])<3.9)&(p[:,2]>8.0)&(p[:,2]<8.9)
            if g_.any(): p[g_,0]-=np.sign(p[g_,0])*.17; p[g_,2]+=.14; ti=ti.copy(); ti[g_]*=.35; B['tint'][i]=ti
            B['pos'][i]=gate_z(p).astype('f4')
    save('halls/gate',q); variant('halls/gate_wing','halls/gate_wing',up,tn,gate_z,size=dict(q_plain=(0,0),q_shu=(.1,.1),q_shu_low=(.1,.2)))
def lantern():
    def post(P,N,t): k=np.clip(1-(P[:,2]-.5)/.9,0,1)[:,None]; e=np.clip((P[:,2]-1.9)/.3,0,1)[:,None]; return (1+(t-1)*.5)*(1+k*A(.04,.40,.65))*(1-e*A(.16,.50,.55))*g3(1+.04*GF(P))
    def f(P): Q=P.copy(); k=np.clip((P[:,2]-3.0)/.15,0,1); Q[:,0]*=1+.075*k; return Q
    for o_ in ('_off','_on'): variant('props/lantern_red'+o_,'props/lantern_red'+o_,dict(shu_mid='q_shu_rot',copper_green='q_patina',copper_brown='q_patina',gold='q_gold'),{'q_shu_rot':post,'q_gold':lambda P,N,t:np.where(((P[:,2]<2.28)&(np.hypot(P[:,0],P[:,1])>.30))[:,None],t*A(.13,.62,1.35),t*A(1.02,.80,.50)),'props':(.25,.27,.29) if o_=='_off' else (1,1,1),'q_patina':(1.25,1.3,1.35),'green':(1.3,1.45,1.8)},f,drop=('granite_smooth',))
if __name__=='__main__':
    for n,f in dict(gate=gate,outer=outer,lantern=lantern,board=board).items():
        if len(sys.argv)<2 or n in sys.argv[1:]: f()
