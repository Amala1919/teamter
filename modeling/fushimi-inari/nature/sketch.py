"""Quick drawings without Blender (flat, lit from one side): sketch.py name+name out.png [az=20 el=10 px=500 max=150000]"""
from veg import *; from PIL import Image
k=dict(az=20.,el=8.,px=500,max=160000); k.update({a:float(b) for a,b in (x.split('=') for x in sys.argv[3:])}); q=leaves_json(); col={a:np.array(b['color']) for a,b in q.items() if 'color' in b}; col.update(bamboo=A(.12,.19,.04) if 0 else col['bamboo'],bark_sugi=A(.12,.07,.045),moss=A(.05,.07,.016)); R=[]
a,e=np.radians(k['az']),np.radians(k['el']); f=A(np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)); r=unit(np.cross(UP,f)); u=np.cross(f,r); L=unit(r*-.6+u*.7+f*.45)
for n in sys.argv[1].split('+'):
    m=Mesh.load(GEO+'/plants/%s.npz'%n); tot=sum(m.count().values()); rs=RNG(1)
    for b,B in m.b.items():
        p,T=B['pos'][0].astype(float),B['tri'][0]; fn=unit(np.cross(p[T[:,1]]-p[T[:,0]],p[T[:,2]]-p[T[:,0]])); sh=.45+.75*np.abs(fn@L); T=T[rs.random(len(T))<k['max']/tot] if tot>k['max'] else T; fn=unit(np.cross(p[T[:,1]]-p[T[:,0]],p[T[:,2]]-p[T[:,0]])); sh=.40+.8*np.abs(fn@L); B['tri']=[np.arange(3*len(T)).reshape(-1,3)]
        for c in Mesh.COLS: B[c]=[B[c][0][T.ravel()]]
        B['tint']=[B['tint'][0]*np.repeat(sh,3)[:,None]*1.3]
    P=np.concatenate([B['pos'][0] for B in m.b.values()]); x,y=P@r,P@u; c=(x.max()+x.min())/2; h=max(np.ptp(x),np.ptp(y))*.52; cy=(y.max()+y.min())/2; I=paint(m,(int(k['px']),)*2,r,u,(c-h,cy-h,c+h,cy+h),col,ss=2); I=I.astype(float); al=I[...,3:]/255; R.append((I[...,:3]*al+(1-al)*A(205,215,225)).astype('u1')); print(n,'%.2f m across'%(2*h),tot)
Image.fromarray(np.concatenate(R,1)).save(sys.argv[2])
