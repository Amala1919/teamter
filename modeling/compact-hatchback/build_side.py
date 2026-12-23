from outlines import *
GAP=2.0; T=6
def skin(rows,name='panel',t=T):
    """solid layer between the traced surface and its copy t mm further in"""
    rows=np.asarray(rows); 
    return '  // shape traced from the four-view drawing\n  %s = skin(%s, back: %s)\n'%(name,grid(rows),grid(inward(rows,t)))
TP=''
def cutout(n,plane,shape): return sketch(n+'_plan',plane,shape)+'  %s = cut(%s_plan, outside: true)\n'%(n,n)
def cutin(n,plane,shape,depth=None): return sketch(n+'_plan',plane,shape)+'  %s = cut(%s_plan%s)\n'%(n,n,', depth: %g'%depth if depth else '')
def rng(p,m=14): b=p.bounds; return b[0]-m,b[1]-m,b[2]+m,b[3]+m
YS='yz(950)'
def topz(p,pad=26):
    """height of the outline's top edge over y, as a smooth function"""
    y0,z0,y1,z1=p.bounds; ys=np.linspace(y0,y1,40); v=[]
    for y in ys:
        c=p.intersection(LineString([(y,z0-9),(y,z1+9)])); v.append(c.bounds[3] if not c.is_empty else np.nan)
    v=np.array(v); ok=~np.isnan(v); f_=PC(ys[ok],v[ok]); a,b=ys[ok][[0,-1]]
    return lambda y: float(f_(np.clip(y,a,b)))+pad
def ygrid(a,b,d): return np.linspace(a,b,max(4,int(round((b-a)/d))+1))
def front_door():
    h=topz(FD); R=side_patch(ygrid(-790,392,31),lambda y:(480,max(h(y),zbelt(y)+80)),9,38,268,zbelt)
    win=WF
    b=TP+skin(R)
    b+='  // door edge, 2 mm inside the gap line\n'+cutout('edge',YS,path(off(FD,-GAP)))
    b+='  // window opening, with the pillar trim and belt strip\n'+cutin('window',YS,path(win))
    part('front_door','フロントドア',BODY,b)
def rear_door():
    h0=topz(RD); h=lambda y:h0(max(y,385)); R=side_patch(ygrid(262,1337,31),lambda y:(480,max(h(y),zbelt(y)+45)),9,38,268,zbelt)
    win=WR
    b=TP+skin(R)
    b+='  // door edge, 2 mm inside the gap line\n'+cutout('edge',YS,path(off(RD,-GAP)))
    b+='  // window opening, with the pillar trim and belt strip\n'+cutin('window',YS,path(win))
    part('rear_door','リアドア',BODY,b)
def window_trim(name,title,D,W,glasses,y0,y1):
    h0=topz(D,14); h=lambda y:h0(max(y,385)) if D is RD else h0(y); R=side_patch(ygrid(y0,y1,48),lambda y:(480,max(h(y),zbelt(y)+40)),8,6,965,zbelt)
    o=off(big(off(W,-1.5).intersection(off(D,-GAP))),0)
    b=skin(R)+'  // fills the window opening of the door\n'+cutout('edge',YS,path(o))
    for k,gl in enumerate(glasses): b+='  // window\n'+cutin('window_%d'%k,YS,path(gl))
    part(name,title,TRIM,b,'ABS','made by injection_mold')
def side_glass():
    h=topz(FD,0); R=side_patch(ygrid(-745,330,54),lambda y:(480,max(h(y),zbelt(y)+40)),8,3,985,zbelt,d=8.3)
    part('front_side_glass','フロントドアガラス',GLASS,skin(R,t=4)+cutout('edge',YS,path(big(off(FG,9).intersection(off(FD,-7))))),'"Glass" (density: 2500 kg/m3)','made by "float glass"')
    h0=topz(RD,0); h=lambda y:h0(max(y,385)); R=side_patch(ygrid(300,1240,50),lambda y:(480,max(h(y),zbelt(y)+40)),8,3,985,zbelt,d=8.3)
    al=big(unary_union([RG,QG,poly(tr(sYZ,"498,178* 512,177* 534,398* 520,398*")).buffer(2)]).buffer(9))
    part('rear_side_glass','リアドアガラス',GLASS,skin(R,t=4)+cutout('edge',YS,path(big(al.intersection(off(RD,-7))))),'"Glass" (density: 2500 kg/m3)','made by "float glass"')
def fender():
    ys=np.r_[np.linspace(-1660,-1540,5)[:-1],np.linspace(-1540,-690,31)]
    R=side_patch(ys,lambda y:(np.interp(y,[-1660,-1100,-860,-690],[630,650,700,728]),1032),0,30,205)
    b=TP+skin(R)
    hood=box=Polygon([(-10,-2000),(676,-2000)]+[tuple(p) for p in tr(tXY,"1960,233 1875,233 1700,228 1686,231 1672,238 1664,247 1640,226 1600,206 1548,197 1515,193*",False)]+[(745,-700),(-10,-700)])
    b+='  // door gap, bumper gap and sill joint\n'+cutout('edge',YS,path(off(FENDER,-GAP)))
    b+='  // wheel arch\n'+cutin('arch',YS,path(ARCHF))
    b+='  // room for the hood and cowl\n'+cutin('hood_gap','xy',path(off(poly(hood),GAP)))
    b+='//LAMP\n'
    b+='  // side marker lamp\n'+cutin('marker',YS,path(off(SIDEMARK,1)))
    part('front_fender','フロントフェンダー',BODY,b)
if __name__=='__main__':
    front_door(); rear_door(); side_glass(); window_trim('front_window_trim','フロント窓枠',FD,WF,[FGv],-790,390); window_trim('rear_window_trim','リア窓枠',RD,WR,[RG,QG],262,1337)
