"""Layered surfaces for the pictures. tex/materials.json describes a layer, this file builds the Cycles nodes from it.
Per vertex: tint (colour factor), glow (light given off), size = (moss, wear): 1 = normal amount, 0 = none. Per object: ['dry'] 1 = under a roof, ['ins'] = number of the inscription."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy; from fi import *
def js(f): return json.load(open(f)) if os.path.exists(f) else {}
MAT,SIGNS,LEAVES=js(TEX+'/materials.json'),js(TEX+'/signs.json'),js(TEX+'/leaves.json')
FALL=dict(shu=(.60,.070,.016),black=(.018,.018,.02),granite=(.27,.255,.235),wood=(.20,.13,.08),moss=(.05,.07,.016),soil=(.05,.034,.02),hiwada=(.10,.075,.055),copper=(.16,.34,.28),plaster=(.75,.73,.68),gold=(.9,.6,.22),bark=(.12,.09,.065),leaf=(.045,.09,.02))
GLOSS=dict(coat=None,rough=.14,ink=.28,inkspec=.45,inkn=.8)      # fresh varnish on all posts of a picture
FLOOR=dict(tint=1.,relief=1.,dry=1)      # the paving of the tunnels: dry and pale; dry=0 gives the damp dark stone, set per picture
WET=dict(v=0.)      # how wet the world is, 0..1; set before the materials are made
SMALL=dict(tl=0,sign=0)      # tests: pictures shrunk on disk before they are loaded (wood, paint and stone to tl, the rest to half of it, sheets with lettering to `sign` = part of their size, but never the outlines of the letters: thin strokes would vanish); 0 = whole
def shrunk(f):
    """a smaller copy of a picture, made once, in tex_small/"""
    n=os.path.basename(f); tl=SMALL['tl']
    if not tl or os.path.dirname(f)!=TEX: return f
    from PIL import Image as I; I.MAX_IMAGE_PIXELS=None; q=I.open(f); w,h=q.size; k=((SMALL['sign'] or 1.) if n[-6:-4] in('_n','_r') or not SIGNS.get(n[5:-4],{}).get('sdf') else 1.) if n[:5]=='sign_' else (tl if n[:4] in('shu_','sumi','gran','pebb','soil','slab','grav','eart','bark','litt','humu','moss') else tl//2)/max(w,h)
    if k>=1: return f
    d=WORK+'/tex_small/%g_%g'%(tl,SMALL['sign']); g=d+'/'+n; os.makedirs(d,exist_ok=True)
    if not os.path.exists(g) or os.path.getmtime(g)<os.path.getmtime(f): t='%s/%d_%s'%(d,os.getpid(),n); q.resize((max(1,round(w*k)),max(1,round(h*k))),I.BOX if k<.5 else I.LANCZOS).save(t,**(dict(quality=95) if n.endswith('.jpg') else {})); os.replace(t,g)
    return g
def image(f,data=False):
    i=bpy.data.images.load(shrunk(f),check_existing=True)
    if data: i.colorspace_settings.name='Non-Color'
    return i
class Net:
    """short hand for shader nodes"""
    def __init__(s,nt): s.nt=nt; s.N=nt.nodes; s.L=nt.links
    def n(s,t,**k):
        x=s.N.new('ShaderNode'+t)
        for a,b in k.items(): setattr(x,a,b)
        return x
    def put(s,v,sock):
        if v is None: return
        if hasattr(v,'is_output') or isinstance(v,bpy.types.NodeSocket): s.L.new(v,sock)
        else: sock.default_value=v
    def math(s,op,a,b=None,c=None,clamp=False):
        x=s.n('Math',operation=op,use_clamp=clamp); s.put(a,x.inputs[0]); s.put(b,x.inputs[1]); s.put(c,x.inputs[2]); return x.outputs[0]
    def ramp(s,v,a,b,lo=0.,hi=1.,smooth=True):
        x=s.n('MapRange',interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR'); s.put(v,x.inputs[0]); [s.put(q,x.inputs[i]) for i,q in zip((1,2,3,4),(a,b,lo,hi))]; return x.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        x=s.n('Mix',data_type='RGBA',blend_type=mode,clamp_factor=True); s.put(f,x.inputs[0]); s.put((*a,1) if isinstance(a,tuple) and len(a)==3 else a,x.inputs[6]); s.put((*b,1) if isinstance(b,tuple) and len(b)==3 else b,x.inputs[7]); return x.outputs[2]
    def lerp(s,f,a,b): x=s.n('Mix',data_type='FLOAT'); s.put(f,x.inputs[0]); s.put(a,x.inputs[2]); s.put(b,x.inputs[3]); return x.outputs[0]
    def noise(s,co,scale,detail=4,rough=.55,dist=0.,kind='NoiseTexture'): x=s.n('TexNoise'); s.put(co,x.inputs['Vector']); x.inputs['Scale'].default_value=scale; x.inputs['Detail'].default_value=detail; x.inputs['Roughness'].default_value=rough; x.inputs['Distortion'].default_value=dist; return x.outputs[0]
    def attr(s,name,kind='GEOMETRY',out='Color'): return s.n('Attribute',attribute_name=name,attribute_type=kind).outputs[out]
    def sep(s,v): x=s.n('SeparateXYZ'); s.put(v,x.inputs[0]); return x.outputs
    def scale(s,col,v): x=s.n('VectorMath',operation='SCALE'); s.put(col,x.inputs[0]); s.put(v,x.inputs['Scale']); return x.outputs[0]
    def tex(s,f,co,data=False): x=s.n('TexImage'); x.image=image(f,data); x.interpolation='Cubic' if data else 'Linear'; s.put(co,x.inputs[0]); return x
GAIN=dict(slab_lane=1.30,slab_hill=1.25)      # granite slabs are two to three times as bright as the dark gravel beside them (photographs of the courts and the terrace)
def surface(name,glow=False):
    if MAT.get(name,{}).get('carved'): return carved(name,MAT[name])
    q=MAT.get('granite_dry' if name=='granite_pave' and FLOOR.get('dry',1) else name,{}); m=bpy.data.materials.new('solid:'+name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=Net(nt); out=g.n('OutputMaterial'); p=g.n('BsdfPrincipled'); g.L.new(p.outputs[0],out.inputs[0]); m.cycles.emission_sampling='FRONT' if glow else 'NONE'
    tile=q.get('tile',[1.,1.]); tile=[tile,tile] if not isinstance(tile,list) else tile; uv=g.n('UVMap',uv_map='UVMap').outputs[0]; mp=g.n('Mapping'); g.put(uv,mp.inputs[0]); mp.inputs[3].default_value=(1/tile[0],1/tile[1],1); co=mp.outputs[0]; geo=g.n('NewGeometry'); pos=geo.outputs['Position']; nz=g.sep(geo.outputs['Normal'])[2]; oi=g.n('ObjectInfo'); rnd=oi.outputs['Random']
    if name[:4]=='shu_': sh=g.n('CombineXYZ'); g.put(g.math('MULTIPLY',rnd,7.31),sh.inputs[0]) if name not in('shu_beam','shu_brown','shu_faded','shu_dark','shu_flame') else None; g.put(g.math('MULTIPLY',rnd,23.7),sh.inputs[1]); g.put(sh.outputs[0],mp.inputs[1])      # every torii shows another part of the picture
    big=g.noise(pos,.55,3); mid=g.noise(pos,3.1,5,.6); fine=g.noise(pos,23.,6,.62); size=g.sep(g.attr('size',out='Vector')); moss_k,wear_k=size[0],size[1]; dry=g.attr('dry','OBJECT','Fac')
    f=TEX+'/'+name
    if q.get('a') and os.path.exists(TEX+'/'+q['a']):
        mp2=None
        if q.get('iso'):      # second look at the picture, turned and shrunk, mixed in by large noise: no visible repeat
            mp2=g.n('Mapping'); g.put(uv,mp2.inputs[0]); mp2.inputs[3].default_value=(.83/tile[0],.83/tile[1],1); mp2.inputs[2].default_value=(0,0,1.9); mp2.inputs[1].default_value=(.37,.61,0); k=g.ramp(g.noise(pos,1.3,2),.46,.54)
        def pick(key,data=False):
            a=g.tex(TEX+'/'+q[key],co,data).outputs[0]; return g.mix(k,a,g.tex(TEX+'/'+q[key],mp2.outputs[0],data).outputs[0]) if mp2 and key!='n' else a
        col=pick('a'); rough=g.sep(pick('r',True))[0] if q.get('r') else q.get('rough',.6); hgt=g.sep(pick('h',True))[0] if q.get('h') else None; nmap=g.tex(TEX+'/'+q['n'],co,True).outputs[0] if q.get('n') else None
    else: key=name.split('_')[0]; col=g.mix(1.,(*FALL.get(key,(.3,.3,.3)),1),(1,1,1,1),'MULTIPLY'); rough=q.get('rough',.55); hgt=fine; nmap=None
    col=g.mix(1.,col,g.attr('tint'),'MULTIPLY')
    if name[:5]=='bark_': col=g.mix(1.,col,BARK,'MULTIPLY')
    if name in GAIN: col=g.scale(col,GAIN[name])
    if name[:5]=='bark_': p.inputs['Specular IOR Level'].default_value=.15      # rough bark swallows the mirror light of the sky; without this trunks turn blue in the shade
    if FLOOR.get('paint') and name[:4]=='shu_' or FLOOR.get('paint') and name in('q7_post_w1','q7_post_w2','q7_beam_2','q7_beam_o'): col=g.mix(1.,col,(*FLOOR['paint'],1),'MULTIPLY')      # duller pigment: less red light thrown about between the beams
    if name in('pebble','soil') and FLOOR.get('strip'): col=g.mix(1.,col,(*FLOOR['strip'],1),'MULTIPLY')      # pebbles and earth beside the paving: drier or damper on the day of the picture
    if name=='q7_mortar' and FLOOR.get('mortar'): col=g.mix(1.,col,(*FLOOR['mortar'],1),'MULTIPLY')      # earth in the long joints: another year, drier or darker
    if name=='granite_pave' and (FLOOR.get('soft') or FLOOR.get('contrast')):      # crystals calmer (soft) or stronger (contrast) than in the picture
        c0=tuple(q.get('color',(.25,.25,.24))); col=g.mix(FLOOR['soft'],col,(*c0,1)) if FLOOR.get('soft') else g.mix(FLOOR['contrast'],col,g.scale(g.mix(1.,col,col,'MULTIPLY'),1./float(np.mean(c0))))
    if name=='granite_pave' and FLOOR['tint']!=1.: t_=FLOOR['tint']; col=g.mix(1.,col,tuple(t_) if np.ndim(t_) else (t_,)*3,'MULTIPLY'); q=dict(q,n_gain=q.get('n_gain',1.)*FLOOR['relief'])
    v=g.math('ADD',g.ramp(big,.3,.7,-.10,.10,False),g.ramp(mid,.25,.75,-.07,.07,False)); hs=g.n('HueSaturation'); g.put(col,hs.inputs['Color']); g.put(g.math('ADD',1.,g.math('MULTIPLY',v,q.get('macro',1.))),hs.inputs['Value']); g.put(g.ramp(rnd,0,1,.5-.006*q.get('vary',1.),.5+.006*q.get('vary',1.),False),hs.inputs['Hue']); col=hs.outputs[0]; rough=g.math('ADD',rough,g.ramp(mid,.25,.75,-.07,.09,False),clamp=True)
    # wear: dust and rain marks; run down upright faces, gather low
    if q.get('dirt',.35)>0: st=g.n('Mapping'); g.put(pos,st.inputs[0]); st.inputs[3].default_value=(7.,7.,.55); run=g.ramp(g.noise(st.outputs[0],1.6,5,.6),.5,.78); up=g.math('ABSOLUTE',nz); d=g.math('MULTIPLY',g.math('MULTIPLY',run,g.ramp(up,.9,.3)),g.math('MULTIPLY',wear_k,q.get('dirt',.35))); col=g.mix(d,col,tuple(q.get('dirt_col',(.055,.048,.038)))); rough=g.lerp(d,rough,.85)
    # moss: on what looks up or stays damp, grows from the joints
    if q.get('moss',0)>0:
        t=g.math('ADD',g.math('ADD',g.ramp(nz,-.2,.9,0,.55,False),g.math('MULTIPLY',mid,.75)),g.math('MULTIPLY',big,.55)); 
        if hgt is not None: t=g.math('SUBTRACT',t,g.math('MULTIPLY',hgt,.35))
        mk=g.math('MULTIPLY',g.ramp(t,1.02,1.28),g.math('MULTIPLY',moss_k,q['moss']),clamp=True); mc=g.mix(g.ramp(fine,.3,.7),(.030,.045,.010),(.095,.125,.026)); col=g.mix(mk,col,mc); rough=g.lerp(mk,rough,.95)
    else: mk=None
    # wet: dark where it soaks in, smooth where a film stands (formula of guide/30_materials.md)
    if WET['v']>0:
        w=g.math('MULTIPLY',g.math('MULTIPLY',g.ramp(nz,-.35,.55),WET['v']),g.math('SUBTRACT',1.,dry),clamp=True); por=q.get('porous',.5)
        den=g.n('VectorMath',operation='MULTIPLY_ADD'); g.put(col,den.inputs[0]); den.inputs[1].default_value=(-.475,)*3; den.inputs[2].default_value=(1,)*3; dv=g.n('VectorMath',operation='DIVIDE'); dv.inputs[0].default_value=(.49,)*3; g.put(den.outputs[0],dv.inputs[1]); wc=g.mix(1.,col,dv.outputs[0],'MULTIPLY'); col=g.mix(g.math('MULTIPLY',w,por),col,wc); film=g.math('MULTIPLY',w,g.ramp(g.math('ADD',mid,0.),.30,.62,.45,1.)); rough=g.lerp(film,rough,g.math('ADD',.07,g.math('MULTIPLY',rough,.30*por)))
    # relief
    nrm=None
    if nmap is not None: x=g.n('NormalMap',uv_map='UVMap'); g.put(nmap,x.inputs['Color']); x.inputs['Strength'].default_value=q.get('n_gain',1.); nrm=x.outputs[0]
    bp=q.get('micro',.4)
    if bp: x=g.n('Bump'); x.inputs['Strength'].default_value=.5; x.inputs['Distance'].default_value=bp/1000; g.put(fine,x.inputs['Height']); g.put(nrm,x.inputs['Normal']) if nrm is not None else None; nrm=x.outputs[0]
    if mk is not None: x=g.n('Bump'); x.inputs['Strength'].default_value=1.; x.inputs['Distance'].default_value=.006; g.put(g.math('MULTIPLY',mk,g.math('ADD',.5,fine)),x.inputs['Height']); g.put(nrm,x.inputs['Normal']); nrm=x.outputs[0]
    g.put(col,p.inputs['Base Color']); g.put(rough,p.inputs['Roughness']); g.put(nrm,p.inputs['Normal']); g.put(nrm,p.inputs['Coat Normal']) if nrm is not None else None; p.inputs['Metallic'].default_value=q.get('metal',0.); p.inputs['Coat Weight'].default_value=q.get('coat',0.) if GLOSS['coat'] is None or name[:4] not in('shu_','sumi') else (GLOSS.get('foot',GLOSS['coat']) if name[:4]=='sumi' else GLOSS['coat']); p.inputs['Coat Roughness'].default_value=q.get('coat_rough',.15) if GLOSS['coat'] is None or name[:4] not in('shu_','sumi') else GLOSS['rough']; p.inputs['IOR'].default_value=q.get('ior',1.5)
    if glow: g.put(col,p.inputs['Emission Color']); g.put(g.attr('glow',out='Fac'),p.inputs['Emission Strength'])
    if q.get('varnish'): varnish(g,p,q,pos)
    return m
def varnish(g,p,q,pos):
    """clear lacquer laid on by hand over the paint (entry `varnish` in materials.json: ripple 0..1, base = shine of the paint below, rough): every post its own ripples and dents and its own shine; thin sharp glints instead of a broad sheen"""
    v=q['varnish']; nt=g.nt; nm=[x for x in nt.nodes if x.type=='NORMAL_MAP']; [nt.links.remove(l) for l in list(p.inputs['Roughness'].links)+list(p.inputs['Coat Normal'].links)]; p.inputs['Roughness'].default_value=v.get('rough',.30); p.inputs['Specular IOR Level'].default_value=v.get('base',.42); p.inputs['Coat IOR'].default_value=v.get('ior',1.75)
    for x in nm: x.inputs['Strength'].default_value=v.get('relief',.10)
    rnd=g.n('ObjectInfo').outputs['Random']; own=lambda a:g.math('FRACT',g.math('MULTIPLY',rnd,a)); mp=g.n('Mapping'); g.put(pos,mp.inputs[0]); mp.inputs[3].default_value=(1.,1.,.55); bp=g.n('Bump'); bp.inputs['Strength'].default_value=1.; g.put(g.math('MULTIPLY',g.math('ADD',.00006,g.math('MULTIPLY',g.math('POWER',own(17.3),2.2),.00085)),v.get('ripple',.7)),bp.inputs['Distance']); g.put(g.math('ADD',g.noise(mp.outputs[0],38.,3,.55),g.math('MULTIPLY',g.noise(mp.outputs[0],9.,2,.5),1.6)),bp.inputs['Height'])
    if nm: x=g.n('NormalMap',uv_map=nm[0].uv_map); g.put(nm[0].inputs['Color'].links[0].from_socket,x.inputs['Color']); x.inputs['Strength'].default_value=.012; g.put(x.outputs[0],bp.inputs['Normal'])
    g.put(bp.outputs[0],p.inputs['Coat Normal']); g.put(g.ramp(own(41.7),0.,1.,.45,1.,False),p.inputs['Coat Weight']); g.put(g.ramp(own(73.1),0.,1.,*v.get('gloss',(.032,.085)),False),p.inputs['Coat Roughness'])
def carved(name,q):
    """a thick post with letters cut into it and lacquered black (match/night_post.py): a colour, n relief, r = roughness | where the cuts are | where the top coat still shines"""
    v=q['carved']; m=bpy.data.materials.new('solid:'+name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=Net(nt); out=g.n('OutputMaterial'); p=g.n('BsdfPrincipled'); g.L.new(p.outputs[0],out.inputs[0]); mp=g.n('Mapping'); g.put(g.n('UVMap',uv_map='UVMap').outputs[0],mp.inputs[0]); mp.inputs[3].default_value=(1/q['tile'][0],1/q['tile'][1],1); t=lambda k,d:g.tex(TEX+'/'+q[k],mp.outputs[0],d).outputs[0]; g.put(g.mix(1.,t('a',False),g.attr('tint'),'MULTIPLY'),p.inputs['Base Color']); r=g.sep(t('r',True)); g.put(r[0],p.inputs['Roughness']); x=g.n('NormalMap',uv_map='UVMap'); g.put(t('n',True),x.inputs['Color']); g.put(x.outputs[0],p.inputs['Normal']); g.put(x.outputs[0],p.inputs['Coat Normal'])
    g.put(g.math('MULTIPLY',r[2],g.lerp(r[1],v.get('coat',.72),v.get('ink',.42))),p.inputs['Coat Weight']); g.put(g.lerp(r[1],v.get('rough',.135),v.get('ink_rough',.10)),p.inputs['Coat Roughness']); g.put(g.lerp(r[1],v.get('base',.22),v.get('ink_base',.07)),p.inputs['Specular IOR Level']); p.inputs['IOR'].default_value=1.5; p.inputs['Coat IOR'].default_value=v.get('ior',2.1); [setattr(x,'interpolation','Cubic') for x in nt.nodes if x.type=='TEX_IMAGE']; m.cycles.emission_sampling='NONE'; return m
def picture(name,glow=False):
    """printed sheet (signs.json): the letters may be cut out (alpha) and lie on another surface"""
    q=SIGNS.get(name,{}); m=bpy.data.materials.new('sign:'+name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=Net(nt); out=g.n('OutputMaterial'); p=g.n('BsdfPrincipled'); m.cycles.emission_sampling='FRONT' if glow else 'NONE'; uv=g.n('UVMap',uv_map='UVMap').outputs[0]
    if q.get('strips'):      # one text per object: ['ins'] chooses the strip
        k=g.attr('ins','OBJECT','Fac'); nc,nr=q['strips']; x,y,_=g.sep(uv); c=g.math('FLOORED_MODULO',k,nc); r=g.math('FLOOR',g.math('DIVIDE',g.math('ADD',k,.01),nc)); cb=g.n('CombineXYZ'); g.put(g.math('DIVIDE',g.math('ADD',x,c),nc),cb.inputs[0]); g.put(g.math('DIVIDE',g.math('ADD',y,r),nr),cb.inputs[1]); uv=cb.outputs[0]
    if q and os.path.exists(TEX+'/'+q['file']): t=g.tex(TEX+'/'+q['file'],uv); col,al=t.outputs[0],t.outputs[1]
    else: col,al=(.5,.45,.4,1),1.
    col=g.mix(1.,col,g.attr('tint'),'MULTIPLY'); g.put(col,p.inputs['Base Color']); p.inputs['Roughness'].default_value=q.get('rough',.6)
    if q.get('r') and os.path.exists(TEX+'/'+q['r']): g.put(g.sep(g.tex(TEX+'/'+q['r'],uv,True).outputs[0])[0],p.inputs['Roughness'])
    if q.get('n') and os.path.exists(TEX+'/'+q['n']): x=g.n('NormalMap',uv_map='UVMap'); g.put(g.tex(TEX+'/'+q['n'],uv,True).outputs[0],x.inputs['Color']); x.inputs['Strength'].default_value=1.; g.put(x.outputs[0],p.inputs['Normal'])
    if glow: g.put(col,p.inputs['Emission Color']); g.put(g.attr('glow',out='Fac'),p.inputs['Emission Strength'])
    if GLOSS.get('ink') and q.get('sdf'):      # carved letters whose lacquer has gone dull: least roughness, flatter slopes
        i=p.inputs['Roughness']; l=i.links[0].from_socket if i.links else None; l is not None and g.put(g.math('MAXIMUM',l,GLOSS['ink']),i); N_=[x for x in nt.nodes if x.type=='NORMAL_MAP']; [setattr(x.inputs['Strength'],'default_value',GLOSS.get('inkn',.5)) for x in N_]; p.inputs['Specular IOR Level'].default_value=GLOSS.get('inkspec',.22)
    if q.get('sdf') and al is not None: al=g.ramp(al,*((.52,.57) if GLOSS.get('ink') else (.47,.53)),0.,1.,False)      # alpha holds the distance to the edge: cut clean at any nearness
    if q.get('alpha'): tr=g.n('BsdfTransparent'); mx=g.n('MixShader'); g.put(al,mx.inputs[0]); g.L.new(tr.outputs[0],mx.inputs[1]); g.L.new(p.outputs[0],mx.inputs[2]); g.L.new(mx.outputs[0],out.inputs[0])
    else: g.L.new(p.outputs[0],out.inputs[0])
    return m
def foliage(name):
    """leaves: glossy above, letting light through; cards are cut out by alpha, leaves of real shape carry no picture ('plain')"""
    q=LEAVES.get(name,{}); m=bpy.data.materials.new('leaf:'+name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=Net(nt); out=g.n('OutputMaterial'); p=g.n('BsdfPrincipled'); tl=g.n('BsdfTranslucent'); mx=g.n('MixShader'); uv=g.n('UVMap',uv_map='UVMap').outputs[0]; oi=g.n('ObjectInfo'); al=None
    if q.get('file') and os.path.exists(TEX+'/'+q['file']): t=g.tex(TEX+'/'+q['file'],uv); col,al=t.outputs[0],t.outputs[1]
    else: col=(*q.get('color',FALL['leaf']),1)
    if name in('kashi','shii','kusu','ever_new','ever_old') and FLOOR.get('leaf_vary'):      # every leaf its own tone, whole twigs lighter or darker, some yellow
        ps=g.n('NewGeometry').outputs['Position']; k_=FLOOR['leaf_vary']; n1=g.ramp(g.noise(ps,13.,1,.4),.34,.66,1/(1+1.3*k_),1+1.3*k_,False); n2=g.ramp(g.noise(ps,1.3,3,.6),.36,.64,1/(1+.9*k_),1+.9*k_,False); col=g.mix(g.ramp(g.noise(ps,.55,2),.56,.66),col,g.mix(1.,col,(1.9,1.45,.55,1),'MULTIPLY')); hv=g.n('HueSaturation'); g.put(col,hv.inputs['Color']); g.put(g.math('MULTIPLY',n1,n2),hv.inputs['Value']); col=hv.outputs[0]
    if name[:4]=='dry_' and FLOOR.get('dry_leaf'): col=g.mix(1.,col,(*FLOOR['dry_leaf'],1),'MULTIPLY')
    col=g.mix(1.,col,g.attr('tint'),'MULTIPLY'); hs=g.n('HueSaturation'); g.put(col,hs.inputs['Color']); g.put(g.ramp(oi.outputs['Random'],0,1,.5-.018*q.get('vary',1.),.5+.018*q.get('vary',1.),False),hs.inputs['Hue']); vb=.2*min(1.,q.get('vary',1.)); g.put(g.ramp(g.math('FRACT',g.math('MULTIPLY',oi.outputs['Random'],7.3)),0,1,1-vb,1+vb,False),hs.inputs['Value']); col=hs.outputs[0]
    g.put(col,p.inputs['Base Color']); p.inputs['Roughness'].default_value=q.get('rough',.42); tc=g.mix(1.,col,(*q.get('through',(1.5,1.45,.55)),1),'MULTIPLY'); g.put(tc,tl.inputs[0]); mx.inputs[0].default_value=q.get('trans',.42); g.L.new(p.outputs[0],mx.inputs[1]); g.L.new(tl.outputs[0],mx.inputs[2]); last=mx
    if al is not None: tr=g.n('BsdfTransparent'); m2=g.n('MixShader'); g.put(g.math('GREATER_THAN',al,.45),m2.inputs[0]); g.L.new(tr.outputs[0],m2.inputs[1]); g.L.new(mx.outputs[0],m2.inputs[2]); last=m2
    g.L.new(last.outputs[0],out.inputs[0]); return m
_mt={}
def material(bucket,name,glow=False):
    k=(bucket,name,glow)
    if k not in _mt: _mt[k]=picture(name,glow) if bucket=='sign' else foliage(name) if bucket=='leaf' else surface(name,glow)
    return _mt[k]
BARK=(.145,.155,.115)      # trunks beside photograph 07: darker, a little green
EARTH=dict(litter=(.45,.45,.45),humus=(.30,.30,.30),soil=(.30,.30,.32),moss=(.62,.62,.62),gravel_court=(.58,.58,.59),gravel_walked=(.60,.60,.62))      # the pictures are stored brighter than the ground is (8 bits); measured beside photograph 07
def earth(layers):
    """forest floor: 'mix:litter+soil+moss'. tint = weights of the first three (r, g, b), a fourth layer gets what is left to 1; the heights of the pictures decide who wins at the border"""
    m=bpy.data.materials.new('mix'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=Net(nt); out=g.n('OutputMaterial'); p=g.n('BsdfPrincipled'); g.L.new(p.outputs[0],out.inputs[0]); uv=g.n('UVMap',uv_map='UVMap').outputs[0]; pos=g.n('NewGeometry').outputs['Position']; W=list(g.sep(g.attr('tint'))); W.append(g.math('SUBTRACT',1.,g.math('ADD',g.math('ADD',W[0],W[1]),W[2]),clamp=True)); mid=g.noise(pos,2.2,5,.62); big=g.noise(pos,.35,3); C=R=N_=H=None; best=None
    for i,l in enumerate(layers):
        q=MAT.get(l,{}); t=q.get('tile',[2,2]); t=t if isinstance(t,list) else [t,t]; mp=g.n('Mapping'); g.put(uv,mp.inputs[0]); mp.inputs[3].default_value=(1/t[0],1/t[1],1); mp.inputs[2].default_value=(0,0,.5*i); co=mp.outputs[0]; co2=None
        if q.get('iso'): m2=g.n('Mapping'); g.put(uv,m2.inputs[0]); m2.inputs[3].default_value=(.81/t[0],.81/t[1],1); m2.inputs[2].default_value=(0,0,.5*i+2.1); m2.inputs[1].default_value=(.37,.61,0); co2=m2.outputs[0]; tw=g.ramp(g.noise(pos,.9,2),.47,.53)      # a second look at the picture, turned, so that nothing repeats
        if q.get('a') and os.path.exists(TEX+'/'+q['a']): c=g.tex(TEX+'/'+q['a'],co).outputs[0]; c=g.mix(tw,c,g.tex(TEX+'/'+q['a'],co2).outputs[0]) if co2 else c; r=g.sep(g.tex(TEX+'/'+q['r'],co,True).outputs[0])[0] if q.get('r') else .9; h=g.sep(g.tex(TEX+'/'+q['h'],co,True).outputs[0])[0] if q.get('h') else mid; n=g.tex(TEX+'/'+q['n'],co,True).outputs[0] if q.get('n') else (.5,.5,1,1)
        else: c=(*FALL.get(l,(.05,.04,.03)),1); r=.9; h=mid; n=(.5,.5,1,1)
        if l in EARTH: c=g.mix(1.,c,EARTH[l],'MULTIPLY')
        v=g.math('ADD',g.math('ADD',g.math('MULTIPLY',W[i],1.6),g.math('MULTIPLY',h,.5)),g.math('MULTIPLY',mid if i!=1 else big,.55))
        if C is None: C,R,N_,best=c,r,n,v
        else: k=g.ramp(g.math('SUBTRACT',v,best),-.07,.07); C=g.mix(k,C,c); R=g.lerp(k,R,r); N_=g.mix(k,N_,n); best=g.math('MAXIMUM',best,v)
    hs=g.n('HueSaturation'); g.put(C,hs.inputs['Color']); g.put(g.ramp(big,.3,.7,.78,1.18,False),hs.inputs['Value']); C=hs.outputs[0]
    if WET['v']>0: d=g.n('HueSaturation'); g.put(C,d.inputs['Color']); d.inputs['Value'].default_value=1-.40*WET['v']; d.inputs['Saturation'].default_value=1+.12*WET['v']; C=d.outputs[0]; R=g.math('MULTIPLY',R,1-.45*WET['v'])
    x=g.n('NormalMap',uv_map='UVMap'); g.put(N_,x.inputs['Color']); g.put(C,p.inputs['Base Color']); g.put(R,p.inputs['Roughness']); p.inputs['Specular IOR Level'].default_value=.12; g.put(x.outputs[0],p.inputs['Normal']); return m
SKY={}      # what rk.sky() was asked for: the haze of far things takes its colour from the same sky
AIR=(1.25e-4,1.6e-4,2.3e-4)      # light lost per metre, red green blue: about 25 km of sight
def distant(kind):
    """things past the edge of the made ground (site/far.py): plain colour from `tint`, and the air in front of it"""
    m=bpy.data.materials.new('far:'+kind); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); g=Net(nt); out=g.n('OutputMaterial'); p=g.n('BsdfDiffuse'); m.cycles.emission_sampling='NONE'; geo=g.n('NewGeometry'); pos=geo.outputs['Position']; col=g.attr('tint')
    f=dict(wood=((.35,.62,1.5),(.06,.7,1.3)),town=((1.1,.85,1.1),(.2,.85,1.12)),roof=((.9,.8,1.15),(.15,.8,1.2)))[kind]
    for (sc,lo,hi) in f: col=g.scale(col,g.ramp(g.noise(pos,sc,3,.6),.3,.7,lo,hi,False))
    if kind=='town':      # rows of windows, 1.8 m by 2.9 m, some covered by shutters
        x,y,_=g.sep(g.n('UVMap',uv_map='UVMap').outputs[0]); a=g.math('DIVIDE',x,1.8); b=g.math('DIVIDE',y,2.9); fx,fy=g.math('FRACT',a),g.math('FRACT',b); cb=g.n('CombineXYZ'); g.put(g.math('FLOOR',a),cb.inputs[0]); g.put(g.math('FLOOR',b),cb.inputs[1]); w=g.n('TexWhiteNoise'); w.noise_dimensions='2D'; g.put(cb.outputs[0],w.inputs['Vector']); r=w.outputs['Value']
        k=g.math('MULTIPLY',g.math('MULTIPLY',g.math('COMPARE',fx,.48,.25),g.math('COMPARE',fy,.55,.22)),g.math('GREATER_THAN',r,.34)); k=g.math('MULTIPLY',k,g.math('GREATER_THAN',y,0.)); col=g.mix(k,col,g.mix(g.math('GREATER_THAN',r,.72),(.035,.04,.045),(.30,.30,.28)))
    d=g.n('CameraData').outputs['View Distance']; T=g.n('CombineXYZ'); [g.put(g.math('EXPONENT',g.math('MULTIPLY',d,-k_)),T.inputs[i]) for i,k_ in enumerate(AIR)]; T=T.outputs[0]
    gr=g.n('VectorMath',operation='MULTIPLY'); g.put(col,gr.inputs[0]); g.put(T,gr.inputs[1]); g.put(gr.outputs[0],p.inputs['Color']); iv=g.n('VectorMath',operation='SUBTRACT'); iv.inputs[0].default_value=(1,1,1); g.put(T,iv.inputs[1])
    if SKY.get('cloud'): h=(SKY['cloud']/683/(7*3.14159/9)/3*1.05,)*3; h=tuple(a*b for a,b in zip(h,SKY.get('tint',(1,1,1))))
    else:      # the sky just above the horizon in the same direction
        i=g.n('VectorMath',operation='SCALE'); g.put(geo.outputs['Incoming'],i.inputs[0]); i.inputs['Scale'].default_value=-1.; fl=g.n('VectorMath',operation='MULTIPLY_ADD'); g.put(i.outputs[0],fl.inputs[0]); fl.inputs[1].default_value=(1,1,0); fl.inputs[2].default_value=(0,0,.03); nn=g.n('VectorMath',operation='NORMALIZE'); g.put(fl.outputs[0],nn.inputs[0])
        k=g.n('TexSky'); k.sky_type='MULTIPLE_SCATTERING'; k.sun_elevation=math.radians(SKY.get('el',30)); k.sun_rotation=math.radians(SKY.get('az',200)); k.sun_disc=False; k.altitude=60; k.air_density=SKY.get('air',1.); [setattr(k,n,SKY.get('dust',1.)) for n in ('aerosol_density','dust_density') if hasattr(k,n)]; g.put(nn.outputs[0],k.inputs[0]); h=g.scale(k.outputs[0],SKY.get('strength',1.))
    e=g.n('Emission'); hz=g.n('VectorMath',operation='MULTIPLY'); g.put(h,hz.inputs[0]); g.put(iv.outputs[0],hz.inputs[1]); g.put(hz.outputs[0],e.inputs[0]); e.inputs[1].default_value=1.; a=g.n('AddShader'); g.L.new(p.outputs[0],a.inputs[0]); g.L.new(e.outputs[0],a.inputs[1]); g.L.new(a.outputs[0],out.inputs[0]); return m
_mat0=material
def material(bucket,name,glow=False):
    k=(bucket,name,glow)
    if name.startswith('far:') and k not in _mt: _mt[k]=distant(name[4:])
    if name.startswith('mix:') and k not in _mt: _mt[k]=earth(name[4:].split('+'))
    return _mat0(bucket,name,glow)
