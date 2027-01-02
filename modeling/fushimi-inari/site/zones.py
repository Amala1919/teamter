"""What the ground is made of, as outlines instead of 25 cm squares. Lanes and borders were read from the aerial photo drawn in the axis frame of the shrine (u = metres from the gate towards the main hall, v = metres to the left).
zones() -> {kind: shapely (multi)polygon in x, y}; LANES are laid with real slabs by site/floor.py. `zones.py <out.png>` draws the map.
kinds: slab (lanes of granite slabs), sett (small cubes beside the approach), plaza, gravel (dark grey crushed stone of the courts), sand (tan trodden ground round the inner hall), asphalt, yard (between houses of the town), stairs, soil (everything else)"""
from plan import *; import shapely; from shapely.geometry import Polygon,LineString,box; from shapely.ops import unary_union
XY=lambda q:[tuple(hall(u,v)) for u,v in q]
# ---- lanes: middle line (u, v), width, stones across, length of a stone
LANES=dict(
 ring_w=dict(l=[(12.35,-10.1),(12.35,12.0)],w=2.3,n=3,len=.9),
 ring_s=dict(l=[(13.5,-9.2),(28.2,-9.2)],w=1.8,n=3,len=.9),
 ring_n=dict(l=[(13.5,10.9),(27.2,10.9)],w=1.8,n=3,len=.9),
 ring_e=dict(l=[(27.3,-8.3),(27.3,10.0)],w=1.8,n=3,len=.9),
 gate_s=dict(l=[(11.25,-10.0),(3.4,-15.4)],w=1.9,n=2,len=1.0),
 north=dict(l=[(2.4,21.0),(17.6,11.8)],w=2.9,n=4,len=1.0),
 shop=dict(l=[(27.0,11.8),(27.0,28.4)],w=1.7,n=2,len=1.0),
 road=dict(l=[(2.3,25.0),(17.0,28.2),(33.0,30.4),(50.,31.0),(74.,31.4)],w=3.6,n=5,len=1.1),
 up_ns=dict(l=[(66.1,10.2),(66.1,29.6)],w=2.6,n=3,len=1.0),
 up_ew=dict(l=[(47.2,17.2),(71.4,17.2)],w=2.9,n=4,len=1.0),
 up_w=dict(l=[(46.4,12.6),(46.4,15.75)],w=2.2,n=3,len=1.0),
 main_s=dict(l=[(59.0,-8.75),(73.2,-8.75)],w=1.5,n=2,len=1.0),
 store=dict(l=[(73.0,-8.0),(73.0,-24.5)],w=1.5,n=2,len=1.0),
 diag_a=dict(l=[(60.6,-9.5),(67.3,-17.3)],w=1.3,n=2,len=1.0),
 diag_b=dict(l=[(72.2,-9.5),(67.3,-17.3)],w=1.3,n=2,len=1.0),
)
AXIS=dict(court=(6.6,33.1,-3.2,3.2),podium=(-6.4,6.5,-7.5,7.5),upper=(36.1,42.5,-9,10))      # laid by stone/paths.py
GRAVEL=[[(6.6,-26),(33.2,-26),(33.2,29),(2.3,29.6),(2.3,16.2),(6.6,13.6)],[(28.5,-26.5),(36,-26.5),(36,-47),(28.5,-47)],[(36,-22),(76.5,-22),(76.5,-6),(78.5,-6),(78.5,31.5),(36,31.5)]]
PLAZA=[[(-14.3,16.3),(2.3,16.3),(2.3,32.2),(-4,32.4),(-15,33),(-22,41),(-27,46),(-31,43),(-24,35),(-19.5,26.5),(-15.2,21)]]
ASPHALT_XY=[[(-152,-17.5),(-108,-15.2),(-62,-12.4),(-36.5,-14.4),(-18,-13.9),(-16.5,-46),(-24,-72),(-71,-72),(-71,-49.5),(-99,-49.5),(-99,-62),(-119,-62),(-119,-36),(-152,-33.5)],
 [(-163.5,-112),(-154.2,-112),(-155.6,110),(-164.0,110)]]
def rdcl(lim=(-420,620,-400,400)):
    """middle lines of the public roads (GSI vector tiles)"""
    import glob; from geo import xy; L=[]
    for g in sorted(glob.glob(DATA+'/tiles/experimental_rdcl*.geojson')):
        for e in json.load(open(g))['features']:
            if e['geometry']['type']=='LineString':
                p=np.array([xy(*q[:2]) for q in e['geometry']['coordinates']]); w=e['properties'].get('Width') or e['properties'].get('rnkWidth') or ''
                if len(p)>1 and lim[0]<p[:,0].mean()<lim[1] and lim[2]<p[:,1].mean()<lim[3]: L.append((p,str(w),e['properties']))
    return L
def lane_poly(q,xyframe=False): return LineString(q['l'] if xyframe else XY(q['l'])).buffer(q['w']/2,cap_style='flat',join_style='mitre')
def strip_poly(line,half,s0=0.,s1=None):
    s=np.arange(s0,(s1 or line.len)+.01,.5); return LineString(line.at(s)[0]).buffer(half,cap_style='flat',join_style='mitre')
def zones():
    Z={}; P=lambda q:Polygon(q).buffer(0)
    lanes=unary_union([lane_poly(q) for q in LANES.values()]+[P(rect(a,b,c,d)) for a,b,c,d in AXIS.values()]); stairs=unary_union([P([s['foot'][0],s['foot'][1],tuple(A(*s['foot'][1])+g),tuple(A(*s['foot'][0])+g)]) for s in STAIRS.values() for g in [(lambda r:A(-r[1],r[0])*s['n']*s['tread'])(unit(A(*s['foot'][1])-A(*s['foot'][0])))]])
    soil=box(-200,-150,440,150); road=unary_union([LineString(p).buffer(2.4) for p,w,_ in rdcl() if p[:,0].max()<-25 or p[:,1].min()>34 and p[:,0].max()<60 or p[:,1].max()<-40 and p[:,0].max()<45])
    S=lambda q:float(HILL.sd([q])[0][0]); a_,b_,c_,d_=S((102.3,22.2)),S((115.2,21.5)),S((72.3,33.2)),S((92.4,33.4)); hill=unary_union([strip_poly(HILL,w,s0,s1) for w,s0,s1 in ((2.48,0,c_+.3),(3.28,S((84.1,33.3))-.3,S((87.9,33.3))+.3),(2.28,d_-.3,a_+.3),(.78,b_-.3,None))]); tunnels=unary_union([strip_poly(RIGHT,1.05),strip_poly(LEFT,1.05)]); q=FLAT['square']['poly']
    Z['slab']=lanes; Z['stairs']=stairs; Z['hill']=hill; Z['tunnel']=tunnels
    Z['sett']=unary_union([strip_poly(SANDO,12.)]+[P(rect(-36,-5,-16.9,-12)),P(rect(-26,-14.3,12,19.5))]); Z['plaza']=unary_union([P(XY(q_)) for q_ in PLAZA]); Z['gravel']=unary_union([P(XY(q_)) for q_ in GRAVEL]); Z['sand']=P(q).union(strip_poly(END,2.6)); Z['asphalt']=unary_union([P(q_) for q_ in ASPHALT_XY]+[road.intersection(soil)]); Z['podium']=P(FLAT['podium']['poly']).union(P(FLAT['basin']['poly'])); Z['gravel']=unary_union([Z['gravel'],P(FLAT['terrace']['poly']),P([(92.2,29.8),(101.9,18.6),(101.9,29.8)]),P([(115.9,12.4),(118.2,10.9),(130.2,11.3),(131.8,12.6),(131.8,23.9),(129.8,25.2),(129.8,30.9),(119.2,31.2),(116.2,30.2),(115.9,25.5)]).buffer(.5).buffer(-.3)])      # terrace with the Tamayama shrine, yard of the Okumiya and the Byakko shrine
    Z['yard']=unary_union([box(-200,32,-12,150),box(-200,-150,-12,-14)]).buffer(-.01)
    used=None; out={}
    for k in ('stairs','slab','podium','sett','hill','tunnel','plaza','gravel','sand','asphalt','yard'): g=Z[k] if used is None else Z[k].difference(used); out[k]=g.buffer(0); used=g if used is None else unary_union([used,g]).buffer(.0005).buffer(-.0005)
    out['soil']=soil.difference(used).buffer(0); return out
COL=dict(stairs=(1,.55,.45),slab=(.95,.95,.9),podium=(.9,.8,.8),sett=(.75,.75,.85),hill=(.9,.9,.95),tunnel=(1,.5,.2),plaza=(.95,.88,.75),gravel=(.55,.6,.62),sand=(.9,.8,.6),terrace=(.7,.75,.7),asphalt=(.45,.45,.5),yard=(.75,.7,.65),soil=(.45,.55,.3))
if __name__=='__main__':
    from PIL import Image,ImageDraw
    Z=zones(); k=5; x0,x1,y0,y1=-200,300,-110,110; I=Image.new('RGB',(int((x1-x0)*k),int((y1-y0)*k))); d=ImageDraw.Draw(I)
    for n,g in Z.items():
        print(n,round(g.area),'m2')
        for p in getattr(g,'geoms',[g]):
            if p.geom_type=='Polygon' and not p.is_empty: d.polygon([((a-x0)*k,(y1-b)*k) for a,b in p.exterior.coords],fill=tuple(int(255*c) for c in COL[n])); [d.polygon([((a-x0)*k,(y1-b)*k) for a,b in h.coords],fill=(0,0,0)) for h in p.interiors]
    order=sorted(((p.area,n,p) for n,g in Z.items() for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon'),key=lambda t:-t[0])
    for a,n,p in order: d.polygon([((a_-x0)*k,(y1-b)*k) for a_,b in p.exterior.coords],fill=tuple(int(255*c) for c in COL[n]))
    I.save(sys.argv[1])
