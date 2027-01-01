"""Everything for the page in few files -> work/fushimi-inari/web/data: manifest.json + parcels (base64 in JSON, because the host hands out no plain binary files)
python3 pack.py [tex=1024] [speed=6]    tex: side of the surface pictures; 512 while trying things out. Encoded pictures are kept in game/tmp/enc.
Streams of a block, one after the other, every 16-bit channel as low then high bytes, each channel as differences along the points:
  pos x y z (u16), layer (u16), normal x y z + seed (u8), uv (u16 x 2), tint r g b + glow (u8), x0..x3 (u8: moss, wear, dry|w0, open|w1), models: j0..j3 (u8: three light places, height step)
  then the triangles of all levels, coarsest first: code = next new point - index, u24 in three byte planes.    light (own stream): log2 r g b, share of sun (u8)"""
from light import *; from flat import Image,LEAF,SIGN,MAT; import gzip,hashlib,base64,shutil,io,collections
OPT=dict(tex=1024,speed=6,parcel=1.9); OPT.update({a:float(b) for a,b in (x.split('=') for x in sys.argv[1:] if '=' in x)}); TEXN=int(OPT['tex']); D=PAGE+'/data'; ENC=GAME+'/tmp/enc'; os.makedirs(ENC,exist_ok=True)
LAY=js(GAME+'/layers.json'); LN=sorted(LAY); LI={n:i for i,n in enumerate(LN)}; LEAFJ=js(GAME+'/leaf.json'); KN=sorted(LEAFJ['kinds']); KI={n:i for i,n in enumerate(KN)}; SH=['gate','gate_cloth','props','approach']; SI={n:i for i,n in enumerate(SH)}
FILES=[]      # (priority, entry, bytes)
def give(b,pri,gz=True): b=gzip.compress(b,9,mtime=0) if gz else b; e=dict(bytes=len(b),id=len(FILES)); FILES.append((pri,e,b)); return dict(e)
def d16(v): v=np.asarray(v,'u2'); d=np.diff(v,prepend=v[:1]*0).astype('u2'); return (d&255).astype('u1').tobytes()+(d>>8).astype('u1').tobytes()
def d8(v): v=np.asarray(v,'u1'); return np.diff(v,prepend=v[:1]*0).astype('u1').tobytes()
def atlas_uv(mat,uv):
    o=uv.astype(float).copy()
    for m in np.unique(mat): w=mat==m; r=LEAFJ['kinds'][str(m)]['rect']; o[w]=np.c_[r[0]+(r[2]-r[0])*np.clip(uv[w,0],0,1),r[1]+(r[3]-r[1])*np.clip(uv[w,1],0,1)]
    return o
def encode(a,lods,bucket,ext,j=None,fine=1/2048):
    """-> bytes, facts, order of the points"""
    L=[t for t in lods[::-1]]; f=np.concatenate([t.ravel() for t in L]); u,first,back=np.unique(f,return_index=True,return_inverse=True); o=np.argsort(first); rank=np.empty(len(o),int); rank[o]=np.arange(len(o)); idx=rank[back.reshape(-1)]; keep=u[o]
    p=a['pos'][keep].astype(float); lo,hi=p.min(0),p.max(0); st=np.full(3,fine)
    for i in range(3):
        while (hi[i]-lo[i])/st[i]>65000: st[i]*=2
    base=np.floor(lo/st)*st; q=np.round((p-base)/st).astype('u2'); m=a['mat'][keep]; uv=a['uv'][keep].astype(float); uv=atlas_uv(m,uv) if bucket=='leaf' else uv; ub=uv.min(0); us=max(float((uv.max(0)-ub).max())/65535,1e-9); w=np.round((uv-ub)/us).astype('u2')
    T=dict(solid=LI,leaf=KI,sign=SI,land={}).get(bucket,{}); names,inv=np.unique(m,return_inverse=True); miss=[n for n in names if str(n) not in T and bucket!='land']; assert not miss or bucket=='sign',miss; lay=np.array([T.get(str(n),0) for n in names])[inv]; n8=np.round(np.clip(a['nrm'][keep],-1,1)*127).astype('i1').view('u1').reshape(-1,3); ti=np.round(np.sqrt(np.clip(a['tint'][keep],0,2)/2)*255).astype('u1'); gl=np.round(np.sqrt(np.clip(a['glow'][keep][:,0],0,64)/64)*255).astype('u1') if 'glow' in a else np.zeros(len(keep),'u1'); seed=a['seed'][keep] if 'seed' in a else np.zeros(len(keep),'u1')
    nx=np.r_[0,np.maximum.accumulate(idx)[:-1]+1]; code=(nx-idx).astype('u4'); S=[d16(q[:,i]) for i in range(3)]+[d16(lay)]+[d8(n8[:,i]) for i in range(3)]+[d8(seed)]+[d16(w[:,i]) for i in (0,1)]+[d8(ti[:,i]) for i in range(3)]+[d8(gl)]+[d8(ext[keep][:,i]) for i in range(4)]+([d8(j[keep][:,i]) for i in range(4)] if j is not None else [])+[((code>>s)&255).astype('u1').tobytes() for s in (0,8,16)]
    at=0; R=[]
    for t in L: R.append([at,t.size]); at+=t.size
    return b''.join(S),dict(nv=len(keep),ni=len(idx),lod=R[::-1],base=base.tolist(),step=st.tolist(),uv=[float(ub[0]),float(ub[1]),us],j=int(j is not None)),keep
def plain(a,b):
    """a little forest floor on a single thing is drawn as litter"""
    w=np.array([str(x).startswith('mix:') for x in a['mat']]) if b=='solid' else np.zeros(1,bool)
    if w.any(): a['mat']=np.where(w,'litter',a['mat']); a['tint']=np.where(w[:,None],.9,a['tint'])
    return a
def seeds(a,lod0):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    n=len(a['pos']); e=np.r_[lod0[:,:2],lod0[:,1:]]; _,l=connected_components(coo_matrix((np.ones(len(e),bool),(e[:,0],e[:,1])),(n,n)),False); c=np.round(a['pos'][np.unique(l,return_index=True)[1]][l]*3); return ((c@np.array([12.9898,78.233,37.719]))*43.7585%1*255).astype('u1')
def pictures(src,name,size,q,fmt='AVIF',mode=None):
    """encoded once; kept as long as the source does not change"""
    k=ENC+'/%s_%d_%d.%s'%(name,size,q,fmt.lower())
    if not os.path.exists(k) or os.path.getmtime(k)<os.path.getmtime(src):
        i=Image.open(src); i=i.convert(mode) if mode else i
        if i.width!=size: i=i.resize((size,round(size*i.height/i.width)),Image.BOX if i.width%size==0 else Image.LANCZOS)
        i.save(k,fmt,quality=q,**(dict(subsampling='4:4:4' if name.endswith('_n') else '4:2:0',speed=int(OPT['speed'])) if fmt=='AVIF' else {}))
    return open(k,'rb').read()
def main():
    import time; t0=time.time(); man=dict(version=1); start=A(-50.,-3.9,0); SOL=js(GAME+'/solid.json'); sc=js(GAME+'/scene.json'); S_=np.load(GAME+'/scene.npz'); SETS=[w for w in ('day','dusk') if w=='day' or os.path.exists(LT+'/dusk.npz') or os.environ.get('TRYDUSK')]; RD={w:reader(w) for w in SETS}; B=[]; tri=np.zeros(3); hidden=0
    for n in sorted(SOL):
        z=np.load(GAME+'/mesh/s_%s.npz'%n,allow_pickle=True); bx=SOL[n]['box']; c=(np.array(bx[:3])+bx[3:])/2; d=float(np.hypot(*(np.clip(start[:2],bx[:2],bx[3:5])-start[:2]))); q=np.clip(start[:2]+(30.,2.),bx[:2],bx[3:5]); seen=any((v:=np.array(k)-start[:2])[0]>0 and abs(v[1])<.72*v[0]+6 for k in (q,(bx[0],q[1]),(bx[3],q[1]),c[:2])); pri=10+d/10 if d<9 or seen and d<48 and not (n in('outer','inner','main','gon','kagura')) else 32+d/20
        for b in ('solid','land','leaf','sign'):
            if b+'.pos' not in z.files: continue
            a={k.split('.',1)[1]:z[k] for k in z.files if k.startswith(b+'.')}; lod=[a.pop('t%d'%i) for i in range(3)]; a=plain(a,b); E={w:RD[w][0](n,b,a['pos'].astype(float),a['nrm'].astype(float)) for w in SETS}; e0=E['day']
            dark=(e0[0].max(1)<=1e-4)&(e0[2]<=1e-3); 
            for i in range(3): k=~dark[lod[i]].all(1); hidden+=int((~k).sum()); lod[i]=lod[i][k]      # faces that no light ever reaches lie inside something
            if not len(lod[0]): continue
            tri+=[len(t) for t in lod]; a['seed']=seeds(a,lod[0]); ext=np.c_[np.clip(a['size']/3*255,0,255),a['dry']*255,np.clip(e0[2],0,1)*255].round().astype('u1') if 'dry' in a else np.c_[np.clip(a['size']/3*255,0,255),np.zeros(len(a['pos'])),np.clip(e0[2],0,1)*255].round().astype('u1')
            def one(lods,p_):
                by,f,keep=encode(a,lods,b,ext,fine=1/1024 if b=='land' else 1/2048); f.update(give(by,p_)); f['light']={w:give(b''.join(d8(v) for v in np.c_[log8(E[w][0][keep],1. if w=='day' else 64.),np.clip(E[w][1][keep],0,1)*255].round().astype('u1').T),p_+(0 if w=='day' else 400)) for w in SETS}; return f
            if pri<30 and b=='solid' and len(a['pos'])>14000 and len(lod[1]): f=one(lod,30.2+(pri-10)/50); f['pre']=dict(one([lod[1],lod[1],lod[2]],pri),b=b,name=n,box=bx)      # large blocks in the first picture: a coarse version first, all of it a moment later
            else: f=one(lod,pri)
            f.update(b=b,name=n,box=bx); B.append(f)
    man['blocks']=B; print('blocks',len(B),'triangles',tri,'left out as hidden',hidden,'%.0f s'%(time.time()-t0),flush=True)
    # models: geometry, copies, light of the copies
    MD=[]; G={w:[] for w in SETS}; off=0; mats=[]; fl=[]; at=0
    for m in sorted(sc['sets']):
        r=REG[m]; T=np.load(GAME+'/mesh/t_%s.npz'%m,allow_pickle=True); M=S_[m+'.m']; F=S_[m+'.f']; e=dict(name=m,first=at,n=len(M),**{k:v for k,v in r.items() if k in('mode','kind','lods','near','far','r','mid','levels','cast','sway','H','tri')}); P,N,K=model_places(m,M,T); e.update(light=off,K=K); parts=[]; d=float(np.min(np.hypot(M[:,3]-start[0],M[:,7]-start[1]))); pri=9 if d<48 or r['kind'] in('tree','torii') else 31.5
        for w in SETS: q=RD[w][1](m,P,N); G[w].append(np.c_[log8(q[0],1. if w=='day' else 64.),(np.round(np.clip(q[1],0,1)*15)*16+np.round(np.clip(q[2],0,1)*15)).astype('u1')])
        for b in ('solid','leaf','sign'):
            if b+'.pos' not in T.files: continue
            a={k.split('.',1)[1]:T[k] for k in T.files if k.startswith(b+'.')}; lod=[a.pop('t%d'%i) for i in range(r['lods'])]
            if not sum(map(len,lod)): continue
            w8=lambda v:np.clip(np.round(v*255),0,255); s=np.clip(a['size']/3*255,0,255).round(); n=len(a['pos'])
            if r['mode']=='pts': ext=np.c_[s,w8(a['lw'][:,0]),w8(a['lw'][:,1])].astype('u1'); j=np.c_[a['li'],np.zeros(n)].astype('u1')
            else: ext=np.c_[s,np.zeros((n,2))].astype('u1'); j=np.c_[np.zeros((n,3)),w8(a['lvl']/max(r['levels']-1,1))].astype('u1')
            e0=np.zeros((0,3),int); cuts=[([e0]+lod[1:],pri),([lod[0]]+[e0]*(len(lod)-1),33)] if r['kind']=='tree' or (len(a['pos'])>6000 and r['kind']=='common') else [(lod,pri)]      # trees: the version for near by comes later than those seen from far
            for L_,p_ in cuts:
                by,f,keep=encode(a,L_,b,ext,j,fine=1/4096 if r['r']<12 else 1/2048); f.update(give(by,p_),b=b)
                if r.get('shapes'): f.update(shapes(m,keep,pri))
                parts.append(f)
        e['parts']=parts; MD.append(e); off+=len(P); mats.append(M); fl.append(F); at+=len(M)
    X=np.concatenate(mats).astype('<f4'); man['models']=MD; man['copies']=dict(n=at,m=give(np.ascontiguousarray(X).view('u1').reshape(-1,4).T.tobytes(),8),f=give(np.concatenate(fl).astype('u1').T.tobytes(),8)); man['copylight']={w:dict(n=off,**give(np.concatenate(G[w]).T.tobytes(),8 if w=='day' else 420)) for w in SETS}; print('models',len(MD),'copies',at,'light places',off,'%.0f s'%(time.time()-t0),flush=True)
    # surfaces: small ones first, full size later
    def two(f,nm,pri,near,n): return [give(pictures(GAME+'/tex/%s_a.png'%f,nm+'_a',size,q),p,False) for size,p,q in ((256,5,48),(TEXN,pri,56 if near else 44))],[give(pictures(GAME+'/tex/%s_n.png'%f,nm+'_n',size,q),p,False) for size,p,q in ((256,5,56),(TEXN if near and n not in('moss','soil','hiwada') else TEXN//2,pri,64 if near else 60))]
    NEAR=('granite_pave','shu_new','shu_mid','shu_old','sumi_foot','granite_rough','granite_old','litter','top_sett0','top_sett1','top_sett2','hiwada','gold','moss','soil'); man['layers']=[]
    for n in LN: a,nn=two('l_'+n,'l_'+n,31 if n in NEAR else 75,n in NEAR,n); man['layers'].append(dict(name=n,a=a,n=nn,**LAY[n]))
    man['leaf']=dict(pages=[give(pictures(GAME+'/tex/leaf_%d.png'%i,'leaf_%d'%i,1024,66),11,False) for i in range(LEAFJ['layers'])],kinds=[dict(name=k,**{a:b for a,b in LEAFJ['kinds'][k].items() if a in('layer','rough','trans','through','cut')}) for k in KN])
    sg=js(TEX+'/signs.json'); man['sheets']=[dict(name=n,alpha=bool(sg[n].get('alpha')),rough=sg[n].get('rough',.6),**give(pictures(TEX+'/'+sg[n]['file'],'sheet_'+n,2048,60,mode='RGBA'),30.5,False)) for n in SH if os.path.exists(TEX+'/'+sg[n]['file'])]
    man['letters']={}
    for n,k2 in (('donor',1),('honou',2)):      # lettering: only where the ink is
        src=TEX+'/'+sg[n]['file']; size=tuple(x//k2 for x in sg[n]['px']); k=ENC+'/ink_%s_%d.avif'%(n,size[0])
        if not os.path.exists(k) or os.path.getmtime(k)<os.path.getmtime(src): Image.open(src).convert('RGBA').split()[3].resize(size,Image.BOX).save(k,'AVIF',quality=60,speed=6)
        man['letters'][n]=dict(strips=sg[n].get('strips'),px=size,**give(open(k,'rb').read(),30.1,False))
    man['sky']={}
    for n in ('a','f','dusk'):
        f=LT+'/sky_%s.npz'%n
        if os.path.exists(f): s=np.maximum(np.load(f)['rgb'].astype('f4'),1e-5); u=np.round(np.clip((np.log2(s)+14)/24,0,1)*65535).astype('u2'); man['sky'][n]=dict(w=s.shape[1],h=s.shape[0],**give(b''.join(d16(u[...,c].ravel()) for c in range(3)),6 if n=='a' else 40 if n=='f' else 430))
    if os.path.exists(GAME+'/lut.npy'): l=np.load(GAME+'/lut.npy'); man['lut']=dict(n=l.shape[0],**give(b''.join(d8(l[...,c].ravel()) for c in range(3)),4))
    if os.path.exists(GAME+'/walk.npz'): w=np.load(GAME+'/walk.npz'); man['walk']=dict(x0=float(w['x0']),y0=float(w['y0']),step=float(w['step']),w=int(w['free'].shape[1]),h=int(w['free'].shape[0]),z0=float(w['z0']),zs=float(w['zs']),**give(b''.join(d8(r) for r in w['free'])+b''.join(d16(r) for r in w['z'].reshape(1,-1)),7))
    man['sun']=sc['sun']; man['lines']=[l.p[::8].round(1).tolist() for l in (HILL,RIGHT,LEFT)]; man['views']=js(GAME+'/views.json',[]); man['light']=dict(lo=LO,hi=HI,gain=dict(day=1.,dusk=64.))
    write(man); page(); print('%.0f s'%(time.time()-t0))
def shapes(m,keep,pri):
    """all shapes of a torii class: differences from the first one"""
    z=np.load(GAME+'/mesh/shapes_%s.npz'%m.split('_')[1],allow_pickle=True); p=np.round(z['pos'][:,keep]*4096).astype('i4'); uv=np.round(z['uv'][:,keep]*2048).astype('i4'); n=np.round(np.clip(z['nrm'][:,keep],-1,1)*127).astype('i1').view('u1').reshape(len(p),-1,3); ti=np.round(np.sqrt(np.clip(z['tint'][:,keep],0,2)/2)*255).astype('u1'); la=np.array([[LI[str(x)] for x in r] for r in z['mat'][:,keep]],'u1'); S=[]
    for v in (*np.moveaxis(p,2,0),*np.moveaxis(uv,2,0)): d=np.r_[v[:1],v[1:]-v[:-1]]; S+=[d16((r&65535).astype('u2')) for r in d]
    for v in (*np.moveaxis(n,2,0),*np.moveaxis(ti,2,0),la): S+=[d8(r) for r in v]
    return dict(shapes=dict(n=len(p),strips=z['strips'].round(5).tolist(),**give(b''.join(S),pri)))
def page():
    """the page itself and the still picture it opens with"""
    shutil.rmtree(PAGE+'/js',ignore_errors=True); shutil.copytree(HW+'/js',PAGE+'/js'); [shutil.copy(HW+'/'+f,PAGE+'/'+f) for f in ('index.html','style.css')]; st=GAME+'/still.jpg'
    if os.path.exists(st): i=Image.open(st).convert('RGB'); i.thumbnail((1600,1600)); i.save(PAGE+'/still.jpg',quality=80,progressive=True)
def write(man):
    """parcels in the order in which the page needs things"""
    shutil.rmtree(D,ignore_errors=True); os.makedirs(D); FILES.sort(key=lambda f:f[0]); par=[]; cur=[]; n=0; early=0; where={}
    def close():
        nonlocal cur,n
        if not cur: return
        b=b''.join(x[2] for x in cur); nm='p%02d-%s.json'%(len(par),hashlib.sha1(b).hexdigest()[:6]); open(D+'/'+nm,'w').write(json.dumps(base64.b64encode(b).decode())); o=0
        for _,e,x in cur: where[e['id']]=(len(par),o); o+=len(x)
        par.append(dict(file=nm,bytes=len(b))); cur=[]; n=0
    for i,f in enumerate(FILES):
        if cur and (n+len(f[2])>OPT['parcel']*1e6 or (f[0]>=30)!=(cur[-1][0]>=30) or (f[0]>=400)!=(cur[-1][0]>=400)): close()
        cur.append(f); n+=len(f[2]); early+=len(f[2])*(f[0]<30)
    close(); man['parcels']=par; man['early']=max(where[e['id']][0] for p,e,_ in FILES if p<30)
    def fill(o):
        if isinstance(o,dict):
            if 'id' in o and 'bytes' in o: o['in'],o['at']=where[o.pop('id')]
            [fill(v) for v in o.values()]
        elif isinstance(o,list): [fill(v) for v in o]
    fill(man); json.dump(man,open(D+'/manifest.json','w'),separators=(',',':')); C=collections.Counter()
    for p,e,b in FILES: C[int(p//10*10)]+=len(b)
    print('parcels',len(par),'%.1f MB, as sent %.1f MB; before the first picture %.1f MB (sent %.1f)'%(sum(p['bytes'] for p in par)/1e6,sum(p['bytes'] for p in par)*4/3e6,early/1e6,early*4/3e6),'manifest %.2f MB'%(os.path.getsize(D+'/manifest.json')/1e6),{k:round(v/1e6,2) for k,v in sorted(C.items())})
if __name__=='__main__': page() if 'page' in sys.argv else main()
