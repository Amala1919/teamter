"""Paths and the building blocks of Ginza's props (geo.py: rounded boxes, tubes, sign faces) for the mountain course. Import this first."""
import os, sys, json, glob, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); import paths
GP = os.path.join(HERE, '..', '..', 'ginza-circuit', 'props'); sys.path.append(GP)
from core import *; from geo import *
HERE = os.path.dirname(os.path.abspath(__file__))
def tris(m): return sum(m.count().values())
def write(name, g, lod=0, quiet=True):
    """library file; the json of the full version carries size, lamps and collision shapes"""
    n = name+('@%d' % lod if lod else ''); g.save(f'{LIB}/.{n}.npz'); os.replace(f'{LIB}/.{n}.npz', f'{LIB}/{n}.npz')
    if not lod: A = g.arrays(); lo = np.min([B['pos'].min(0) for B in A.values()], 0); hi = np.max([B['pos'].max(0) for B in A.values()], 0); json.dump(dict(lights=g.lights, solid=g.solid, tris=tris(g), lo=lo.round(3).tolist(), hi=hi.round(3).tolist()), open(f'{LIB}/{name}.json', 'w'))
    if not quiet: print(f'{n:26s}', g.count())
    return tris(g)
_CL = []
def inside(p, q):
    """points q in the polygon p (even-odd)"""
    x, y = q[:, :1], q[:, 1:2]; a, b = p, np.roll(p, -1, 0); d = b[:, 1]-a[:, 1]; d = np.where(np.abs(d) < 1e-12, 1e-12, d); return (((a[:, 1] > y) != (b[:, 1] > y)) & (x < (b[:, 0]-a[:, 0])*(y-a[:, 1])/d+a[:, 0])).sum(1) % 2 == 1
def cleared(xy, pad=0.):
    """True where trees and plants are taken away for props (props/clear.json: list of corner lists)"""
    if not _CL: _CL.extend(c for d in ('props', 'structures') if os.path.exists(f := f'{WORK}/{d}/clear.json') for c in json.load(open(f)))
    xy = np.asarray(xy, float); m = np.zeros(len(xy), bool)
    for p in _CL:
        p = np.array(p); c = p.mean(0); m |= inside(c+(p-c)*(1+pad), xy)
    return m
