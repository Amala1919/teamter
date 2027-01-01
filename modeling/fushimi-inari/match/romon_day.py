"""What was there on one day only, for the picture `q_romon` -> geo/match/rm_*.npz and match/romon_day.json (names and places). The place itself is made by approach/front.py and halls/coat.py"""
import sys,os; HERE_=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.dirname(HERE_)+'/approach',HERE_]
from front import *
def printed(c,s):
    """one clear letter of the brush font as a flat shape, s metres high"""
    from halls.fittings import glyph; from skimage.measure import find_contours; a=np.pad(np.asarray(glyph(c,220,.94),float)/255,3); P=[g for g in (Polygon([((x-3)/220-.5,.5-(y-3)/220) for y,x in q]).buffer(0) for q in find_contours(a,.4)) if g.area>2e-4]; P.sort(key=lambda g:-g.area); G_=Polygon()
    for g in P: G_=G_.difference(g) if G_.contains(g.representative_point()) else G_.union(g)
    return affinity.scale(G_.buffer(.010),s,s,origin=(0,0)).simplify(.0006)
def street():
    """what people put there: cones with a striped bar, a notice with drawings, bamboo stand"""
    m=Mesh(); W_='paper'; 
    CONE=((-7.71,-13.57,.10),(-5.53,-13.70,-.08)); ZC=Z0-.010      # both stand on the rough strip before the kerb
    for x,y,t in CONE:
        M=place((x,y,ZC),t); M=M@np.array([[1,0,.02,0],[0,1,0,0],[0,0,1,0],[0,0,0,1.]])@np.diag([1,1,1.055,1]); lathe(m,[(.168,.030),(.150,.042),(.033,.70),(.030,.715),(.016,.732),(0,.735)],W_,M=M,n=28,tint=(1.10,1.13,1.18)); plate(m,rect(-.185,-.185,.185,.185).buffer(.01),.014,W_,.004,2,M@move(0,0,.020),tint=(1.05,1.08,1.12)); plate(m,rect(-.205,-.205,.205,.205),.024,'sumi_old',.003,1,M@move(0,0,0),tint=(.7,.7,.7))
        for i,c in enumerate('伏見稲荷大社'):      # lettering of the place, in red, down the front
            from halls.fittings import letters_gilt; z=.545-i*.078; r=.150-(z-.03)*(.117/.67); g=printed(c,.076); q=Mesh(); plate(q,g,.0012,'cloth_red',0,1,frame((0,-r-.001,z),(1,0,0),unit(A(0,.172,.98)),unit(A(0,-.98,.172))),back=False,tint=(1.0,2.2,2.6)); m.join(q,M)
    a,b=[A(x,y-.045,ZC+.655) for x,y,_ in CONE]; a=a+(a-b)*.9; n=22; L=b-a
    for i in range(n): p,q=a+L*i/n,a+L*(i+1)/n; s=lambda t:A(0,0,-.012*math.sin(math.pi*t)); tube(m,[p+s(i/n),q+s((i+1)/n)],.0155,W_ if i%2 else 'cloth_red',12,ends=False,tint=(1.1,1.12,1.15) if i%2 else (1.2,1.3,1.3))
    # notice: how to use the basin, all invented (sheet `notice` of halls/gate_sheet.py)
    from halls.fittings import sheet; c=on(43.5,667,1,-12.45); F=frame((c[0]-.475,-12.45,c[2]-.25),(1,0,.012),(0,0,1),(0,-1,0)); plate(m,rect(-.478,-.008,.478,.528),.012,W_,.002,1,F@move(0,0,-.014),tint=(.40,.43,.49)); X,Z=np.meshgrid((-.475,.475),(0,.52)); sheet(m,'notice','notice',np.stack([X,0*X,Z],-1),M=F@np.linalg.inv(frame((0,0,0),(1,0,0),(0,0,1),(0,-1,0))),tint=(.52,.52,.53))
    for x in (-9.3,-8.45): tube(m,[(x,-12.40,-2.3),(x,-12.40,-.9)],.02,'sumi_old',10,tint=(4,4,4.2))
    for p,q,r in (((-8.50,-13.0,-2.3),(-8.46,-13.0,-1.03),.032),((-8.75,-12.98,-1.24),(-8.28,-13.02,-1.20),.030),((-8.60,-13.06,-1.10),(-8.33,-12.96,-1.06),.026)): tube(m,[A(*p)+(A(*q)-A(*p))*t for t in (0,.3,.31,.32,.66,.67,.68,1)],[r,r,r*1.15,r,r,r*1.15,r,r],'bamboo',14,tint=(2.1,1.35,1.0))
    return m
def papers():
    """small signs and papers: two plates at the posts of the passage, a wooden board behind the hedge, four paper zigzags"""
    m=Mesh(); R=RNG(17)
    for u in (561,720):
        c=on(u,609,1,-3.05); M=frame(c,(1,0,0),(0,0,1),(0,-1,0)); plate(m,rect(-.05,-.15,.05,.12),.02,'paper',.004,1,M,tint=(1.1,1.1,1.1)); plate(m,rect(-.030,-.115,.030,.09),.022,'cloth_red',.002,1,M,back=False,tint=(1.3,2.,2.)); plate(m,rect(-.008,-.09,.008,.07),.024,'paper',0,1,M,back=False)
    c=on(213,598,1,-7.15); M=frame(c,(1,0,0),(0,0,1),(0,-1,0)); plate(m,Polygon([(-.14,-.30),(.14,-.30),(.14,.20),(0,.27),(-.14,.20)]),.025,'wood_hinoki',.004,1,M,tint=(.95,.80,.52)); plate(m,Point(0,-.14).buffer(.085).difference(Point(0,-.14).buffer(.062)),.028,'sumi',0,1,M,back=False); plate(m,affinity.rotate(rect(-.07,-.15,.07,-.13),40),.028,'sumi',0,1,M,back=False); plate(m,rect(-.018,-.02,.018,.18),.028,'sumi_old',0,1,M,back=False,tint=(2,2,2))
    for u in (587,622,660,696):
        c=on(u,537.5,1,12.9); t=np.linspace(0,1,25)
        for q_ in (1,-1): tube(m,np.c_[c[0]+q_*.066*np.cos(np.pi*3*t),np.full(25,c[1]+.02*q_),c[2]-.43*t],.019,'paper',6,tint=(1.1,1.1,1.12))      # paper strips folded across each other
    for _ in range(26):      # crumbs and bits of leaf on the swept stone
        x,y=R.uniform(-6.5,6.5),R.uniform(-17.5,-13.7); r=R.uniform(.006,.016); a=R.uniform(0,6.28); m.add('solid',[(x+r*k_*math.cos(a+t),y+r*math.sin(a+t),Z0+.004+.004*(t>2)) for t,k_ in ((0,1.6),(1.6,.6),(3.1,1.5),(4.6,.5))],[(0,1,2),(0,2,3)],[(0,0),(.01,0),(.01,.01),(0,.01)],'wood_dark',nrm=(0,0,1),tint=(1.,.8,.6) if _%3 else (2.5,1.8,.9))
    for u,wd,hg,sh,tn in ((609,.050,.215,0,.95),(616.5,.016,.17,3,.55),(623,.014,.225,-2,.85),(631,.046,.21,0,.9),(640,.052,.22,1,1.),(648.5,.018,.20,-1,.8),(655.5,.030,.13,4,.45),(663.5,.048,.225,0,.95)):      # paper rings on strings, each turned another way
        c=on(u,574+sh,1,15.3+R.uniform(-.2,.2)); tube(m,[c+A(wd*math.sin(t),0,hg*math.cos(t)) for t in np.linspace(0,2*np.pi,20)],.023,'paper',6,tint=(tn,tn,tn*.98),ends=False)
    for u in (605.5,612.5,620,627,635.5,644.5,652,659.5,667.5,674): a_,b_=on(u,567.5,1,15.55),on(u+R.normal(0,.3),592,1,15.55); tube(m,[a_,b_],R.uniform(.018,.040),'wood_dark',6,tint=A(.55,.40,.35)*R.uniform(.5,1.1),ends=False)      # dark uprights of the hall behind
    for _ in range(26): u=R.uniform(604,678); v=R.uniform(596,611); c=on(u,v,1,14.6+R.uniform(-.4,.4)); w_,h_=R.uniform(.05,.20),R.uniform(.05,.22); k=R.random(); rbox(m,(c[0]-w_/2,c[1],c[2]-h_),(c[0]+w_/2,c[1]+.15,c[2]),'paper' if k<.3 else 'q_gold' if k<.45 else 'wood_dark' if k<.8 else 'q_shu',.008,.3,(0,0,0),skip='zY',tint=tuple(A(1,1,1)*R.uniform(.25,.8)))      # things on the tables
    for u in (588,695): c=on(u,584,1,13.6); rbox(m,(c[0]-.16,13.5,c[2]-.9),(c[0]+.16,13.8,c[2]+.05),'q_shu',.01,.3,(0,0,0),skip='z'); rbox(m,(c[0]-.24,13.45,c[2]+.05),(c[0]+.24,13.85,c[2]+.10),'q_shu',.01,.3,(0,0,0),skip='z',tint=(1.2,2.4,3.))
    for u0,u1 in ((571,601),(603,629),(661,684),(686,714)):
        a_,b_=on(u0,617.5,1,13.45),on(u1,606,1,13.45); w_,h_=b_[0]-a_[0],b_[2]-a_[2]; n_=max(2,int(round(w_/.155))); plate(m,rect(0,0,w_,h_).difference(unary_union([Point((i_+.5)*w_/n_,h_*.55).buffer(.045,8) for i_ in range(n_)])),.03,'q_shu',.004,1,frame(a_,(1,0,0),(0,0,1),(0,-1,0)),tint=(1.1,1.1,1.1))
    a_,b_=on(631,607,1,12.9),on(657,600,1,12.9); rbox(m,(a_[0],12.9,a_[2]),(b_[0],13.3,b_[2]),'plaster',.02,.3,(0,0,0),skip='z',tint=(.8,.8,.8))
    return m
def bib(jewel):
    """the cloth of 2020: wide, bleached to salmon, sewn together round the whole neck"""
    sys.path.insert(0,HERE+'/props'); import gate_key as GK,fox_gate as FG,fox as FX
    o=GK.JEWEL if jewel else {}; P,_=FG.bib2(o,half=(-2.15,2.35),drop=.262,nu=220,flare=((-2.2,.110),(-1.3,.108),(-.8,.096),(0.,.086),(.8,.080),(1.5,.092),(2.4,.110)),gather=.004); m=Mesh(); P=P[:,::-1]*A(-1,1,1) if jewel else P; c=Mesh(); FX.cloth(c,P,'cloth_white',.0030,.62,.28,tint=(1,1,1),hem=(.04,(.93,.90,.90))); w,w2,w3=Wave(90+jewel,.10,.40),Wave(92,.02,.08),Wave(93,.05,.2)
    def sun(b,P_,t): z=(P_[:,2]-P[...,2].min())/np.ptp(P[...,2]); soot=np.clip(w3(P_*A(1.6,1.6,.25)+jewel)-1.05,0,1)[:,None]; a=np.clip(.45+.30*w(P_)+.25*z,0,1)[:,None]; return t*(A(.78,.125,.125)*(1-a)+A(.88,.235,.230)*a)*(1+.05*w2(P_*A(1,1,.4)))[:,None]*(1-.55*soot)*1.18
    recolor(c,sun); s=(-5.42,-6.071,2.028) if not jewel else (5.21,-6.071,2.064); m.join(c,move(*s)@turn('z',90 if not jewel else -90)@np.diag([1.24,1.24,1.24,1.])@move(0,0,GK.ZT)); return m
AGE=[dict(geo='props/fox_bronze',hide=['cloth_red','cloth_white','props'],paint=dict(gate_bronze=[1.85,1.70,1.65])),dict(geo='props/pedestal_gate_top',paint=dict(gate_granite=[1.28,1.27,1.26]))]      # before the foxes were painted anew in 2023: paler, bluer, bib faded; stone dry and bright
DAY=dict(rm_street=street,rm_papers=papers,rm_bib_l=lambda:bib(0),rm_bib_r=lambda:bib(1))
if __name__=='__main__':
    for n,f in DAY.items():
        if len(sys.argv)<2 or n in sys.argv[1:]: keep('match/'+n,f())
    json.dump([dict(geo='match/'+n,m=G[:3].round(6).ravel().tolist()) for n in DAY]+AGE,open(HERE+'/match/romon_day.json','w'),indent=0)
