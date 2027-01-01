"""Which model stands where: read from out/place_*.json -> game/scene.json + game/scene.npz (matrices), used by bake.py and pack.py   python3 scene.py"""
from common import *
SUN=dict(a=dict(az=239,el=8.5,sky=dict(dust=1.2,veil=.85,veil_seed=2.3)),f=dict(az=235,el=22.,sky=dict(dust=1.,veil=.45,veil_seed=4.1)))      # a: approach and halls, f: hill and forest; the page moves from one to the other between x = 70 and 98
LANES=dict(a=[(hall(-8,0),15.,150.),(A(-52.,-4.),9.,60.)],f=[(RIGHT.at(RIGHT.len-16)[0][0],11.,36.),(A(197.,-17.),9.,42.),(A(165.,-4.),8.,32.),(LEFT.at(LEFT.len*.62)[0][0],5.,30.),(RIGHT.at(20.)[0][0],4.,30.),(HILL.at(HILL.len-22.)[0][0],5.,30.)])      # where the sun must come through: trees in these lanes throw no shadow
def zone_of(x): return np.where(np.asarray(x)<84,'a','f')
def shades(p,z):
    s=SUN[z]; a=np.radians(s['az']); u=A(np.sin(a),np.cos(a)); return any(0<(p-t)@u<reach and abs((p-t)[0]*u[1]-(p-t)[1]*u[0])<half for t,half,reach in LANES[z])
def model_of(g):
    """geo name -> name of the light model, None: it is part of the blocks (solid.py)"""
    n=g.split('/')[-1]
    if g.startswith('torii/'): return None if 'great' in g else 'torii_'+n.rstrip('0123456789')
    if g.startswith('stone/peb'): return 'peb%d'%(int(n[3:])%2)
    if g.startswith('stone/sett'): return 'sett%d'%(int(n[4:])%3)
    if g.startswith('plants/'):
        for e in ('_near','_mid','_far'):
            if n.endswith(e): n=n[:-len(e)]
        k,_,v=n.rpartition('_'); return k+'_a' if k=='bamboo' else k+('_b' if os.path.exists(GEO+'/plants/%s_b_mid.npz'%k) else '_a') if v=='c' and k in('sugi','hinoki','shii','kashi','kusu') else n      # two shapes of a kind are enough, turned and scaled
    return g.replace('/','__')
def build():
    REG=js(GAME+'/models.json'); S={}; miss={}; n=0
    for l,g,M,k in places(['torii','stone','trees','under','leaves','props','approach','halls']):
        m=model_of(g)
        if m is None: continue
        if m not in REG:
            if l in('trees','under','leaves') or '/plants' in g: miss[m]=miss.get(m,0)+1
            continue
        p=M[:2,3]; z=str(zone_of(p[0])); S.setdefault(m,[]).append((M[:3].ravel(),k.get('ins',0),int(g.split('/')[1].lstrip('abcdefghijklmnopqrstuvwxyz_')) if m.startswith('torii_') else 0,k.get('dry',0),0 if REG[m].get('cast',1)==0 or l=='trees' and shades(p,z) else 1)); n+=1
    q={}; I={}; o=0
    for m in sorted(S): E=S[m]; M=np.array([e[0] for e in E],'f8'); i=np.lexsort((np.floor(M[:,7]/16),np.floor(M[:,3]/16))); q[m+'.m']=M[i]; q[m+'.f']=np.array([e[1:] for e in E],'f4')[i]; I[m]=dict(first=o,n=len(E)); o+=len(E)
    np.savez_compressed(GAME+'/scene.npz',**q); json.dump(dict(sets=I,count=o,sun=SUN),open(GAME+'/scene.json','w')); print('things',n,'sets',len(I),'without a model:',miss)
    print('trees that let the sun pass:',sum(int((q[m+'.f'][:,3]==0).sum()) for m in I if REG[m]['kind']=='tree'),'of',sum(I[m]['n'] for m in I if REG[m]['kind']=='tree'))
if __name__=='__main__': build()
