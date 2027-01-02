"""Numbers of a wood in a picture: share and size of the sky holes, brightness in depth, colour spread, contrast by size of detail. wood_measure.py <name> [picture ...] ; names: see ZONE (zones as polygons in pixels of the photograph, 1280 wide)"""
import sys,os,numpy as np; from PIL import Image,ImageDraw; from scipy.ndimage import label,gaussian_filter as gf
H=os.path.dirname(os.path.abspath(__file__)); W=H+'/../../work/fushimi-inari/'
# zone: photograph, polygon of pure wood (no torii, no stone), lens (pixels per metre at 1 m)
ZONE=dict(
 f07_l=('torii/07_double_path.jpg',[(125,0),(560,0),(560,92),(420,86),(250,82),(125,76)]),
 f07_m=('torii/07_double_path.jpg',[(560,0),(840,0),(840,104),(700,110),(690,82),(560,92)]),
 f07_r=('torii/07_double_path.jpg',[(840,0),(1160,0),(1160,66),(1000,86),(840,104)]),
 n18=('torii/18_night_03.jpg',[(0,0),(350,0),(340,240),(322,560),(0,560)]),
 a44_r=('torii/44_front_row.jpg',[(1000,120),(1278,60),(1278,560),(1010,560)]), a44_t=('torii/44_front_row.jpg',[(560,0),(980,0),(980,120),(560,140)]),
 k35_r=('torii/35_fox_senbon.jpg',[(880,0),(1278,0),(1278,900),(960,900),(820,420)]),
 h28=('torii/28_autumn.jpg',[(0,0),(1278,0),(1278,300),(640,420),(0,420)]))
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); LW=np.array([.2126,.7152,.0722])
def measure(im,poly,name=''):
    w=1280.; im=im.convert('RGB'); s=im.width/w; im=im.resize((1280,int(round(im.height/s))),Image.LANCZOS) if im.width!=1280 else im; a=np.asarray(im,float)/255; M=Image.new('L',im.size,0); ImageDraw.Draw(M).polygon(poly,fill=1); M=np.asarray(M)>0; l=lin(a)@LW; y=a@np.array([.299,.587,.114]); mx,mn=a.max(2),a.min(2); sat=(mx-mn)/np.maximum(mx,1e-3)
    top=np.quantile(y[M],.995); sky=M&(y>max(.62*top,.35))&(sat<.17)&(a[...,2]>=a[...,0]-.02); L,n=label(sky); ar=np.bincount(L.ravel())[1:] if n else np.array([0]); ar=ar[ar>=2]; d=2*np.sqrt(ar/np.pi) if len(ar) else np.array([0.]); N=M&~sky; q=np.percentile(l[N],(5,25,50,75,95)); mid=np.median(l[N]); C=[]
    for r in (1,2,4,8,16,32): b=gf(np.where(M,y,y[M].mean()),r)-gf(np.where(M,y,y[M].mean()),2*r); C.append(b[M].std())
    hsv=np.asarray(im.convert('HSV'),float); leaf=N&(l>mid*.6)&(sat>.12); hue=hsv[...,0][leaf]*360/255
    print('%-9s sky %4.1f %%, holes/10kpx %4.1f, diameter px 50/90/max %.1f %.1f %.0f, in holes>10px %2.0f %% | light(lin) 5/25/50/75/95 %s ratio95/5 %.0f | sat %.2f hue %.0f+-%.0f | contrast at 1,2,4,8,16,32 px %s'%(name,100*sky.sum()/M.sum(),len(ar)/M.sum()*1e4,np.median(d),np.quantile(d,.9),d.max(),100*ar[d>10].sum()/max(ar.sum(),1),np.round(q,3).tolist(),q[-1]/max(q[0],1e-4),np.median(sat[leaf]),np.median(hue),hue.std(),(1000*np.array(C)).round().astype(int).tolist()))
if __name__=='__main__':
    for n in sys.argv[1].split(','):
        f,p=ZONE[n]; measure(Image.open(W+'refs/'+f),p,'photo '+n[-4:])
        for o in sys.argv[2:]: measure(Image.open(o),p,'ours')
