"""The light far version against the tree it is made from: every kind twice, left put together from boughs, right in one piece, seen from <dist> metres with the ordinary lens. farcheck.py <out.png> [dist=40] [kinds=kashi,shii,...]; prints brightness, colour and how much of the sky each one covers"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/..',H+'/../render',H+'/../match']
k=dict(dist='40',kinds='kashi,shii,young,kusu,sugi,hinoki',spp='24',gb='1.9',threads='3'); k.update(x.split('=') for x in sys.argv[2:])
from seat import seat; seat(float(k['gb']),'far trees'); from rk import *; import forest,dev,resource; from PIL import Image
D=float(k['dist']); K=k['kinds'].split(','); mm=35.; F=1280*mm/36; step=max(7.5,13.*640/F*D/30*.55); S=start(int(k['spp']),.05,int(k['threads']),1280,560); S.render.film_transparent=True; sky(215,35,cloud=9000.); TH=dict(kashi=.42,shii=.42,kusu=.42,young=.25); R=[]
for i,n in enumerate(K):
    J=forest.frames()[n]; v=1; sc=min(1.,14./J[str(v)]['H'])
    for sd in range(99):
        E=forest.assemble('plants/%s_a_near'%n,np.eye(4),1000*v+sd+7,thin=TH.get(n,.05))
        if E[0]['geo'].endswith('_wood%d'%v): break
    for j in (0,1):
        P=place(((i*2+j-len(K)+.5)*step,0,0),0.)@np.diag([sc,sc,sc,1.])
        if j: put('plants/%s_tree%d_far'%(n,v),P)
        else: [put(e['geo'],P@np.r_[np.array(e['m']).reshape(3,4),[[0,0,0,1]]]) for e in E]
        R.append((n,'light' if j else 'boughs',(i*2+j-len(K)+.5)*step))
camera(A(0,-D,1.6),A(0,0,7.0),mm*len(K)*0+1280/ (2*len(K)*step)*D*36/1280); shoot(sys.argv[1]+'.exr'); im=bpy.data.images.load(os.path.abspath(sys.argv[1])+'.exr'); w,h=im.size; a=np.array(im.pixels[:],'f4').reshape(h,w,4)[::-1]; os.remove(sys.argv[1]+'.exr'); x=1280/len(R)
al=a[...,3]; L=(a[...,:3]@A(.2126,.7152,.0722)); e=.16/np.median(L[al>.9])
for i,(n,t,_) in enumerate(R): z=(slice(None),slice(int(i*x),int((i+1)*x))); q=al[z]>.5; c=a[z][...,:3][q]*e; ys,xs=np.nonzero(q); b=(slice(ys.min(),int(ys.min()+(ys.max()-ys.min())*.6)),slice(xs.min(),xs.max()+1)); print('%-7s %-7s colour %s  dark/bright %.3f %.3f  covered in the crown box %.2f'%(n,t,c.mean(0).round(3),*np.quantile(c@A(.2126,.7152,.0722),(.1,.9)),al[z][b].mean()))
enc=lambda v:np.where(v<.0031308,12.92*v,1.055*np.maximum(v,1e-9)**(1/2.4)-.055); o=a[...,:3]*e+(1-al[...,None])*1.; Image.fromarray((enc(o).clip(0,1)*255).astype('u1')).save(sys.argv[1]); print('peak %.2f GB'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6))
