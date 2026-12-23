from build2 import *
import asm
from lib import _c
def headlamp():
    setmode('front'); us=np.linspace(-215,235,16); vs=np.linspace(-190,190,15); 
    P=HL; x0,y0,x1,y1=P.bounds; us=np.linspace(x0-10,x1+10,17); vs=np.linspace(y0-10,y1+10,15); R=HV.cast(us,vs)
    big_=Point(*fXZ((968,300))).buffer(74,quad_segs=24); sm=Point(*fXZ((985.3,310.3))).buffer(30,quad_segs=16)
    part('headlamp_cover','ヘッドランプ','#7f868c',skin(R,t=6)+HV.cutter(P.buffer(-2),True)+cutm(FRONT,[big_,sm],900,'openings for the two lamps'),'PC',INJ)
    part('headlamp_ring','ヘッドランプ縁',TRIM,skin(crop(R,'xz',big_),t=6,d=8)+out(FRONT,big_.buffer(9)),ABS,INJ)
    part('headlamp_lens','ヘッドランプ主灯','#e6d98f',skin(crop(R,'xz',big_),t=5,d=1)+out(FRONT,big_.buffer(-14)),'PC',INJ)
    part('headlamp_small','ヘッドランプ補助灯','#e6d98f',skin(crop(R,'xz',sm),t=5,d=1)+out(FRONT,sm.buffer(-3)),'PC',INJ)
def taillamp():
    setmode('rear'); P=TL; x0,y0,x1,y1=P.bounds; R=TV.cast(np.linspace(x0-10,x1+10,17),np.linspace(y0-10,y1+10,17))
    wh=poly(rXZ(np.r_[[(947,552.3)],crom([(947,552.3),(949,546.5),(955,541),(966,539),(977,541),(983,546.5),(985,552.3)],8)[1:]])); br=poly(rXZ([(958,554),(974,554),(974,571),(957,571)]))
    part('tail_lamp','テールランプ','#a3232b',skin(R,t=7)+TV.cutter(P.buffer(-2),True)+cutm(REAR,[wh,br],900,'openings for the inner lenses'),'PMMA',INJ)
    part('tail_lamp_lens','テールランプ白レンズ','#e9e4dc',skin(crop(R,'xz',wh),t=6,d=1)+out(REAR,wh.buffer(-1)),'PMMA',INJ)
    part('tail_lamp_bright','テールランプ赤レンズ','#e0262c',skin(crop(R,'xz',br),t=6,d=1)+out(REAR,br.buffer(-1)),'PMMA',INJ)
AX='  // the wheel turns about this line\n  frame axle = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])\n'
def wheels():
    for n,t,xi in (('front_tire','フロントタイヤ',635),('rear_tire','リアタイヤ',629)):
        pts=[(xi+6,249),(xi,262),(xi-3,280),(xi,300),(xi+10,317),(xi+28,326),(xi+60,328),(866,328),(902,326),(922,317),(932,300),(936,280),(933,262),(925,249)]
        b='  // tyre section turned about the axle\n  sketch section on xz { outline = %s }\n  tire = revolve(section, axis: x)\n'%path(poly(dense(np.array(pts,float),[i in(0,13) for i in range(14)],True,8)),.4)
        b+='  // two shallow side lines, as drawn\n  sketch lines on yz(940) { rings = circle(d: 604) - circle(d: 598) + circle(d: 524) - circle(d: 519) }\n  side_lines = cut(lines, depth: 14)\n'+AX
        part(n,t,'#5b5e61',b,'"Rubber" (density: 1150 kg/m3)','made by "rubber molding"')
    pr=[(642,248),(642,238),(662,229),(868,222),(872,212),(846,72),(846,0),(868,0),(868,66),(874,72),(892,204),(897,214),(903,226),(912,236),(918,241),(918,248)]
    from shapely.geometry import Polygon as Pg
    r1,r2=88,204; W=[]
    sec=Point(0,0).buffer(r2,quad_segs=48).difference(Point(0,0).buffer(r1,quad_segs=32))
    sp=unary_union([rotate(B(0,-27,400,27),a,origin=(0,0)) for a in (30,90,150,210,270,330)]); 
    for q in sec.difference(sp).geoms: q=big(q.buffer(-13).buffer(13,quad_segs=10)); W.append(q)
    b='  // rim and six-spoke disc turned about the axle\n  sketch section on xz { outline = polygon([%s]) }\n  rim = revolve(section, axis: x)\n'%', '.join('[%g, %g]'%q for q in pr)
    b+='  // openings between the spokes\n  sketch windows on yz(930) { openings = %s }\n  spokes = cut(windows, depth: 110)\n'%(' + '.join(path(p,.5) for p in W))
    b+='  // hub ring\n  sketch ring on yz(866) { ring = circle(d: 134) - circle(d: 72) }\n  hub_ring = extrude(ring, 12)\n'+AX
    part('rim','ホイール',RIMC,b,'"6061 aluminum"','made by forge then machine')
    b='  // single centre nut\n  sketch hexagon on yz(868.5) { nut = polygon([%s]) }\n  nut = extrude(hexagon, 20)\n  sketch bore_plan on yz(900) { bore = circle(d: 30) }\n  bore = cut(bore_plan, depth: 14)\n'%', '.join('[%.2f, %.2f]'%(33.5*np.cos(a),33.5*np.sin(a)) for a in np.arange(6)*np.pi/3)+AX
    part('center_nut','センターナット','#8a5638',b,'"6061 aluminum"','made by turn then coat')
    b='  // disc and bell behind the spokes\n  sketch section on xz { outline = polygon([[700, 0], [700, 62], [770, 62], [770, 80], [776, 172], [808, 172], [808, 84], [838, 76], [838, 0]]) }\n  disc = revolve(section, axis: x)\n'
    part('brake','ブレーキディスク','#7d7468',b,'"Cast iron" (density: 7200 kg/m3)','made by cast then turn')
def wingsurf(X,u):
    a=np.abs(X); LE=interp([0,272,627,842,900],[1642,1626,1589,1556,1545])(a); TE=interp([0,390,686,842,900],[1921,1885,1824,1764,1740])(a); y=LE+(TE-LE)*u
    top=interp([0,.08,.2,.35,.5,.7,.85,1],[1036,1047,1053,1057,1062,1075,1088,1104])(u); bot=interp([0,.08,.2,.35,.5,.7,.85,1],[1031,1012,998,991,995,1019,1052,1097])(u)
    return y,top,bot+ (a/842)**2*20*np.clip(1-np.abs(2*u-.75),0,1)
def wing():
    X=np.linspace(-839.5,839.5,21); U=np.array([0,.06,.14,.24,.35,.47,.6,.72,.84,.93,1]); Xg,Ug=np.meshgrid(X,U); y,t,b_=wingsurf(Xg,Ug); T=np.stack([Xg,y,t],-1)[::-1]; Bt=np.stack([Xg,y,b_],-1)[::-1]
    def slant(a0,a1,s): return Polygon([(s*(a0-40),1500),(s*(a1-40),1500),(s*(a1+110),1960),(s*(a0+110),1960)])
    redz=unary_union([slant(a,b,s) for s in (1,-1) for a,b in ((22,120),(255,370),(488,600),(712,812))])
    full=B(-900,1505,900,1955); base='  // upside-down wing section, swept as in the top view\n  blade = skin(%s, back: %s)\n'%(grid(T),grid(Bt))
    def multi(ps): _c[0]+=1; return '  // stripes\n  sketch stripes_%d on xy(1400) { areas = %s }\n  stripes = cut(stripes_%d, outside: true)\n'%(_c[0],' + '.join(polytxt(p) for p in ps),_c[0])
    part('wing_red','リアウイング 赤',RED,base+multi([q.buffer(-.3,join_style='mitre') for q in redz.geoms]))
    part('wing_white','リアウイング 白',WHITE,base+multi([q.buffer(-.3,join_style='mitre') for q in full.difference(redz).geoms]))
    x=np.linspace(-839.5,839.5,29); y,t,b_=wingsurf(x,1.+0*x); r=lambda dy: np.stack([np.stack([x,y+dy,0*x+1109],-1),np.stack([x,y+dy,0*x+1091],-1)])[:,::-1]
    part('wing_flap','リアウイング後縁',PURPLE,'  // upright strip along the trailing edge\n  strip = skin(%s, back: %s)\n'%(grid(r(5.5)),grid(r(.6))))
    e=poly(sYZ(np.array([(739.3,477.5),(742,475),(784,471.2),(787.3,474.5),(787,490),(785.5,503),(782,521),(779.5,524.6),(752,517.5),(744.5,513.5),(741.8,507)]))).buffer(-8).buffer(8)
    part('wing_end','ウイング翼端板',GREEN,'  // plate at the end of the wing\n  sketch plate_plan on yz(840.5) { outline = %s }\n  plate = extrude(plate_plan, 11)\n'%path(e,.5))
    # stay: foot follows the deck, top follows the underside of the wing
    ys=np.linspace(1648,1806,8); yy,_,bb=wingsurf(np.full(200,285.),np.linspace(0,1,200)); zt=np.interp(ys,yy,bb)-1.; setmode('rear'); yb=np.linspace(1532,1722,8); zb=on_top(np.full(8,285.),yb)[:,2]+1.
    p=[(a,b) for a,b in zip(yb,zb)]+[(a,b) for a,b in zip(ys[::-1],zt[::-1])]
    part('wing_stay','ウイングステー',DARK,'  // upright between deck and wing\n  sketch stay_plan on yz(277) { outline = polygon([%s]) }\n  stay = extrude(stay_plan, 16)\n'%', '.join(fmt(q) for q in p),'"6061 aluminum"','made by waterjet then coat')
def superell(y,z,a,b,n=3.2,k=25):
    t=np.linspace(0,2*np.pi,k); c,s=np.cos(t),np.sin(t); return np.stack([y+a*np.sign(c)*np.abs(c)**(2/n),z+b*np.sign(s)*np.abs(s)**(2/n)],-1)
def mirror():
    S=[]
    for x,k in ((736,.55),(738.5,.75),(745,.9),(757,.985),(780,1.),(815,1.),(850,.99),(872,.95),(886,.86),(894,.7),(897,.48)):
        q=superell(-381+(x-815)*.12,825,57*k,42*k); q[-1]=q[0]; S.append(np.c_[np.full(len(q),x),q])
    back=lambda x:-381+(x-815)*.12+57
    b='  // housing traced from the side and front views\n  housing = sew([%s])\n'%grid(S)
    pk=rect_=B(752,794,880,856).buffer(-20).buffer(20); b+='  // room for the glass\n'+frame3('glass_side',(815,-300,0),(0,1,0),(-1,0,0))+'  sketch pocket_plan on glass_side { outline = %s }\n  pocket = cut(pocket_plan, depth: 28)\n'%path(translate(sc_(pk,-1,1,origin=(0,0)),815,0))
    part('mirror_housing','ドアミラー',DARK,b,made='made by layup')
    part('mirror_glass','ミラー','#aebac2','  // flat mirror just inside the housing\n  sketch glass_plan on xz(327.5) { outline = %s }\n  glass = extrude(glass_plan, 3, down: true)\n'%path(pk.buffer(-2)),'"Glass" (density: 2500 kg/m3)','made by "float glass"')
    setmode('door'); p=on_side(-391.,722.); n=normal(p[None])[0]; q=p+n*2.
    b='  // stalk from the door to the housing\n  stalk = tube(along: [[%.1f, %.1f, %.1f], [%.1f, %.1f, %.1f], [790, -388, 770], [790, -386, 781.5]], d: 13, bend: 9)\n'%(*(q+n*4),*(q+n*22))
    b+=frame3('foot_place',q,n,(0,1,0))+'  sketch foot_plan on foot_place { outline = ellipse(52, 26) }\n  foot = extrude(foot_plan, 6)\n'
    part('mirror_arm','ドアミラーステー',DARK,b,'"6061 aluminum"','made by "tube bending" then coat')
def small():
    # antenna
    setmode('cabin'); p=on_top(0.,246.); z=p[2]
    b='  // foot on the roof\n  sketch foot on xy(%.1f) { outline = circle(d: 34, center: [0, 246]) }\n  sketch neck on xy(%.1f) { outline = circle(d: 12, center: [0, 249]) }\n  base = loft([foot, neck])\n  mast = tube(along: [[0, 249, %.1f], [0, 270, 1371]], d: 6)\n'%(z+3,z+34,z+28)
    part('antenna','アンテナ',TRIM,b,ABS,INJ)
    # wiper; it lies on the car's left half in the top view
    T=lambda s,n: resamp(np.stack([(crom(np.array(s,float),10)[:,1]-236)*5.915,(crom(np.array(s,float),10)[:,0]-454)*5.28],-1),n)
    bl=T([(294,264),(303,284),(314,308),(326.5,333)],9); ar=T([(263.5,226.5),(278,248),(293,270),(309,293)],9); S=on_top(np.abs(bl[:,0]),bl[:,1]); S[:,0]=bl[:,0]; n=normal(S); n[:,0]*=np.sign(S[:,0]); B0=S+n*8
    setmode('cabin'); A=on_top(np.abs(ar[:,0]),ar[:,1]); setmode('front'); A2=on_top(np.abs(ar[:,0]),ar[:,1]); A[:,2]=np.fmax(np.nan_to_num(A[:,2]),A2[:,2]); A[:,0]=ar[:,0]; A[:,2]+=np.interp(np.linspace(0,1,9),[0,.3,.7,1],[16,34,34,22])
    for _ in range(3): A[1:-1]=(A[:-2]+2*A[1:-1]+A[2:])/4
    tb=lambda P,d,n: '  %s = tube(along: spline([%s]), d: %g)\n'%(n,', '.join('[%.1f, %.1f, %.1f]'%tuple(q) for q in P),d)
    m=np.argmin(np.linalg.norm(B0-A[-1],axis=1)); 
    b='  // rubber blade\n'+tb(B0,9,'blade')+'  // arm\n'+tb(A,11,'arm')+'  // holder between arm and blade\n  holder = tube(along: [[%.1f, %.1f, %.1f], [%.1f, %.1f, %.1f]], d: 12)\n'%(*A[-1],*(B0[m]-[0,0,-1]))
    c=A[0]; b+='  // pivot\n  sketch pivot_plan on xy(%.1f) { outline = circle(d: 30, center: [%.1f, %.1f]) }\n  pivot = extrude(pivot_plan, %.1f)\n'%(A2[0,2]-2.5,c[0],c[1],c[2]+9-A2[0,2]+2.5)
    part('wiper','ワイパー',TRIM,b,'"1018 steel"','made by stamp then coat')
def under():
    b='  // flat floor, narrow beside the wheels\n  sketch floor_plan on xy(60) { outline = polygon([[-835, -716], [-905, -716], [-905, -860], [-590, -860], [-590, -1560], [-740, -1590], [-740, -1720], [740, -1720], [740, -1590], [590, -1560], [590, -860], [905, -860], [905, -716], [835, -716], [835, 810], [590, 810], [590, 1455], [-590, 1455], [-590, 810], [-835, 810]]) }\n  floor = extrude(floor_plan, 10)\n'
    part('underbody','床下パネル',LIN,b,made='made by layup')
    b='  // ramp that rises to the tail\n  sketch ramp_plan on yz(-600) { outline = polygon([[1458, 74], [1890, 214], [1890, 222], [1458, 82]]) }\n  ramp = extrude(ramp_plan, 1200)\n'
    for k,px in enumerate((1002.5,1029,1137,1163.5)):
        x=-(px-1083)*5.376; b+='  sketch fin_%d_plan on yz(%.1f) { outline = polygon([[1500, 91], [1885, 216], [1912, 224], [1916, 62], [1880, 57], [1580, 72]]) }\n  fin_%d = extrude(fin_%d_plan, 9)\n'%(k+1,x-4.5,k+1,k+1)
    part('diffuser','ディフューザー',DARK,b,made='made by layup')
    p=poly(sYZ([(728,655.2),(819,655.2),(819,624.6),(810.5,624.6),(810.5,622.5),(757.5,622.5),(750,634)])); part('diffuser_end','ディフューザー側板',DARK,'  // upright at the outer end of the diffuser\n  sketch plate_plan on yz(604) { outline = %s }\n  plate = extrude(plate_plan, 10)\n'%path(p,.5),made='made by layup')
    b='  // plate round the two tail pipes\n  sketch plate_plan on xz(-1874) { outline = %s - circle(d: 84, center: [51, 343]) - circle(d: 84, center: [-51, 343]) }\n  plate = extrude(plate_plan, 6, down: true)\n'%path(B(-129,280,129,412).buffer(-34).buffer(34))
    b+=''.join('  pipe_%d = tube(along: [[%d, 1841, 343], [%d, 1937, 343]], d: 80, wall: 4)\n'%(i+1,x,x) for i,x in enumerate((51,-51)))+'  // straps between pipes and plate\n  sketch strap_plan on xz(-1876) { straps = rect(8, 12, center: [51, 386]) + rect(8, 12, center: [-51, 386]) + rect(24, 8, center: [0, 343]) }\n  straps = extrude(strap_plan, 3, down: true)\n'
    part('exhaust','マフラー出口','#9a948a',b,'"304 stainless"','made by "tube bending" then weld')
LINB=dict(made='made by layup')
def liners():
    setmode('front'); xs=np.linspace(0,1,9); ys=ctr(-1760,-690,60); part('front_liner','内側カバー前',LIN,skin(symm(taper(xs,ys,interp([-1760,-1650,-1500,-1300,-690],[420,520,560,560,560]))),t=3,d=48),**LINB)
    zs=np.linspace(150,560,12); part('nose_liner','内側カバー前面',LIN,skin(wrap_z(zs,True,-1640,16),t=3,d=62),**LINB)
    setmode('door'); R=explicit(np.linspace(-800,330,15),lambda y:(float(np.interp(y,[-800,-745,-719],[690,690,float(zbelt(-719))-4])) if y<-719 else float(zbelt(y))-4,150),12); part('side_liner','内側カバー側面',LIN,skin(R,t=3,d=22),**LINB)
    setmode('cabin'); ys=np.linspace(-590,845,17); zb=np.where(ys>-50,BELT(ys),sYZ(np.stack([0*ys,np.interp(ys,[-735,-575,-285,-50],[541.2,538.9,536.6,535.2])],-1))[:,1]); xb=on_side(ys,zb+6)[:,0]-np.interp(ys,[-590,-400],[22,16])
    part('belt_liner','内側カバー窓下',LIN,'  // dark strip behind the joint between the cabin and the lower body\n  strip = skin(%s, thick: 3)\n'%grid(np.stack([np.stack([xb,ys,zb+16],-1),np.stack([xb,ys,zb+7],-1),np.stack([xb,ys,zb-np.interp(ys,[300,420],[12,1])],-1)])),**LINB)
    setmode('rear'); R=fan_y(np.linspace(360,1520,15),lambda y:float(np.interp(y,[360,850,900,1035,1050,1130],[650,650,420,420,485,485])),170,14,560); R=R-normal(R)*np.interp(R[...,1],[700,880,1040,1130],[30,44,44,30])[...,None]; part('quarter_liner','内側カバー後部側面',LIN,skin(R,t=3,d=0)+cut(SIDE,ARCHR.buffer(14),note='clear of the wheel arch')+cut(SIDE,Polygon([(1500,0),(1900,0),(1900,300),(1500,300)]),note='clear of the tail'),**LINB)
    part('rear_liner','内側カバー後部',LIN,skin(symm(taper(np.linspace(0,1,9),ctr(1040,1600,60),interp([1040,1085,1125,1600],[400,405,470,470]))),t=3,d=40),**LINB)
    A=lambda k: np.array([[[x,1905-1.9e-4*x*x-2.2e-10*x**4-max(0,z-470)*.62-k,z] for x in np.linspace(690,-690,15)] for z in np.linspace(715,290,10)]); part('tail_liner','内側カバー後面',LIN,'  // plain dark lining behind the rear mesh\n  panel = skin(%s, back: %s)\n'%(grid(A(84)),grid(A(87))),**LINB)
    setmode('cabin'); part('cabin_liner','内側カバー室内',LIN,skin(symm(taper(np.linspace(0,1,8),ctr(-800,1050,103),interp([-800,-600,0,500,800,930,1050],[540,600,610,600,575,520,430]))),t=3,d=24),**LINB)
    for nm,ti,A_,cy,xi in (('front_wheel_well','ホイールハウス前',ARCHF,-1225,588),('rear_wheel_well','ホイールハウス後',ARCHR,1225,617)):
        zc=100 if 'front' in nm else 95; h=B(-3000,zc,3000,2000); o=big(A_.buffer(4).intersection(h)); i_=big(A_.buffer(1.4).intersection(B(-3000,0,3000,2000)))
        b='  // tunnel just behind the edge of the wheel arch\n  sketch outer on yz(%d) { outline = %s }\n  block = extrude(outer, %d)\n  // space for the wheel\n  sketch inner on yz(990) { outline = %s }\n  space = cut(inner, depth: %d)\n'%(xi,path(o,.5),880-xi,path(i_,.5),990-xi-3)
        b+='  // hole for the hub\n  sketch hub on yz(560) { outline = circle(d: 200, center: [%d, 328]) }\n  hub_hole = cut(hub, depth: 60)\n'%cy
        b=b.replace("hub on yz(560)","hub on yz(%d)"%(xi+20)); part(nm,ti,LIN,b,**LINB)
def digits(fr,h): return '  sketch digits on %s { digits = text("101", height: %g, font: bold, italic: true, at: [0, 0], align: center) }\n'%(fr,h)
def decals():
    # side number panel, right way round on both sides
    setmode('rear'); R=fan_y(np.linspace(495,820,9),lambda y:860,140,10,340,a0=60); R=R[:, :]
    bands=[('red',RED,578.3,597.2),('yellow',YELLOW,597.4,624.3),('white','#f7f5f0',624.5,642.2)]; full=poly(sYZ([(551,578.3),(606.5,578.3),(605.5,642.2),(550.3,642.2)])).buffer(-14).buffer(14)
    for s,sd in ((1,'left'),(-1,'right')):
        Q=R*[s,1,1]; pl=SIDE if s>0 else None; c=sYZ((578.4,611.2))
        F='' if s>0 else '  // seen from the other side\n  frame far_side = place(origin: [-1000, 0, 0], z: [-1, 0, 0], x: [0, -1, 0])\n'; plane='yz(1000)' if s>0 else 'far_side'; mp=(lambda p:p) if s>0 else (lambda p: sc_(p,-1,1,origin=(0,0)))
        film=lambda o,t: skin(Q,t=t,d=-o-t)
        for n,col,a,b in bands:
            za,zb=sYZ((0,b))[1],sYZ((0,a))[1]; p=big(full.intersection(B(400,za,900,zb))); part('side_number_%s_%s'%(n,sd),'側面ゼッケン %s'%{'red':'赤','yellow':'黄','white':'白'}[n],col,F+film(1.4,1.2)+out(plane,mp(p),.3),'PVC','made by cut')
        fr=frame3('digit_place',(1000*s,c[0],c[1]-66),(s,0,0),(0,s,0)); part('side_number_digits_%s'%sd,'側面ゼッケン 101','#565a5e',film(2.9,1.2)+fr+digits('digit_place',132)+'  numbers = cut(digits, outside: true)\n','PVC','made by cut')
    # number panel on the right front fender, read from the front
    setmode('front'); xs=np.array([-912,-900,-880,-850,-800,-740,-680,-620,-560,-500,-470.]); ys=ctr(-1480,-990,40); G=on_top(-xs[None],ys[:,None]); G=fill(G[::-1]); G[...,0]*=-1; 
    t=lambda l: poly(np.stack([(np.array(l,float)[:,1]-236)*5.915,(np.array(l,float)[:,0]-454)*5.28],-1)).intersection(B(-906,-2000,0,0))
    for n,col,l in (('white','#f7f5f0',[(197,78.5),(213.5,80.5),(193.5,133.5),(178.5,124)]),('yellow',YELLOW,[(214,80.5),(244.5,93),(225,147),(194,133.8)]),('red',RED,[(245,93),(261.5,100),(243,150.5),(225.5,147.3)])):
        part('hood_number_%s'%n,'フェンダーゼッケン %s'%{'red':'赤','yellow':'黄','white':'白'}[n],col,skin(G,t=2,d=-3)+out(TOP,big(t(l)).buffer(-.3),.3),'PVC','made by cut')
    c=np.array([(116-236)*5.915,(217-454)*5.28]); a=np.radians(-19.5); x=np.array([np.cos(a),np.sin(a),0]); u=np.array([-np.sin(a),np.cos(a),0]); o=np.r_[c,1400]-u*62
    part('hood_number_digits','フェンダーゼッケン 101','#565a5e',skin(G,t=1.2,d=-4.4)+frame3('digit_place',o,(0,0,1),x)+digits('digit_place',124)+'  numbers = cut(digits, outside: true)\n','PVC','made by cut')
    setmode('rear'); R=crop(rear_rows()[1],'xz',PLATE101,2)
    part('rear_number','後部ゼッケン 黄',YELLOW,skin(R,t=1.2,d=-2)+out(REAR,PLATE101,.3),'PVC','made by cut')
    c=rXZ((1013.5,583.3)); part('rear_number_digits','後部ゼッケン 101','#565a5e',skin(R,t=1.2,d=-3.6)+frame3('digit_place',(c[0],2100,c[1]),(0,1,0),(-1,0,0))+digits('digit_place',82)+'  numbers = cut(digits, outside: true)\n','PVC','made by cut')
if __name__=='__main__':
    for n in sys.argv[1:] or ['headlamp','taillamp','wheels','wing','mirror','small','under','liners','decals']: globals()[n]()
    print(*DONE)
