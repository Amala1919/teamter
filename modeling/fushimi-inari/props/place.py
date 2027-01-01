"""Where the props stand -> out/place_props.json. Lanterns carry "lit": the name of their burning version for the evening. python3 place.py"""
from pc import *; from plan import *
P=[]; PF=1.2+.33
def add(geo,M,**k): P.append(dict(geo='props/'+geo,m=np.asarray(M)[:3].round(5).ravel().tolist(),**k))
def on(line,s,d=0.,dz=0.,turnz=0.): p,t=line.at(s,d); return place((*p[0],float(ground(p)[0])+dz),math.atan2(t[0,1],t[0,0])-math.pi/2+turnz)
def hg(u,v): return float(ground(hall(u,v))[0])
T=[e for e in json.load(open(OUT+'/place_torii.json')) if e['geo'].startswith(('torii/s','torii/o','torii/t33'))]; TP=np.array([[e['m'][3],e['m'][7],e['m'][11]] for e in T])
# ---- the fork
import fork_props as FP; W_=FP.W; add('torii_stone',W_); add('marker',W_@FP.marker_place()); add('fork_sapling',W_); FORK=[W_@m for m in FP.lantern_places()]      # as photographed
# ---- stone foxes on both sides before the stone torii, looking at each other across the path, letters towards those who come
for s in (1,-1):
    M=on(HILL,HILL.len-3.75,s*2.95,dz=-.05); add('pedestal_fox',M); add('fox_stone_jewel' if s<0 else 'fox_stone_scroll',M@move(0,0,PF)@turn('z',90*s))
# ---- small lanterns in the tunnels, hooked to the tie beam nearest to every ninth metre; on the left for those who come down
LA=json.load(open(HERE+'/match/posts.json'))['lanterns']
TURN=dict(RIGHT={41.5:2,50.5:6,59.:7,76.5:4,67.3:4},LEFT={23.5:4,32.5:6,41.:0,50.:1,57.:2,61.7:1})      # how each one is turned (steps of 1.5 degrees)
for name,line,rest in (('RIGHT',RIGHT,(41.5,50.5,59.,76.5)),('LEFT',LEFT,(23.5,32.5,41.,50.,57.))):      # two of them where photographs show them, the others about every nine metres
    s,d=line.sd(TP[:,:2]); ok=np.flatnonzero(np.abs(d)<.25)
    for w,side in [(x,None) for x in rest]+[tuple(x) for x in LA[name]]: i=ok[np.argmin(np.abs(s[ok]-w))]; M=np.r_[np.array(T[i]['m']).reshape(3,4),[[0,0,0,1]]]; M[:3,:3]=place((0,0,0),math.atan2(M[1,0],M[0,0]))[:3,:3]; add('lantern_black_off',M@move(.48 if side is None else side,0,1.722)@turn('z',45+(TURN[name][round(w,1)]-4)*1.5),lit='props/lantern_black_on',dry=0)
for M in FORK: add('lantern_black_off',M,lit='props/lantern_black_on',dry=0)
# ---- the gate: red standing lanterns at the foot of the stairs, foxes at the head of them
for s in (1,-1):
    add('lantern_red_off',at('gate')@move(-5.85 if s>0 else 5.39,-11.95,-2.04 if s>0 else -2.005)@np.diag([1.08,1.08,1.08,1.]),lit='props/lantern_red_on')      # their stones: approach/front_feet
    add('pedestal_gate_l' if s>0 else 'pedestal_gate_r',at('gate')); [add(g,at('gate')@move(-5.42 if s>0 else 5.21,-6.071,2.028 if s>0 else 2.064)@turn('z',90*s)@np.diag([1.24,1.24,1.24,1.])) for g in ('pedestal_gate_top','fox_bronze_key' if s>0 else 'fox_bronze_jewel')]      # sizes measured on photographs of the whole gate
sys.path.insert(0,HERE+'/match'); json.dump([[e['m'][3],e['m'][7],e['geo']] for e in P],open(OUT+'/props_plain.json','w')); import night_stretch; night_stretch.props(P)
if __name__=='__main__': json.dump(P,open(OUT+'/place_props.json','w')); print(len(P),'placed'); import collections; print(collections.Counter(e['geo'] for e in P)); [print('  missing',g) for g in {e['geo'] for e in P} if not os.path.exists(GEO+'/%s.npz'%g)]
