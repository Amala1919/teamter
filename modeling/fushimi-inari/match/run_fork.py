"""Takes the picture `q_fork` and lays it beside the photograph: run_fork.py <out folder> [spp=] [w=] [thr=] [threads=] [crop=x0,y0,x1,y1 in pixels of the photograph] [tl=] [only=1: without plants] [gb=]"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../render',H+'/..']
k=dict(spp=24.,w=1280.,thr=.05,threads=3.,tl=2048.,gb=4.8,crop=None); out=sys.argv[1]; k.update({a:(tuple(map(float,b.split(','))) if ',' in b else float(b)) for a,b in (x.split('=') for x in sys.argv[2:])})
from seat import seat; seat(k['gb'],'q_fork')
from rk import *; import fork,time; from mats import WET
s=fork.SHOT; w=int(k['w']); h=round(w*853/1280); S=start(int(k['spp']),k['thr'],int(k['threads']),w,h); S.render.use_simplify=True; S.cycles.texture_limit_render=str(int(k['tl'])); t=time.time(); fork.own(s,k); print('built in %.0f s'%(time.time()-t),flush=True)
if k['crop']: x0,y0,x1,y1=k['crop']; R=S.render; R.use_border=R.use_crop_to_border=True; R.border_min_x,R.border_max_x,R.border_min_y,R.border_max_y=x0/1280,x1/1280,1-y1/853,1-y0/853
os.makedirs(out,exist_ok=True); shoot(out+'/q_fork%s.exr'%('_c' if k['crop'] else ''))
