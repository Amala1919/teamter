"""Places where no trees or plants may stand (corners in world x, y; same form as props/clear.json) and good places for loose props -> clear.json, spots.json"""
from iro import *; from tunnel import runs
def sq(s0, s1, d0, d1, step=8.):
    """strip along the course as four-cornered pieces"""
    S = div(s0, s1, step); return [[C.pos(float(a), d, 0)[:2].round(2).tolist() for a, d in ((u, d0), (v, d0), (v, d1), (u, d1))] for u, v in zip(S, S[1:])]
def main():
    P = json.load(open(DIR+'/.keep_station'))+json.load(open(DIR+'/.keep_falls'))
    for r in json.load(open(DIR+'/.keep_town')): P += sq(*r)
    for a, b in runs(C.tunnel > 0): P += sq(a-3, a+5, -6.6, 6.6)+sq(b-5, b+3, -6.6, 6.6)
    for a, b in runs(C.bridge > 0): P += sq(a-2, b+2, -8.6, 8.6)
    P.append([[-1378., 152.], [-1378., 198.], [-1552., 204.], [-1552., 146.]])      # meadow that keeps the lake in view from the gate
    json.dump(P, open(DIR+'/clear.json', 'w')); z = 1273.66; h = np.pi/2             # props look along +x at yaw 0
    S = [('vending_a', 291.2, -8.95+.0, z, -h), ('vending_b', 292.3, -8.95, z, -h), ('bin_pair', 293.6, -9.2, z, -h), ('bench_wood', 305.5, -9.4, z, -h), ('nobori_dango', 283.4, -11.4, z, -h), ('nobori_yuba', 286.2, -11.4, z, -h), ('nobori_soba', 289.0, -11.4, z, -h), ('nobori_coffee', 303., -11.4, z, -h), ('nobori_momiji', 308.4, -11.4, z, -h), ('binocular', 331.9, -8.5, 1273.52, 0.), ('binocular', 331.9, -3.5, 1273.52, 0.), ('r_view_board', 331.6, -12.2, 1273.52, np.pi), ('picnic', 324., -6., 1273.52, 0.), ('picnic', 318., -4.5, 1273.52, .2), ('bench_wood', 327., -1., 1273.52, -h)]
    S = [[a, *[round(float(x), 3) for x in v]] for a, *v in S]+json.load(open(DIR+'/.keep_spots')); json.dump(S, open(DIR+'/spots.json', 'w')); print('clear', len(P), 'spots', len(S))
main() if __name__ == '__main__' else None
