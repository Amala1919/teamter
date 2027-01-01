"""Where a visitor can walk: free distance to the next obstacle and height of the floor on a grid -> game/walk.npz; viewpoints of the pictures -> game/views.json   python3 walk.py [picture.png]"""
from scene import *; from scipy.ndimage import distance_transform_edt,label,binary_dilation,binary_closing
ST=.15; X0,X1,Y0,Y1=-152.,277.,-90.,55.; REG=js(GAME+'/models.json'); LOW,HIGH=.32,1.65
def sample(p,t,d=.07):
    """points all over the triangles"""
    a,b,c=p[t[:,0]],p[t[:,1]],p[t[:,2]]; l=np.maximum(np.linalg.norm(b-a,axis=1),np.maximum(np.linalg.norm(c-a,axis=1),np.linalg.norm(c-b,axis=1))); n=np.clip(np.ceil(l/d),1,160).astype(int); R=[]
    for k in np.unique(n): w=n==k; i,j=np.meshgrid(np.arange(k+1),np.arange(k+1)); m=i+j<=k; u=(i[m]/k)[None,:,None]; v=(j[m]/k)[None,:,None]; q=a[w][:,None]*(1-u-v)+b[w][:,None]*u+c[w][:,None]*v; R.append(q.reshape(-1,3).astype('f4'))
    return np.concatenate(R) if R else np.zeros((0,3))
def build(out=None):
    nx,ny=int((X1-X0)/ST)+1,int((Y1-Y0)/ST)+1; X,Y=np.meshgrid(X0+np.arange(nx)*ST,Y0+np.arange(ny)*ST); xy=np.c_[X.ravel(),Y.ravel()]; Z=ground(xy).reshape(ny,nx); K=ground(xy,'kind').reshape(ny,nx); ok=np.isin(K,(1,2,3,4)); ok|=binary_closing(np.pad(ok,12),structure=np.hypot(*np.mgrid[-7:8,-7:8])<=7.2)[12:-12,12:-12]; gy,gx=np.gradient(Z,ST); ok&=(np.hypot(gx,gy)<1.35)|(K==3); hit=np.zeros((ny,nx),bool)
    def mark(q):
        i=np.round((q[:,0]-X0)/ST).astype(int); j=np.round((q[:,1]-Y0)/ST).astype(int); w=(i>=0)&(i<nx)&(j>=0)&(j<ny); i,j,z=i[w],j[w],q[w,2]; h=z-Z[j,i]; w=(h>LOW)&(h<HIGH); hit[j[w],i[w]]=True
    for n in js(GAME+'/solid.json'):
        q=np.load(GAME+'/mesh/s_%s.npz'%n,allow_pickle=True)
        for b in ('solid','leaf'):
            if b+'.pos' in q.files and len(q[b+'.t0']):
                p,t=q[b+'.pos'].astype(float),q[b+'.t0']; g=p[t]; zc=g[:,:,2]; gz=ground(g.mean(1)[:,:2]); w=(zc.max(1)>gz+LOW)&(zc.min(1)<gz+HIGH+.3)
                if w.any(): mark(sample(p,t[w]))
    S=js(GAME+'/scene.json')['sets']; M_=np.load(GAME+'/scene.npz')
    for m in S:
        r=REG[m]
        if r['kind'] in('litter','bed','under'): continue
        M=M_[m+'.m'].reshape(-1,3,4)
        if r['kind']=='tree':      # the trunk only
            s=np.linalg.norm(M[:,:,0],axis=1); a=np.linspace(0,2*np.pi,12,endpoint=False); [mark(np.c_[M[:,0,3]+np.cos(t)*r['rad'][0]*s*.8,M[:,1,3]+np.sin(t)*r['rad'][0]*s*.8,M[:,2,3]+1.]) for t in a]; continue
        q=np.load(GAME+'/mesh/t_%s.npz'%m,allow_pickle=True); P=[]
        for b in ('solid','leaf'):
            if b+'.pos' in q.files and len(q[b+'.t1']): P.append(sample(q[b+'.pos'].astype(float),q[b+'.t1']))
        if P: p=np.concatenate(P); p=p[np.unique(np.round(p/.06).astype(int),axis=0,return_index=True)[1]]; [mark(p@k[:,:3].T+k[:,3]) for k in M.astype(float)]
    free=ok&~hit; d=distance_transform_edt(free)*ST; dy,dx=np.gradient(Z,ST); body=d>.24; L,n=label(body); main=np.zeros_like(body)
    ids={int(L[int(round((p[1]-Y0)/ST)),int(round((p[0]-X0)/ST))]) for l in (SANDO,HILL,RIGHT,LEFT) for p in l.p[::20]}-{0}; sizes={i:int((L==i).sum()) for i in ids}; big=max(sizes,key=sizes.get); main=L==big; keep=binary_dilation(main,iterations=3)&free; np.save(TMP+"/walk_parts.npy",L.astype("i4")); d=distance_transform_edt(keep)*ST
    z0=float(Z[keep].min())-.5; zs=1/1024; zz=np.where(binary_dilation(keep,iterations=6),np.clip((Z-z0)/zs,0,65535),0); idx=distance_transform_edt(~binary_dilation(keep,iterations=4),return_distances=False,return_indices=True); zz=np.clip((Z-z0)/zs,0,65535)[tuple(idx)]
    np.savez_compressed(GAME+'/walk.npz',free=np.clip(np.round(d/.02),0,255).astype('u1'),z=zz.round().astype('u2'),x0=X0,y0=Y0,step=ST,z0=z0,zs=zs); print('grid',nx,ny,'free m2 %.0f'%(keep.sum()*ST*ST),'separate pieces on the walked lines',{k:round(v*ST*ST) for k,v in sizes.items()})
    for name,l,a in (('approach',SANDO,0),('hill',HILL,0),('right',RIGHT,0),('left',LEFT,0),('end',END,0)):      # can the walked lines be walked?
        s=np.arange(.3,l.len,.15); p=l.at(s)[0]; w=d[np.clip(np.round((p[:,1]-Y0)/ST).astype(int),0,ny-1),np.clip(np.round((p[:,0]-X0)/ST).astype(int),0,nx-1)]; b=w<.24; r=np.flatnonzero(np.diff(np.r_[0,b.astype(int),0])); print('  %-9s blocked %.1f m of %.0f, narrowest %.2f m'%(name,b.sum()*.15,l.len,w.min()*2),[(round(float(s[i]),1),round(float(s[min(j,len(s)-1)]),1)) for i,j in zip(r[::2],r[1::2])][:12])
    if out: from PIL import Image; I=np.zeros((ny,nx,3),'u1'); I[...,1]=np.clip(d*120,0,255); I[hit]=(255,60,40); I[ok&~keep&~hit]=(60,60,120); Image.fromarray(I[::-1]).save(out)
NAMES=dict(sando='二の鳥居と楼門',gate='楼門の正面',fox='鍵をくわえた狐',gaihai='外拝殿の灯籠',naihai='内拝殿の向拝',asagiri='大鳥居の並び',fork='千本鳥居の分かれ道',bend='右の道の曲がり角',arc='左の道の弧',mistway='石畳に低く')
def views():
    """cameras of render/shots.py"""
    import types; src=open(HF+'/render/shots.py').read(); a=src.index('def P('); b=src.index('def scene('); g=dict(globals()); exec(src[a:b],g); R=[]
    for k,t in NAMES.items():
        s=g['SHOT'].get(k)
        if not s: continue
        c,l=np.array(s['cam'](),float),np.array(s['look'](),float); v=l-c; w,h=s['size']; R.append(dict(id=k,name=t,pos=c.round(3).tolist(),yaw=round(math.degrees(math.atan2(v[1],v[0])),3),pitch=round(math.degrees(math.atan2(v[2],math.hypot(v[0],v[1]))),3),mm=s['mm'],f=s.get('f',8),size=[w,h],dusk=s['light']=='yoi',dev={a:(list(b) if isinstance(b,tuple) else b) for a,b in s.get('dev',{}).items() if (a!='exposure' or s['light']=='yuu') and a in('exposure','warm','sat','shadow','light','vig','orange','black','bloom')},wet=s.get('wet',0.),mist=(s.get('mist') or {}).get('density',0)))
    json.dump(R,open(GAME+'/views.json','w'),ensure_ascii=False); print('views',[r['id'] for r in R])
if __name__=='__main__': views(); build(sys.argv[1] if len(sys.argv)>1 else None)
