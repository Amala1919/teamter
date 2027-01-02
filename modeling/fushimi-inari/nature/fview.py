"""Test pictures of the wood in the real scene with an honest sky (the camera sees the same sky that lights the leaves): fview.py <f07|b31|n18|wide> <out.npz> [spp=16] [w=1280] [crop=x0,y0,x1,y1] [gb=] [trees=90]
then fview.py show <out.npz> <out.png>: developed so that the middle tone of the wood equals the photograph, beside it, with the measures of wood_measure.py"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../match',H+'/../render',H+'/../tex',H+'/..',H+'/../site']
import numpy as np
REF=H+'/../../work/fushimi-inari/refs/torii/'
V=dict(f07=dict(photo='07_double_path.jpg',size=(1280,853),crop=(0,0,1280,128),zones=('f07_l','f07_m','f07_r')),
 b31=dict(photo='31_peternel_2018.jpg',size=(1280,853),crop=(380,480,960,853),zones=(),sun=(241.,35.)),
 n18=dict(photo='18_night_03.jpg',size=(1280,1707),crop=(0,0,360,560),zones=()))
def lod(n,c,far,r):
    """trees more than `far` metres from the camera in one piece instead of their boughs: a third of the things to place"""
    import json; from rk import layout; from kit import OUT; L=json.load(open(OUT+'/place_%s.json'%n)); F=json.load(open(OUT+'/place_%s_lod.json'%n)); d=lambda e:np.hypot(e['m'][3]-c[0],e['m'][7]-c[1]); use={e['id'] for e in F if d(e)>far}; N=[{a:b for a,b in e.items() if a!='id'} for e in L if e.get('id') not in use]+[{a:b for a,b in e.items() if a!='id'} for e in F if e['id'] in use]; t='_view%d'%os.getpid(); f=OUT+'/place_%s.json'%t; json.dump(N,open(f,'w')); print('pieces',len(L),'->',len(N)); layout([t],c[:2],r); os.remove(f)
def survey(n):
    """one of the views drawn by lot (survey/a.json), or 'x,y,angle from east to north,pitch,mm[,sun compass,height]'"""
    import json,math; from plan import ground
    if ',' in n: a=[float(t) for t in n.split(',')]; q=dict(xy=a[:2],yaw=a[2],pitch=a[3],mm=a[4],up=1.5,tall=False,light='day' if len(a)>5 else 'cloud',az=a[5] if len(a)>5 else 0,el=a[6] if len(a)>6 else 35)
    else: w,t_=n.split(':') if ':' in n else ('a',n); q=[t for t in json.load(open(H+'/../../work/fushimi-inari/survey/%s.json'%w)) if t['name']==t_][0]
    x,y=q['xy']; c=np.array([x,y,float(ground([(x,y)])[0])+q['up']]); b,p=math.radians(q['yaw']),math.radians(q['pitch']); sz=(853,1280) if q['tall'] else (1280,853); return dict(photo=None,size=sz,crop=(0,0)+sz,zones=(),sun=(q['az'],q['el']) if q['light']=='day' else None,cam=(c,c+np.array([math.cos(b)*math.cos(p),math.sin(b)*math.cos(p),math.sin(p)])*5,q['mm'],0.,(0,0)))
def camera_of(n):
    if n not in V or 'cam' in V[n]: return V[n]['cam']
    if n=='f07': import doublepath as DP; c=DP.SHOT; return c['cam'](),c['look'](),c['mm'],c['roll'],(0,0)
    if n=='b31': import own_rows; c=own_rows.SHOT['m_qt_31']; return c['cam'](),c['look'](),c['mm'],c['roll'],c['shift']
    import night_stretch as NS,night_post as NP,math; C0,R3,_=NS.frame18(); F,f,r,u=NP.cam(); return C0,C0+R3@f*2,F*36/1707,math.degrees(math.atan2((R3@r)[2],(R3@u)[2])),(0,0)
PATH31=[(400,853),(470,760),(600,640),(740,560),(880,520),(885,560),(825,640),(812,740),(815,853)]
def flecks(im,poly,name):
    """sun on the floor: share, number, length and width of the lit pieces"""
    from PIL import Image,ImageDraw; from scipy.ndimage import label; from wood_measure import lin,LW
    l=lin(np.asarray(im.convert('RGB'),float)/255)@LW; M=Image.new('L',im.size,0); ImageDraw.Draw(M).polygon(poly,fill=1); M=np.asarray(M)>0; m=np.median(l[M]); m=min(m,np.quantile(l[M],.35)*1.25); k=M&(l>max(3.5*m,.10)); L,c=label(k); ar=np.bincount(L.ravel())[1:]; E=[]
    for i in np.nonzero(ar>=12)[0]+1: y,x=np.nonzero(L==i); e=np.sqrt(np.linalg.eigvalsh(np.cov(np.c_[x,y].T)+np.eye(2)*.1)); E.append((4*e[1],4*e[0]))
    E=np.array(E) if E else np.zeros((1,2))+1; print('%-6s lit %.1f %%, %d pieces, length 25/50/75/90 %s, width 50/90 %s, long:wide %.1f, shade %.3f'%(name,100*k.sum()/M.sum(),len(E),np.percentile(E[:,0],(25,50,75,90)).round().astype(int),np.percentile(E[:,1],(50,90)).round(1),np.median(E[:,0]/E[:,1]),m))
def specks(im,poly,name,t):
    from PIL import Image,ImageDraw; from scipy.ndimage import label,gaussian_filter as gf; from wood_measure import lin,LW
    l=lin(np.asarray(im.convert('RGB'),float)/255)@LW; M=Image.new('L',im.size,0); ImageDraw.Draw(M).polygon(poly,fill=1); M=np.asarray(M)>0; k=M&(l>t); L,c=label(k); ar=np.bincount(L.ravel())[1:]; ar=ar[ar>=2] if c else np.array([0]); d=2*np.sqrt(ar/np.pi) if len(ar) else np.array([0.]); g=gf(k.astype(float),9)>.10; L2,_=label(g); b=np.sqrt(np.bincount(L2.ravel())[1:]); b=np.sort(b[b>8])[::-1].round().astype(int); print('%-6s bright %.2f %%, %d specks, diameter 50/90/max %s, clusters %s'%(name,100*k.sum()/M.sum(),len(ar),np.round([np.median(d),np.quantile(d,.9),d.max()],1),b[:12]))
P18=[(0,0),(350,0),(340,240),(322,560),(0,560)]
def show(f,o,ev=None):
    from PIL import Image; from wood_measure import measure,ZONE,lin,LW; z=np.load(f); a=z['a'].astype(float); nm=str(z['name'])
    if nm not in V:
        import sys as _s; _s.path[:0]=[H+'/../render',H+'/../match']; import survey as SV; Image.fromarray((SV.plain(a.astype('f4'))*255+.5).astype('u1')).save(o); print(Image.open(o).size); return
    v=V[nm]; c=z['crop'].astype(int); W_,H_=v['size']; ph=Image.open(REF+v['photo']).convert('RGB').resize((W_,H_),Image.LANCZOS); cr=ph.crop(tuple(c)); d=z['depth']; L=a@LW; sky=float(z['sky']); k=(d<1e4)&(d>7.)
    nm=str(z['name'])
    if nm!='f07':
        from PIL import ImageDraw; enc=lambda x:np.where(x<.0031308,12.92*x,1.055*np.maximum(x,1e-9)**(1/2.4)-.055); pl=lin(np.asarray(cr,float)/255)@LW; 
        if nm=='b31': P_=Image.new('L',(W_,H_),0); ImageDraw.Draw(P_).polygon(PATH31,fill=1); Mk=np.asarray(P_.crop(tuple(c)))>0; Mk=np.asarray(Image.fromarray(Mk).resize((L.shape[1],L.shape[0]))) ; pm=np.asarray(P_.crop(tuple(c)))>0; e=np.quantile(pl[pm],.35)/np.quantile(L[Mk],.35) if ev is None else ev
        else: e=.30/sky if ev is None else ev
        full=Image.new('RGB',(W_,H_)); full.paste(Image.fromarray((enc(np.minimum(a*e,1.)).clip(0,1)*255+.5).astype('u1')).resize((c[2]-c[0],c[3]-c[1]),Image.LANCZOS),(c[0],c[1]))
        if nm=='b31': [flecks(i,PATH31,n_) for i,n_ in ((ph,'photo'),(full,'ours'))]
        else: specks(ph,P18,'photo',.02); specks(full,P18,'ours',.02)
        b=full.crop(tuple(c)); s=1.6; R=lambda i:i.resize((int(i.width*s),int(i.height*s)),Image.LANCZOS); I=Image.new('RGB',(R(cr).width*2+6,R(cr).height)); I.paste(R(cr),(0,0)); I.paste(R(b),(R(cr).width+6,0)); I.save(o); full.save(o[:-4]+'_full.jpg',quality=95); return
    from PIL import ImageDraw; M=Image.new('L',(W_,H_),0); [ImageDraw.Draw(M).polygon(ZONE[n][1],fill=1) for n in v['zones']]; M=np.asarray(M.crop(tuple(c)))>0; pl=lin(np.asarray(cr,float)/255); q=np.median((pl@LW)[M&((pl@LW)<.62)]); e=q/np.median(L[M&k&(L<sky*.9)]) if ev is None else ev; x=a*e; print('exposure %.3f, sky at %.2f of white'%(e,sky*e)); y=np.where(x<.0031308,12.92*x,1.055*np.maximum(x,1e-9)**(1/2.4)-.055); hi=x>.6; y=np.where(hi,1-(1-.7974)*np.exp(-(x-.6)*.98/(1-.7974)),y)
    im=Image.fromarray((y.clip(0,1)*255+.5).astype('u1')); full=Image.new('RGB',(W_,H_)); full.paste(im.resize((c[2]-c[0],c[3]-c[1]),Image.LANCZOS),(c[0],c[1])); 
    for n in v['zones']: measure(ph,ZONE[n][1],'photo'+n[-2:]); measure(full,ZONE[n][1],'ours'+n[-2:])
    b=full.crop(tuple(c)); s=1.85*1080/(c[2]-c[0]) if c[2]-c[0]>900 else 1.5; R=lambda i:i.resize((int(i.width*s),int(i.height*s)),Image.LANCZOS); I=Image.new('RGB',(R(cr).width,R(cr).height*2+6)); I.paste(R(cr),(0,0)); I.paste(R(b),(0,R(cr).height+6)); I.save(o); full.save(o[:-4]+'_full.jpg',quality=95); print(I.size)
if __name__=='__main__':
    if sys.argv[1]=='show': show(*sys.argv[2:4],*(map(float,sys.argv[4:5]))); sys.exit()
    k=dict(spp=16.,w=1280.,gb=dict(f07=5.2,b31=4.6,n18=4.6).get(sys.argv[1],8.2),trees=95.,threads=3.,crop=None,cloud=14000.,tl=1024.); k.update({a:tuple(map(float,b.split(','))) if ',' in b else float(b) for a,b in (x.split('=') for x in sys.argv[3:])}); n=sys.argv[1]; V.setdefault(n,None); V[n]=V[n] or survey(n); v=V[n]
    from seat import seat; seat(k['gb'],'wood '+n); import time,resource; t=time.time(); from rk import *; from plan import *; from mats import WET,FLOOR; import mats; mats.BARK=tuple(np.array((1.,1.,.97))*float(k['bark'])) if 'bark' in k else mats.BARK; W_,H_=v['size']; w=int(k['w']); h=round(w*H_/W_); S=start(int(k['spp']),.05,int(k['threads']),w,h); S.render.use_simplify=True; S.cycles.texture_limit_render=str(int(k['tl'])); WET['v']=0.; FLOOR.update(leaf_vary=float(k.get('vary',0.)))
    c,lk,mm,roll,sh=camera_of(n); c=np.asarray(c); view(c,lk,mm,w if W_>H_ else w*H_/W_); lz=k['cloud']/683/(7*np.pi/9); [put('land/'+t_) for t_ in ('near','far','hills','town') if os.path.exists(GEO+'/land/%s.npz'%t_)]
    if v.get('sun'): sky(*v['sun'],dust=.8)
    else: sky(0,40,cloud=k['cloud'],tint=(.97,1.,1.03))
    LIT.update(v='_off',near=60.,swap={},skip=None,sun=None,ahead=None); LIT['clear']=LIT['clear'][:2]; T_={'f07':(('torii',13),('props',14),('extra',10)),'b31':(('torii',32),('extra',12),('strip',12)),'n18':(('torii',16),)}.get(n,(('torii',40),('stone',30),('props',30),('extra',45),('strip',22),('halls',60),('approach',60),('precinct',60))); [put('stone/'+q) for q in (() if n in('f07','n18') else ('right','left') if n=='b31' else [os.path.basename(g)[:-4] for g in sorted(__import__('glob').glob(GEO+'/stone/*.npz')) if not any(t_ in g for t_ in('/peb','/sett'))])]; lod('trees',c,k.get('lod',32.),k['trees']); [layout([q],c[:2],r) for q,r in T_+((('under',18),) if n in('b31','n18') else (('under',34),('leaves',16)))]; n in('f07','b31','n18') or [put('halls/'+h,at(h)) for h in HALLS if np.hypot(*(np.array(HALLS[h]['at'])-c[:2]))<70 and os.path.exists(GEO+'/halls/%s.npz'%h)]; [setattr(n_.inputs['Specular IOR Level'],'default_value',float(k['floorspec'])) for m_ in bpy.data.materials if 'floorspec' in k and m_.name.startswith('mix') and m_.use_nodes for n_ in m_.node_tree.nodes if n_.type=='BSDF_PRINCIPLED']; camera(c,lk,mm,None,None,roll,sh); print('triangles %.2f M, objects %d, built in %.0f s'%(sum(len(m.polygons) for m in bpy.data.meshes)/1e6,len(bpy.data.objects),time.time()-t),flush=True)
    b=k['crop'] or v['crop']; R=S.render; R.use_border=R.use_crop_to_border=True; R.border_min_x,R.border_max_x,R.border_min_y,R.border_max_y=b[0]/W_,b[2]/W_,1-b[3]/H_,1-b[1]/H_; bpy.context.view_layer.use_pass_z=True; q_=R.image_settings; hasattr(q_,'media_type') and setattr(q_,'media_type','MULTI_LAYER_IMAGE'); q_.file_format='OPEN_EXR_MULTILAYER'; q_.color_depth='32'; q_.exr_codec='ZIP'; f=sys.argv[2]; shoot(f+'.exr'); from fork_dev import exr; a=exr(f+'.exr','Combined'); d=exr(f+'.exr','Depth')[...,0]; os.remove(f+'.exr'); el=np.radians(20); np.savez_compressed(f,a=a.astype('f4'),depth=d.astype('f4'),crop=np.array(b),name=n,sky=lz*(2/3*np.sin(el)+1/3)); print('peak %.2f GB, %.0f s'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,time.time()-t))
