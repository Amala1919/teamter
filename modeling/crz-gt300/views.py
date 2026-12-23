"""Drawing px -> mm. Front is -Y, up is +Z, the ground is z=0, y=0 is midway between the axles.

The drawing has no numbers and its four views disagree, so the published figures win:
length 4445, width 1940, wheelbase 2555, tyres 330/40R18. Heights above the fenders are
pressed down, because the side view is drawn about 12 % taller than the front view.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator as PC
WB = 2555.; FY, RY = -WB/2, WB/2
_y = PC([60, 67, 78, 95, 150, 536, 560, 590, 614, 639, 644, 652], [-2270, -2217, -2130, -1990, -1581, 1277.5, 1458, 1760, 1935, 2178, 2227, 2300])
_yi = PC(_y(np.linspace(60, 652, 600)), np.linspace(60, 652, 600))
def _press(h, k, z0): return np.where(h < z0, h, z0+(h-z0)*k)
def side(p): p = np.asarray(p, float); return np.stack([_y(p[..., 0]), _press((655-p[..., 1])*7.406, .754, 700.)], -1)      # -> y,z
def front(p): p = np.asarray(p, float); return np.stack([(352-p[..., 0])*5.389, _press((343-p[..., 1])*5.389, .87, 750.)], -1)  # picture left -> +x here (body is symmetric)
def rear(p): p = np.asarray(p, float); return np.stack([(p[..., 0]-997)*5.543, _press((343.75-p[..., 1])*5.543, .87, 750.)], -1)
def top(p): p = np.asarray(p, float); return np.stack([(563-p[..., 1])*7.99, (p[..., 0]-716)*7.91-2217], -1)              # -> x,y
def _un(z, k, z0): return np.where(z < z0, z, z0+(z-z0)/k)
INV = {'side': lambda q: (_yi(np.clip(q[..., 1], -2270, 2300)), 655-_un(q[..., 2], .754, 700.)/7.406),
       'front': lambda q: (352+q[..., 0]/5.389, 343-_un(q[..., 2], .87, 750.)/5.389),
       'rear': lambda q: (997+q[..., 0]/5.543, 343.75-_un(q[..., 2], .87, 750.)/5.543),
       'top': lambda q: (716+(q[..., 1]+2217)/7.91, 563-q[..., 0]/7.99)}
def pts(s): return np.array([[float(c) for c in t.split(',')] for t in s.replace('*', '').split()])
def smooth(s, n=10, closed=True):
    """'x,y x,y* ...' : Catmull-Rom curve through px points, '*' marks a corner"""
    P = pts(s); C = [t.endswith('*') for t in s.split()]; N = len(P); out = []
    for i in range(N if closed else N-1):
        a, b = P[i], P[(i+1) % N]; p = a if C[i] or (not closed and i == 0) else P[i-1]; q = b if C[(i+1) % N] or (not closed and i == N-2) else P[(i+2) % N]
        if C[i] and C[(i+1) % N]: out.append(a[None]); continue
        t = np.linspace(0, 1, n, endpoint=False)[:, None]; m0 = (b-p)/2 if not C[i] else (b-a); m1 = (q-a)/2 if not C[(i+1) % N] else (b-a)
        out.append((2*t**3-3*t**2+1)*a+(t**3-2*t**2+t)*m0+(-2*t**3+3*t**2)*b+(t**3-t**2)*m1)
    if not closed: out.append(P[-1:])
    return np.concatenate(out)
