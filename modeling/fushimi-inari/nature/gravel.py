"""The gravel of the courts and the terrace, taken from real pieces like the forest floor (ground_tiles.py): broken stones of 7 to 20 mm are thrown one on another, then photographed from straight above, so that black gaps stand between them.
gravel.py <folder> <names..>: gravel_court (loose, dark grey) and gravel_walked (trodden: finer, grit between the stones) -> tex/<name>_a.jpg, _n.png, _r.png, _h.png, materials.json"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import numpy as np,json; import ground_tiles as G; SIDE=G.SIDE=1.6
# mean colour (linear) on the ground and the factor EARTH in render/mats.py; courts: photographs of 2024 and of the terrace give gravel at 0.35 to 0.55 of the slabs beside it
WANT=dict(gravel_court=((.128,.126,.119),.58),gravel_walked=((.140,.135,.124),.60)); CELL=.002; N=int(round(SIDE/CELL)); unit=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
KIND=[((.125,.128,.130),.46),((.175,.176,.172),.24),((.085,.088,.092),.16),((.175,.150,.120),.08),((.29,.285,.27),.035)]      # dark sandstone and chert, grey, black, brown, pale quartz
def templates(R,n=40):
    from scipy.spatial import ConvexHull; L=[]
    for _ in range(n):
        q=unit(R.normal(0,1,(int(R.integers(9,14)),3)))*R.uniform(.82,1.,(1,1))*np.array([1.,R.uniform(.62,.95),R.uniform(.45,.8)]); h=ConvexHull(q); f=q[h.simplices]; n_=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0]); k=(n_*f.mean(1)).sum(1)<0; f[k]=f[k][:,::-1]; L.append(f)
    return L
def turn(R,n,flat=.35):
    a=R.uniform(0,2*np.pi,n); t=R.normal(0,flat,(n,2)); z=unit(np.c_[t,np.ones(n)]); x=np.c_[np.cos(a),np.sin(a),np.zeros(n)]; y=unit(np.cross(z,x)); x=np.cross(y,z); return np.stack([x,y,z],-1)
def build(name,out):
    from scipy.ndimage import gaussian_filter,maximum_filter; R=np.random.default_rng(91 if name=='gravel_court' else 92); g=lambda mm:(lambda q:q/q.std())(gaussian_filter(R.normal(0,1,(N//4,N//4)),mm/1000/CELL/4,mode='wrap').repeat(4,0).repeat(4,1)); Z=(.0025*g(160)+.0012*g(50))*(1. if name=='gravel_court' else .22); base=Z.copy(); T_=templates(R); P=[];C=[]
    pr=np.array([k[1] for k in KIND]); pr=pr/pr.sum(); col=np.array([k[0] for k in KIND]); walked=name=='gravel_walked'; cell=lambda p:(np.floor(p[:,1]/CELL).astype(int)%N,np.floor(p[:,0]/CELL).astype(int)%N)
    for lo,hi,num in (((.006,.016,40000),(.003,.008,53000),(.007,.018,19000),(.0015,.005,67000)) if walked else ((.007,.018,35500),(.008,.020,31000),(.006,.016,23000))):
        r=np.exp(R.uniform(np.log(lo),np.log(hi),num))/2; r=np.sort(r)[::-1]
        for b in np.array_split(np.arange(num),14):
            n=len(b); p=R.uniform(0,SIDE,(5,n,2)); p=p[np.argmin([Z[cell(a)] for a in p],0),np.arange(n)]; k=R.integers(0,len(T_),n); M=turn(R,n,.30 if not walked else .18); rb=r[b]; c=cell(p); z=Z[c]+rb*(.30 if not walked else .10); kind=R.choice(len(KIND),n,p=pr); t=col[kind]*np.exp(R.normal(0,.20,(n,1)))*np.exp(R.normal(0,.03,(n,3)))
            for j in range(len(T_)):
                i=np.flatnonzero(k==j)
                if len(i): f=np.einsum('nab,tvb->ntva',M[i],T_[j])*rb[i][:,None,None,None]; f+=np.c_[p[i],z[i]][:,None,None]; P.append(f.reshape(-1,3).astype('f4')); C.append(np.repeat(t[i],T_[j].shape[0]*3,0).astype('f4'))
            new=np.full((N,N),-9.); np.maximum.at(new,c,z+rb*.42); w=max(1,int(round(float(rb.mean())*.75/CELL))); new=maximum_filter(new,2*w+1,mode='wrap'); Z=np.maximum(Z,new)
    m=301; u=np.linspace(0,SIDE,m); X,Y=np.meshgrid(u,u); Q=np.c_[X.ravel(),Y.ravel()]; q=(np.arange(m-1)[:,None]*m+np.arange(m-1)).ravel(); tr=np.r_[np.c_[q,q+1,q+1+m],np.c_[q,q+1+m,q+m]]; V=np.c_[Q,base[cell(Q)]-.001]; P.append(V[tr].reshape(-1,3).astype('f4')); C.append(np.tile(np.array([.10,.085,.07],'f4')*(1.25 if walked else .8),(len(tr)*3,1)))
    P=np.concatenate(P).reshape(-1,3,3); C=np.concatenate(C).reshape(-1,3,3); A=[P];B=[C]
    for dx in (-SIDE,0,SIDE):
        for dy in (-SIDE,0,SIDE):
            if dx or dy: s=P+np.array([dx,dy,0],'f4'); k=((s[...,:2].max(1)>-.012)&(s[...,:2].min(1)<SIDE+.012)).all(1); A.append(s[k]); B.append(C[k])
    A=np.concatenate(A); n_=unit(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0])); V=A.reshape(-1,3); np.savez(out+'/%s_mesh.npz'%name,pos=V,tri=np.arange(len(V)).reshape(-1,3).astype('i4'),uv=np.zeros((len(V),2),'f4'),tint=np.concatenate(B).reshape(-1,3)/.05,nrm=np.repeat(n_,3,0).astype('f4'),mat=np.zeros(len(V),'i2'),names=np.array(['clod'])); print(name,'triangles %.2f M, height %.1f mm, spread %.1f mm'%(len(A)/1e6,np.ptp(Z)*1000,np.std(Z)*1000),flush=True)
def finish(name,out):
    from PIL import Image; from kit import TEX; from scipy.ndimage import gaussian_filter; L=lambda n:np.load(out+'/%s_%s.npy'%(name,n)).astype('f4'); col,dep,sha=L('col')[...,:3],L('dep'),L('sha'); hz=2.-dep; lo,hi=np.quantile(hz,(.0005,.9995)); h=np.clip((hz-lo)/(hi-lo),0,1); ao=np.clip(sha/np.quantile(sha,.97),.03,1.); c=np.clip(col,0,3)*(.10+.90*ao**1.25)[...,None]; mean,k=WANT[name]; c=c*(np.array(mean)/k/c.reshape(-1,3).mean(0)); c=np.where(c>.75,.75+.25*np.tanh((c-.75)/.25),c)
    enc=np.where(c<.0031308,12.92*c,1.055*np.maximum(c,1e-9)**(1/2.4)-.055); I=lambda a:Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')); to=TEX+'/_new_'; I(enc).save(to+name+'_a.jpg',quality=93,subsampling=0); z=gaussian_filter(hz,.8,mode='wrap'); st=2*SIDE/hz.shape[0]; lim=lambda d:1.5*np.tanh(d/1.5); nx,ny=-lim((np.roll(z,-1,1)-np.roll(z,1,1))/st),-lim((np.roll(z,1,0)-np.roll(z,-1,0))/st); nl=np.sqrt(nx*nx+ny*ny+1); I(np.stack([nx/nl,ny/nl,1/nl],-1)*.5+.5).save(to+name+'_n.png'); I(h).save(to+name+'_h.png'); I(.74+.14*(1-h)).save(to+name+'_r.png')
    for e in ('a.jpg','n.png','h.png','r.png'): os.replace(to+name+'_'+e,TEX+'/%s_%s'%(name,e))
    f=TEX+'/materials.json'; q=json.load(open(f)); q[name]=dict(q.get(name,{}),tile=[2.0,2.0] if name=='gravel_court' else [SIDE,SIDE],micro=.1,macro=1.,color=[round(float(v),3) for v in c.reshape(-1,3).mean(0)],height_mm=round(float(hi-lo)*1000,2)); json.dump(q,open(f+'.t','w'),indent=1); os.replace(f+'.t',f); print(name,q[name],'dark tenth / mean / light tenth',np.quantile(c.mean(-1),(.1,.5,.9)).round(3))
if __name__=='__main__':
    out=sys.argv[1]; os.makedirs(out,exist_ok=True)
    if sys.argv[2] in ('build','shoot','finish'): dict(build=build,shoot=lambda n,o:G.shoot(n,o,4096 if n=='gravel_court' else 2048,20,5.2),finish=finish)[sys.argv[2]](sys.argv[3],out); sys.exit()
    for n in sys.argv[2:]:
        for k in ('build','shoot','finish'): os.system('%s %s %s %s %s'%(sys.executable,os.path.abspath(__file__),out,k,n))      # one process each: the memory is given back in between
