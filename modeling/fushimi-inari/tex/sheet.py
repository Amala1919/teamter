"""Looking at the surfaces: sheet.py [names ...] [crop=.3] [tile=3] [out=file]
without options: every surface, whole tile, lit from the upper left. crop = metres shown (from the middle, pixel for pixel). tile = repeated n x n, to find repeats."""
from tx import *
def shade(name,win=None,rep=1,px=420,sun=(-.55,.55,.62),maps=False):
    q=json.load(open(OUT+'/materials.json'))[name]; op=lambda k:Image.open(OUT+'/'+q[k]); a,n,r=op('a'),op('n'),op('r'); R=a.size[0]; w,h=q['tile']; s=max(w,h)
    if win: bx=(R//2-int(win/w*R/2),R//2-int(win/h*R/2)); bx=(max(bx[0],0),max(bx[1],0)); bx=(*bx,R-bx[0],R-bx[1]); a,n,r=a.crop(bx),n.crop(bx),r.crop(bx); w,h=min(win,w),min(win,h)
    k=px/max(w,h)/rep; Z=(max(int(w*k),8),max(int(h*k),8)); f=lambda i:np.asarray(i.resize(Z,Image.BOX if i.size[0]>Z[0] else Image.BICUBIC),f4)/255; c=lin(f(a)); nn=f(n)*2-1; ro=f(r)[...,None]; nn/=np.linalg.norm(nn,axis=2,keepdims=True); L=np.array(sun)/np.linalg.norm(sun); V=np.array([0,0,1.]); Hv=(L+V)/np.linalg.norm(L+V); d=np.clip(nn@L,0,1)[...,None]; al=ro**2; nh=np.clip(nn@Hv,0,1)[...,None]; D=al**2/(np.pi*((nh**2)*(al**2-1)+1)**2); m=q.get('metal',0); sp=D*(.04*(1-m)+c*m)/4; sky=.5+.5*nn[...,1:2]; o=c*(1-m)*(d*1.15/ .8+.34+.16*sky)*.9+sp*d*1.1+m*c*(.25+.5*sky); o=srgb(o); o=np.tile(o,(rep,rep,1)); return Image.fromarray((o*255).clip(0,255).astype('u1'))
def sheet(names,out,px=420,cols=8,**k):
    from PIL import ImageFont; rows=-(-len(names)//cols); S=Image.new('RGB',(cols*(px+6),rows*(px+24)),(40,40,40)); d=ImageDraw.Draw(S)
    for i,n in enumerate(names): im=shade(n,px=px,**k); x,y=i%cols*(px+6),i//cols*(px+24); S.paste(im,(x,y+18)); d.text((x+4,y+3),n,fill=(230,230,230))
    S.save(out,quality=92); print(out,S.size)
if __name__=='__main__':
    o=dict(x.split('=') for x in sys.argv[1:] if '=' in x); J=json.load(open(OUT+'/materials.json')); a=[x for x in sys.argv[1:] if '=' not in x]; names=[n for n in J if not a or any(n==x or (x.endswith('*') and n.startswith(x[:-1])) for x in a)]; sheet(names,o.get('out',OUT+'/contact.jpg'),int(o.get('px',420)),int(o.get('cols',min(8,len(names)))),win=float(o['crop']) if 'crop' in o else None,rep=int(o.get('tile',1)))
