"""Map data of the shrine hill from the Geospatial Information Authority tiles -> ../../work/fushimi-inari/data. Source to name: 国土地理院, edited."""
import os,sys,json,math,gzip,subprocess,numpy as np; from concurrent.futures import ThreadPoolExecutor; from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); D=os.path.abspath(H+'/../../work/fushimi-inari/data'); T=D+'/tiles'; os.makedirs(T,exist_ok=True)
sys.path.insert(0,H); from geo import LAT0,LON0,KX,KY
def px(la,lo,z): n=2**z; return (lo+180)/360*n,(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n
def ll(x,y,z): n=2**z; return math.degrees(math.atan(math.sinh(math.pi*(1-2*y/n)))),x/n*360-180
def get(kind,z,x,y,ext):
    f='%s/%s_%d_%d_%d.%s'%(T,kind,z,x,y,ext)
    if not os.path.exists(f) and not os.path.exists(f+'.none'):
        r=subprocess.run(['curl','-sSf','-m','40','--retry','2','-o',f,'https://cyberjapandata.gsi.go.jp/xyz/%s/%d/%d/%d.%s'%(kind,z,x,y,ext)],capture_output=True)
        if r.returncode: open(f+'.none','w').close()
    return f if os.path.exists(f) else None
def span(b,z): x0,y1=[int(v) for v in px(b[0],b[1],z)]; x1,y0=[int(v) for v in px(b[2],b[3],z)]; return [(x,y) for y in range(y0,y1+1) for x in range(x0,x1+1)]
def dem(kind,z,b):
    J=span(b,z)
    def one(q):
        f=get(kind,z,*q,'png')
        if not f: return np.full((256,256),np.nan)
        t=np.array(Image.open(f).convert('RGB')).astype(int); v=t[:,:,0]*65536+t[:,:,1]*256+t[:,:,2]; return np.where(v==8388608,np.nan,np.where(v<8388608,v,v-16777216)*.01)
    A=dict(zip(J,ThreadPoolExecutor(4).map(one,J))); xs=sorted({x for x,_ in J}); ys=sorted({y for _,y in J}); G=np.block([[A[(x,y)] for x in xs] for y in ys]); n=2**z*256
    lo=(np.arange(xs[0]*256,(xs[-1]+1)*256)+.5)/n*360-180; yy=(np.arange(ys[0]*256,(ys[-1]+1)*256)+.5)/n; la=np.degrees(np.arctan(np.sinh(np.pi*(1-2*yy)))); return G[::-1],(lo-LON0)*KX,(la[::-1]-LAT0)*KY
if __name__=='__main__':
    B=(34.9632,135.7690,34.9712,135.7842); out={}
    for k,z in (('dem1a_png',17),('dem5a_png',15)): G,x,y=dem(k,z,B); print(k,G.shape,'holes %.1f%%'%(np.isnan(G).mean()*100),np.nanmin(G),np.nanmax(G),'step %.2f m'%np.diff(x).mean(),x[[0,-1]].round(),y[[0,-1]].round()); out.update({k:G.astype('f4'),k+'_x':x,k+'_y':y})
    G,x,y=dem('dem_png',13,(34.90,135.70,35.05,135.86)); print('far',G.shape,np.isnan(G).mean(),np.nanmax(G)); out.update(far=G.astype('f4'),far_x=x,far_y=y); np.savez_compressed(D+'/dem.npz',**out)
    for z in (18,): print('photo',sum(bool(get('seamlessphoto',z,*q,'jpg')) for q in span((34.9645,135.7705,34.9690,135.7785),z)))
    for k,z in (('experimental_rdcl',16),('experimental_fgd',18),('experimental_anno',15)):
        J=span((34.9640,135.7700,34.9695,135.7800),z); print(k,sum(bool(f) for f in ThreadPoolExecutor(4).map(lambda q:get(k,z,*q,'geojson'),J)),'of',len(J))
