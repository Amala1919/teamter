"""CityGML -> compact pickle in local metres (x east, y north, z up; origin 139.7655E 35.6735N). python3 -I gml.py in.gml out.pkl"""
import sys,math,pickle,re,numpy as np
from lxml import etree
LON0,LAT0=139.7655,35.6735
a=6378137.0; f=1/298.257222101; e2=f*(2-f); s=math.sin(math.radians(LAT0)); N=a/math.sqrt(1-e2*s*s); M=a*(1-e2)/(1-e2*s*s)**1.5
KX=math.radians(1)*N*math.cos(math.radians(LAT0)); KY=math.radians(1)*M
course=np.load(sys.argv[3]) if len(sys.argv)>3 else None      # lon lat of the course
C=np.c_[(course[:,0]-LON0)*KX,(course[:,1]-LAT0)*KY]
from scipy.spatial import cKDTree
seg=np.linspace(0,1,8,endpoint=False)[:,None,None]; tree=cKDTree((C[:-1]*(1-seg)+C[1:]*seg).reshape(-1,2)); REACH=float(sys.argv[4])
ln=lambda e: e.tag.rsplit('}',1)[-1] if isinstance(e.tag,str) else ''
GID='{http://www.opengis.net/gml}id'
def ring(t):
    v=np.array(t.split(),float).reshape(-1,3); p=np.c_[(v[:,1]-LON0)*KX,(v[:,0]-LAT0)*KY,v[:,2]]
    return p[:-1] if len(p)>3 and np.allclose(p[0],p[-1]) else p
SURF={'WallSurface','RoofSurface','GroundSurface','OuterCeilingSurface','OuterFloorSurface','ClosureSurface','Window','Door','BuildingInstallation','TrafficArea','AuxiliaryTrafficArea','BridgeInstallation','BridgeConstructionElement','BridgePart','OuterBridgeConstruction','outerBridgeConstruction','outerBridgeInstallation'}
out=[]; tex={}      # ring id -> (image, uv)
def walk(e,lod,surf,fn,acc):
    for c in e:
        n=ln(c)
        if not n: continue
        l,s_,g=lod,surf,fn
        m=re.match(r'lod(\d)',n)
        if m: l=int(m.group(1))
        if n in SURF: s_=n; q=[x.text for x in c if ln(x) in('function','class') and x.text]; g=','.join(q) or fn
        if n=='Polygon':
            ext=None; holes=[]; pid=c.get(GID); rid=None
            for r in c:
                k=ln(r); L=[x for x in r.iter() if ln(x)=='LinearRing']; 
                for x in L:
                    t=[y.text for y in x.iter() if ln(y)=='posList']
                    if not t: continue
                    p=ring(t[0])
                    if k=='exterior': ext=p; rid=x.get(GID)
                    else: holes.append(p)
            if ext is not None: acc.append([l,s_,g,ext.astype(np.float32),[h.astype(np.float32) for h in holes],pid,rid])
        else: walk(c,l,s_,g,acc)
KEEP={'class','function','usage','measuredHeight','storeysAboveGround','name','width','height','species','crownDiameter','trunkDiameter','yearOfConstruction'}
for ev,e in etree.iterparse(sys.argv[1],events=('end',),huge_tree=True,resolve_entities=False,no_network=True):
    n=ln(e)
    if n=='cityObjectMember':
        for o in e:
            if not ln(o): continue
            acc=[]; walk(o,None,None,None,acc)
            if not acc: continue
            c=np.concatenate([p[3][:,:2] for p in acc[:40]])
            if tree.query(c[::max(1,len(c)//12)])[0].min()>REACH: continue
            top=max(p[0] or 0 for p in acc); A={}
            for x in o:
                if ln(x) in KEEP and x.text and x.text.strip(): A[ln(x)]=x.text.strip()
            out.append(dict(id=o.get(GID),kind=ln(o),attr=A,lods=sorted({p[0] for p in acc}),polys=[p for p in acc if p[0]==top]+([p for p in acc if p[0]==0 or p[0]==1] if 0 else [])))
        e.clear()
        while e.getprevious() is not None: del e.getparent()[0]
    elif n=='ParameterizedTexture':
        img=None
        for x in e.iter():
            k=ln(x)
            if k=='imageURI': img=x.text
            elif k=='textureCoordinates': tex[(x.get('ring') or '').lstrip('#')]=(img,np.array(x.text.split(),np.float32).reshape(-1,2))
        e.clear()
used={p[6] for o in out for p in o['polys']}
pickle.dump(dict(objs=out,tex={k:v for k,v in tex.items() if k in used}),open(sys.argv[2],'wb'),-1)
from collections import Counter
print(sys.argv[2],len(out),'objects',sum(len(o['polys']) for o in out),'polygons',len([1 for k in tex if k in used]),'textured rings; lods',Counter(max(o['lods']) for o in out).most_common())
