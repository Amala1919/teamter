"""Surfaces of the picture `q_fork`, made to lie where they lie: paving in the coordinates of the ground, the front posts unrolled. fork_tex.py [names]"""
import sys,os,json; H_=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H_+'/../tex',H_]
from tx import *; import tx,p07; from s_paint import coat,cracks,knocks,grey_wood
V=np.array(json.load(open(H_+'/fork.json'))['v']); CAM,zz,_,_,_=p07.parts(V); S_=lambda a,b,x:smooth(a,b,x)
def view(x,y):
    """pixel of the photograph where a point of the ground stands"""
    P=np.stack([x,y,zz(x,y)],-1).astype(float); p,w=CAM.see(P); return p[...,0].astype(f4),p[...,1].astype(f4)
g_=lambda x,m,s:np.exp(-((x-m)/s)**2/2)
def granite(t,worn,dirt,big=.0088,base=.215,amp=1.12,relief=1.,strokes=None):
    """hammered granite, brightness and relief in one piece: pale broken tips, hollows with dirt, every mineral grain a little different; worn 0..1 = tips rubbed together to a pale smooth face. In the photograph such stone runs over a factor of ten from the hollows to the tips"""
    a=t.band(big,.50,1.,1.3); b=t.band(big*2.4,.5); f=t.noise(.0042,.0011,.25); s=t.band(.0040,.45); x=(.70*a+.30*b+.50*s if strokes is None else strokes+.25*b+.35*s); x=-x/x.std(); x=x-.16*(x*x-1); x=np.where(x>1.,1.+(x-1)*.55,x); sp=t.cells(.0036,.5)[2]; n=int(sp.max())+1; gr=t.per(sp,n,0,1)
    k=mix(f4(amp),f4(amp*.34),worn); l=k*x+.34*(gr-.5)*2+.16*f+.15*t.noise(.35,.04,.8); v=mix(f4(base),f4(base*1.42),worn)*2.**l; v=np.where(gr>.93,np.maximum(v,mix(v,f4(.60),f4(.55))),v); v=np.clip(v,.016,.66); lo=S_(.0,-1.6,x)*(1-.6*worn); c=rgb(A(.995,1.,1.075),v); c=mix(c,c*A(1.16,.97,.90),lo*.8); film=S_(-.6,2.,t.crumb(.16)+1.2*dirt-.4); c=mix(c,c*A(.50,.45,.42),film*dirt*.75)
    return c,relief*(mix(f4(.72),f4(.22),worn)*x+.05*f+.3*t.band(.05,.5)),np.clip(.80+.05*f-.12*worn-.06*np.clip(x,0,2),.45,.95),lo
@layer('q7_front',4.4,2.2,4096,porous=.5,moss=.05,dirt=.0,micro=.0,macro=.15,vary=.0,note='front paving of q_fork in the coordinates of its ground: u = x + 2.2, v = y - 1.5 (metres)')
def q7_front(t):
    px,py=view(t.X-2.2,t.Y+1.5); n=t.noise(.30,.03,.7); n2=t.noise(.16,.02,.8); py=py+16*n; px=px+38*t.noise(.35,.05,.8); near=S_(800,826,py); g1=S_(724,748,py)*S_(826,800,py)
    worn=np.clip(g1*(.95*S_(300,400,px)*S_(1010,900,px)+.62*S_(300,215,px)+.5*S_(1000,1050,px))+.25*n2+.10*S_(700,712,py)*S_(760,744,py)*g_(px,640,150)*3,0,1)*(1-.8*near)
    dirt=np.clip(S_(752,716,py)*(.75+.35*n)*S_(1085,990,px)+.55*S_(.55,1.5,n2+.6*n)*(1-near)+.06,0,1); c1,h1,r1,_=granite(t,worn,dirt,.0060,base=.262,amp=.66); c2,h2,r2,_=granite(t,.25*worn,.5*dirt,.0084,base=.275,amp=.88); k=np.clip(near*(.8+.3*n2),0,1); c=mix(c1,c2,k); damp=S_(.5,1.7,t.crumb(.33,1.8)+.4*n); c=mix(c,c*A(.60,.57,.55),damp*.55*(1-.5*near)); return dict(col=c,h=h1*(1-k)+h2*k,rough=np.clip(r1*(1-k)+r2*k-.18*damp,.35,.95))
@layer('q7_kerb',2.,2.,2048,porous=.5,moss=.1,dirt=.0,micro=.0,macro=.3,vary=.2)
def q7_kerb(t): n=t.noise(.35,.04,.7); c,h,r,_=granite(t,np.clip(.25+.22*n,0,1),np.clip(.55+.3*t.noise(.25,.03),0,1)); return dict(even=.4,reach=.3,col=c,h=h,rough=r)
@layer('q7_way',2.,2.,4096,porous=.5,moss=.1,dirt=.0,micro=.0,macro=.35,vary=.2,note='paving inside the tunnels: trodden, dirt in the hollows')
def q7_way(t): n=t.noise(.45,.05,.7); c,h,r,_=granite(t,np.clip(.42+.20*n,0,1),np.clip(.42+.25*t.noise(.3,.03),0,1),.0078,base=.072,amp=1.22); c=c*A(1.085,.975,1.01); return dict(even=.5,reach=.35,col=c,h=h*.9,rough=r)
@layer('q7_chisel',1.2,1.2,2048,porous=.5,moss=.1,dirt=.0,micro=.0,macro=.3,vary=.2,note='slanting strokes of the pick')
def q7_chisel(t):
    wa=t.band(.0095,.40,1.,2.1); a=nd.rotate(np.tile(wa,(2,2)),-58,reshape=False,mode='wrap',order=1)[t.R//2:t.R//2+t.R,t.R//2:t.R//2+t.R].astype(f4); a/=a.std(); c,h,r,_=granite(t,np.clip(.10+.1*t.noise(.3,.05),0,1),np.full_like(a,.3),base=.125,amp=1.25,relief=1.5,strokes=.9*a); c=c*A(1.06,.98,1.01); return dict(col=c,h=h,rough=r)
def column(t,key,blobs):
    """weathered granite column, unrolled: u = round the post (0 towards the camera), v = height; blobs = clouds of lichen, soot and wet, given at pixels of the picture: (x, y, half width, half height, colour factor, strength)"""
    import p07_rows
    q=json.load(open(H_+'/fork_rows.json'))['stone_'+key]; x,y,r,le,_,_=q; sd=1 if key=='a' else -1; u=(t.X+t.w/2)%t.w-t.w/2; z=t.Y; face=np.arctan2(-y,-x); an=face+u/r; rr=r*(1-.028*z); P=np.stack([x+sd*le*z+rr*np.cos(an),y+rr*np.sin(an),float(zz(x,y))+z],-1).astype(float); p,w=CAM.see(P); hid=np.abs(u)>r*1.62; px,py=p[...,0].astype(f4),p[...,1].astype(f4)
    I=t.cells(.0025,.5)[2]; n=int(I.max())+1; g=t.per(I,n,0,1); f=t.noise(.0026,.0008,.2); s=t.band(.0034,.45); m=t.band(.020,.6); lump=t.band(.085,.6); v=.335*np.exp(.125*s+.09*f+.07*m+.05*lump); c=rgb(A(.99,1.,1.01),v); c=mix(c,A(.165,.160,.158),((g<.13)*.55).astype(f4)); c=mix(c,A(.56,.56,.56),((g>.88)*.38).astype(f4)); pit=S_(1.25,2.3,-s+.4*f-.25*m); c=mix(c,A(.12,.115,.105),pit*.45)
    wob=t.crumb(.14,2.2); wx,wy=7*t.noise(.16,.03,1.),26*t.noise(.25,.04,1.)
    for bx,by,sx,sy,col,k in blobs: e=np.exp(-(np.abs((px+wx-bx)/sx)**2.4+np.abs((py+wy-by)/sy)**2.4)); e=np.where(hid,.08,e); c=mix(c,c*A(*col),np.clip(e*(1+.22*wob),0,1)*k*.80)
    ru=.75*t.noise(.050,.008,.8,1,9)+.75*t.noise(.16,.02,.9,1,4); dark=S_(.25,1.9,ru)*np.interp(z,[0,.25,1.,3],[1.,.55,.60,1.]).astype(f4); c=mix(c,c*A(.60,.61,.50),dark*.42); li=S_(.9,2.1,-ru+.3*wob); c=mix(c,c*A(1.14,1.14,1.16),li*.40)      # rain runs down it, dark and pale
    thin=S_(1.3,1.9,t.noise(.011,.002,.5,1,40)); c=mix(c,c*A(.55,.53,.44),thin*.10); chip=S_(1.9,2.15,t.crumb(.030,1.3)); c=mix(c,rgb(A(1.,.99,.97),v*1.28),chip*.7); foot=np.exp(-np.clip((z-.112)/(.042+.018*wob),0,9)); c=mix(c,c*A(.36,.33,.27),np.clip(foot,0,1)*.85)
    return dict(col=c,h=.13*s+.07*m+.06*f+.9*lump-.30*pit-1.1*chip,rough=np.clip(.84+.05*f,.6,.95))
GR,BR,GY,LI,DK=(.66,.74,.40),(.70,.66,.50),(.74,.73,.74),(1.20,1.20,1.22),(.52,.52,.46)
PC_=dict(porous=.6,moss=.0,dirt=.0,micro=.0,macro=.2,vary=.0)
@layer('q7_column_a',1.5,3.,4096,**PC_)
def q7_column_a(t): return column(t,'a',[(6,150,26,330,GR,1.),(18,40,34,80,DK,.5),(104,150,22,190,(.80,.90,.55),.85),(70,60,30,110,LI,.45),(66,260,34,150,LI,.55),(62,470,40,110,LI,.45),(28,600,34,120,GR,1.),(38,700,30,90,BR,.8),(85,640,30,60,LI,.35),(80,730,45,40,(.80,.86,.60),.8),(112,500,12,220,(.9,.95,.75),.6)])
@layer('q7_column_b',1.5,3.,4096,**PC_)
def q7_column_b(t): return column(t,'b',[(1178,110,26,200,BR,1.),(1180,230,30,130,GR,1.),(1204,300,24,80,GR,.9),(1172,60,20,120,DK,.7),(1222,70,12,160,LI,.75),(1262,140,26,190,(.78,.80,.58),.9),(1186,430,32,100,GY,.9),(1240,420,40,110,(.95,.95,.92),.5),(1182,560,30,90,(.92,.94,.90),.5),(1236,620,34,110,GR,.95),(1262,560,20,120,BR,.5),(1200,720,40,40,BR,.55),(1175,660,20,80,(.85,.88,.70),.7)])
@layer('q7_collar',1.5,1.5,2048,porous=.6,moss=.3,dirt=.0,micro=.0,macro=.3,vary=.0)
def q7_collar(t):
    I=t.cells(.0029,.5)[2]; n=int(I.max())+1; u=t.per(I,n,0,1); f=t.noise(.0024,.0007,.2); s=t.band(.0040,.45); m=t.band(.05,.6); c=rgb(A(1.,1.005,1.01),.36*np.exp(.14*s+.10*f+.08*m)); c=mix(c,A(.17,.17,.165),((u<.13)*.58).astype(f4)); c=mix(c,A(.55,.55,.56),((u>.89)*.40).astype(f4)); dk=S_(.0,2.,t.crumb(.20)); c=mix(c,c*A(.66,.65,.58),dk*.6); sp=S_(1.5,2.3,t.crumb(.035,1.4)); c=mix(c,c*A(.5,.47,.40),sp*.55); return dict(col=c,h=.12*s+.08*f+.7*m,rough=np.clip(.80+.05*f,.5,.95))
@layer('q7_iron',1.,1.,1024,porous=.3,moss=.0,dirt=.0,micro=.0,macro=.5,vary=.0,note='cast iron covers: brown rust rubbed grey, dust')
def q7_iron(t):
    f=t.noise(.004,.0012,.25); r=S_(-1.,1.4,t.crumb(.07)); c=mix(A(.034,.033,.036),A(.072,.042,.034),r); c=rgb(c,1+.10*f); c=mix(c,A(.12,.11,.105),.4*S_(.3,2.2,t.crumb(.10))); return dict(col=c,h=.15*f+.1*r,rough=.72)
@layer('q7_mortar',.8,.8,1024,porous=.7,moss=.0,dirt=.0,micro=.0,macro=.5,vary=.0)
def q7_mortar(t): f=t.noise(.003,.0009,.2); c=mix(A(.30,.215,.145),A(.20,.155,.115),S_(-1,1.4,t.crumb(.09))); return dict(col=rgb(c,1+.14*f),h=.25*f,rough=.93)
# ---- the front posts, unrolled: v = height above the ground (0 to 2.4 m), u = round the post, 0 = towards the camera (pictures run from -half to +half)
W_=.42
def bleach(t,d,lo,hi,c0,c1,k=1.):
    """paint that the sun has turned salmon: from height lo (none) over the middle (c0) to hi (c1)"""
    z=t.Y+.10*t.noise(.10,.01,.7,1,5)+.05*t.noise(.02,.003,.5,1,14); a=S_(lo,(lo+hi)/2,z)*k; b=S_((lo+hi)/2,hi,z)*k; L=d['col']@A(.2126,.7152,.0722); r=(L/L.mean())[...,None]; c=mix(d['col'],A(*c0)*r,a); d['col']=mix(c,A(*c1)*r,b); return d
def post(t,c0,c1,hair,slit,knock,ticks,wear,chalk,rough,seed=0):
    """paint on a round post of the front pair; wear = list of (u, z, half width, half height, how much paint is gone)"""
    d=coat(t,c0,c1,hair,slit,knock,ticks,.0,chalk,rough,-.2); c,h,ro=d['col'],d['h'],d['rough']; u=(t.X+W_/2)%W_-W_/2; z=t.Y; gone=np.zeros_like(u); edge=t.noise(.030,.0016,.45,1,6)
    for (a,b,w,hh,k) in wear: gone=np.maximum(gone,k*np.exp(-(((u-a)/w)**2+((z-b)/hh)**2)))
    sway=.006*t.noise(.10,.02,1.,1,3); g=t.warp(t.noise(.0060,.0010,.35,1,26),sway,0*sway); swirl=np.sin(2*np.pi*((u+.018*np.sin(7*z+1)+.010*t.noise(.06,.01,1.,1,2))/.0105)); ring=.55*swirl+.8*g
    off=S_(.42,.62,gone+.16*edge-.10*g); rim=S_(.26,.44,gone+.16*edge-.10*g)*(1-off); wood=mix(A(.20,.155,.085),A(.40,.335,.205),S_(-1.2,1.3,ring)); wood=mix(wood,A(.24,.235,.175),.55*S_(-.5,1.5,t.crumb(.10,3.))); wood=mix(wood,A(.055,.036,.022),.8*S_(1.05,1.9,-ring+.5*edge)); wood=mix(wood,A(.52,.20,.07),.35*S_(.2,1.6,t.crumb(.03,3.)))
    c=mix(c,rgb(c*A(.92,.80,.70),.92),rim*.55); c=mix(c,wood,off); wa=(.004*t.noise(.10,.02,1.1,1,3),0*u); m=S_(.05,.35,gone); op=np.maximum(cracks(t,60,.16,.0016,wa),cracks(t,26,.30,.0022,wa))*m; c=mix(c,A(.030,.018,.012),op*.92); h=h-.35*op-.18*off+.07*g*off; ro=mix(ro,np.full_like(u,.86),off); return dict(col=c,h=h,rough=ro)
def long_crack(t,d,u0,z0,z1,w=.0012,slant=0.,seed=1,dark=.95):
    """one old crack that runs nearly the whole length of the post"""
    u=(t.X+W_/2)%W_-W_/2; n=.0035*np.interp(t.Y.ravel(),np.linspace(0,2.4,60),nd.gaussian_filter1d(np.random.default_rng(seed).normal(0,1,60),4)*2.5).reshape(u.shape).astype(f4); x=u-(u0+slant*(t.Y-z0)+n); th=w*(.55+.45*np.clip(t.noise(.10,.01,.6,1,8)*.5+.8,0,1.4))*S_(z0-.02,z0+.10,t.Y)*S_(z1+.02,z1-.16,t.Y); k=np.clip(1.2-np.abs(x)/np.maximum(th,1e-5),0,1)*(th>1e-4); d['col']=mix(d['col'],A(.028,.014,.009),k*dark); li=np.clip(1-np.abs(x-th*1.6)/np.maximum(th*.8,1e-5),0,1)*(th>1e-4); d['col']=mix(d['col'],rgb(d['col'],1.18),li*.5); d['h']=d['h']-.45*k; return d
def grime(t,d,z0,z1,k,tone=(.17,.105,.032)):
    """brown-green water that comes down from under the lintel"""
    run=S_(.0,1.9,t.noise(.016,.003,.5,1,26)+.4*t.noise(.1,.02))*S_(z0,z1,t.Y+.06*t.noise(.03,.006,.6,1,10)); d['col']=mix(d['col'],A(*tone),run*k); return d
P7=dict(ior=1.26,coat=.0,porous=.1,moss=.0,dirt=.0,micro=.0,macro=.15,vary=.0)
@layer('q7_post_la',W_,2.4,2048,**P7)
def q7_post_la(t):
    d=bleach(t,post(t,(.670,.128,.021),(.700,.145,.026),60,26,160,260,[(.045,.76,.022,.18,.76),(.030,1.35,.012,.18,.58),(-.040,1.05,.016,.24,.60),(.052,.62,.03,.10,.75),(.00,.85,.02,.35,.46)],.30,.44),1.15,2.05,(.715,.180,.080),(.715,.285,.240)); d=long_crack(t,d,.022,.60,1.62,.0011,.004,3); d=long_crack(t,d,-.046,.95,1.55,.0009,.0,5,.8); return grime(t,d,1.95,2.15,.75)
@layer('q7_post_lb',W_,2.4,2048,**P7)
def q7_post_lb(t):
    d=bleach(t,post(t,(.650,.124,.021),(.690,.145,.030),50,20,120,240,[(-.020,.74,.034,.19,1.02),(.036,.68,.018,.14,.85),(-.032,1.06,.017,.24,.66),(.016,1.20,.012,.16,.50),(.0,.60,.055,.05,.75)],.35,.42),1.25,2.08,(.715,.165,.062),(.715,.270,.215)); d=long_crack(t,d,-.030,.80,1.50,.0012,.006,7); d=long_crack(t,d,.046,.60,1.95,.0010,.010,8,.75); return grime(t,d,1.98,2.12,.7)
@layer('q7_post_ra',W_,2.4,2048,**P7)
def q7_post_ra(t):
    d=post(t,(.710,.150,.021),(.740,.168,.026),34,7,90,190,[(.05,.9,.012,.3,.44)],.18,.36); return long_crack(t,d,.004,.55,1.70,.0009,-.004,9,.85)
@layer('q7_post_rb',W_,2.4,2048,**P7)
def q7_post_rb(t):
    d=post(t,(.715,.158,.024),(.750,.178,.029),40,12,520,420,[(.012,1.25,.013,.22,.45),(-.046,1.10,.012,.30,.46)],.22,.36); d=long_crack(t,d,.004,.52,1.78,.0016,.001,11); return long_crack(t,d,-.050,.60,1.40,.0010,.0,12,.7)
@layer('q7_post_w1',W_,2.4,2048,**P7)
def q7_post_w1(t):
    """an old post of the row: many opened cracks, long narrow strips where the paint has come off"""
    d=post(t,(.680,.145,.026),(.715,.175,.040),90,60,160,420,[(.050,1.00,.012,.42,.90),(.020,1.30,.009,.36,.80),(-.040,1.15,.011,.46,.92),(.066,1.45,.008,.30,.72),(-.010,.85,.010,.26,.74),(-.064,.80,.009,.24,.70)],.45,.46); d=long_crack(t,d,.030,.55,1.90,.0016,.006,21); d=long_crack(t,d,-.022,.60,1.80,.0013,-.004,22); d=long_crack(t,d,-.055,.55,1.60,.0012,.003,23); return grime(t,d,1.85,2.15,.5)
@layer('q7_post_w2',W_,2.4,2048,**P7)
def q7_post_w2(t):
    """another: dark checks all over, one broad bare place"""
    d=post(t,(.660,.130,.022),(.700,.150,.030),130,90,120,620,[(.035,1.15,.017,.30,1.00),(-.050,.95,.010,.34,.78),(.005,.70,.012,.16,.70)],.35,.44); d=long_crack(t,d,.012,.52,1.95,.0019,.004,31); d=long_crack(t,d,-.040,.60,1.70,.0011,.007,32); return d
@layer('q7_cap',1.2,1.2,2048,ior=1.22,coat=.0,porous=.1,moss=.0,dirt=.0,micro=.0,macro=.3,vary=.0,note='tarred roof boards: blue-black, run down in streaks, dull')
def q7_cap(t):
    """u = round the board, v = along"""
    f=t.noise(.0035,.0008,.25); dr=.6*t.noise(.0075,.0012,.6,22,1)+.7*t.noise(.045,.005,.7,10,1); g=S_(.5,1.9,dr); ch=S_(1.5,2.0,t.crumb(.018,1.6)); c=rgb(A(.0120,.0150,.0172),1+.25*f); c=mix(c,A(.040,.044,.044),g*.55); c=mix(c,A(.085,.062,.036),S_(1.2,2.1,-dr+.3*f)*.35); c=mix(c,A(.075,.058,.042),ch*.7); return dict(col=c,h=.35*g+.10*f-.6*ch+.25*t.band(.05,.6),rough=np.clip(.88+.04*f-.12*g,.6,.97))
# ---- beams of the front torii: u .004 to .122 front of the tie beam (from below), .123 to .211 front of the lintel; v = along, 0 = middle
def beams(t,c0,c1,rough,chalk=.3): d=coat(t,c0,c1,30,2,40,60,.0,chalk,rough,-.4); return d,t.X,(t.Y+1.2)%2.4-1.2
def runs(t,h,k,a=1.): return S_(.9-.5*k,2.3-.6*k,.55*t.noise(.011,.002,.6,24,1)+.75*t.noise(.060,.006,.7,12,1)+.60*t.noise(.40,.06,.9,3,1)+.5*h)*a*(.25+.75*S_(-.5,1.1,t.noise(.55,.10,.9,1,3)))      # drips of every width, in groups
PB=dict(ior=1.26,coat=.0,porous=.1,moss=.0,dirt=.0,micro=.0,macro=.15,vary=.0)
@layer('q7_beam_l',1.2,2.4,2048,**PB)
def q7_beam_l(t):
    d,u,x=beams(t,(.745,.180,.110),(.785,.203,.130),.45); c=d['col']; li=((u>.1225)&(u<.30)).astype(f4); h=np.clip((u-.123)/.088,0,1); low=S_(.35,.0,h+.15*t.noise(.03,.004,.5,8,1)); f=t.noise(.003,.0008,.2); c=mix(c,A(.68,.255,.145),li*.6); c=mix(c,rgb(A(.33,.205,.060),1+.07*f),li*runs(t,1-h,.55)*.55); c=mix(c,rgb(A(.17,.130,.040),1+.08*f),li*low*S_(.1,1.6,t.noise(.15,.01,.6,2,1)+.6)*.70); c=mix(c,rgb(A(.20,.145,.045),1+.07*f),li*runs(t,1-h,.9)*S_(.95,1.15,x)*.8); c=mix(c,c*A(.94,.86,.80),.35*S_(.6,2.,t.crumb(.2,1,2.))); d.update(col=c); return d
@layer('q7_beam_2',1.2,2.4,2048,**PB)
def q7_beam_2(t):
    d,u,x=beams(t,(.690,.190,.110),(.730,.240,.165),.50); c=d['col']; li=((u>.1225)&(u<.30)).astype(f4); h=np.clip((u-.123)/.088,0,1); f=t.noise(.003,.0008,.2); c=mix(c,A(.70,.395,.350),li*.9); r=runs(t,1-h,1.05); c=mix(c,rgb(A(.30,.215,.060),1+.08*f),li*r*.9); c=mix(c,rgb(A(.115,.110,.030),1+.10*f),li*np.clip(r*1.5-.55,0,1)*.9); c=mix(c,rgb(mix(A(.34,.225,.085),A(.16,.130,.045),S_(-1,1.2,t.noise(.03,.004,.5,10,1))),1+.08*f),li*S_(.45,.75,x+.1*t.noise(.05,.01))*.85); d.update(col=c); return d
@layer('q7_beam_r',1.2,2.4,2048,**PB)
def q7_beam_r(t):
    d,u,x=beams(t,(.710,.148,.021),(.740,.166,.026),.37,.15); c=d['col']; li=((u>.1225)&(u<.30)).astype(f4); h=np.clip((u-.123)/.088,0,1); c=mix(c,A(.50,.115,.026),li*runs(t,h,.35)*.5); c=mix(c,c*A(.93,.82,.72),.4*S_(.4,2.,t.crumb(.2,1,2.))); d.update(col=c); return d
@layer('q7_beam_o',1.2,2.4,2048,**PB)
def q7_beam_o(t):
    """years of brown-green water over the lintel"""
    d,u,x=beams(t,(.660,.150,.034),(.700,.185,.050),.50); c=d['col']; li=((u>.1225)&(u<.30)).astype(f4); h=np.clip((u-.123)/.088,0,1); f=t.noise(.003,.0008,.2); k=S_(-1.3,.9,t.crumb(.16,1,3.)+.5*t.noise(.022,.003,.5,18,1)); c=mix(c,rgb(mix(A(.42,.205,.045),A(.225,.170,.042),k),1+.09*f),li*.92); c=mix(c,rgb(A(.120,.115,.030),1+.10*f),li*S_(.7,2.,t.noise(.05,.005,.6,6,1)+.4*t.noise(.3,.05))*.8); d.update(col=c,rough=np.clip(d['rough']+.2*li,.2,.95)); return d
if __name__=='__main__':
    for n in sys.argv[1:] or [k for k in tx.L if k.startswith('q7_')]: print(n,make(n) or '',flush=True)
