"""Outlines given in millimetres, and small solids that every car needs."""
import numpy as np, shapely
from shapely.geometry import Polygon, Point, box
from shapely.affinity import scale
from mesh import as_poly
def pts(s): return np.array([[float(c) for c in t.split(',')] for t in s.replace('*', '').split()])
def smooth(s, n=8, closed=True):
    """'a,b a,b* ...' : Catmull-Rom curve through the points, '*' marks a corner"""
    P = pts(s); C = [t.endswith('*') for t in s.split()]; N = len(P); out = []
    for i in range(N if closed else N-1):
        a, b = P[i], P[(i+1) % N]; p = a if C[i] or (not closed and i == 0) else P[i-1]; q = b if C[(i+1) % N] or (not closed and i == N-2) else P[(i+2) % N]
        if C[i] and C[(i+1) % N]: out.append(a[None]); continue
        t = np.linspace(0, 1, n, endpoint=False)[:, None]; m0 = (b-p)/2 if not C[i] else (b-a); m1 = (q-a)/2 if not C[(i+1) % N] else (b-a)
        out.append((2*t**3-3*t**2+1)*a+(t**3-2*t**2+t)*m0+(-2*t**3+3*t**2)*b+(t**3-t**2)*m1)
    if not closed: out.append(P[-1:])
    return np.concatenate(out)
def line(s): return smooth(s, closed=False)
def poly(s): return as_poly(smooth(s))
def flipx(q): return scale(as_poly(q), -1, 1, origin=(0, 0))
def both(q): q = as_poly(q); return shapely.MultiPolygon([q, flipx(q)])
def mid(q):
    """outline of the +x half -> one outline over the centre line"""
    return shapely.union_all([as_poly(q), flipx(q)]).buffer(.05)
def rnd(q, r): return as_poly(q).buffer(-r).buffer(2*r).buffer(-r)
def disc(a, b, r, n=10): return Point(a, b).buffer(r, quad_segs=n)
def rrect(w, h, r, n=4):
    a = []
    for cx, cy, s in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 1), (-w/2+r, -h/2+r, 2), (w/2-r, -h/2+r, 3)): t = np.radians(90*s+np.linspace(0, 90, n)); a.append(np.c_[cx+r*np.cos(t), cy+r*np.sin(t)])
    return np.concatenate(a)
def foil(c, th, cam, n=18):
    """wing section, upside down: closed line from the trailing edge round the nose, chord c along the first axis"""
    t = .5*(1-np.cos(np.linspace(0, np.pi, n))); y = 5*th*(.2969*np.sqrt(t)-.126*t-.3516*t**2+.2843*t**3-.1015*t**4)+.004; m = -cam*4*t*(1-t); up = np.c_[t, m+y][::-1]; lo = np.c_[t, m-y][1:]; return np.r_[up, lo]*c
def smoothp(p):
    """round the corners of a path"""
    p = np.array(p, float)
    for _ in range(2 if len(p) > 2 else 0): p = np.r_[p[:1], np.stack([p[:-1]*.8+p[1:]*.2, p[:-1]*.2+p[1:]*.8], 1).reshape(-1, 3)[1:-1], p[-1:]]
    return p
