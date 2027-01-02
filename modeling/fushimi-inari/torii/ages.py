"""Which inscription stands on which torii: the date must fit the paint. A post of 1978 is not fresh, one of last spring is not flaking. ages.match(list of places) sets `ins`; the same text does not come back within most of the sheet"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from fi import *
YEARS=dict(shu_new=3,shu_mid=11,shu_rose=18,shu_ring=27,shu_worn=29,shu_old=31,shu_pink=38)      # how long ago each lacquer was last put on
NOW=2026
def look(g,_c={}):
    """(mean age of the paint of the two posts, name of the sheet) of a shape"""
    if g not in _c:
        m=Mesh.load(GEO+'/%s.npz'%g); B=m.arrays(); d=B['solid']; a=[]
        for i,n in enumerate(m.names):
            if n not in YEARS: continue
            z=d['pos'][d['mat'].ravel()==i]
            if len(z)>150 and np.ptp(z[:,2])>1.1: a.append(YEARS[n])
        sh=[n for i,n in enumerate(m.names) if n.startswith('donor') and 'sign' in B and (B['sign']['mat'].ravel()==i).any()]; _c[g]=(float(np.mean(a)) if a else 15.,sh[0] if sh else None)
    return _c[g]
def match(O_):
    SG=json.load(open(TEX+'/signs.json')); L={}
    for e in O_:
        if '/great' in e['geo']: continue
        a,sh=look(e['geo']); y=SG.get(sh,{}).get('years') if sh else None
        if y: L.setdefault(sh,[]).append((e,a,y))
    for sh,E in sorted(L.items()):
        R=np.random.default_rng(sum(map(ord,sh))); E.sort(key=lambda q:(str(q[0].get('line')),q[0].get('s') or 0.)); last={}; d=[]
        for k,(e,a,y) in enumerate(E):
            n=len(y); cost=np.array([(abs(NOW-v-a)/9. if v else 1.6)+(9. if k-last.get(i,-999)<min(n*.55,26) else 0)+.9*np.exp(-(k-last.get(i,-999))/n) for i,v in enumerate(y)])+R.normal(0,.25,n); i=int(cost.argmin()); e['ins']=i; last[i]=k
            if y[i]: d.append(abs(NOW-y[i]-a))
        print('dates and paint,',sh,len(E),'posts, years apart: median %.0f, worst tenth %.0f'%(np.median(d),np.quantile(d,.9)),flush=True)
