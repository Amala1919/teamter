"""Single fallen leaves and bits of cedar on the swept places east of x = 70: few in the open, more in the lee of kerbs, walls and bases, where the broom does not reach -> out/place_scatter.json"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from zones import *; from scipy.ndimage import gaussian_filter,map_coordinates
R=np.random.default_rng(606); KIND=[('fallen_shii',.27),('fallen_oak',.17),('fallen_camphor',.24),('fallen_long_a',.05),('fallen_long_c',.05),('fallen_long_e',.05),('fallen_maple_red',.05),('fallen_maple_orange',.03),('fallen_cedar',.09)]
F=gaussian_filter(R.normal(0,1,(256,256)),3.,mode='wrap'); F/=F.std(); blot=lambda q:np.clip(.55+.75*map_coordinates(F,[q[:,1]*2.2%255,q[:,0]*2.2%255],order=1),.04,2.4)
Z=zones(); K=[Polygon(k['pts']) for k in json.load(open(OUT+'/keep_built.json')) if 'floor' not in k['name'] and 'forecourt' not in k['name'] and 'stairs' not in k['name'] and 'square' not in k['name']]; east=box(70,-95,282,60); solid=unary_union(K); L=[]
for zone,open_,rim in (('gravel',1.1,9.),('hill',.55,5.),('sand',.55,7.),('tunnel',.0,2.2)):
    g=Z[zone].intersection(east).difference(solid); x0,y0,x1,y1=g.bounds; q=np.c_[R.uniform(x0,x1,400000),R.uniform(y0,y1,400000)]; q=q[shapely.contains_xy(g,*q.T)]; dens=len(q)/g.area; edge=shapely.distance(unary_union([g.boundary,solid.boundary]),shapely.points(q)); want=(open_+rim*np.exp(-edge/.16))*blot(q); q=q[R.random(len(q))<want/dens]; z=ground(q); n0=len(L)
    for (x,y),h in zip(q,z):
        k=KIND[R.choice(len(KIND),p=np.array([v for _,v in KIND])/sum(v for _,v in KIND))][0]; a=R.uniform(0,6.283); s=R.uniform(.72,1.12)*(.7 if 'maple' in k else 1.); t=R.normal(0,.10,2); n=unit(A(t[0],t[1],1.)); u=unit(np.cross(A(-math.sin(a),math.cos(a),0),n)); v=np.cross(n,u); M=np.c_[u*s,v*s,n*s*(1 if R.random()<.6 else 1),A(x,y,float(h)+.003)]; L.append(dict(geo='plants/'+k,m=M.round(4).ravel().tolist()))
    print(zone,'%.0f m2'%g.area,len(L)-n0,'pieces')
json.dump(L,open(OUT+'/place_scatter.json','w'))
