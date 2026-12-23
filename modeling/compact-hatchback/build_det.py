from build_main import *
ID=lambda a:np.asarray(a,float)
def ident(s,closed=True): return poly(tr(ID,s,closed))
def xzout(n,shape): return cutout(n,'xz',shape)
def rects(l): return unary_union([Polygon([(a,b),(c,b),(c,d),(a,d)]) for a,b,c,d in l])
FX=lambda px:(px-637.5)*1.68
FZz=lambda py:(1022-py)*1.68
INJP='made by injection_mold'
def windows(region,bars,minarea=220):
    g=region.difference(bars); return [big(big(w.buffer(-1.5)).buffer(1.5)) for w in (g.geoms if hasattr(g,'geoms') else [g]) if w.buffer(-3).area>minarea]
def bar(pts,w):
    return LineString([(FX(a),FZz(b)) for a,b in pts]).buffer(w/2,cap_style='square')
def grille():
    G=off(sym(GRILLE),-1.5); zs=np.linspace(612,790,9)
    R=plan_patch(True,zs,-1560,18,d=9)
    B=[bar([(300,y),(980,y)],w) for y,w in ((568,20),(590,7),(612,7),(633,7),(650,8))]
    for a,b in (((408,572),(468,652)),((475,572),(530,640)),((540,572),(596,640)),((735,572),(679,640)),((800,572),(745,640)),((867,572),(807,652))): B.append(bar([a,b],9))
    B+= [Polygon([(FX(531),FZz(609)),(FX(601),FZz(609)),(FX(601),FZz(652)),(FX(531),FZz(652))]),Polygon([(FX(608),FZz(570)),(FX(667),FZz(570)),(FX(652),FZz(652)),(FX(623),FZz(652))])]
    W=windows(off(G,-5),unary_union(B),60)
    b=skin(R,t=14)+'  // outline\n'+cutout('edge','xz',path(G))+'  // openings between the bars\n'
    for k,w in enumerate(W): b+=cutin('opening_%d'%k,'xz',path(w,1.5)) if False else frontcut('opening_%d'%(k+1),path(w,1.2)) 
    part('grille','フロントグリル',TRIM,b,'ABS',INJP)
    # camera housing on the car's right side of the grille
    b='  // box behind the opening, front face just ahead of the bars\n  sketch box_plan on xz(1798) { outline = rect(92, 48, center: [%.1f, %.1f], corner: 5) }\n  body = extrude(box_plan, 8)\n'%(FX(567.5),FZz(630))
    part('camera_box','カメラカバー',DARK,b,'ABS',INJP)
def intake():
    G=off(sym(INTAKE),-1.5); zs=np.linspace(316,470,8); R=plan_patch(True,zs,-1530,18,d=15)
    B=[bar([(300,794),(980,794)],7)]+[bar([(x,740),(x,840)],7) for x in (458,530,602,660,674,746,818,860)]
    W=windows(off(G,-6),unary_union(B),120)
    b=skin(R,t=10)+'  // outline\n'+cutout('edge','xz',path(G))+'  // openings\n'
    for k,w in enumerate(W): b+=frontcut('opening_%d'%(k+1),path(w,1.2))
    part('intake_grille','ロアグリル',TRIM,b,'ABS',INJP)
def fog():
    zs=np.linspace(395,570,8); x,z=abs(FOGF[0]),FOGF[1]
    R=plan_patch(True,zs,-1500,16,xmin=560,d=5)
    b=skin(R,t=8)+cutout('edge','xz','circle(d: 139, center: [%.1f, %.1f])'%(x,z))+'  // lamp opening\n'+cutin('lamp_hole','xz(1950)','circle(d: 101, center: [%.1f, %.1f])'%(x,z),560)
    part('fog_lamp_ring','フォグランプ枠',TRIM,b,'ABS',INJP)
    b=skin(inward(R,4),t=8)+cutout('edge','xz','circle(d: 98, center: [%.1f, %.1f])'%(x,z)); part('fog_lamp','フォグランプ','#c3ced4',b,'PC',INJP)
    R=plan_patch(True,np.linspace(462,552,5),-1530,16,d=3); R=R[:,(R[2,:,0]<-380)&(R[2,:,0]>-505)]
    xs=np.linspace(-480,-402,5); zz=np.linspace(465,549,5); R=np.array([on_front(xs,zv) for zv in zz])[::-1]; R=inward(R,3)
    part('front_tow_cover','牽引フックカバー前',BODY,skin(R,t=5)+cutout('edge','xz','rect(51, 66, center: [-441, 507], corner: 5)'),'PP',INJ)
def plates():
    yf=float(on_front(np.array([0.]),np.array([523.]))[0,1]); yr=float(on_rear(np.array([0.]),np.array([795.]),900.)[0,1])
    print('plate y',yf,yr)
    b='  // blank plate, 4 mm clear of the bumper centre\n  sketch plate_plan on xz(%.1f) { outline = rect(376, 176, center: [0, 523], corner: 9) }\n  plate = extrude(plate_plan, 3)\n'%(-yf+7)
    b+='  // two spacers behind the plate\n  sketch spacer_plan on xz(%.1f) { spacers = circle(d: 22, center: [-105, 575]) + circle(d: 22, center: [105, 575]) }\n  spacers = extrude(spacer_plan, 6)\n'%(-yf+1.2)
    part('front_plate','ナンバープレート前','#f2f2ee',b,'"6061 aluminum"','made by stamp then coat')
    b='  // blank plate in the tailgate recess\n  frame lean = place(origin: [0, %.2f, 795], z: [0, %.5f, %.5f], x: [-1, 0, 0])\n'%(yr-6.5+8,*NR)
    b+='  sketch plate_plan on lean { outline = rect(376, 176, corner: 9) }\n  plate = extrude(plate_plan, 3)\n  sketch spacer_plan on lean { spacers = circle(d: 22, center: [-105, 55]) + circle(d: 22, center: [105, 55]) }\n  spacers = extrude(spacer_plan, 5.5, down: true)\n'
    part('rear_plate','ナンバープレート後','#f2f2ee',b,'"6061 aluminum"','made by stamp then coat')
def NRf():
    n=normal(on_rear(np.array([0.]),np.array([795.]),900.))[0]; return n[1]/np.hypot(n[1],n[2]),n[2]/np.hypot(n[1],n[2])
NR=NRf()
def bumps():
    # rear reflectors, tow cover, valances
    x,z=abs(FOGR[0]),FOGR[1]
    R=inward(plan_patch(False,np.linspace(425,550,6),1560,14,xmin=590),7)
    part('rear_reflector','リフレクター','#c8363a',skin(R,t=9)+cutout('edge','xz','circle(d: 73, center: [%.1f, %.1f])'%(x,z)),'PMMA',INJP)
    xs=np.linspace(486,556,5); zz=np.linspace(502,565,5); R=np.array([on_rear(xs,zv,900.) for zv in zz])[::-1,::-1]; R=inward(R,11.5)
    part('rear_tow_cover','牽引フックカバー後',BODY,skin(R,t=5)+cutout('edge','xz','rect(47, 43, center: [521, 533], corner: 5)'),'PP',INJ)
    R=plan_patch(True,np.linspace(183,243,5),-1500,20,d=16)
    part('front_valance','フロント下部カバー',TRIM,skin(R,t=5)+cutout('edge','xz','rect(1368, 53.5, center: [0, 209.7], corner: 8)'),'PP',INJP)
    R=plan_patch(False,np.linspace(200,330,7),1500,20,d=16)
    part('rear_valance','リア下部カバー',TRIM,skin(R,t=5)+cutout('edge','xz','rect(1080, 110, center: [0, 268], corner: 14)')+'  // room for the tail pipe\n'+cutin('pipe_hole','xz(-1420)','circle(d: 52, center: [-396, 257])',600),'PP',INJP)
    part('exhaust','マフラー出口','#9aa0a4','  // round tail pipe under the bumper\n  exhaust_pipe = tube(along: [[-396, 1420, 252], [-396, 1560, 252], [-396, 1802, 262]], d: 40, bend: 60, wall: 2)\n','"304 stainless"','made by "tube bending"')
def handle(name,title,out,cup,cuptitle):
    O=poly(tr(sYZ,out)); c=sYZ(np.array([cup[0]]))[0]; ry,rz=cup[1]*1.79,cup[2]*1.749
    y0,z0,y1,z1=O.bounds; ys=np.linspace(y0-8,y1+8,15); zs=np.linspace(z1+8,z0-8,8)
    Y,Z=np.meshgrid(ys,zs); P=on_side(Y,Z); n=normal(P)
    u=(Y-y0)/(y1-y0); arch=np.clip(1-np.abs(2*u-1)**2.6,0,1); v=(Z-(z0+z1)/2)/((z1-z0)/2); crown=1-.28*np.clip(np.abs(v),0,1.2)**2
    lift=lambda a,b,c_: (a+b*arch)*c_
    outer=P+n*lift(5,17,crown)[...,None]; inner=P+n*lift(.6,8,1.)[...,None]
    b='  // grip, arched away from the door\n  grip = skin(%s, back: %s)\n'%(grid(outer),grid(inner))+'  // outline\n'+cutout('edge',YS,path(O,.6))
    part(name,title,BODY,b,'ABS',INJ)
    # cup
    yy=np.linspace(c[0]-ry-9,c[0]+ry+9,13); zz=np.linspace(c[1]+rz+9,c[1]-rz-9,13); Y,Z=np.meshgrid(yy,zz); P=on_side(Y,Z); n=normal(P)
    r2=((Y-c[0])/ry)**2+((Z-c[1])/rz)**2; dep=8.2+19*np.clip(1-r2,0,1)**.75
    A=P-n*dep[...,None]; B=P-n*(dep+3)[...,None]
    b='  // hollow behind the grip\n  bowl = skin(%s, back: %s)\n'%(grid(A),grid(B))+cutout('edge',YS,'ellipse(%.1f, %.1f, center: [%.1f, %.1f])'%(2*ry+12,2*rz+12,c[0],c[1]))
    part(name+'_cup',cuptitle,BODY,b,'ABS',INJ)
    return 'ellipse(%.1f, %.1f, center: [%.1f, %.1f])'%(2*ry,2*rz,c[0],c[1])
def handles():
    a=handle('front_door_handle','ドアハンドル前',"928,461 940,457 970,457 1000,458.5 1040,461.5 1070,466 1080,472 1070,480 1040,482 1000,483 970,483 940,483 928,479",((1015,472),32,31),'ドアハンドル受け前')
    b=handle('rear_door_handle','ドアハンドル後',"394,449 402,445 430,445 460,446 500,448 525,451 536,456.5 525,462 500,464 460,466 430,467 402,467 394,463",((470,455),33,31),'ドアハンドル受け後')
    for f,e in (('front_door',a),('rear_door',b)):
        p=OUT+f+'.part.txt'; s=open(p).read(); s=s[:s.index('  // hollow behind the handle')] if '  // hollow behind the handle' in s else s.replace(WORLD+'}\n','')
        open(p,'w').write(s+'  // hollow behind the handle\n'+cutin('handle_hollow',YS,e)+WORLD+'}\n')
    open(W+'cups.txt','w').write(a+'|'+b)
MO=ident("768,1130 771,1140 784,1143 820,1140 862,1133 905,1121 945,1106 975,1090 996,1071 1007,1050 1000,1036 985,1024 962,1013 925,1003 870,994 815,989 780,988 769,993 767,1010 767,1060")
def mirror():
    R0=np.asarray(MO.exterior.coords[:-1]); i0=np.argmin(R0[:,0]+0*R0[:,1]); R0=np.roll(R0,-np.argmax(R0[:,1]),0); q=np.r_[R0,R0[:1]]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; t=np.linspace(0,s[-1],41)
    O=np.stack([np.interp(t,s,q[:,k]) for k in (0,1)],-1); O[-1]=O[0]; C=np.array([868.,1062.])
    # turn direction: seen from the rear the curves must run so that the solid is right way out; sew works it out
    def secs(g=0.):
        S=[]
        for y,k in ((-529,.885),(-545,.945),(-566,.985),(-592,1.),(-620,.975),(-648,.905),(-670,.79),(-686,.63),(-697,.42),(-702,.22),(-703.5,.03)):
            P=C+(O-C)*k; S.append(np.stack([P[:,0],np.full(len(P),y),P[:,1]],-1))
        return np.array(S)
    S=secs()
    # in the top view the housing is swept: rear face slants back toward the tip, depth shrinks outward
    sl=62/187.; yr=lambda x:-574+sl*(x-788); yf=lambda x:-704+(x-815)*(92/178.)
    t=(S[...,1]+529)/(-175.); S[...,1]=yr(S[...,0])+(yf(S[...,0])-yr(S[...,0]))*t
    sw='  shell_shape = sew([%s])\n'%grid3(S); c_=np.hypot(1,sl); n=np.array([-sl,1,0])/c_; o=np.array([868,yr(868),1062])
    rear2=Polygon((O-C)*.885*[-c_,1]).buffer(0); pocket=off(rear2,-7)
    def fr_(name,d): q=o-n*d; return '  frame %s = place(origin: [%.2f, %.2f, %.2f], z: [%.5f, %.5f, 0], x: [%.5f, %.5f, 0])\n'%(name,*q,n[0],n[1],-1/c_,-sl/c_)
    top='  // housing traced from the front, side and top views\n'+sw
    pk='  // room for the mirror glass\n'+fr_('rear_face',-20)+'  sketch pocket_plan on rear_face { opening = %s }\n  pocket = cut(pocket_plan, depth: 28)\n'%path(pocket)
    split=lambda z0,z1:'  sketch split_plan on xz(800) { part_off = rect(700, %g, center: [900, %g]) }\n  split_line = cut(split_plan, depth: 400)\n'%(z1-z0,(z0+z1)/2)
    b=top+'  // lower part is the dark base\n'+split(827,1027)+pk
    b+='  // side turn lamp opening\n  sketch signal_plan on xz(800) { opening = rect(200, 18, center: [1032, 1039]) }\n  signal_slot = cut(signal_plan, depth: 262)\n'
    part('mirror_housing','ドアミラー',BODY,b,'ABS',INJ)
    b=top+'  // keep only the lamp strip\n  sketch strip_plan on xz { strip = rect(150, 16.6, center: [1008.5, 1039]) }\n  strip = cut(strip_plan, outside: true)\n  // rear part stays with the housing\n  sketch back_plan on xy { back = rect(400, 100, center: [950, -489.5]) }\n  back = cut(back_plan)\n'
    part('mirror_lamp','ドアミラーウインカー','#e08a2c',b,'PMMA',INJP)
    b=top+'  // only the lower part\n'+split(1025.5,1325.5)+pk
    b+='  // arm to the door\n  sketch arm_root on yz(700) { outline = rect(92, 40, center: [-640, 1002], corner: 14) }\n  sketch arm_end on yz(822) { outline = rect(84, 28, center: [-626, 1007], corner: 11) }\n  arm = loft([arm_root, arm_end])\n'
    b+='  // arm ends 1 mm off the door trim\n  door_side = cut(surface: %s, toward: [-1, 0, 0])\n'%grid(np.array([[ [on_side(y,z)[...,0]+1,y,z] for y in np.linspace(-760,-480,8)] for z in np.linspace(1160,930,8)],float))
    part('mirror_base','ドアミラー下部',TRIM,b,'ABS',INJP)
    b='  // mirror surface, 2 mm inside the housing edge\n'+fr_('rear_face',6)+'  sketch glass_plan on rear_face { outline = %s }\n  glass = extrude(glass_plan, 4)\n'%path(off(pocket,-1.5))
    part('mirror_glass','ミラー','#aebac2',b,'"Glass" (density: 2500 kg/m3)','made by "float glass"')
def snap(A,B):
    d=crom(B,30); A=np.array(A); A[-1]=d[np.argmin(np.linalg.norm(d-A[-1],axis=1))]; return A
def tube_on(P,d,name): return '  %s = tube(along: spline([%s]), d: %g)\n'%(name,', '.join('[%.1f, %.1f, %.1f]'%tuple(p) for p in P),d)
def lift(q,h): n=normal(q); return q+n*np.asarray(h)[:,None]
def topline(s,n): 
    P,C=parse(s); q=crom(P,12) if len(P)>2 else np.linspace(P[0],P[1],20); i=np.linspace(0,len(q)-1,n).round().astype(int); q=tXY(q[i]); return on_top(q[:,0],q[:,1])
def armpath(A,h):
    # even height over the cowl step: one direction for the whole arm, then smoothed
    P=np.array(A)+np.array([0,-.5,.866])*np.asarray(h)[:,None]
    for _ in range(3): P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
    return P
def wipers():
    def one(name,title,blade,arm,cap):
        B=topline(blade,9); A=snap(topline(arm,9),B); 
        t=np.linspace(0,1,9); hA=np.interp(t,[0,.25,.6,.85,1],[14,25,27.5,23.5,17.8]); b='  // rubber blade\n'+tube_on(lift(B,np.full(9,9.8)),9,'blade')+'  // arm from pivot to blade\n'+tube_on(armpath(A,hA),11,'arm')
        c=lift(A[:1],[0.])[0]; b+='  // pivot cap\n  sketch cap_plan on xy(%.1f) { outline = circle(d: 30, center: [%.1f, %.1f]) }\n  cap = extrude(cap_plan, %.1f)\n  soft = fillet(edges(cap.end), 4)\n'%(cowl_z(c[0],c[1])+5.0,c[0],c[1],c[2]+19-cowl_z(c[0],c[1]))
        # joint between blade and arm
        e=armpath(A,hA)[-1]; b+='  // blade holder\n  sketch holder_plan on xy(%.1f) { outline = circle(d: 13, center: [%.1f, %.1f]) }\n  holder = extrude(holder_plan, 9)\n'%(e[2]-4,e[0],e[1])
        part(name,title,DARK,b,'"1018 steel"','made by stamp then coat')
    one('wiper_right','ワイパー右',"1577,250 1610,356 1639,468","1672,655 1668,560 1657,430 1640,385 1611,340",0)
    one('wiper_left','ワイパー左',"1642,490 1637,650 1618,800","1635,902 1645,850 1650,760 1648,690 1633,655",0)
    P,C=parse("460,384 550,386 640,384"); q=crom(P,10); q=rXZ(q[np.linspace(0,len(q)-1,8).round().astype(int)]); B=on_rear(q[:,0],q[:,1],900.)
    P,C=parse("708,432 690,414 665,391 640,380 560,377 490,379"); q=crom(P,10); q=rXZ(q[np.linspace(0,len(q)-1,11).round().astype(int)]); A=on_rear(q[:,0],q[:,1],900.)
    A=snap(A,B); n0=normal(A[:1])[0]; c=A[0]
    b='  // rubber blade\n'+tube_on(lift(B,np.full(8,7.)),9,'blade')+'  // arm\n'+tube_on(lift(A,np.interp(np.linspace(0,1,11),[0,.3,1],[13,20,13])),12,'arm')
    b+='  // pivot cap\n  frame pivot = place(origin: [%.1f, %.1f, %.1f], z: [%.4f, %.4f, %.4f])\n  sketch cap_plan on pivot { outline = circle(d: 36) }\n  cap = extrude(cap_plan, 20)\n'%(*(c+n0*1.5),*n0)
    part('rear_wiper','リアワイパー',DARK,b,'"1018 steel"','made by stamp then coat')
def small():
    M.setsil(M.SC2)
    c=on_top(np.array([-450.]),np.array([1135.]))[0]; n=normal(c[None])[0]; M.setsil(M.SC)
    z=c[2]
    b='  // foot on the roof\n  sketch foot on xy(%.1f) { outline = ellipse(44, 118, center: [-450, 1138]) }\n  sketch crown on xy(%.1f) { outline = ellipse(16, 46, center: [-450, 1150]) }\n  base = loft([foot, crown])\n'%(z-4,z+26)
    b+='  // mast, leaning back\n  mast = tube(along: [[-450, 1142, %.1f], [-470, 1270, 1656]], d: 7)\n'%(z+14)
    ys=np.linspace(1040,1240,7); xs=np.linspace(-500,-400,6)
    b+='  // foot follows the roof\n  roof_side = cut(surface: %s, toward: [0, 0, -1])\n'%grid(on_top(xs[None],ys[:,None])+[0,0,.6])
    part('antenna','アンテナ',TRIM,b,'ABS',INJP)
    b='  // red lens under the spoiler lip\n  sketch lamp_plan on xz(-1546) { outline = rect(148, 22, center: [0, 1390], corner: 4) }\n  lens = extrude(lamp_plan, 50, down: true)\n'
    part('high_brake_lamp','ハイマウントストップランプ','#c8363a',b,'PMMA',INJP)
def wheel():
    T0=ident("664,197* 655,206 650,235 653,260 661,277 678,286.5 700,290 735,291 771,290 793,286.5 809,277 817,262 821,235 817,206 808,197*")
    T0=Polygon([(a,b) for a,b in T0.exterior.coords])
    b='  // tyre section turned about the axle\n  sketch section on xz { outline = %s }\n  tire = revolve(section, axis: x)\n'%path(T0,.5)
    b+='  // tread grooves and side line\n  sketch grooves on xz { a = rect(9, 14, center: [700, 288]) + rect(9, 14, center: [735, 288]) + rect(9, 14, center: [770, 288]) }\n  tread = cut(grooves, axis: x)\n  sketch line on yz(840) { outline = circle(d: 548) - circle(d: 538) }\n  side_line = cut(line, depth: 28.5)\n'
    b+='  // the wheel turns about this line\n  frame axle = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])\n'
    part('tire','タイヤ','#5b5e61',b,'"Rubber" (density: 1150 kg/m3)','made by "rubber molding"')
    cx,cy=725.,814.; W=lambda a:np.stack([(cx-np.asarray(a)[...,0])*1.7908,(cy-np.asarray(a)[...,1])*1.7908],-1)
    S=["707,713 735,713 729,732 722,757 719,785 703,785 699,760","753,717 768,723 757,765 742,790 733,790 741,745","803,752 826,775 800,779 775,784 757,798 743,795 752,768","792,811 828,808 829,795 822,793 790,798 762,803 762,812","748,816 780,816 822,851 808,877 775,835 755,828","753,835 799,889 783,899 757,862 746,845"]
    P=[]
    for q in S:
        p=Polygon(W(parse(q)[0])).buffer(0); p=p.intersection(Polygon([(181*np.cos(t),181*np.sin(t)) for t in np.linspace(0,2*np.pi,240,endpoint=False)])); p=big(p.difference(Polygon([(46*np.cos(t),46*np.sin(t)) for t in np.linspace(0,2*np.pi,90)]))); p=big(big(p.buffer(-2)).buffer(2,quad_segs=8)); print('win',round(p.area),[round(v) for v in p.bounds]); P.append(p)
    from shapely.affinity import rotate
    P+= [rotate(p,180,origin=(0,0)) for p in P]
    pr=[(664,197),(664,186),(690,176),(776,176),(782,160),(786,60),(784,0),(806,0),(809,60),(807,120),(800,168),(802,186),(806,190),(806,197)]
    b='  // rim and spoke disc turned about the axle\n  sketch section on xz { outline = polygon([%s]) }\n  rim = revolve(section, axis: x)\n'%', '.join('[%g, %g]'%q for q in pr)
    b+='  // openings between the spokes, traced from the side view\n  sketch windows on yz(830) { openings = %s }\n  spokes = cut(windows, depth: 60)\n'%(' + '.join(path(p,1.) for p in P))
    lugs=[W((712,788)),W((750,805)),W((733,842)),W((698,825))]
    b+='  // centre bore step and four wheel nuts\n  sketch nuts on yz(830) { pockets = %s }\n  nut_pockets = cut(nuts, depth: 32)\n'%(' + '.join('circle(d: 26, center: %s)'%fmt(l) for l in lugs))
    b+='  sketch bolts on yz(784) { bolts = %s }\n  nut_heads = extrude(bolts, 19)\n'%(' + '.join('circle(d: 19, center: %s)'%fmt(l) for l in lugs))
    b+='  sketch cap_ring on yz(830) { ring = circle(d: 50) - circle(d: 45) }\n  cap_line = cut(cap_ring, depth: 26)\n'
    b+='  // the wheel turns about this line\n  frame axle = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])\n'
    part('rim','ホイール','#c9cdd0',b,'"6061 aluminum"','made by cast then mill')
    b='  // dark disc and hub behind the spokes\n  sketch section on xz { outline = polygon([[560, 0], [560, 60], [742, 60], [742, 150], [756, 150], [756, 70], [772, 70], [772, 0]]) }\n  hub = revolve(section, axis: x)\n'
    part('brake','ブレーキとハブ',DARK,b,'"Cast iron" (density: 7200 kg/m3)','made by cast')
def liners():
    a,bq=open(W+'cups.txt').read().split('|')
    ys=np.r_[np.linspace(-775,1330,46)[:-1],np.linspace(1330,1640,8)]
    t0=PC([-775,-592,-296,-118,125,1290,1340,1640],[610,570,515,500,500,500,625,625])
    R=side_patch(np.linspace(-1490,-812,18),lambda y:(np.interp(y,[-1500,-1300,-800],[680,735,742]),2000),0,16,225,d=14.5)
    part('fender_liner','内側カバー前フェンダー',LIN,skin(R,t=3)+'  // clear of the wheel arch\n'+cutin('front_arch',YS,path(off(ARCHF,8))),'PP',INJP)
    R=side_patch(ys,lambda y:(float(t0(y)),2000),0,34,238,d=15.5)
    b=skin(R,t=3)+'  // clear of the wheel arches\n'+cutin('rear_arch',YS,path(off(ARCHR,8)))+'  // clear of the handle hollows\n'
    def grow(e,k): 
        import re as r_; v=[float(x) for x in r_.findall(r'-?[\d.]+',e)]; return 'ellipse(%.1f, %.1f, center: [%.1f, %.1f])'%(v[0]+k,v[1]+k,v[2],v[3])
    b+=cutin('front_hollow',YS,grow(a,14))+cutin('rear_hollow',YS,grow(bq,14))
    b+='  // clear of lamps and mirror\n'
    part('side_liner','内側カバー側面',LIN,b,'PP',INJP)
    xs=np.array([0,120,240,350,440,520.]); ys=np.linspace(-1480,1335,44)
    R=symm(on_top(xs[None],ys[:,None]))[::-1]; R=inward(R,38)
    part('top_liner','内側カバー上面',LIN,skin(R,t=3),'PP',INJP)
    def inner(front,zs,yl,k):
        R=plan_patch(front,zs,yl,18,d=0); c=np.array([0,-1000. if front else 1000.,0]); R=(R-c)*[k,k,1]+c; return R,(R-c)*[k-.005,k-.005,1]/[k,k,1]+c
    A,B_=inner(True,np.linspace(300,770,15),-1610,.93)
    part('front_liner','内側カバー前面',LIN,'  // plain dark lining behind the grille\n  panel = skin(%s, back: %s)\n'%(grid(A),grid(B_)),'PP',INJP)
    R=plan_patch(False,np.linspace(345,1040,20),1694,18,d=27)
    part('rear_liner','内側カバー後面',LIN,skin(R,t=3),'PP',INJP)
    for nm,ti,A_ in (('front_wheel_well','ホイールハウス前',ARCHF),('rear_wheel_well','ホイールハウス後',ARCHR)):
        zcut=Polygon([(-3000,236),(3000,236),(3000,2000),(-3000,2000)]); o=big(off(A_,5).intersection(zcut)); i_=big(off(A_,2.2).intersection(Polygon([(-3000,100),(3000,100),(3000,2000),(-3000,2000)])))
        b='  // tunnel just behind the edge of the wheel arch\n  sketch outer on yz(545) { outline = %s }\n  block = extrude(outer, 221)\n'%path(o,.5)+'  // space for the wheel\n  sketch inner on yz(790) { outline = %s }\n  space = cut(inner, depth: 242)\n'%path(i_,.5)
        ylo,yhi=(-1490,-860) if 'front' in nm else (1010,1620)
        ring=big(off(A_,20).difference(off(A_,3.4)).intersection(Polygon([(ylo,430),(yhi,430),(yhi,2000),(ylo,2000)])))
        b+='  // lip that hides the gap behind the arch edge\n  sketch lip_plan on yz(749) { lip = %s }\n  lip = extrude(lip_plan, 3)\n'%path(ring,.5)
        cy=-1168 if 'front' in nm else 1333
        b+='  // hole for the hub\n  sketch hub on yz(560) { outline = circle(d: 140, center: [%d, 287]) }\n  hub_hole = cut(hub, depth: 30)\n'%cy
        part(nm,ti,LIN,b,'PP',INJP)
    R=side_patch(np.linspace(1335,1520,9),lambda y:(560,2000),0,16,1290,d=7)
    part('spoiler_side','スポイラー脇パネル',BODY,skin(R,t=2.5)+'  // only the corner between spoiler and pillar\n'+cutout('edge',YS,path(poly(tr(sYZ,"318,146* 232,160* 232,215* 318,215*"))))+'  // clear of the spoiler\n'+cutin('spoiler_gap','xy(1700)',path(off(sym(SPOIL_T),1.5))),'ABS',INJ)
    b='  // flat floor with narrower ends beside the wheels\n  sketch floor_plan on xy(196) { outline = polygon([[-660, -800], [-530, -800], [-530, -1640], [530, -1640], [530, -800], [660, -800], [660, 965], [530, 965], [530, 1500], [-530, 1500], [-530, 965], [-660, 965]]) }\n  floor = extrude(floor_plan, 12)\n'
    part('underbody','床下パネル',LIN,b,'"1018 steel"','made by stamp then coat')
LIN='#33363a'
MIR=['front_wheel_well','rear_wheel_well','spoiler_side','front_door','rear_door','front_fender','side_body','side_marker','sill_strip','front_side_glass','rear_side_glass','front_window_trim','rear_window_trim','roof_molding','headlamp','headlamp_lens','headlamp_marker','tail_lamp','tail_lamp_lens','fog_lamp','fog_lamp_ring','rear_reflector','front_door_handle','front_door_handle_cup','rear_door_handle','rear_door_handle_cup','mirror_housing','mirror_lamp','mirror_base','mirror_glass','side_liner','fender_liner']
ONE=['hood','cowl','windshield','roof','spoiler','rear_glass','tailgate','plate_recess','rear_bumper','rear_bumper_step','rear_bumper_center','front_bumper','front_bumper_step','front_bumper_groove','front_bumper_center','grille','camera_box','intake_grille','front_tow_cover','rear_tow_cover','front_plate','rear_plate','front_valance','rear_valance','exhaust','wiper_right','wiper_left','rear_wiper','antenna','high_brake_lamp','top_liner','front_liner','rear_liner','underbody']
WH=['tire','rim','brake']
def main_asm():
    s='partdown 2\n// Exterior model traced from the four-view drawing. Front is toward -Y, up is +Z.\nassembly "コンパクトカー 3Dモデル" {\n'
    s+='  // axle centres\n  frame front_axle = place(origin: [0, -1168, 287], z: [0, 0, 1], x: [1, 0, 0])\n  frame rear_axle = place(origin: [0, 1333, 287], z: [0, 0, 1], x: [1, 0, 0])\n'
    s+='  // the same places for the mirrored parts, whose x axis points the other way\n  frame mirror_side = place(origin: [0, 0, 0], z: [0, 0, 1], x: [-1, 0, 0])\n  frame front_axle_mirror = place(origin: [0, -1168, 287], z: [0, 0, 1], x: [-1, 0, 0])\n  frame rear_axle_mirror = place(origin: [0, 1333, 287], z: [0, 0, 1], x: [-1, 0, 0])\n'
    s+='  // wheel hubs, z along the axle\n'+''.join('  frame %s_hub%s = place(origin: [0, %d, 287], z: [%d, 0, 0], x: [0, 1, 0])\n'%(e,m,y,k) for e,y in (('front',-1168),('rear',1333)) for m,k in (('',1),('_mirror',-1)))+'\n'
    J=lambda a,f='world':'  joint %s_seat = fixed(%s, %s.seat, same_way: true)\n'%(a,f,a)
    for p in ONE: s+='  use %s = part("%s.part")\n'%(p,p)+J(p)
    s+='\n  // side parts are drawn once and mirrored\n'
    for p in MIR:
        s+='  use %s_l = part("%s.part")\n'%(p,p)+J(p+'_l')+'  use %s_r = part("%s.part", mirror: yz)\n'%(p,p)+J(p+'_r','mirror_side')
    s+='\n  // wheels\n'
    for e in ('front','rear'):
        for d,m in (('l',''),('r','_mirror')):
            q=', mirror: yz' if m else ''
            for w in WH: s+='  use %s_%s_%s = part("%s.part"%s)\n'%(w,e,d,w,q)
            s+='  joint wheel_%s_%s = revolute(%s_hub%s, tire_%s_%s.axle, same_way: true)\n'%(e,d,e,m,e,d)
            s+='  joint rim_%s_%s_seat = fixed(tire_%s_%s.axle, rim_%s_%s.axle, same_way: true)\n'%(e,d,e,d,e,d)
            for w in ('brake',): s+=J('%s_%s_%s'%(w,e,d),e+'_axle'+m)
    open(OUT+'main.asm.txt','w').write(s+'}\n')
ALL=['grille','intake','fog','plates','bumps','handles','mirror','wipers','small','wheel','liners','main_asm']
if __name__=='__main__':
    for n in ALL:
        if want(n): 
            try: globals()[n]()
            except Exception as e:
                import traceback; traceback.print_exc()
