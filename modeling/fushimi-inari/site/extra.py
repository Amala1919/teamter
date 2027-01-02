"""Small things along the way, from the prop makers' store -> out/place_extra.json"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from plan import *
L=[]; R=np.random.default_rng(4)
def put(g,x,y,yaw,z=None,tilt=0.): L.append(dict(geo=g,m=(place((x,y,(ground([[x,y]])[0] if z is None else z)-.02),yaw))[:3].round(5).ravel().tolist()))
def beside(g,s,d,turn=0.): p,t=HILL.at(s,d); put(g,*p[0],math.atan2(t[0,1],t[0,0])-math.pi/2+turn)
s0=float(HILL.sd([(119.3,11.5)])[0][0])
for i,s in enumerate(np.arange(s0+1.5,HILL.len-9,11.5)):      # old stone lanterns behind the big torii, by turns left and right
    beside('props/lantern_stone_old_off' if i%3 else 'props/lantern_stone_off',s+R.uniform(-1,1),(2.75 if i%2 else -2.75)+R.normal(0,.15),(-.5 if i%2 else .5)*math.pi*-1+R.normal(0,.08))
for x,y in ((105.5,25.1),(105.5,18.4),(116.6,24.9),(116.4,18.1)): put('props/lantern_stone_off',x,y,-math.pi/2)
O_=HALLS['okusha']; M=at('okusha'); w=lambda x,y:(M@np.array([x,y,0,1]))[:2]
for g,x,y,a in (('props/ema_rack',-6.6,-3.2,.35),('props/torii_small_rack',6.8,-3.4,-.3),('props/lantern_stone_off',-3.9,-6.4,0),('props/lantern_stone_off',3.9,-6.4,0),('props/bench',-8.6,-7.5,1.2),('props/bench',8.4,-8.,-1.1)): p=w(x,y); put(g,*p,O_['yaw']+a)
sys.path.insert(0,HERE+'/match'); import own_things; L+=own_things.things()      # stakes, seedlings and the young growth outside the tunnels
# at the bend of the right way (s 60 to 70) the sun comes low from the side of the left row of photograph 31 (negative d): every second plant behind that row is left out there, so that flecks reach the feet of the posts as in photograph 31
B_=[]
for i,e in enumerate(L):
    if e['geo'].startswith(('plants/under','plants/shrub')):
        s_,d_=[float(np.ravel(q)[0]) for q in RIGHT.sd([(e['m'][3],e['m'][7])])]
        if 60.<s_<70. and -4.6<d_<-1.5: B_.append((s_,i))
out_={i for n,(s_,i) in enumerate(sorted(B_)) if n%2}; L[:]=[e for i,e in enumerate(L) if i not in out_]
json.dump(L,open(OUT+'/place_extra.json','w')); print('extra',len(L))
