"""The finished ground as a grid of 0.25 m: soil from the 1 m heights, smoothed; level courts, stairs and the beds of the paths cut into it -> out/ground.npz (x0, y0, step, z, kind, dem)
kind: 0 forest soil, 1 stone paving, 2 gravel, 3 stairs, 4 court (stone and gravel), 5 edge of a path, 6 town"""
from plan import *; from scipy.ndimage import map_coordinates,gaussian_filter,distance_transform_edt
import shapely,fork
ST=.25; X0,X1,Y0,Y1=-200.,440.,-150.,150.
def grid(): x=np.arange(X0,X1+ST/2,ST); y=np.arange(Y0,Y1+ST/2,ST); return x,y,*np.meshgrid(x,y)
def soil(X,Y):
    z=np.load(DATA+'/dem.npz'); G,gx,gy=z['dem1a_png'].astype(float),z['dem1a_png_x'],z['dem1a_png_y']; h=np.isnan(G); G=G[tuple(distance_transform_edt(h,return_distances=False,return_indices=True))]
    G=gaussian_filter(G,.9); return map_coordinates(G,[np.interp(Y.ravel(),gy,np.arange(len(gy))),np.interp(X.ravel(),gx,np.arange(len(gx)))],order=3,mode='nearest').reshape(X.shape)
def inside(poly,X,Y): return shapely.contains_xy(shapely.Polygon(poly),X,Y)
def out_dist(m): return distance_transform_edt(~m)*ST
def bed(Z,K,line,half,X,Y,S0=None,S1=None,win=7.,shoulder=1.2,kind=1,crown=.0,lock=(),of=None,own=None):
    """level strip along a line: height = smoothed soil along it (or along the line `of` with the same s); own(s, h) may change the heights; banks run out over `shoulder`"""
    from scipy.ndimage import gaussian_filter1d
    s=line.t; x,y=(of or line).p.T; i=((y-Y0)/ST); j=((x-X0)/ST); h=map_coordinates(Z,[i,j],order=1); h=gaussian_filter1d(h,win/(s[1]-s[0])/2.3,mode='nearest')
    for a,b,za,zb in lock: w=(s>=a)&(s<=b); h[w]=np.interp(s[w],[a,b],[za,zb])
    if own: h=own(s,h)
    x,y=line.p.T; near=(X>x.min()-half-4)&(X<x.max()+half+4)&(Y>y.min()-half-4)&(Y<y.max()+half+4); q=np.c_[X[near],Y[near]]; S,D=line.sd(q); H=np.interp(S,s,h); a=np.abs(D); ends=(S>-.3)&(S<line.len+.3)
    if S0 is not None: ends&=(S>=S0)&(S<=S1)
    w=np.clip((a-half)/shoulder,0,1); w=w*w*(3-2*w); z=Z[near]; k=K[near]; f=ends&(a<half+shoulder); z[f]=(H*(1-w)+z*w)[f]-crown*(np.minimum(a,half)[f]/half)**2; k[ends&(a<=half)]=kind; k[ends&(a>half)&(a<half+.5)&(k==0)]=5; Z[near]=z; K[near]=k; return h
def main(plain=False):
    """plain: the left row as surveyed, without the bend of photograph 33 (out/ground_plain.npz): the wood was drawn on it (nature/place.py)"""
    x,y,X,Y=grid(); dem=soil(X,Y); Z=dem.copy(); K=np.zeros(Z.shape,'u1'); K[(X<-12)&((Y>32)|(Y<-14))]=6
    for n,f in FLAT.items():
        m=inside(f['poly'],X,Y); d=out_dist(m); z=f['z']
        if isinstance(z,tuple): u,_=uv(np.c_[X.ravel(),Y.ravel()]); u=u.reshape(X.shape); u0,u1=u[m].min(),u[m].max(); z=z[0]+(z[1]-z[0])*np.clip((u-u0)/(u1-u0),0,1)
        w=np.clip(d/(.8 if n!='square' else 1.6),0,1); w=w*w*(3-2*w); f_=d<1.7; Z[f_]=(z*(1-w)+Z*w)[f_]; K[m]=4 if n!='basin' else 1
    prof={}
    prof['sando']=bed(Z,K,SANDO,12.,X,Y,win=16,shoulder=2.5,kind=1,lock=((SANDO.len-20.45,SANDO.len-4.15,36.35,37.567),(SANDO.len-4.15,SANDO.len,37.567,37.567)))      # level in front of the stairs, then down to the second torii
    for q in PAVED: K[inside(q,X,Y)&(K!=4)]=1
    S=lambda l,p: float(l.sd([p])[0][0])
    a=S(HILL,(102.3,22.2)); b=S(HILL,(115.2,21.5)); c=S(HILL,(72.3,33.2)); d=S(HILL,(92.4,33.4)); e1,e2=S(HILL,(84.1,33.3)),S(HILL,(87.9,33.3))
    for lo,hi,hf in ((0,c,2.6),(e1,e2,3.2),(d,a,2.4),(b,HILL.len,1.15)): prof['hill%d'%lo]=bed(Z,K,HILL,hf,X,Y,lo,hi,win=8 if lo>40 else 3)
    prof['right']=bed(Z,K,RIGHT,1.05,X,Y,win=9,shoulder=.9); sys.path.insert(0,HERE+'/match'); import night_rows; prof['left']=bed(Z,K,LEFT0 if plain else LEFT,1.05,X,Y,win=9,shoulder=.9,of=LEFT0,own=None if plain else night_rows.slope33)
    fork.set_survey(dict(LEFT=(LEFT.t,prof['left']),RIGHT=(RIGHT.t,prof['right'])))
    fork.into_grid(Z,K,X,Y)      # measured heights where the two tunnels begin
    for n,s in STAIRS.items():
        p,q=np.array(s['foot'][0],float),np.array(s['foot'][1],float); r=unit(q-p); g=A(-r[1],r[0]); W=np.linalg.norm(q-p); f=(X-p[0])*r[0]+(Y-p[1])*r[1]; t=(X-p[0])*g[0]+(Y-p[1])*g[1]; L=s['n']*s['tread']; m=(f>=0)&(f<=W)&(t>=0)&(t<=L); k=np.ceil(np.clip(t/s['tread'],1e-6,s['n'])); rise=(s['z1']-s['z0'])/s['n']; sl=s['z0']+rise*np.clip(t/s['tread']+.5,0,s['n'])
        e=(t>-.01)&(t<L+.01); w=np.clip(np.maximum(-f,f-W)/1.1,0,1); w=w*w*(3-2*w); b_=e&(w<1); Z[b_]=(sl*(1-w)+Z*w)[b_]; Z[m]=(s['z0']+rise*k)[m]; K[m]=3
    U,V=[a.reshape(X.shape) for a in uv(np.c_[X.ravel(),Y.ravel()])]      # beds of the front (made by approach/front.py): the soil lies a hand below their own
    for u0,u1,v0,v1,f in ((-13.0,-6.95,-16.2,-4.6,lambda u,v:-2.02+.024*(-v-5)+.62*np.clip((u+12.8)/5.4,0,1)**1.1),(-8.6,-7.3,4.6,15.2,lambda u,v:0*u-1.17),(-9.35,-8.6,4.6,15.2,lambda u,v:0*u-2.25),(-7.3,-5.9,4.6,15.2,lambda u,v:0*u-.07),(-6.95,-5.9,-16.2,-4.4,lambda u,v:0*u-.10)): m=(U>=u0)&(U<=u1)&(V>=v0)&(V<=v1)&(K!=3); Z[m]=39.86+f(U,V)[m]-.10
    np.savez_compressed(OUT+('/ground_plain.npz' if plain else '/ground.npz'),x0=X0,y0=Y0,step=ST,z=Z.astype('f4'),kind=K,dem=dem.astype('f4')); print('ground',Z.shape,Z.min().round(1),Z.max().round(1),{int(k):int((K==k).sum()*ST*ST) for k in np.unique(K)}); return X,Y,Z,K
if __name__=='__main__':
    import plan; row=plan.LEFT; plan.LEFT=plan.LEFT0; main(True); plan.LEFT=row; X,Y,Z,K=main(); from PIL import Image,ImageDraw
    gy,gx=np.gradient(Z,ST); s=np.clip(.62-gx*.55+gy*.55,0,1); C=np.array([(.75,.72,.6),(.95,.95,.98),(.95,.9,.75),(1,.6,.5),(.8,.9,1),(.7,.85,.6),(.85,.8,.85)])[K]; im=Image.fromarray((C*s[...,None]*255).astype('u1')[::-1]); (im.save(sys.argv[1]) if len(sys.argv)>1 else None)      # picture of the zones: ground.py <file.png>
