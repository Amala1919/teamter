"""Finds the sky of a photograph: renders the scene small, once for every piece of sky (with the trees shading and without), then solves for the mixture that comes nearest to the photograph.
relight.py render <folder> [w=320] [spp=16] [gb=]   -> basis.npz        relight.py solve <folder>   -> match/fork_sky.json"""
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../render',H+'/..']
import numpy as np
LO,MI,HI=(0,22),(22,50),(50,90)
PIECES=[(LO,a) for a in range(0,360,45)]+[(MI,a) for a in range(0,360,90)]+[(HI,None)]      # height above the horizon, direction in the frame of the picture (0 = into it, clockwise)
def sky_image(weights,AN,w=256,h=128):
    """equirectangular sky (rows from below to above) in world directions from one weight per piece; soft borders"""
    from scipy.ndimage import gaussian_filter
    v=(np.arange(h)+.5)/h; u=(np.arange(w)+.5)/w; el=(v-.5)*180; az=(u-.5)*2*np.pi; X,Y=-np.cos(az),np.sin(az)      # u = atan2(y,-x)/2pi + .5
    c,s=np.cos(AN),np.sin(AN); r=X*c+Y*s; f=-X*s+Y*c; b=np.degrees(np.arctan2(r,f))%360; I=np.zeros((h,w))
    for (e,a),k in zip(PIECES,weights):
        m=(el>=e[0])&(el<e[1]); q=np.ones(w,bool) if a is None else np.abs((b-a+180)%360-180)<=(22.5 if e==LO else 45)
        I[np.ix_(m,q)]+=k
    return gaussian_filter(I,(1.5,3),mode=('nearest','wrap'))
def sky_world(I,tint=(.97,1.,1.04),seen=None):
    import bpy; h,w=I.shape; S=bpy.context.scene; W=bpy.data.worlds.new('sky'); S.world=W; W.use_nodes=True; nt=W.node_tree; im=bpy.data.images.new('sky',w,h,float_buffer=True); im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(np.concatenate([I[...,None]*np.array(tint),np.ones((h,w,1))],-1).astype('f4').ravel()); im.pack() if False else im.update(); t=nt.nodes.new('ShaderNodeTexEnvironment'); t.image=im; nt.links.new(t.outputs[0],nt.nodes['Background'].inputs[0]); 
    if seen is not None:      # what the camera itself sees through the leaves: white cloud
        b=nt.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value=(.96,1.,1.05,1); b.inputs[1].default_value=seen; l=nt.nodes.new('ShaderNodeLightPath'); x=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(l.outputs['Is Camera Ray'],x.inputs[0]); nt.links.new(nt.nodes['Background'].outputs[0],x.inputs[1]); nt.links.new(b.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],nt.nodes['World Output'].inputs[0])
    W.cycles.sampling_method='MANUAL'; W.cycles.sample_map_resolution=256
def tree_shade(shade):
    """shade=False: the trees let all light through (they stay visible)"""
    import bpy
    for o in bpy.context.scene.objects:
        if o.type=='MESH' and o.data.name.split('.')[0].split('/')[-1].startswith(('sugi','hinoki','kashi','shii','kusu','young','bamboo','momiji')): o.visible_shadow=shade; o.visible_diffuse=shade
# openings in the roof of leaves, each a soft disc: place, point it looks at (frame of the picture), diameter in metres
GAPS=dict(low_behind=((0.,-1.7,1.75),(0,6.,1.6),2.6),low_left=((-2.3,-1.5,1.9),(1.,6.,1.5),2.2),low_right=((2.3,-1.5,1.9),(-1.,6.,1.5),2.2),behind_left=((-4.,-3.,3.4),(0,4.5,1.),4.),behind_right=((4.,-3.,3.4),(0,4.5,1.),4.),behind=((0,-3.2,4.6),(0,5.,1.),3.5),left_out=((-5.4,8.8,3.3),(-1.9,10.8,1.2),3.),between_near=((0.,7.,4.6),(0.,7.,0.),2.),between_far=((1.4,13.5,5.2),(1.0,13.5,0.),4.),right_out=((9.4,10.,4.2),(4.6,11.5,1.2),4.),right_far=((15.5,21.,4.8),(10.,24.,1.4),5.),middle_far=((5.,23.,4.8),(9.,24.5,1.4),5.),right_end=((13.2,37.,6.2),(16.,39.,2.4),6.),wood_mid=((1.0,13.5,10.2),(2.6,30.,12.2),8.),wood_left=((-4.,8.,8.),(-7.,17.,7.5),7.),wood_right=((7.,8.,8.5),(12.,21.,8.5),7.))
def gap(name,power=1000.,tint=(.97,1.,1.04)):
    import bpy; import doublepath as DP; from mathutils import Matrix; p,t,d=GAPS[name]; p,t=np.array(p,float),np.array(t,float); z=p-t; z/=np.linalg.norm(z); x=np.cross((0,1.,0) if abs(z[2])>.95 else (0,0,1.),z); x/=np.linalg.norm(x); M=np.eye(4); M[:3,:3]=np.stack([x,np.cross(z,x),z],1); M[:3,3]=p; l=bpy.data.lights.new(name,'AREA'); l.shape='DISK'; l.size=d; l.spread=1.9 if name.startswith(('left_out','right_','wood')) else 3.1416; l.energy=power; l.color=tint; o=bpy.data.objects.new(name,l); bpy.context.scene.collection.objects.link(o); o.matrix_world=Matrix((DP.SF.W@M).tolist()); o.visible_camera=False; o.visible_glossy=name.startswith('right_out'); return o
if __name__=='__main__':
    OUT_=sys.argv[2]; k=dict(w=320.,spp=16.,gb=6.5,tl=512.); k.update({a:float(b) for a,b in (x.split('=') for x in sys.argv[3:])})
    if sys.argv[1]=='render':
        from seat import seat; seat(k['gb'],'relight fork')
        from rk import *; import doublepath as DP,shots,time; from mats import WET,FLOOR; from fork_dev import exr
        w=int(k['w']); h=round(w*853/1280); S=start(int(k['spp']),.2,3,w,h); S.render.use_simplify=True; S.cycles.texture_limit_render=str(int(k['tl'])); k['plants']=1; s=DP.SHOT; FLOOR.update(s['floor']); shots.scene(s,k); os.makedirs(OUT_,exist_ok=True); B=[]; t=time.time(); print(sorted({o.data.name for o in bpy.context.scene.objects if o.type=='MESH'})[:12])
        if k.get('gaps'):
            sky_world(np.zeros((128,256))); G=[]
            for n_ in GAPS: o=gap(n_); shoot(OUT_+'/b.exr'); G.append(exr(OUT_+'/b.exr').astype('f4')); bpy.data.objects.remove(o); np.savez_compressed(OUT_+'/gaps.npz',b=np.array(G)); print('gap',n_,'%.0f s'%(time.time()-t),flush=True)
            sys.exit()
        for sh in (True,False):
            tree_shade(sh)
            for i in range(len(PIECES)): sky_world(sky_image(np.eye(len(PIECES))[i],DP.SF.AN)); shoot(OUT_+'/b.exr'); B.append(exr(OUT_+'/b.exr').astype('f4')); np.savez_compressed(OUT_+'/basis.npz',b=np.array(B)); print('piece',sh,i,'%.0f s'%(time.time()-t),flush=True)
    else:
        from fork_dev import photo; from grade import dec,small; from scipy.optimize import minimize; from scipy.ndimage import gaussian_filter as gf
        B=np.load(OUT_+'/basis.npz')['b'].astype(float); m=len(PIECES); ok=np.array([e!=LO or a in(0,45,315) for e,a in PIECES]*2); N=['sky %s %s %s'%(e,a,t) for t in('shade','open') for e,a in PIECES]      # low sky behind is shut off by the wood; its light comes as an opening instead
        if os.path.exists(OUT_+'/gaps.npz'): g_=np.load(OUT_+'/gaps.npz')['b'].astype(float); B=np.concatenate([B,g_]); ok=np.r_[ok,np.ones(len(g_),bool)]; N+=list(GAPS)
        n,h,w,_=B.shape; LW=np.array([.2126,.7152,.0722]); P=dec(photo(H+'/../../work/fushimi-inari/refs/torii/07_double_path.jpg',(w,h))); q=lambda a:gf(a,2.)[2::4,2::4]; y=q(P@LW); B=np.stack([q(np.minimum(b@LW,np.quantile(b@LW,.998))) for b in B]); lim=np.array([np.quantile(b,.5) for b in B]); scale=B.mean((1,2)); scale=scale+.03*scale[:2*m].max()*(np.arange(n)<2*m); B=B/scale[:,None,None]
        Y,X=np.mgrid[2:h:4,2:w:4]*(1280/w); W=np.where(Y<95,.35,1.); lp=np.log2(y+.004); G0=k.get('exp',0)
        def f(u,out=False):
            a=np.exp(u[:n])*ok*(np.r_[np.ones(m),np.full(m,0. if k.get('noopen') else 1.),np.ones(n-2*m)]); g=G0 or .84+.14*np.tanh(u[n]); E=np.tensordot(a,B,1); E=E/E.mean(); l=g*np.log2(E+2e-3); c=np.average(lp-l,weights=W); r=lp-l-c
            if out: return a/(a@B.mean((1,2))),g,r
            return np.average(np.sqrt(r*r+.04),weights=W)+.004*np.sum(np.sqrt(a/a.sum()))+.010*(1-g)
        best=None
        for sd in range(4):
            r=minimize(f,np.r_[np.random.default_rng(sd).normal(-1,.5,n),0.],method='L-BFGS-B',bounds=[(-9,4)]*n+[(-3,3)],options=dict(maxiter=400)); best=r if best is None or r.fun<best.fun else best
        a,g,r=f(best.x,True); print('cost %.3f  exponent %.2f'%(best.fun,g)); [print('   %-28s %5.1f %% of the light'%(N[i],100*a[i])) for i in np.argsort(-a) if a[i]>.004]; a=np.where(a<.004,0,a)/scale
        for nm,(x0,x1,y0,y1) in dict(front=(440,640,760,850),col_l=(40,110,200,640),col_r=(1172,1250,200,640),tie_l=(200,540,176,194),tie_r=(770,1100,178,188),row_l=(185,300,300,420),far_l=(340,500,300,360),row_r=(740,820,330,430),far_r=(870,960,330,370),between=(612,690,210,330),way_l=(350,480,520,640),way_r=(830,960,520,650),way_far=(900,965,440,500),wood_l=(300,500,10,70),wood_r=(950,1150,10,60),pebbles=(215,280,600,650)).items(): k_=(X>=x0)&(X<x1)&(Y>=y0)&(Y<y1); print('  %-8s photo brighter by %+.2f stops'%(nm,np.median(r[k_])))
        json.dump(dict(shade=a[:m].tolist(),open=a[m:2*m].tolist(),gaps={x:float(1000*v) for x,v in zip(GAPS,a[2*m:])},exponent=float(g)),open(H+'/fork_sky.json','w'))
