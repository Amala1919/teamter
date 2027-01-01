"""The plan: lines, levels and stairs, read from the 1 m heights, the building outlines and the aerial photo. One place for every position."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fi import *
AX=math.radians(4.2); O=A(-1.5,-1.3); E_=A(math.cos(AX),math.sin(AX)); N_=A(-math.sin(AX),math.cos(AX))      # axis of the shrine: from the gate towards the main hall (local u = forwards/east, v = left/north)
def hall(u,v=0.): return O+E_*u+N_*v
def uv(xy): r=np.atleast_2d(xy)[:,:2]-O; return r@E_,r@N_
YAW=AX-math.pi/2      # things made with their front towards -y and placed with this turn look west, down the approach
# ---- lines people walk (x, y). `sando` the approach, `hill` from the court behind the halls to the fork, `left`/`right` the two tunnels, `square` past the inner hall
SANDO=Line([(-160,-11.9),(-139,-9.6),(-100,-6.7),(-60,-4.6),(-31.7,-2.9),(-15.02,-2.29)])
HILL=Line([(66,33.0),(73,33.2),(84,33.3),(88,33.3),(92,33.4),(96.5,31.6),(99.6,27),(101.2,22.8),(104,21.6),(115,21.6),(118.4,18.5),(119.4,11),(121.3,5),(125,2.4),(136.5,2.6),(150.2,1.4),(156.6,-.4),(166.7,-4.6),(177,-9),(187.2,-12.9),(191.8,-14.3),(194.141,-16.203),(196.665,-17.736)])      # the end as photograph 07 shows it (match/p07_world.py)
BENDS=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/bends.json'))      # surveyed lines with the two sharp bends measured from photographs (match/ways.py)
RIGHT=Line(BENDS['RIGHT'],.1)
LEFT=Line(BENDS['LEFT'],.1); LEFT0=Line(BENDS['LEFT'],.1)      # LEFT0: the surveyed left row; forest and the free rhythm of the torii keep to it
if 'COURSE33' in BENDS:      # the bend of photograph 33 (match/night_course.py) laid into LEFT between s 16 and 44, with the same s; everything outside stays as surveyed
    _c=BENDS['COURSE33']; _q=np.array(_c['points']); _s=np.linspace(*_c['span'],len(_q)); _i=(LEFT.t>=_s[0])&(LEFT.t<=_s[-1]); LEFT.p[_i]=np.stack([np.interp(LEFT.t[_i],_s,_q[:,k]) for k in (0,1)],-1); _d=unit(np.gradient(LEFT.p,axis=0)); LEFT.dir[_i]=_d[_i]; LEFT.n[_i]=np.c_[-_d[_i,1],_d[_i,0]]
END=Line([(249.5,-70.7),(254,-70.4),(262,-69.8)])
# ---- level ground: polygon (x, y) and height, or (height at the first corner edge, height at the far edge, direction)
def rect(u0,u1,v0,v1): return [tuple(hall(u,v)) for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))]
FLAT=dict(
 basin=dict(poly=rect(-13.6,-9.1,5.0,15.6),z=37.62),
 podium=dict(poly=rect(-7.0,6.6,-17,13.5),z=39.86),
 court=dict(poly=rect(6.6,33.2,-26,29),z=(40.02,40.46)),
 upper=dict(poly=rect(36.0,76.5,-22,31.5),z=42.34),
 terrace=dict(poly=[(92.2,29.8),(104,29.8),(104,51),(83.5,49),(83.5,38.5),(92.2,37.6)],z=46.95),
 square=dict(poly=[(250.2,-60.5),(276,-60.5),(276,-88),(259,-88),(258,-78.5),(250.2,-76.3)],z=60.0))
# ---- stairs: foot line (two points, left to right seen going up), run direction, steps, tread, heights
STAIRS=dict(
 gate=dict(foot=(tuple(hall(-13.51,4.6)),tuple(hall(-13.51,-4.35))),n=13,tread=.50,z0=37.567,z1=39.80),      # measured on photographs; the stones are made by approach/front.py
 inner=dict(foot=(tuple(hall(32.9,5.2)),tuple(hall(32.9,-5.2))),n=11,tread=.33,z0=40.46,z1=42.34),
 back1=dict(foot=((72.4,36.6),(72.4,30.0)),n=18,tread=.64,z0=42.50,z1=45.35),
 back2=dict(foot=((88.0,36.6),(88.0,30.0)),n=10,tread=.42,z0=45.45,z1=46.95),
 hill=dict(foot=((102.6,24.2),(102.6,19.2)),n=23,tread=.53,z0=47.95,z1=51.55))
WATER=dict(at=hall(-12.44,10.8),yaw=YAW,z=37.3,eaves=(7.9,6.7))      # the basin house left of the stairs
PAVED=[rect(-36,-5,-16.9,-12),rect(-26,-14.3,12,19.5)]      # sett areas beside the approach, laid by approach/
# ---- halls: middle of the plan (local u, v from the axis), turn, height of the ground they stand on, size over the eaves (across the front, front to back)
HALLS=dict(
 gate=dict(at=hall(0,0),yaw=YAW,z=39.86,eaves=(16.6,12.2)),
 outer=dict(at=hall(19.2,.1),yaw=YAW,z=40.20,eaves=(17.4,12.5)),
 inner=dict(at=hall(51.1,.1),yaw=YAW,z=42.34,eaves=(22.8,13.)),
 main=dict(at=hall(64.8,.3),yaw=YAW,z=42.34,eaves=(17.0,14.1)),
 kagura=dict(at=hall(43.5,-25.8),yaw=math.pi+YAW+math.pi/2,z=42.34,eaves=(13.2,10.8)),
 gon=dict(at=hall(76.8,16.6),yaw=YAW,z=42.34,eaves=(12.6,11.)),
 okusha=dict(at=A(260.4,-72.6),yaw=math.radians(6)-math.pi/2,z=60.0,eaves=(10.,8.1)))      # west front, towards the end of the tunnels
def at(h): d=HALLS[h]; return place((*d['at'],d['z']),d['yaw'])
