from build_ends import *
ONLY=set(sys.argv[1:])
def want(n): return not ONLY or n in ONLY
P1='"ABS"'; INJ='made by injection_mold then coat'
def uniside():
    ys=np.r_[np.linspace(-925,-500,12)[:-1],np.linspace(-500,820,26)[:-1],np.linspace(820,1668,27)]
    xs=PC([-925,-896,-592,-296,-118,125,1400,1668],[676,645,600,545,530,505,480,470])
    R=side_patch(ys,lambda y:(float(xs(y)),2000),0,38,216)
    b=skin(R)+'  // sill, tail and pillar edges\n'+cutout('edge',YS,path(off(UNISIDE,-GAP)))
    b+='  // one opening for both doors\n'+cutin('doorway',YS,path(off(DOORS,1.5)))
    b+='  // rear wheel arch\n'+cutin('arch',YS,path(ARCHR))
    b+='  // roof, windscreen and cowl\n'+cutin('roof_gap','xy',path(off(big(unary_union([CABIN_T.buffer(.5),COWL_T.buffer(.5)])),GAP)))
    b+=lampcut(False,False)
    back=big(unary_union([REARG,poly(re('625.5,380* 214,380* 212.5,392* 206,413* 206,436* 625.5,436*'))]).buffer(1).buffer(-1))
    b+='  // rear glass and tailgate side edge\n'+rearcut('tailgate_gap',path(off(back,GAP+.5)))
    b+='  // pillar slots\n'+sketch('slots_plan',YS,' + '.join('slot(from: %s, to: %s, width: 14)'%(fmt(a),fmt(c)) for a,c in SLOTP))+'  slots = cut(slots_plan)\n'
    # pillar garnish lines
    part('side_body','サイドボディ',BODY,b)
def fender2():
    ys=np.r_[np.linspace(-1655,-1540,5)[:-1],np.linspace(-1540,-696,31)]
    R=side_patch(ys,lambda y:(np.interp(y,[-1660,-1100,-860,-690],[620,650,700,726]),1032),0,30,216)
    b=skin(R)
    H=Polygon([(-10,-2000),(676,-2000)]+[tuple(p) for p in tr(tXY,"1960,233 1875,233 1700,228 1686,231 1672,238 1664,247 1640,226 1600,206 1548,197 1515,193",False)]+[(745,-690),(-10,-690)])
    b+='  // door gap, bumper gap and sill joint\n'+cutout('edge',YS,path(off(FENDER,-GAP)))
    b+='  // wheel arch\n'+cutin('arch',YS,path(ARCHF))
    b+='  // room for the hood and cowl\n'+cutin('hood_gap','xy',path(off(poly(np.array(H.exterior.coords[:-1])),GAP)))
    b+=lampcut(True,False)
    b+='  // side marker lamp\n'+cutin('marker',YS,path(off(SIDEMARK,1)))
    part('front_fender','フロントフェンダー',BODY,b)
    R=side_patch(np.linspace(-985,-855,4),lambda y:(700,860),0,4,770,d=1)
    part('side_marker','サイドマーカー','#e08a2c',skin(R,t=8)+cutout('edge',YS,path(off(SIDEMARK,-.5))),'PMMA','made by injection_mold')
def skirt():
    R=side_patch(np.linspace(-845,1065,22),lambda y:(600,232),0,5,176,d=9)
    part('sill_strip','サイドシル下部',TRIM,skin(R,t=8)+cutout('edge',YS,path(SILLSTRIP)),'ABS','made by injection_mold')
def hood():
    xs=np.array([0,110,215,315,390,435,465,492,518,545,580,615,645,670,690.]); C=[]
    for x in xs:
        o=np.array([x,-1150.,560.]); 
        th=np.linspace(np.radians(-12),np.radians(74),300); D=np.stack([0*th,-np.sin(th),np.cos(th)],-1); p=root(o,D,0,900,n=26,it=18)
        p=p[~np.isnan(p[:,0])]
        # rear start follows the cowl line, front end follows the grille line
        yr=np.interp(x,[0,191,334,459,561,642,700],[-1218,-1212,-1192,-1160,-1123,-1072,-1066])+34
        i=np.argmax(p[:,1]<=yr); zf=np.interp(x,[0,412,460,512,560,663,700],[752,752,800,872,890,900,905]); j=len(p)-1-np.argmax(p[::-1,2]>=zf)
        C.append(res_curve(p[i:j+1],38))
    R=symm(np.stack(C,1))   # rows from the rear forwards, columns in x
    H=sym(HOOD_T)
    b=skin(R)+'  // rear and side edges\n'+topout('edge',path(off(H,-GAP)))
    lo=[(0,776.),(405,776.)]
    b+='  // front edge above the grille\n'+frontcut('front_edge',path(poly(np.array([(-440,778.5),(440,778.5),(440,600.),(-440,600.)]))))
    b+=lampcut(True,True)
    part('hood','ボンネット',BODY,b)
_bk=lambda x: np.interp(abs(x),[0,191,334,459,561,642,700,730],[-1218,-1212,-1192,-1160,-1123,-1072,-1010,-900])-6
_fr=lambda x: np.interp(abs(x),[0,280,405,592,669,718,730],[-1050,-1038,-1020,-950,-905,-850,-845])+16
def cowl_col(x,n=9):
    ys=np.linspace(_bk(x),_fr(x),n); z=on_top(np.full(n,min(abs(x),726)),ys)[:,2]; t=(ys-ys[0])/(ys[-1]-ys[0])
    return ys,np.minimum(z,z[0]+4)-7-6*np.sin(np.pi*t)*(1-ss(560,720,abs(x)))
def cowl_z(x,y): ys,z=cowl_col(x,15); return float(np.interp(y,ys,z))
def cowl():
    # dark plastic panel between hood and windscreen, slightly sunk
    xs=np.array([0,120,240,350,450,540,610,660,700,728]); C=[]
    for x in xs: ys,zz=cowl_col(x); C.append(np.stack([0*ys+x,ys,zz],-1))
    R=symm(np.stack(C,1)); low=np.array(R); low[...,2]-=5
    b='  // shape between hood and windscreen\n  panel = skin(%s, back: %s)\n'%(grid(R[::-1]),grid(low[::-1]))
    b+='  // edge\n'+topout('edge',path(off(sym(COWL_T),-1)))
    zz=[cowl_z(252,-1143),cowl_z(-272,-1138)]
    b+='  // two washer nozzles\n'+''.join('  sketch nozzle_%d_plan on xy(%.1f) { outline = rect(34, 24, center: [%d, %d], corner: 5) }\n  nozzle_%d = extrude(nozzle_%d_plan, 10)\n'%(k+1,zz[k]-3,x,y,k+1,k+1) for k,(x,y) in enumerate(((252,-1143),(-272,-1138))))
    part('cowl','カウルパネル',TRIM,b,'PP','made by injection_mold')
def windshield():
    xs=np.array([0,110,220,330,430,520,590,640,680.]); C=[]
    for x in xs:
        o=np.array([x,-300.,700.]); th=np.linspace(np.radians(-8),np.radians(80),360); D=np.stack([0*th,-np.sin(th),np.cos(th)],-1); p=root(o,D,0,1000,n=30,it=18); p=p[~np.isnan(p[:,0])]
        yt=np.interp(x,[0,191,405,569,700],[-359,-354,-332,-297,-262])+16; yb=np.interp(x,[0,280,405,592,669,700],[-1052,-1041,-1022,-950,-905,-880])-4
        i=np.argmax(p[:,1]<=yt); j=np.argmax(p[:,1]<=yb) or len(p)-1
        C.append(res_curve(p[i:j+1],14))
    R=inward(symm(np.stack(C,1)),1.5)
    part('windshield','フロントガラス',GLASS,skin(R,t=5)+'  // glass edge\n'+topout('edge',path(off(sym(WIND_T),-1.5))),'"Glass" (density: 2500 kg/m3)','made by "float glass"')
def roof():
    xs=np.array([0,120,240,335,378,403,428,453,478,505,535,565,606]); ys=np.r_[np.linspace(-380,-100,6)[:-1],np.linspace(-100,1385,18)]
    R=symm(on_top(xs[None],ys[:,None]))[::-1]
    part('roof','ルーフ',BODY,skin(R)+'  // roof edge along the drip channels\n'+topout('edge',path(off(sym(ROOF_T),-1))))
    R=on_top(np.linspace(474,592,5)[None],ys[:,None]); R=inward(R,3)[::-1]
    part('roof_molding','ルーフモール',TRIM,skin(R,t=5)+topout('edge',path(off(DITCH_T,-.8))),'PVC','made by injection_mold')
def spoiler():
    M.setsil(M.SC2); xs=np.array([0,120,240,335,372,396,420,480,535,575,605,628.]); ys=np.linspace(1328,1628,12)
    R=symm(on_top(xs[None],ys[:,None])); M.setsil(M.SC)
    t=np.interp(ys,[1328,1380,1420,1476,1549,1602,1628],[14,22,44,65,40,13,10]); lo=R.copy(); lo[...,2]-=t[:,None]
    b='  // top follows the roof, underside tapers to the lip\n  wing = skin(%s, back: %s)\n'%(grid(R[::-1]),grid(lo[::-1]))
    b+='  // outline\n'+topout('edge',path(off(sym(SPOIL_T),-2.5)))
    b+='  // high brake lamp opening\n'+'  sketch lamp_plan on xz(-1480) { opening = rect(152, 60, center: [0, 1374]) }\n  lamp_pocket = cut(lamp_plan, depth: 215)\n'
    part('spoiler','リアスポイラー',BODY,b,'ABS',INJ)
def rear_glass():
    zs=np.linspace(1030,1392,13); xs=np.array([0,110,220,330,430,520,590,645,690,722.])
    R=[]
    for z in zs:
        xm=np.interp(z,[1030,1080,1200,1392],[722,716,682,628]); R.append(on_rear(xs*xm/722,z,900.))
    R=inward(symm(np.array(R))[::-1,::-1],1.5)
    part('rear_glass','リアガラス',GLASS,skin(R,t=5)+rearcut('edge',path(off(sym(REARG),-2))).replace('depth: 560','outside: true'),'"Glass" (density: 2500 kg/m3)','made by "float glass"')
def tailgate():
    zs=np.r_[np.linspace(582,700,6)[:-1],np.linspace(700,870,6)[:-1],np.linspace(870,960,8)[:-1],np.linspace(960,1068,7)]; xs=np.array([0,100,200,300,390,470,540,600,650,690,718.])
    R=symm(np.array([on_rear(xs*np.interp(z,[582,1000,1068],[1,1,.985]),z,900.) for z in zs]))[::-1,::-1]
    b=skin(R)+'  // edge\n'+rearcut('edge',path(off(sym(TGUP.intersection(poly(re("625.5,404* 500,404 400,403 300,397 213,389.5* 206,412* 206,436* 150,436* 150,700* 625.5,700*")))),-GAP))).replace('depth: 560','outside: true')
    b+=lampcut(False,True)
    b+='  // number plate recess\n'+rearcut('recess',path(sym(TGPLATE)))
    part('tailgate','バックドア',BODY,b)
    zs=np.linspace(664,900,7); xs=np.linspace(0,350,8); R=inward(symm(np.array([on_rear(xs,z,900.) for z in zs]))[::-1,::-1],6.5)
    part('plate_recess','ナンバー座面',BODY,skin(R,t=4)+cutout('edge','xz',path(off(sym(TGPLATE),7))),made='made by stamp then coat')
def rear_bumper():
    zs=np.r_[np.linspace(262,340,7)[:-1],np.linspace(340,600,10)[:-1],np.linspace(600,826,8)]
    def pp(d=0,zz=zs,yl=1478,n=27,**k): return plan_patch(False,zz,yl,n,d=d,**k)
    b=skin(pp())+'  // side edges, wheel arches\n'+cutout('sides',YS,path(off(RB_S,-GAP)))+'  // bottom edge\n'+cutout('bottom','xz',path(sym(RB_R)))
    b+='  // tailgate opening\n'+rearcut('tailgate_gap',path(off(sym(TGUP),GAP)))+lampcut(False,True)
    b+='  // stepped centre\n'+rearcut('step',path(sym(RREC1)))
    part('rear_bumper','リアバンパー',BODY,b,'PP',INJ)
    z2=np.linspace(340,655,13)
    R=pp(7.4,z2,1560,24)
    b=skin(R,t=5)+cutout('edge','xz',path(off(sym(RREC1),7)))+'  // tailgate opening\n'+rearcut('tailgate_gap',path(off(sym(TGUP),GAP+4)))+'  // centre panel\n'+rearcut('centre',path(sym(RREC2)))
    part('rear_bumper_step','リアバンパー段差部',BODY,b,'PP',INJ)
    R=pp(13.2,z2,1590,24)
    b=skin(R,t=5)+cutout('edge','xz',path(off(sym(RREC2),7)))+'  // reflectors\n'
    b+='  sketch reflector_plan on xz(-1420) { reflectors = circle(d: 76, center: [%.1f, %.1f]) + circle(d: 76, center: [%.1f, %.1f]) }\n  reflector_holes = cut(reflector_plan, depth: 560)\n'%(abs(FOGR[0]),FOGR[1],-abs(FOGR[0]),FOGR[1])
    b+='  // towing eye cover\n  sketch tow_plan on xz(-1420) { gap = rect(51, 47, center: [521, 533], corner: 7) }\n  tow_hole = cut(tow_plan, depth: 560)\n'
    part('rear_bumper_center','リアバンパー中央',BODY,b,'PP',INJ)
FOGCUT='  // fog lamps\n  sketch fog_plan on xz(1950) { fogs = circle(d: 142, center: [%.1f, %.1f]) + circle(d: 142, center: [%.1f, %.1f]) }\n  fog_holes = cut(fog_plan, depth: 560)\n'%(abs(FOGF[0]),FOGF[1],-abs(FOGF[0]),FOGF[1])
def front_bumper():
    zs=np.r_[np.linspace(206,262,5)[:-1],np.linspace(262,372,11)[:-1],np.linspace(372,600,8)[:-1],np.linspace(600,800,9)]
    yl=lambda z: -1405 if z>640 else -1478
    def pp(d=0,zz=zs,yl=-1400,n=27,**k): return plan_patch(True,zz,yl,n,d=d,**k)
    b=skin(pp())+'  // side edges and wheel arches\n'+cutout('sides',YS,path(off(FB_S,-GAP)))
    b+='  // rounded lower corners, as in the front view\n'+cutout('corners','xz',path(sym(poly(fr('637.5,300* 60,300* 60,760* 143,770 147,800 151,825 158,847 170,866 190,880 215,887 260,888* 637.5,888*')))))
    b+='  // hood and grille opening\n'+frontcut('grille_gap',path(sym(FB_UP)))+lampcut(True,True)
    b+='  // stepped centre\n'+frontcut('step',path(sym(REC1)))
    part('front_bumper','フロントバンパー',BODY,b,'PP',INJ)
    z2=np.r_[np.linspace(290,372,8)[:-1],np.linspace(372,690,12)]
    b=skin(pp(7.4,z2,-1500,24),t=5)+cutout('edge','xz',path(off(sym(REC1),7)))+'  // inner step\n'+frontcut('inner',path(sym(REC2)))
    part('front_bumper_step','フロントバンパー段差部',BODY,b,'PP',INJ)
    zg=np.r_[np.linspace(316,372,7)[:-1],np.linspace(372,690,12)]
    b=skin(pp(13.4,zg,-1530,24),t=5)+cutout('edge','xz',path(off(sym(REC2),6)))+'  // centre panel\n'+frontcut('inner',path(off(sym(REC3),-5)))+'  // lower air intake\n'+frontcut('intake',path(sym(INTAKE)))+FOGCUT
    part('front_bumper_groove','バンパー溝部',TRIM,b,'PP','made by injection_mold')
    z3=np.linspace(345,612,12)
    b=skin(pp(3,z3,-1560,22),t=5)+cutout('edge','xz',path(sym(REC3)))
    b+=FOGCUT+'  // towing eye cover\n  sketch tow_plan on xz(1950) { gap = rect(55, 70, center: [-441, 507], corner: 7) }\n  tow_hole = cut(tow_plan, depth: 560)\n'
    part('front_bumper_center','フロントバンパー中央',BODY,b,'PP',INJ)
HM=float(proj(on_front(np.array([691.]),np.array([865.])),FO,FU)[0,0])
def lamps():
    zs=np.r_[np.linspace(712,880,9)[:-1],np.linspace(880,938,7)]
    R=plan_patch(True,zs,lambda z:-1310,20,xmin=360,d=0)
    s=FF+'  // lamp outline\n  sketch edge_plan on lamp_view { outline = %s }\n  edge = cut(edge_plan, outside: true)\n'
    inn=off(HLP,-15)
    b=skin(R,t=6)+s%path(off(HLP,-GAP+.5))+'  // lens opening\n  sketch lens_plan on lamp_view { lens = %s }\n  lens = cut(lens_plan)\n'%path(inn)
    part('headlamp','ヘッドランプ外枠',TRIM,b,'ABS','made by injection_mold')
    b=skin(inward(R,1.5),t=7)+s%path(off(inn,-1))+'  // position lamp\n'+'  sketch marker_plan on %s { marker = rect(38, 54, center: [%s, 865], corner: 7) }\n  marker = cut(marker_plan)\n'%('lamp_view','%.0f'%HM)
    part('headlamp_lens','ヘッドランプレンズ','#c3ced4',b,'PC','made by injection_mold')
    b=skin(inward(R,.5),t=7)+FF+'  // marker outline\n  sketch edge_plan on lamp_view { outline = rect(35, 51, center: [%.0f, 865], corner: 6) }\n  edge = cut(edge_plan, outside: true)\n'%HM
    part('headlamp_marker','ポジションランプ','#e08a2c',b,'PC','made by injection_mold')
    zs=np.linspace(786,1040,14); R=plan_patch(False,zs,lambda z:1560,18,xmin=440,d=0)
    t=RF+'  // lamp outline\n  sketch edge_plan on lamp_view { outline = %s }\n  edge = cut(edge_plan, outside: true)\n'
    inn=off(TLP,-19)
    b=skin(R,t=6)+t%path(off(TLP,-GAP+.5))+'  // inner lens\n  sketch lens_plan on lamp_view { lens = %s }\n  lens = cut(lens_plan)\n'%path(inn)
    part('tail_lamp','テールランプ外周','#8e2229',b,'PMMA','made by injection_mold')
    part('tail_lamp_lens','テールランプレンズ','#c8363a',skin(inward(R,-1.5),t=7)+t%path(off(inn,-1)),'PMMA','made by injection_mold')
if __name__=='__main__':
    for n in ['uniside','fender2','skirt','hood','cowl','windshield','roof','spoiler','rear_glass','tailgate','rear_bumper','front_bumper','lamps']:
        if want(n): globals()[n]()
