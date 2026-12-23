from build import *
from master import ss as ss_
import build as BB
HAND=poly(sYZ([(489.5,553),(525,553),(525,566.5),(489.5,566.5)])).buffer(-32).buffer(32)
def explicit(ys,zf,n,w=None):
    """grid straight from the side surface; zf(y) -> (top, bottom)"""
    c=[]
    for y in ys:
        a,b=zf(y); t=np.linspace(0,1,n) if w is None else w; z=a+(b-a)*t; c.append(np.stack([M.Sside(y,z,'door' if M.MODE=='door' else 'rear')+0*z,0*z+y,z],-1))
    return np.stack(c,1)
def door():
    setmode('door'); w=np.r_[np.linspace(0,.3,12)[:-1],np.linspace(.3,1,12)]
    R=explicit(np.linspace(-790,490,24),lambda y:(float(zbelt(y))+16,140),23,w)
    D=DOOR.buffer(-2); top=Polygon(np.r_[GREENLINE,[(1500,2000),(-2200,2000)]]).buffer(0)
    hc=cut(SIDE,HAND.buffer(1),note='handle recess')
    splitcol('door',{'':'ドア上部','_lower':'ドア'},(R,''),[('',GREEN,top)],D.intersection(top),SIDE)
    W=D.difference(top); part('door_lower','ドア',WHITE,skin(crop(R,'yz',W))+out(SIDE,big(W.buffer(-.45)),.35)+hc)
    r=explicit(np.linspace(170,390,8),lambda y:(675,560),6); part('door_handle','ドアハンドル座',WHITE,skin(r,t=3,d=5)+out(SIDE,HAND.buffer(-.5)))
    p=poly(sYZ([(492.5,556),(516.5,556),(516.5,563.3),(492.5,563.3)])).buffer(-14).buffer(14); part('door_paddle','ドアハンドル',RIMC,skin(r,t=7,d=-3)+out(SIDE,p),'"6061 aluminum"','made by machine')
QL=np.r_[[(530,530.5)],crom([(530,530.5),(536.5,534),(540.8,540),(542.3,550),(540.5,567),(535,587),(527,605),(518,622),(510,633)],8)[1:],[(500,640.3)]]
QUART=poly(sYZ(np.r_[QL,[(500,642.4),(606,642.4),(609.5,646),(610.5,651),(610.5,657),(640,661),(700,661),(757.5,624.5),(784,624.5),(781.3,616),(780.2,600),(779.3,577),(778,571),(790,571),(790,470),(636,470),(633,524.2),(600,526.2),(560,528.6)]]))
PF=poly(sYZ([(535.5,641),(535.5,638.2),(550,635.7),(607,624.4),(640,621.5),(640,670),(535.5,670)])); PR=poly(sYZ(np.r_[[(735,576)],crom([(748,575),(755,573.5),(765,571),(772,568),(779,564.5),(790,558)],8),[(800,558),(800,640),(735,640)]]))
GQ=poly(sYZ(np.r_[crom([(525,547.2),(545,547),(562,546.5),(575,544.5),(590,540),(610,534.5),(632,528),(645,523.5),(662,516)],8),[(662,460),(525,460)]]))
CREST=lambda: poly(tr(sYZ,"613,543.5 630,539 650,535.8 670,533.4 690,532.6 710,533.2 730,535 749,538.4",False)) 
def quarter():
    from master import ss
    setmode('rear'); ys=np.r_[np.linspace(232,1000,20)[:-1],np.linspace(1000,1560,15)[:-1],np.linspace(1560,1782,8)]
    R=fan_y(ys,lambda y:float(np.interp(y,[232,900,1100,1500,1785],[690,570,470,460,430])),52,40,560)
    w_=lambda y,z: ss(470,560,y)*(1-ss(1480,1640,y))*ss(540,620,z); S_=R.copy()
    for j,y in enumerate(ys):
        k=np.exp(-.5*((ys-y)/75)**2)*np.gradient(ys); d_=ys-y; m0,m1,m2=k.sum(),(k*d_).sum(),(k*d_*d_).sum(); q=k*(m2-m1*d_)/(m0*m2-m1*m1); v=np.einsum('j,ijk->ik',q,R); S_[:,j]=R[:,j]+(v-R[:,j])*np.array([1,0,1])*w_(y,R[:,j,2])[:,None]
    print('fender evened out by up to %.1f mm'%np.linalg.norm(S_-R,axis=-1).max()); R=S_
    top=big(unary_union([CABT.intersection(B(-900,938,900,2000)),DECK,B(-440,900,440,1800),B(-516,1688,516,1900),B(-560,200,560,1000)])).buffer(2.1)
    ln=LineString(tr(sYZ,"616,542.6 630,539 650,535.8 670,533.4 690,532.6 710,533.2 730,535 748,538.2",False)).buffer(2.4)
    c=cut(SIDE,ARCHR,note='wheel arch')+cut(SIDE,SLIT,note='air inlet behind the door')+cut(TOP,big(top),note='room for the cabin and rear deck')+TV.cutter(TL.buffer(2),note='room for the tail lamp')
    splitcol('quarter',{'_purple_front':'リアフェンダー前下部','_purple_rear':'リアフェンダー後下部','_green':'リアフェンダー緑部','':'リアフェンダー'},(R,c),[('_purple_front',PURPLE,PF),('_purple_rear',PURPLE,PR),('_green',GREEN,GQ)],QUART.buffer(-2,join_style='mitre').difference(ARCHR.buffer(-30)),SIDE)
    W=QUART.buffer(-2,join_style='mitre').difference(ARCHR.buffer(-30)).difference(unary_union([PF,PR,GQ]))
    part('quarter','リアフェンダー',WHITE,skin(crop(R,'yz',big(W)))+out(SIDE,big(big(W).buffer(-.45,join_style='mitre')),.35)+c)
    S=fan_y(np.linspace(355,520,7),lambda y:700,130,14,430); part('quarter_inlet','側面インテーク奥板',TRIM,skin(S,t=3,d=22)+out(SIDE,big(SLIT.buffer(9).intersection(B(0,161,2000,900)))),ABS,INJ)
def sill():
    b='  // rocker section run along the side\n  sketch section on xz(710) { outline = polygon([[846, 56], [905, 56], [917, 66], [917, 134], [911, 146], [882, 157], [846, 157]]) }\n  rocker = extrude(section, 1524, down: true)\n'
    part('sill','サイドシル',PURPLE,b)
    p=poly(sYZ(np.r_[[(322,645.6),(605,645.6)],crom([(605,645.6),(608.5,648),(608.5,654),(605,656.6)],5)[1:],[(322,656.6)]]))
    part('sill_strip','サイドシル帯',TRIM,'  // flat band on the rocker\n  sketch band_plan on yz(917.5) { outline = %s }\n  band = extrude(band_plan, 3)\n'%path(p),'PVC','made by cut')
    v=poly(sYZ(np.r_[[(288,612.9),(311.2,612.9)],crom([(311.2,612.9),(313.2,628),(316,638),(319.2,644)],6)[1:],[(319.2,661),(291.5,661)],crom([(291.5,661),(289.3,650),(288.6,635),(288,612.9)],6)[1:-1]])).difference(ARCHF.buffer(1))
    part('side_vent','フェンダー後部ダクト',TRIM,'  // flat duct side behind the front wheel\n  sketch duct_plan on yz(918) { outline = %s }\n  duct = extrude(duct_plan, 8)\n'%path(big(v)),made='made by layup')
# ---- cabin
def cabcurve(s): return s
setmode('cabin')
_e=sYZ(crom([(541,479.5),(560,488.3),(575,496.8),(590,508),(605,521)],6)); _E=on_side(_e[:,0],_e[:,1]); _t=np.linspace(0,1,len(_E)); _l=_E[0,0]+(_E[-1,0]-_E[0,0])*(_E[:,1]-_E[0,1])/(_E[-1,1]-_E[0,1]); _b=(_E[:,1]-_E[0,1])/(_E[-1,1]-_E[0,1]); _b=_b*(1-_b)
RGS=np.stack([_l+_b*((_E[:,0]-_l)@_b)/(_b@_b),_E[:,1]],-1); _z=on_top(RGS[:,0],RGS[:,1])[:,2]      # smooth edge between rear glass and quarter window: top view, then the height for the side view
RQ=poly(np.r_[tr(sYZ,"541,479.5* 545.5,486 549.5,497 551.5,508 552.7,518 555,522 560,523.3 580,522.8 605,521",False),np.stack([RGS[:,1],_z],-1)[::-1][1:-1]])
RGB=tXY(crom([(652,236),(651,205),(646.5,172),(637,150),(624,138)],8)); RGB=np.r_[RGB,crom(np.r_[RGB[-1:],[[RGS[-1,0]-14,RGS[-1,1]+22]],RGS[-1:]],6)[1:]]
RGLASS=big(halfpoly(tc(ROOF_R)[::-1],RGS,RGB[::-1][1:]).buffer(-30).buffer(30))
HEAD=halfpoly(tc(WS_T)[::-1],tc("412,151 420.5,153"),tc(ROOF_F)[::-1][1:])
RFB=tc(RF_B)
def ringpart(n,title,R,P,w,t,d):
    part(n,title,TRIM,skin(R,t=t,d=d)+out(TOP,P.buffer(-1.8))+cut(TOP,P.buffer(-w),note='glass opening'),'PVC','made by injection_mold')
FLOAT='"Glass" (density: 2500 kg/m3)'; GM='made by "float glass"'
def screens():
    setmode('cabin'); ys=ctr(-985,-200,46); XM=interp([-985,-900,-780,-640,-500,-200],[400,520,640,703,680,560]); R=symm(taper(np.r_[np.linspace(0,.8,11)[:-1],np.linspace(.8,1,6)],ys,XM))
    ringpart('windshield_seal','フロントガラス枠',R,WIND,20,5,0); g_=big(WIND.buffer(-21))
    y1=tc("365,236 366,205 369,170 376.5,134 379,122"); y2=tc("384.5,236 385.5,205 388,170 393.5,136 395.5,122")
    up=lambda c: halfpoly(c,np.array([[900,c[-1][1]],[900,0],[0,0.]]))
    a,b=up(y1),up(y2); gl=g_.difference(a); ye=g_.intersection(a).difference(b); wh=g_.intersection(b)
    part('windshield','フロントガラス',GLASS,skin(crop(R,'xy',big(gl)),t=5,d=.5)+out(TOP,big(gl).buffer(-.3)),FLOAT,GM)
    part('banner_yellow','フロントガラス帯 黄',YELLOW,skin(crop(R,'xy',big(ye)),t=5,d=.5)+out(TOP,big(ye).buffer(-.3)),FLOAT,GM)
    part('banner_white','フロントガラス帯 白',WHITE,skin(crop(R,'xy',big(wh)),t=5,d=.5)+out(TOP,big(wh).buffer(-.3)),FLOAT,GM)
    xs=np.r_[np.linspace(0,160,5)[:-1],np.linspace(160,190,3)[:-1],np.linspace(190,470,8)[:-1],np.linspace(470,525,4)]; ys=ctr(-222,520,44); part('roof','ルーフ',GREEN,skin(symm(topgrid(xs,ys)))+out(TOP,ROOF.buffer(-2)))
    xs=np.linspace(0,540,15); ys=ctr(-262,-165,20); part('roof_header','ルーフ前縁',GREEN,skin(symm(topgrid(xs,ys)))+out(TOP,HEAD.buffer(-2)))
    ys=ctr(440,1045,46); XM=interp([440,600,800,900,1045],[530,600,625,590,480]); R=symm(taper(np.r_[np.linspace(0,.75,10)[:-1],np.linspace(.75,1,8)],ys,XM))
    ringpart('rear_glass_seal','リアガラス枠',R,RGLASS,26,5,0); part('rear_glass','リアガラス',GLASS,skin(R,t=5,d=.5)+out(TOP,RGLASS.buffer(-26.6)),FLOAT,GM)
CABOPEN=big(unary_union([p.buffer(2) for p in (WIND,HEAD,ROOF,RGLASS)]))
FRAME=poly(sYZ([(317,541),(345,538.9),(400,536.6),(500,531.9),(528,530.1),(560,528.4),(600,526),(616.5,525.2),(616.5,440),(317,440)]))
BELT=interp(*sYZ([(400,536.6),(500,531.9),(528,530.1),(560,528.4),(600,526),(633,524)]).T)
def xrear(y): setmode('rear'); r=on_side(y,BELT(y))[...,0]; setmode('cabin'); return r
def frame():
    setmode('cabin'); ys=np.r_[np.linspace(-735,-420,11)[:-1],np.linspace(-420,420,20)[:-1],np.linspace(420,876,14)]
    R=fan_y(ys,lambda y:float(np.interp(y,[-735,-600,-200,450,950],[600,560,440,430,430])),715,24,520)
    Xr=xrear(ys); Q=[]
    for j,y in enumerate(ys):
        if y<200: Q.append(resamp(R[:,j],(lambda k: (1-k)*np.linspace(0,1,23)+k*np.r_[np.linspace(0,.76,17),np.linspace(.76,1,7)[1:]])(float(ss_(-350,100,y))))); continue
        b0=float(BELT(y)); c=R[:,j]; xc=np.interp(b0+6,c[::-1,2],c[::-1,0]); w0=Xr[j]-3-xc; w=max(12.,w0); lo_=c[c[:,2]<=b0+24]; c=c[c[:,2]>b0+24]; r_=min(18,w*.7); k0=np.array([xc,y,b0+6.]); k1=k0+[r_,0,0]; tt=np.linspace(0,1,5)[1:,None]; e_=float(ss_(8,20,w0))
        Q.append(np.r_[resamp(c,17),(1-e_)*resamp(np.r_[c[-1:],lo_],7)[1:]+e_*np.r_[c[-1]*(1-tt)**2+2*k0*tt*(1-tt)+k1*tt**2,[k0+[r_+(w-r_)*.5,0,-.3],k0+[w,0,-.6]]]]); print('ledge',round(y),round(w0,1),end='; ')
    R=np.stack(Q,1)
    b=skin(R)+out(SIDE,FRAME.buffer(-2,join_style='mitre'))+cut(TOP,CABOPEN,note='room for the roof and the glass')+cut(SIDE,WIN.buffer(1),note='side window')+cut(SIDE,RQ.buffer(1),note='rear quarter window')
    part('cabin_frame','キャビン側面',GREEN,b)
    ys=np.linspace(-590,420,22); r=fan_y(ys,lambda y:float(np.interp(y,[-600,-300,420],[600,500,500])),715,18,520)
    part('window_trim','サイドガラス枠',TRIM,skin(crop(r,'yz',WIN),t=5,d=1)+out(SIDE,WIN.buffer(-1))+cut(SIDE,WIN.buffer(-17),note='glass opening'),'PVC','made by injection_mold')
    part('side_glass','サイドガラス',GLASS,skin(crop(r,'yz',WIN),t=5,d=2)+out(SIDE,WIN.buffer(-17.8)),'PC','made by thermoform')
    ys=np.linspace(440,815,14); r=fan_y(ys,lambda y:440,790,18,520); part('quarter_window','リアクォーターパネル',TRIM,skin(r,t=4,d=7.5)+out(SIDE,big(RQ.buffer(6))),'PC','made by thermoform')
    A=RGB[RGB[:,1]>=862]; A=np.r_[A,[[np.interp(862,RGB[::-1,1],RGB[::-1,0]),862]]]; nA=np.stack([np.gradient(A[:,1]),-np.gradient(A[:,0])],-1); nA/=np.linalg.norm(nA,axis=1)[:,None]; nA*=np.sign((nA@[.5,1]).sum()); A=resamp(np.maximum(A+2.2*nA,[0,0]),22)
    yb=np.array([930,908,885,862.]); xb=xrear(yb)-3; B1=RFB[RFB[:,1]>945]; nB=np.stack([np.gradient(B1[:,1]),-np.gradient(B1[:,0])],-1); nB/=np.linalg.norm(nB,axis=1)[:,None]; nB*=np.sign((nB@[.5,1]).sum()); B_=resamp(np.r_[np.maximum(B1-2.2*nB,[0,0]),np.stack([xb,yb],-1)],22)
    setmode('cabin'); za=on_top(A[:,0],A[:,1])[:,2]; setmode('rear'); zb=on_top(B_[:,0],B_[:,1])[:,2]; zb[-4:]=np.maximum(zb[-4:],BELT(B_[-4:,1])+4)
    t=np.linspace(0,1,6)[:,None]; G=np.stack([A[None,:,k]*(1-t)+B_[None,:,k]*t for k in (0,1)]+[za*(1-t)+zb*t+18*t*(1-t)],-1); print('rear rim',np.round(np.c_[A,za,B_,zb])[::3]); setmode('cabin')
    part('rear_frame','リアガラス下枠',GREEN,skin(symm(G)))
def deck():
    setmode('rear'); ys=ctr(1010,1762,40); R=symm(taper(np.linspace(0,1,17),ys,lambda y:float(np.interp(y,[1010,1100,1762],[600,600,505]))))
    part('rear_deck','リアデッキ',WHITE,skin(R)+out(TOP,DECK.buffer(-2))+cut(TOP,big(unary_union([LID.buffer(2),B(-368,1700,368,1800)])),note='engine lid'))
    v=[poly(tXY([(681,191),(693.5,191),(693.5,228),(681,228)])).buffer(-8).buffer(8)]; s=[B(77,(x-454)*5.28-8.5,262,(x-454)*5.28+8.5).buffer(-7).buffer(7) for x in (706.8,713.6,720.4,727.2,734,740.8,747.6,754.2)]
    ops=[q for p in v+s for q in both(p)]
    r=symm(taper(np.linspace(0,1,11),ys[3:],lambda y:400)); part('engine_lid','エンジンフード',WHITE,skin(r)+out(TOP,LID.buffer(-2))+cutm(TOP,ops,note='vents and slots'))
    part('lid_mesh','エンジンフード通気口',TRIM,skin(symm(taper(np.linspace(0,1,9),ctr(1175,1290,20),lambda y:300)),t=3,d=9)+out(TOP,B(-280,1185,280,1280)),ABS,INJ)
    xs=np.linspace(-236,236,13); a=on_top(xs,1172+0*xs-.00009*xs**2*2); c=on_top(xs,1194+0*xs-.00009*xs**2*2); n=normal(a)
    q=np.stack([c+n*9,a+n*9]); part('high_brake_lamp','ハイマウントストップランプ',RED,'  // bar lamp lying on the deck below the rear glass\n  lens = skin(%s, back: %s)\n'%(grid(q),grid(np.stack([c+n*1,a+n*1]))),'PMMA',INJ)
def rear_rows():
    setmode('rear'); zs=np.r_[np.linspace(222,300,5)[:-1],np.linspace(300,430,7)[:-1],np.linspace(430,560,8)[:-1],np.linspace(560,738,9)]
    return zs,wrap_z(zs,False,1640,28)
def rear():
    zs,R=rear_rows(); dk=cut(TOP,big(unary_union([DECK,LID,B(-480,1500,480,1700)])).buffer(2),note='room for the rear deck'); lam=TV.cutter(TL.buffer(2),note='room for the tail lamps')+TV.cutter(TL.buffer(2),mirror=True,note='same on the other side')
    z0=rXZ((0,558.1))[1]
    part('tail_panel','リアパネル',WHITE,skin(crop(R[:11],'xz',B(-520,z0,520,738)))+out('xz(-1300)',Polygon([(-540,z0+2),(540,z0+2),(540,z0+12),(514.5,z0+60),(514.5,737),(-514.5,737),(-514.5,z0+60),(-540,z0+12)])).replace('outside: true','outside: true')+dk+lam)
    lo=rXZ([(905,624.3),(936,624.3),(968.6,624.3)]); full=sym(poly(np.r_[[(-.5,z0-2),(960,z0-2)],[(960,lo[0][1])],lo,[rXZ((968.8,622.4)),rXZ((983,622.4)),(-.5,rXZ((0,622.4))[1])]]))
    full=big(full.difference(ARCHD)); pw=poly(rXZ([(1083,593.5),(948.8,593.5),(946,588),(930,578),(921,567),(915,568),(890,568),(890,650),(1083,650)])); pw=sym(pw)
    qs=poly(sYZ(np.r_[[(700,571),(778,571),(779.3,577),(780.2,600),(781.3,616),(784,624.5),(784,660),(700,660)]])).buffer(2.); up=poly(sYZ([(700,400),(790,400),(790,571.4),(700,571.4)])).buffer(2.)
    c=cut(SIDE,qs,note='joint with the rear fender')+cut(SIDE,up,note='above the joint')+cutm(REAR,both(OUTL.buffer(1)),900,'side outlets')+lam
    w=full.difference(pw); p=full.intersection(pw)
    part('rear_bumper','リアバンパー',WHITE,skin(crop(R,'xz',big(w)))+out(REAR,big(big(w).buffer(-.45)),.4)+c+cut(REAR,SLOTM,900,note='mesh slot'))
    for q in sorted(p.geoms,key=lambda g:g.centroid.x) if hasattr(p,'geoms') else [p]:
        if q.centroid.x>10: part('rear_bumper_purple','リアバンパー紫部',PURPLE,skin(crop(wrap_z(zs,False,1675,26,xmin=300),'xz',q))+out(REAR,big(q.buffer(-.45)),.4)+c)
    rear_x=lambda e: on_rear(e[:,0],e[:,1],1100)
    fitmesh('rear_outlet','リアサイドアウトレット',OUTL.intersection(B(0,0,878,2000)),rear_x,'y',30,21,3.4,45,0); 
    s=SLOTM; fitmesh('rear_slot','リア中央メッシュ',s,rear_x,'y',16,16,3,45)
    a=big(ARCHD.intersection(B(-600,rXZ((0,621.5))[1],600,700))); mesh('diffuser_mesh','リア下部メッシュ',sc_(a.buffer(-1.5),-1,1,origin=(0,0)),(0,1836,0),(0,1,0),(-1,0,0),22,3.4,45)
    b_=B(-603,rXZ((0,631))[1],603,rXZ((0,623))[1]); mesh('lower_mesh','リア下部メッシュ帯',b_,(0,1898,0),(0,1,0),(-1,0,0),22,3.4,45)
BB.MIRX=['rear_bumper_purple']
if __name__=='__main__':
    for n in sys.argv[1:] or ['door','quarter','sill','screens','frame','deck','rear']: globals()[n]()
    print(DONE)
