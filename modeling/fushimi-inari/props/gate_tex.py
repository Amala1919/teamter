"""Two surfaces of the gate foxes, measured by eye from photographs in high sun: weathered bronze without gloss (gate_bronze) and comb-dressed granite (gate_granite). python3 gate_tex.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/tex')
from tx import *
S=.115; st=lambda n,a,b:smooth((a-.5)/S,(b-.5)/S,n) if b>a else smooth(-(a-.5)/S,-(b-.5)/S,-n)
@layer('gate_bronze',1.2,1.2,2048,metal=0.,ior=1.50,porous=.1,moss=0.,dirt=0.,micro=.1,macro=.10,vary=.05,note='cast bronze under a thin blue-grey skin, v = up: fine rain lines hang down, pits of the casting; darkness, runs and dust come from the tint of the figure')
def gate_bronze(t):
    hair=t.noise(.0060,.0009,.45,1,26.); line=t.noise(.0125,.0011,.55,1,18.); pit=t.noise(.0042,.0010,.3); dust=t.noise(.0090,.0010,.45); a=t.noise(.10,.004,.9)
    col=np.broadcast_to(A(.088,.122,.128),(t.R,t.R,3))*rgb(A(1,1,1),1+.05*a); col=mix(col,A(.172,.196,.172),.62*smooth(.95,1.75,line)); col=mix(col,A(.042,.060,.070),.58*smooth(-.95,-1.75,line)); col=mix(col,A(.150,.184,.182),.42*smooth(.9,1.8,hair)); col=mix(col,A(.050,.072,.082),.42*smooth(-.9,-1.8,hair)); col=mix(col,A(.190,.200,.165),.55*smooth(1.7,2.3,dust)); col=mix(col,A(.030,.040,.046),.70*smooth(-1.9,-2.5,pit))
    return dict(col=col*A(.93,.99,.985),h=.05*pit.clip(-3,1)+.03*hair,rough=.50+.05*hair-.06*smooth(.6,1.6,line)+.10*smooth(1.5,2.2,dust))
@layer('gate_granite',1.6,1.6,2048,porous=.55,moss=.05,dirt=.0,micro=.1,macro=.12,vary=.05,note='granite dressed with a comb chisel: short level cuts, black mica and white quartz of 2 to 5 mm, v = up')
def gate_granite(t):
    g=t.noise(.0052,.0010,.25); q=t.noise(.0062,.0010,.2); mica=t.noise(.0058,.0011,.15); cut=t.noise(.0060,.0011,.35,3.2,1); cut2=t.noise(.0085,.0012,.35,4.0,1); bg=t.noise(.40,.03,.9); rust=t.noise(.16,.004,.8)
    col=np.broadcast_to(A(.395,.368,.315),(t.R,t.R,3))*rgb(A(1,1,1),1+.13*g.clip(-2,2)+.022*bg); col=mix(col,A(.70,.67,.60),.75*smooth(1.25,1.9,q)); col=mix(col,A(.150,.140,.120),.72*smooth(1.05,1.75,cut)); col=mix(col,A(.58,.55,.48),.45*smooth(-1.2,-1.9,cut)); col=mix(col,A(.175,.165,.145),.60*smooth(1.35,2.0,cut2)); col=mix(col,A(.045,.043,.042),.90*smooth(1.75,2.15,mica)); col=mix(col,A(.40,.31,.19),.30*smooth(1.5,2.6,rust))
    return dict(col=col,h=.05*g-.16*smooth(.9,1.8,cut)-.12*smooth(1.2,2.,cut2),rough=.86)
if __name__=='__main__': [make(n) for n in sys.argv[1:] or ('gate_bronze','gate_granite')]
