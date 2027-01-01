"""The three tunnel pictures that stand beside photographs: cameras from match/cams.json (match/place.py)"""
import json,os; J=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/cams.json'))
def cam(n,**k): q=J[n]; W,H=q['size']; return dict(cam=lambda:__import__('numpy').array(q['p']),look=lambda:__import__('numpy').array(q['look']),mm=q['mm'],roll=q['roll'],shift=(0.,q['cy']/W),size=(W,H),dev=dict(),near=12,**k)
SHOT=dict(q_bend=cam('q_bend',light='kumori',wet=0.),q_night=cam('q_night',light='yoi',wet=0.,f=5.6,focus=7.5,sky=dict(el=-9,strength=.004),lamp=dict(gain=3.,color=(1,.66,.34)),floor=dict(dry=0,tint=1.8),gloss=dict(coat=.7,rough=.13)),q_long=cam('q_long',light='kumori',wet=0.,floor=dict(dry=0,tint=2.1,relief=.6)))
