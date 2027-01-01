"""Two surfaces of the gate foxes, measured by eye from photographs in high sun: weathered bronze without gloss (gate_bronze) and comb-dressed granite (gate_granite). python3 gate_tex.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/tex')
from tx import *
S=.115; st=lambda n,a,b:smooth((a-.5)/S,(b-.5)/S,n) if b>a else smooth(-(a-.5)/S,-(b-.5)/S,-n)
@layer('gate_bronze',1.2,1.2,2048,metal=0.,ior=1.40,porous=.1,moss=0.,dirt=0.,micro=.1,macro=.35,vary=.1,note='old bronze under a dull blue-grey skin, v = up: rain streaks hang down; darkness, runs and dust come from the tint of the figure')
def gate_bronze(t):
    a=t.noise(.14,.0012,.69); c=t.noise(.033,.0012,.74); f=t.noise(.0072,.0009,.74); rr=t.noise(.030,.0012,.69,1,10.6); hr=t.noise(.0085,.0009,.69,1,13.)
    col=mix(A(.060,.092,.112),A(.112,.140,.140),st(a,.36,.66)); col=mix(col,A(.155,.180,.162),.55*st(c,.42,.70)); col=mix(col,A(.200,.212,.175),.20*st(rr,.56,.74)); col=mix(col,A(.034,.052,.060),.22*st(rr,.44,.30)); col=mix(col,A(.070,.096,.106),.40*st(f,.35,.65)); col=mix(col,A(.190,.212,.190),.24*st(hr,.55,.72)); col=mix(col,A(.040,.058,.068),.22*st(hr,.44,.30))
    return dict(col=col*A(.89,.985,.975),h=.10*c+.07*f,rough=.665+.05*(.6*a+.4*c),even=.5)
@layer('gate_granite',1.6,1.6,2048,porous=.55,moss=.05,dirt=.0,micro=.15,macro=.5,vary=.2,note='granite dressed with a comb chisel: fine lines lie level, v = up')
def gate_granite(t):
    sp=t.noise(.0034,.0011,1.); sq=t.noise(.0068,.0012,.74); bg=t.noise(.45,.03,.86); md=t.noise(.11,.003,.74); tool=t.noise(1/150,.0011,.74,3.95,1); rain=t.noise(.09,.0015,.69,1,10.); fl=t.noise(.0026,.0010,1.)
    col=mix(A(.225,.206,.170),A(.505,.470,.392),st(sp,.38,.62)); col=mix(col,A(.235,.220,.195),st(sq,.56,.68)); col=mix(col,A(.09,.085,.08),.75*st(fl,.66,.72)); col=mix(col,A(.290,.278,.255),.34*st(bg,.38,.72)); col=mix(col,A(.235,.218,.190),.46*st(tool,.42,.62)); col=mix(col,A(.60,.565,.49),.38*st(tool,.44,.28)); col=mix(col,A(.195,.180,.158),.42*st(rain,.54,.76))
    d=t.level(t.noise(.55,.02,.9)); col=mix(col,A(.17,.165,.155),.45*smooth(.006,.0,d)*st(md,.50,.66)); md2=t.noise(.05,.004,.5); col=col*rgb(A(1.12,1.10,1.07),1+.075*md2.clip(-2,2)); col=mix(col,A(.16,.15,.135),.55*st(t.noise(.011,.0015,.8),.67,.74)); return dict(col=col,h=.06*sp+.08*tool,rough=.86,even=.4)
if __name__=='__main__': [make(n) for n in sys.argv[1:] or ('gate_bronze','gate_granite')]
