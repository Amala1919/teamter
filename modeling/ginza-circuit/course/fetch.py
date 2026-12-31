"""The lap as corner points on the map, and the PLATEAU files of the four map squares it crosses -> data/ (about 1 GB). Source to name: 国土交通省 PLATEAU, edited."""
import sys,os,json,subprocess,urllib.request; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import numpy as np; from gmlc import KX,KY,LON0,LAT0
D=os.path.abspath(os.environ.get('GINZA_WORK',H+'/../../work/ginza-circuit'))+'/data'; os.makedirs(D,exist_ok=True)
LAP=[[139.764635,35.671533],[139.765028,35.671242],[139.7659,35.672048],[139.768981,35.675],[139.769238,35.675381],[139.76975,35.676216],[139.767108,35.677313],[139.766667,35.677273],[139.765958,35.677429],[139.765072,35.677654],[139.765113,35.67741],[139.764975,35.677074],[139.764825,35.676802],[139.76465,35.676555],[139.76426,35.676105],[139.763616,35.675635],[139.762719,35.675859],[139.76155,35.676102],[139.761177,35.675],[139.760873,35.674025],[139.762409,35.673061],[139.762818,35.67283],[139.764635,35.671533]]
q=np.array(LAP); p=np.c_[(q[:,0]-LON0)*KX,(q[:,1]-LAT0)*KY]; l=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; t=np.linspace(0,l[-1],225); np.save(D+'/course_xy0.npy',np.c_[np.interp(t,l,p[:,0]),np.interp(t,l,p[:,1])]); np.save(D+'/course_ll.npy',np.c_[np.interp(t,l,q[:,0]),np.interp(t,l,q[:,1])])
API='https://api.plateauview.mlit.go.jp/datacatalog/citygml/m:'; REACH=dict(tran=90,frn=90,bldg=420,brid=90,veg=90)
for m in ('53394600','53394601','53394610','53394611'):
    cat=json.load(urllib.request.urlopen(API+m))
    for kind,reach in REACH.items():
        for c in [c for c in cat['cities'] if c['files'].get(kind)][:1]:      # the squares on the ward border are stored whole by the first ward
            for f in c['files'].get(kind,[]):
                g='%s/%s_%s_%s.gml'%(D,kind,m,c['cityCode'])
                if not os.path.exists(g): print(f['url'],flush=True); urllib.request.urlretrieve(f['url'],g+'.part'); os.rename(g+'.part',g)
                o='%s/%s_%s_%s.pkl'%(D,kind,m,c['cityCode'])
                if not os.path.exists(o): subprocess.run([sys.executable,'-I',H+'/gml.py',g,o,D+'/course_ll.npy',str(reach)],check=True)      # -I: nothing beside the download is imported
