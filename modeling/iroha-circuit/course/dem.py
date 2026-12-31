"""heights from the GSI elevation tiles as one grid: near (5 m data, 3.8 m cells) and far (10 m data, for the mountains around) -> data/dem.npz"""
import os,sys,math,subprocess,numpy as np; from concurrent.futures import ThreadPoolExecutor; from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(H,'..','..','work','iroha-circuit','data'); os.makedirs(D+'/dem',exist_ok=True)
LO0,LA0=139.514,36.737; K=math.pi/180*6371000; KX=K*math.cos(math.radians(LA0))      # same origin as the road
def fx(la,lo,z): n=2**z; return (lo+180)/360*n,(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n
def tile(kind,z,x,y):
    f='%s/dem/%s_%d_%d_%d.png'%(D,kind,z,x,y)
    if not os.path.exists(f):
        r=subprocess.run(['curl','-sSf','-m','30','--retry','2','-o',f,'https://cyberjapandata.gsi.go.jp/xyz/%s/%d/%d/%d.png'%(kind,z,x,y)],capture_output=True)
        if r.returncode: return np.full((256,256),np.nan)
    t=np.array(Image.open(f).convert('RGB')).astype(int); v=t[:,:,0]*65536+t[:,:,1]*256+t[:,:,2]; return np.where(v==8388608,np.nan,np.where(v<8388608,v,v-16777216)*.01)
def block(kinds,z,b):
    x0,y1=[int(v) for v in fx(b[0],b[1],z)]; x1,y0=[int(v) for v in fx(b[2],b[3],z)]; J=[(x,y) for y in range(y0,y1+1) for x in range(x0,x1+1)]; out=None
    for kind,zz in kinds:
        if zz==z: T=dict(zip(J,ThreadPoolExecutor(8).map(lambda q:tile(kind,z,*q),J))); A=np.block([[T[(x,y)] for x in range(x0,x1+1)] for y in range(y0,y1+1)])
        else:      # coarser tiles fill holes
            k=2**(z-zz); xs=(np.arange(x0*256,(x1+1)*256)+.5)/k-.5; ys=(np.arange(y0*256,(y1+1)*256)+.5)/k-.5; X0,Y0=x0//k,y0//k; X1,Y1=x1//k,y1//k; J2=[(x,y) for y in range(Y0,Y1+1) for x in range(X0,X1+1)]; T=dict(zip(J2,ThreadPoolExecutor(8).map(lambda q:tile(kind,zz,*q),J2))); B=np.block([[T[(x,y)] for x in range(X0,X1+1)] for y in range(Y0,Y1+1)]); from scipy.ndimage import map_coordinates; Y,X=np.meshgrid(ys-Y0*256,xs-X0*256,indexing='ij'); A=map_coordinates(np.nan_to_num(B,nan=1269.),[Y,X],order=1,mode='nearest')
        out=A if out is None else np.where(np.isnan(out),A,out)
    n=2**z*256; lo=((np.arange(x0*256,(x1+1)*256)+.5)/n*360-180); yy=(np.arange(y0*256,(y1+1)*256)+.5)/n; la=np.degrees(np.arctan(np.sinh(np.pi*(1-2*yy)))); return out[::-1],(lo-LO0)*KX,((la-LA0)*K)[::-1]
if __name__=='__main__':
    A,x,y=block([('dem5a_png',15),('dem_png',14)],15,(36.7145,139.4760,36.7585,139.5460)); B,X,Y=block([('dem_png',12)],12,(36.62,139.36,36.86,139.67))
    np.savez(D+'/dem.npz',near=A.astype('f4'),nx=x,ny=y,far=np.nan_to_num(B,nan=1269.).astype('f4'),fx=X,fy=Y); print('near',A.shape,x[[0,-1]].round(),y[[0,-1]].round(),'holes',int(np.isnan(A).sum()),np.nanmin(A),np.nanmax(A),'| far',B.shape,X[[0,-1]].round(),Y[[0,-1]].round(),np.nanmax(B))
