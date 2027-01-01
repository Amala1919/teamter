"""Overview picture: shaded relief from the 1 m heights, building outlines, road lines. map.py out.png x0 y0 x1 y1 px_per_m [photo]"""
import sys,json,glob,pickle,numpy as np; from geo import *; from PIL import Image,ImageDraw,ImageFont; from scipy.ndimage import map_coordinates,gaussian_filter
out,x0,y0,x1,y1,k=sys.argv[1],*map(float,sys.argv[2:7]); W,H=int((x1-x0)*k),int((y1-y0)*k); z=np.load(DATA+'/dem.npz'); G,gx,gy=z['dem1a_png'],z['dem1a_png_x'],z['dem1a_png_y']; G=np.where(np.isnan(G),np.nanmin(G),G)
X=x0+(np.arange(W)+.5)/k; Y=y1-(np.arange(H)+.5)/k; YY,XX=np.meshgrid(np.interp(Y,gy,np.arange(len(gy))),np.interp(X,gx,np.arange(len(gx))),indexing='ij'); h=map_coordinates(G,[YY,XX],order=1)
if 'photo' in sys.argv:
    import math; P=np.array(Image.open(DATA+'/photo18.png')).astype(float); n=2**18*256; px=((X/KX+LON0)+180)/360*n-229937*256; la=np.radians(Y/KY+LAT0); py=(1-np.arcsinh(np.tan(la))/np.pi)/2*n-103862*256; V,U=np.meshgrid(py,px,indexing='ij'); im=np.stack([map_coordinates(P[...,c],[V,U],order=1,mode='nearest') for c in range(3)],-1)
else:
    gy_,gx_=np.gradient(gaussian_filter(h,k*.35)); s=np.clip(.62+(gx_-gy_*-1)*-1.6*k*.5,0,1); sl=np.hypot(gx_,gy_)*k; im=np.stack([s*255*(1-np.clip(sl-.15,0,.5)*.5),s*255,s*235],-1)
I=Image.fromarray(im.clip(0,255).astype('u1')); d=ImageDraw.Draw(I); f=lambda p:[((a-x0)*k,(y1-b)*k) for a,b in p]
for lv in range(0,240,2 if k<3 else 1):
    pass
for g in glob.glob(DATA+'/5235*.pkl'):
    for o in pickle.load(open(g,'rb'))['objs']:
        r=max((p for p in o['polys'] if np.ptp(p[3][:,2])<.1),key=lambda p:-p[3][:,2].mean(),default=None)
        if r is None: continue
        q=r[3]; c=q[:,:2].mean(0)
        if x0<c[0]<x1 and y0<c[1]<y1:
            d.line(f(q[:,:2])+f(q[:1,:2]),fill=(220,40,30),width=max(1,int(k/2)))
            if k>=2: hgt=max(p[3][:,2].max() for p in o['polys'])-q[:,2].min(); d.text(f([c])[0],'%.1f'%hgt,fill=(160,0,0))
for g in glob.glob(DATA+'/tiles/experimental_rdcl*.geojson'):
    for e in json.load(open(g))['features']:
        if e['geometry']['type']=='LineString': d.line(f([xy(*p[:2]) for p in e['geometry']['coordinates']]),fill=(20,70,230),width=max(1,int(k/2)))
step=20 if k>1.5 else 50
for v in np.arange(np.ceil(x0/step)*step,x1,step): d.line(f([(v,y0),(v,y1)]),fill=(120,120,120),width=1); d.text(f([(v+.5,y1)])[0],'%d'%v,fill=(0,0,0))
for v in np.arange(np.ceil(y0/step)*step,y1,step): d.line(f([(x0,v),(x1,v)]),fill=(120,120,120),width=1); d.text(f([(x0,v)])[0],'%d'%v,fill=(0,0,0))
I.save(out); print(I.size)
