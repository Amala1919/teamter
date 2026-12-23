"""Model over the four-view drawing: python3 compare.py side|front|rear|top  (needs DRAWING)"""
import pickle, sys, numpy as np
from look import overlay
from paths import W as WORK
from views import FY, RY
import scene as S
P, W, K, U = pickle.load(open(WORK+'parts.pkl', 'rb'))[0]; col = lambda t: np.array((S.PAL.get(t) or S.GLA.get(t) or ({'paint': (.93, .24, .07), 'carbon': (.1, .1, .11), 'mesh': (.06, .06, .06), 'light': (1, .95, .8), 'redlens': (.6, .05, .05)}[t],))[0])*200+50
parts = [(m, col(t)) for n, (m, t) in P.items() if n != 'antenna']+[((m if s > 0 else m.mirror()).shift((s*788, y, 355)), col(t)) for m, t in W.values() for s in (1, -1) for y in (FY, RY)]
overlay(parts, 3, 'c', sys.argv[1:] or ('side', 'front', 'rear', 'top'))
