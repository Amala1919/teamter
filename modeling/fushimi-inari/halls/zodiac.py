"""The twelve iron lanterns of the outer hall: a square box on four curved legs under a small roof with turned-up corners; front and back show a sign of the zodiac (own drawings) in a round opening, the sides a star lattice, white paper behind. Origin = eye of the ring at the top. halls/zodiac_1..12_off|on"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from wood_b import *
def el(x,y,a,b,r=0): return affinity.rotate(affinity.scale(Point(x,y).buffer(1,20),a,b),r)
def rod(*p,w=.05):
    """stroke through points, w one width or first and last"""
    p=np.array(p,float); w0,w1=(w,w) if np.ndim(w)==0 else w; t=np.linspace(0,1,len(p)) if len(p)<3 else None
    if len(p)>2: from scipy.interpolate import splprep,splev; p=np.array(splev(np.linspace(0,1,40),splprep(p.T,s=0,k=min(3,len(p)-1))[0])).T
    return shape([(p,np.linspace(w0,w1,len(p)))])
def spiral(x,y,r0,r1,a0,a1,w0,w1): a=np.radians(np.linspace(a0,a1,60)); r=np.linspace(r0,r1,60); return shape([(np.c_[x+r*np.cos(a),y+r*np.sin(a)],np.linspace(w0,w1,60))])
U=lambda *g:unary_union([x for x in g])
def mirror(g): return affinity.scale(g,-1,1,origin=(0,0))
def aries():
    h=spiral(.34,.16,.50,.10,120,-420,.115,.05); f=U(el(0,-.02,.27,.36),el(0,-.42,.17,.22),el(-.36,-.12,.17,.07,20),el(.36,-.12,.17,.07,-20)); f=f.difference(U(el(-.12,.02,.045,.035),el(.12,.02,.045,.035),el(-.06,-.50,.03,.02),el(.06,-.50,.03,.02))); return U(f,h,mirror(h),rod((-.12,.34),(0,.46),(.12,.34),w=.10))
def taurus():
    h=rod((.18,.22),(.52,.30),(.68,.60),(.48,.86),w=(.12,.02)); f=U(el(0,.02,.33,.36),el(0,-.36,.22,.28),el(0,-.56,.24,.14),el(.48,.04,.20,.085,-18),el(-.48,.04,.20,.085,18)).difference(U(el(-.16,.05,.05,.035),el(.16,.05,.05,.035),el(-.09,-.56,.045,.03),el(.09,-.56,.045,.03))); return U(f,h,mirror(h),el(0,.30,.22,.13))
def gemini():
    def one(s): return U(el(s*.34,.52,.13,.15),el(s*.34,.10,.15,.30),rod((s*.28,-.10),(s*.24,-.45),(s*.30,-.84),w=(.095,.055)),rod((s*.42,-.10),(s*.50,-.45),(s*.50,-.80),w=(.095,.055)),rod((s*.30,.26),(s*.12,.12),(0,.20),w=(.07,.05)),rod((s*.42,.27),(s*.62,.10),(s*.70,.42),w=(.07,.045)),el(s*.34,.64,.15,.07))
    return U(one(1),one(-1),el(.70,.50,.09,.09),el(-.70,.50,.09,.09))
def cancer():
    legs=[rod((.34,-.06-.12*i),(.60,.02-.15*i),(.72+.03*(i==1),-.20-.17*i),w=(.055,.02)) for i in range(4)]; claw=U(rod((.30,.14),(.56,.28),(.46,.52),w=(.08,.09)),el(.42,.66,.15,.20,20)).difference(Polygon([(.40,.64),(.28,.95),(.44,.95)])); r=U(*legs,claw); b=el(0,-.06,.44,.32).difference(U(el(-.12,.06,.035,.045),el(.12,.06,.035,.045),spiral(0,-.16,.16,.16,200,340,.018,.018))); return U(b,r,mirror(r),rod((.10,.20),(.12,.32),w=.035),rod((-.10,.20),(-.12,.32),w=.035),el(.12,.35,.05,.05),el(-.12,.35,.05,.05))
def leo():
    m=U(*[el(.50*np.cos(a),.50*np.sin(a)+.02,.20,.12,np.degrees(a)+18) for a in np.linspace(0,2*np.pi,15)[:-1]],el(0,.02,.50,.50)); f=el(0,-.02,.37,.40); ring=f.difference(f.buffer(-.035)); eyes=U(el(-.14,.08,.06,.038,-10),el(.14,.08,.06,.038,10)); nose=U(Polygon([(-.09,-.10),(.09,-.10),(0,-.20)]),rod((0,-.18),(0,-.25),w=.016),rod((0,-.25),(-.08,-.29),(-.15,-.25),w=.018),rod((0,-.25),(.08,-.29),(.15,-.25),w=.018)); return m.difference(U(ring.difference(rect(-.6,-.05,.6,.02)),eyes,nose))
def virgo():
    dress=Polygon([(-.13,.30),(.13,.30),(.11,.04),(.20,-.30),(.34,-.84),(-.34,-.84),(-.20,-.30),(-.11,.04)]).buffer(.03); wing=U(*[rod((.08,.22),(.34+.08*i,.46-.14*i),(.62+.03*i,.62-.24*i),w=(.06,.03)) for i in range(4)]); corn=U(rod((-.12,.24),(-.34,.06),(-.46,.24),w=(.055,.04)),rod((-.46,.10),(-.50,.70),w=.018),*[el(-.50+s*.045,.50+.085*i,.03,.055,-s*25) for i in range(4) for s in (-1,1)]); g=U(dress,el(0,.52,.12,.15),el(.03,.60,.15,.12),el(.08,.42,.10,.20),rod((0,.40),(0,.28),w=.055),wing,mirror(wing).difference(rect(-1,.0,-.30,1)),corn); return g.difference(U(rod((-.06,-.10),(-.12,-.78),w=.014),rod((.06,-.10),(.10,-.78),w=.014),rod((-.11,.05),(.11,.05),w=.014)))
def libra():
    pan=lambda s:U(rod((s*.56,.40),(s*.34,-.16),w=.014),rod((s*.56,.40),(s*.78,-.16),w=.014),Polygon([(s*.32,-.14),(s*.80,-.14),(s*.70,-.30),(s*.56,-.35),(s*.42,-.30)]).buffer(.02),el(s*.56,.42,.05,.05)); return U(rod((-.58,.40),(-.30,.52),(0,.44),(.30,.52),(.58,.40),w=.042),rod((0,.74),(0,-.66),w=(.03,.06)),el(0,.78,.08,.08),el(0,.46,.10,.10).difference(el(0,.46,.045,.045)),Polygon([(-.34,-.80),(.34,-.80),(.22,-.68),(.07,-.60),(-.07,-.60),(-.22,-.68)]).buffer(.02),pan(1),pan(-1))
def scorpio():
    t=[(.02,-.10),(.14,-.38),(.40,-.48),(.60,-.26),(.58,.06),(.40,.24)]; P=np.array(t); from scipy.interpolate import splprep,splev; q=np.array(splev(np.linspace(0,1,7),splprep(P.T,s=0,k=3)[0])).T; seg=[el(*p,.125-.010*i,.105-.008*i,i*35) for i,p in enumerate(q)]; sting=Polygon([(.44,.32),(.36,.16),(.20,.30),(.14,.44),(.30,.38)]).buffer(.012); legs=[rod((-.04+.02*i,.02-.10*i),(-.34,.06-.17*i),(-.52+.06*i,-.16-.17*i),w=(.035,.015)) for i in range(4)]+[rod((.0,.22-.08*i),(.18,.30-.05*i),(.24+.02*i,.12-.05*i),w=(.03,.014)) for i in range(2)]; arm=U(rod((-.16,.30),(-.46,.34),(-.52,.60),w=(.05,.06)),el(-.44,.74,.10,.17,-25).difference(Polygon([(-.43,.72),(-.50,1.),(-.34,.98)])),rod((.02,.34),(.14,.52),(.02,.70),w=(.045,.055)),el(-.06,.80,.09,.14,30).difference(Polygon([(-.06,.78),(-.20,.98),(-.02,1.)]))); return U(el(-.08,.22,.17,.20,15),el(-.04,.0,.15,.18,10),*seg,rod(*q,w=(.075,.05)),sting,*legs,arm)
def sagittarius():
    b=rod((-.62,.60),(-.34,.68),(.20,.52),(.52,.20),(.68,-.34),(.60,-.62),w=.055); s=U(rod((-.60,.60),(-.22,-.22),w=.016),rod((.60,-.60),(-.22,-.22),w=.016)); a=U(rod((-.56,-.56),(.52,.52),w=.032),Polygon([(.76,.76),(.38,.62),(.50,.50),(.62,.38)]),*[Polygon([(-.70+.12*i,-.60+.12*i),(-.58+.12*i,-.48+.12*i),(-.66+.12*i,-.34+.12*i),(-.78+.12*i,-.46+.12*i)]) for i in range(3)],*[Polygon([(-.60+.12*i,-.70+.12*i),(-.48+.12*i,-.58+.12*i),(-.34+.12*i,-.66+.12*i),(-.46+.12*i,-.78+.12*i)]) for i in range(3)]); return U(b,s,a)
def capricorn():
    body=rod((-.30,.18),(-.10,-.08),(.24,-.20),(.52,-.06),(.50,.24),(.28,.30),w=(.20,.055)); tail=U(el(.18,.42,.07,.17,-40),el(.10,.26,.07,.16,35)); head=U(el(-.46,.40,.15,.12,-35),el(-.62,.28,.10,.075,-40),Polygon([(-.66,.22),(-.60,.05),(-.54,.20)])); horn=U(rod((-.42,.50),(-.30,.74),(-.04,.80),w=(.055,.018)),rod((-.36,.46),(-.20,.62),(.02,.62),w=(.05,.016))); legs=U(rod((-.28,.04),(-.50,-.20),(-.38,-.52),w=(.075,.045)),rod((-.14,-.06),(-.22,-.36),(-.06,-.62),w=(.075,.045))); fin=Polygon([(.10,-.30),(.28,-.62),(.34,-.28)]); return U(body,tail,head,horn,legs,fin,el(-.28,.44,.11,.045,-20)).difference(U(el(-.49,.43,.028,.028),*[spiral(.10+.13*i,-.17+.02*i,.07,.07,210,330,.011,.011) for i in range(4)]))
def aquarius():
    jar=affinity.rotate(U(el(0,.0,.26,.30),Polygon([(-.09,.24),(.09,.24),(.10,.40),(-.10,.40)]),Polygon([(-.17,.40),(.17,.40),(.15,.47),(-.15,.47)]),Polygon([(-.12,-.26),(.12,-.26),(.16,-.36),(-.16,-.36)]),spiral(.22,.20,.13,.13,-60,150,.032,.032),spiral(-.22,.20,.13,.13,30,240,.032,.032)),118,origin=(0,0)); jar=affinity.translate(jar,.22,.38); w=lambda d,k:rod(*[(-.26-d*.10+.07*np.sin(z*9+d),.18-z) for z in np.linspace(0,.55+.1*k,7)],w=(.04,.028)); wave=lambda y,x0,x1:rod(*[(x,y+.045*np.sin(x*11)) for x in np.linspace(x0,x1,13)],w=.030); return U(jar,w(0,1),w(1,0),w(2,1),wave(-.52,-.66,.66),wave(-.68,-.56,.56),wave(-.36,-.20,.76))
def pisces():
    def fish(): return U(el(0,0,.42,.155),Polygon([(.34,0),(.66,.20),(.58,0),(.66,-.20)]),Polygon([(-.08,.13),(.10,.27),(.18,.10)]),Polygon([(-.04,-.13),(.08,-.24),(.14,-.10)])).difference(U(el(-.29,.03,.03,.03),spiral(-.20,0,.09,.09,-60,60,.012,.012),*[spiral(-.06+.13*i,0,.07,.07,-60,60,.010,.010) for i in range(3)]))
    a=affinity.translate(affinity.rotate(fish(),18,origin=(0,0)),-.06,.40); b=affinity.translate(affinity.rotate(fish(),198,origin=(0,0)),.06,-.40); return U(a,b,rod((-.44,.26),(-.70,.0),(-.30,-.06),(.30,.06),(.70,.0),(.44,-.26),w=.022))
SIGNS_=[('aries',aries),('taurus',taurus),('gemini',gemini),('cancer',cancer),('leo',leo),('virgo',virgo),('libra',libra),('scorpio',scorpio),('sagittarius',sagittarius),('capricorn',capricorn),('aquarius',aquarius),('pisces',pisces)]
TI=dict(tint=(.62,.66,.70)); B=.145; HB=.275      # half width and height of the box
def face(fig):
    """iron sheet with a round opening that holds the figure; three thin ties keep it in place"""
    r=.108; c=(0,HB*.52); o=Point(c).buffer(r,40); f=affinity.translate(affinity.scale(fig(),r*1.04,r*1.04,origin=(0,0)),*c).simplify(.0005); ties=[]
    for a in (90,210,330,30,150,270):
        d=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]); l=LineString([np.array(c)+d*r*1.05,np.array(c)+d*r*.25]); x=l.intersection(f)
        if not x.is_empty and len(ties)<4: q=Point(np.array(c)+d*r*1.05); e=q.distance(f); ties.append(LineString([np.array(c)+d*r*1.05,np.array(c)+d*(r*1.05-e-.006)]).buffer(.0028))
    w=lambda z:B-.006+.016*(1-z/HB); s=Polygon([(-w(0),0),(w(0),0),(w(HB),HB),(-w(HB),HB)]); return s.difference(o).union(f.intersection(o)).union(unary_union(ties).intersection(o)).buffer(0),o.buffer(.010).difference(o)
def star():
    """side sheet: lattice of six-pointed stars"""
    w=lambda z:B-.006+.016*(1-z/HB); s=Polygon([(-w(0),0),(w(0),0),(w(HB),HB),(-w(HB),HB)]); i=rect(-B+.03,.030,B-.03,HB-.030); p=.062; L=[]
    for a in (0,60,120):
        d=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]); n=np.array([-d[1],d[0]])
        for k in range(-7,8): q=np.array([0,HB/2])+n*k*p*.5; L.append(LineString([q-d*.4,q+d*.4]).buffer(.0023 if k%2 else .0034))
    return s.difference(i).union(unary_union(L).intersection(i))
def build(fig,on,m=None):
    m=m or Mesh(); z0=-.50+.085; M=move(0,0,z0); tilt=math.degrees(math.atan2(.016,HB)); g,rim=face(fig); st=star()
    for a in range(4):
        Q=M@turn('z',90*a)@move(0,-B-.016,0)@turn('x',-tilt)
        if a%2==0: plate(m,g,.0045,'iron',.0012,1,Q@upright(),**TI); plate(m,rim,.009,'iron',.002,1,Q@upright((0,-.001,0)),back=False,**TI)
        else: plate(m,st,.0045,'iron',.0010,1,Q@upright(),**TI)
        q=Mesh(); w=B-.004; q.quad('solid',[(-w-.010,.012,.012),(w+.010,.012,.012),(w,.012,HB-.01),(-w,.012,HB-.01)],'paper',**(dict(glow=1.15,tint=(1,.70,.40)) if on else dict(tint=(1.08,1.06,1.)))); m.join(q,Q)
        for z,h,d in ((-.006,.022,.016),(HB-.012,.020,.016)): bar(m,(-B-.020+.010*(z>0),.002,z),(B+.020-.010*(z>0),.002,z),d,h,'iron',b=.003,M=Q,**TI)
        # apron with a cloud edge and the leg at the corner
        x=np.linspace(-B-.012,B+.012,61); y=-.020-.020*np.abs(np.cos((x/(B+.012))*np.pi*1.5))**.7; plate(m,Polygon(np.r_[np.c_[x,y],[[B+.012,0],[-B-.012,0]]]).buffer(0),.005,'iron',.001,1,Q@upright((0,-.002,0)),**TI)
        C=M@turn('z',90*a+45); R_=(B+.014)*math.sqrt(2); t=np.linspace(0,1,9); P=np.c_[0*t,-(R_-.006+.055*t**2.2),.01-.095*t]; sweep(m,[(-.016,-.005),(.016,-.005),(.016,.006),(-.016,.006)],P,(0,-1,0),'iron',scale=np.c_[1-.25*np.sin(t*2.2),1+0*t],M=C,**TI); lathe(m,[(0,-.010),(.011,-.007),(.013,0),(.009,.007),(0,.010)],'iron',at=(0,P[-1,1]-.006,-.083),M=C,n=10,**TI)
        bar(m,(0,-R_+.004,0),(0,-R_+.016*math.sqrt(2)+.004,HB),.016,.016,'iron',b=.003,up=(0,1,0),mid=True,M=C,**TI)
    q=Mesh(); q.quad('solid',[(-B,-B,.004),(-B,B,.004),(B,B,.004),(B,-B,.004)],'iron',tint=(.4,.4,.4)); m.join(q,M); q=Mesh(); q.quad('solid',[(-B,-B,.008),(B,-B,.008),(B,B,.008),(-B,B,.008)],'iron',tint=(.5,.5,.5)); m.join(q,M)
    # roof: four hollow slopes, corners swept up
    RW=.215; zr=z0+HB-.004; n=17; u=np.linspace(-1,1,n); v=np.linspace(0,1,7)
    for a in range(4):
        for k,(dz,fl) in enumerate(((0,False),(-.007,True))):
            P=np.zeros((7,n,3))
            for j,t in enumerate(v): hw=RW*(1-t)+.060*t; c=np.abs(u)**3.2; P[j]=np.c_[u*hw*(1+.07*c*(1-t)),np.full(n,-hw)*(1+.07*c*(1-t)),zr+dz+.088*t**1.35+.026*c*(1-t)**2]
            q=Mesh(); skin(q,P,'iron',flip=fl,**TI); m.join(q,turn('z',90*a))
            if k==0: top=P[0].copy()
            else: q=Mesh(); skin(q,np.stack([P[0],top]),'iron',**TI); m.join(q,turn('z',90*a))
        C=turn('z',90*a+45); t=np.linspace(0,1,10); d=(RW*(1.07)+(.060-RW*1.07)*t)*math.sqrt(2); tube(m,np.r_[[(0,-d[0]-.020,zr+.040)],np.c_[0*t,-d,zr+.006+.088*t**1.35+.026*(1-t)**2]],np.r_[.0035,np.full(10,.006)],'iron',8,M=C,**TI)
    block(m,(-.062,-.062,zr+.080),(.062,.062,zr+.095),'iron',.003,**TI); lathe(m,[(.040,0),(.042,.008),(.028,.016),(.020,.026),(.030,.040),(.032,.050),(.022,.062),(.010,.070),(0,.072)],'iron',at=(0,0,zr+.094),n=24,**TI)
    zt=zr+.094+.070; tube(m,[(.016*np.cos(a),0,zt+.012+.016*np.sin(a)) for a in np.linspace(0,2*np.pi,17)],.0035,'iron',8,**TI); return m,zt+.024
if __name__=='__main__':
    for i,(n,f) in enumerate(SIGNS_):
        for on in (0,1):
            m,zt=build(f,on); q=Mesh(); q.join(m,move(0,0,-zt)); heal(q); check(q,n) ; save('halls/zodiac_%d_%s'%(i+1,('off','on')[on]),q,sign=n)
