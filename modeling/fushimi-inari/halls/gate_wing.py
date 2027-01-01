"""Roofed corridors left and right of the tower gate, in the frame of the gate: window wall to the approach (-y), open posts and benches to the court (+y)."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from halls.wood import *; from halls.fittings import *
D,YW,YP=2.55,-1.72,1.72; PROF=[(0,3.05),(.6,3.34),(1.2,3.65),(1.8,4.01),(2.2,4.30),(2.45,4.50),(2.55,4.53)]
def wing(s,x1,posts,x0=4.72+.03):
    """s=-1 left, 1 right; runs from x0 to x1 (both positive, mirrored for the left), posts at the given x"""
    m=Mesh(); xs=np.array(posts); h=2.66
    for x in xs:
        for y in (YW,YP): bar(m,(x,y,.03),(x,y,h),.175,.175,OLD if y>0 else RED,b=.012,up=(0,1,0),mid=True,size=(1,1.5)); m.join(part(block,(x-.16,y-.16,-.05),(x+.16,y+.16,.03),'granite_smooth',.012))
        bar(m,(x,YW,h-.30),(x,YP,h-.30),.13,.20); bar(m,(x,YW,h+.02),(x,0,h+.02),.16,.20); bar(m,(x,0,h+.02),(x,YP,h+.02),.16,.20); bar(m,(x,0,h+.22),(x,0,4.05),.14,.14,up=(0,1,0),mid=True)
    a,b=xs[0],xs[-1]; L0,L1=x0,x1-.12
    for y in (YW,YP): bar(m,(L0,y,h),(L1,y,h),.17,.20)
    bar(m,(L0,0,4.02),(L1,0,4.02),.17,.20)
    # window wall: sill, white field, rail, windows between white strips, long beam with gilt nail covers
    panels=lambda p,q,z0,z1:[m.quad('solid',c,WHITE,size=(.4,1)) for c in ([(p,YW-.022,z0),(q,YW-.022,z0),(q,YW-.022,z1),(p,YW-.022,z1)],[(q,YW+.022,z0),(p,YW+.022,z0),(p,YW+.022,z1),(q,YW+.022,z1)])]
    nail=nail_cover(.055)
    for p,q in zip(xs[:-1],xs[1:]):
        w=min(1.46,q-p-.80); c=(p+q)/2; panels(p,q,.2,.95); panels(p,c-w/2+.012,.95,h); panels(c+w/2-.012,q,.95,h); panels(c-w/2-.05,c+w/2+.05,2.42,h); m.join(slat_window(w,1.46,n=13,fr=.07,d=.06),move(c,YW,.98))
    for z,hh,ww in ((.04,.22,.15),(.88,.12,.14),(2.42,.15,.15)): bar(m,(a,YW,z),(b,YW,z),ww,hh)
    for x in xs:
        for yy,t in ((YW-.088,0),(YW+.088,180)): m.join(nail,move(x,yy,2.495)@turn('z',t))
    F=gable_roof(m,x0,x1,D,PROF,verge=(0,1),thick=.18)
    # single row of rafters with gilt ends, white boards between
    k=int(round((x1-x0-.3)/.53)); 
    for sy in (-1,1):
        for i in range(k+1):
            x=x0+.15+i*(x1-x0-.35)/k; P,Q=A(x,0,4.19),A(x,sy*(D-.28),2.755); y=np.linspace(0,1,5)[:,None]; pts=P+(Q-P)*y; pts[:,2]-=.27*np.sin(np.pi*y[:,0]); bow(m,pts,.085,.105,RED); tip(m,pts[-1],pts[-1]-pts[-2],.085,.105,.07,)
        y=np.linspace(0,1,9); zz=4.19+(2.755-4.19)*y-.27*np.sin(np.pi*y)+.100; X=np.linspace(x0,x1-.15,30); q=Mesh(); skin(q,np.stack([np.c_[X,np.full(30,sy*(D-.24)*v),np.full(30,z)] for v,z in zip(y,zz)]),WHITE,flip=sy>0,tint=(.94,.93,.92)); m.join(q); bar(m,(x0,sy*(D-.30),2.855),(x1-.14,sy*(D-.30),2.855),.09,.045)
    # gable end: boards, white field, pendant
    t=np.linspace(0,D,40); z=np.array([F(v,x1) for v in t]); g=lambda o:np.r_[np.c_[-(D-t),z-o],np.c_[(D-t),z-o][::-1]]; B=Polygon(np.r_[g(.20),g(.42)[::-1]]).buffer(0).intersection(rect(-D+.22,0,D-.22,9)); N=place((x1-.30,0,0),math.pi/2)
    for p in getattr(B,'geoms',[B]): plate(m,p,.06,RED,.006,1,N@upright((0,.03,0)))
    G=Polygon(np.r_[g(.21),[[D-.5,2.8],[-D+.5,2.8]]]).buffer(0).intersection(rect(YW,2.8,YP,9)); 
    for off,turned in ((xs[-1]+.03,0),(xs[-1]-.03,1)): plate(m,G,.02,WHITE,0,1,place((off,0,0),math.pi/2+math.pi*turned)@upright((0,.0,0)),back=False)
    m.join(pendant(.42),N@move(0,-.055,F(D,x1)-.36))
    ridge_box(m,x0,x1-.16,4.50,lift=0.,w=.34,h=(.08,.16,.11),bosses=[x0+(i+.5)*(x1-x0)/3 for i in range(3)],r=.10)
    q=Mesh(); E=ridge_end(.62,.16); sc=np.diag([.72,1,.9,1.]); q.join(E,sc); m.join(q,place((x1-.06,0,4.22),math.pi/2))
    # benches
    for p,q_ in zip(xs[:-1],xs[1:]):
        c=(p+q_)/2; 
        for j in range(3): m.join(part(block,(c-.80,YW+.35+j*.125,.40),(c+.80,YW+.35+j*.125+.115,.435),'wood_dark',.005,tint=(1.5,1.2,1.1),size=(0,2)))
        for x in (c-.62,c+.62):
            for yy in (YW+.40,YW+.68): bar(m,(x,yy,0),(x,yy,.40),.055,.055,'wood_dark',up=(0,1,0),mid=True)
            bar(m,(x,YW+.36,.34),(x,YW+.71,.34),.05,.06,'wood_dark')
    return m if s>0 else _mirror(m)
def _mirror(m):
    q=Mesh(); q.join(m,np.diag([-1,1,1,1.])); return q
def build(): m=wing(1,16.7,[5.02+2.12*i for i in range(6)]); m.join(wing(-1,14.0,[5.02+1.95*i for i in range(5)])); return m
if __name__=='__main__': m=build(); finish(m); print('healed',heal(m)); check(m,'wing'); save('halls/gate_wing_raw',m,note='both corridors in the frame of the gate: left (north) to x=-14.0, right (south) to x=16.7')
