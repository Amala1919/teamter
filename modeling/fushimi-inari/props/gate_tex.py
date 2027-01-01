"""Two surfaces of the gate foxes, measured by eye from photographs in high sun: weathered bronze without gloss (gate_bronze) and comb-dressed granite (gate_granite). python3 gate_tex.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/tex')
from tx import *
S=.115; st=lambda n,a,b:smooth((a-.5)/S,(b-.5)/S,n) if b>a else smooth(-(a-.5)/S,-(b-.5)/S,-n)
@layer('gate_bronze',1.2,1.2,2048,metal=0.,ior=1.42,porous=.1,moss=0.,dirt=0.,micro=.1,macro=.10,vary=.05,note='cast bronze under a thin blue-grey skin, v = up: fine rain lines hang down, pits of the casting; darkness, runs and dust come from the tint of the figure')
def gate_bronze(t):
    hair=t.noise(.0060,.0009,.45,1,26.); line=t.noise(.0125,.0011,.55,1,18.); pit=t.noise(.0042,.0010,.3); dust=t.noise(.0090,.0010,.45); a=t.noise(.10,.004,.9)
    col=np.broadcast_to(A(.088,.122,.128),(t.R,t.R,3))*rgb(A(1,1,1),1+.05*a); col=mix(col,A(.172,.196,.172),.20*smooth(.95,1.75,line)); col=mix(col,A(.042,.060,.070),.20*smooth(-.95,-1.75,line)); col=mix(col,A(.150,.184,.182),.20*smooth(.9,1.8,hair)); col=mix(col,A(.050,.072,.082),.20*smooth(-.9,-1.8,hair)); col=mix(col,A(.190,.200,.165),.60*smooth(1.35,2.1,dust)); col=col*rgb(A(1,1,1),1+.09*t.noise(.0055,.0012,.3).clip(-2.5,2.5)); col=mix(col,A(.030,.040,.046),.70*smooth(-1.9,-2.5,pit))
    return dict(col=col*A(.98,.985,.955),h=.05*pit.clip(-3,1)+.03*hair,rough=.59+.03*hair+.05*a.clip(-2,2)+.10*smooth(1.5,2.2,dust))
@layer('gate_granite',1.6,1.6,2048,porous=.55,moss=.05,dirt=.0,micro=.1,macro=.12,vary=.05,note='granite dressed with a comb chisel: short level cuts, black mica and white quartz of 2 to 5 mm, v = up')
def gate_granite(t):
    g=t.noise(.0042,.0010,.2,1.6,1); q=t.noise(.0046,.0010,.15,1.5,1); mica=t.noise(.0048,.0011,.1); cut=t.noise(.0052,.0010,.3,7.5,1); cut2=t.noise(.0068,.0011,.3,11.,1); bg=t.noise(.40,.03,.9); rust=t.noise(.16,.004,.8)
    col=np.broadcast_to(A(.425,.397,.342),(t.R,t.R,3))*rgb(A(1,1,1),1+.22*g.clip(-2,2)+.035*bg+.05*t.noise(.030,.004,.4)); col=mix(col,A(.80,.77,.70),.95*smooth(1.0,1.6,q)); col=mix(col,A(.105,.098,.085),.88*smooth(.95,1.6,cut)); col=mix(col,A(.58,.55,.48),.45*smooth(-1.2,-1.9,cut)); col=mix(col,A(.150,.141,.122),.58*smooth(1.0,1.7,cut2)); col=mix(col,A(.045,.043,.042),.95*smooth(1.6,1.95,mica)); col=col*mix(A(1.02,1.0,.955),A(.985,1.0,1.02),smooth(-1.,1.,t.noise(.30,.012,.6)))
    return dict(col=col,h=.05*g-.16*smooth(.9,1.7,cut)-.08*smooth(1.,1.7,cut2),rough=.86)
if __name__=='__main__': [make(n) for n in sys.argv[1:] or ('gate_bronze','gate_granite')]
