"""Furniture of the first-class entrances round the two grand staircases: settees and easy chairs in blue, palms in raised holders, smokers' stands, carpets under the seats,
large canvases for the half landings. After the description quoted in en.wikipedia.org/wiki/Grand_Staircase_of_the_Titanic; the shapes of holder, stand and carpet are free. Origin on the floor, back towards -x."""
import numpy as np
from meshlib import *
from belongings import picture, rug
from seating import sofa, armchair
PI = np.pi; lin = np.linspace; F = lambda f, *a, **k: (lambda: f(*a, **k))
def frond(m, P, S, r, l0=.27, w0=.0125, k0=.34, n=17):                # one kentia leaf: bare stalk, then leaflets folded along their rib that arch over and hang at the tip
    P = A(P, float); u = lin(0, 1, len(P)); at = lambda k: A([np.interp(k, u, P[:, i]) for i in range(3)]); m.tube(P, [.0065*(1-.78*k) for k in u], 'leaf', 6, caps=False); t = lin(0, 1, 7); wd = A([.30, .82, 1., .96, .78, .45, .04])
    for j in range(n):
        for s in (-1, 1):
            k = min(1., k0+(1-k0)*(j+.5*(s > 0))/(n-1)); f = norm(at(min(1, k+.03))-at(k-.03)); a = .95-.62*(k-k0)/(1-k0)+r.uniform(-.07, .07); d = norm(S*s*np.sin(a)+f*np.cos(a)); ll = l0*(.55+.45*np.sin(PI*min(1, (k-k0)/(1-k0)*.80+.16)))*r.uniform(.92, 1.06); dr = r.uniform(.30, .52)
            C = at(k)+np.outer(t*ll, d)+np.outer(ll*(.10*np.sin(PI*t)-dr*t**2.2), [0, 0, 1.]); e = norm(np.cross(d, [0, 0, 1.])); w = w0*wd*(.8+.5*ll/l0); up = A([0, 0, 1.])
            G = np.stack([C-np.outer(w, e)-np.outer(w*.42, up), C, C+np.outer(w, e)-np.outer(w*.42, up)], 1); m.grid(G, 'leaf', flip=True)
def palm(m, z0, h, R, sd, N=11, soil=.15):
    r = np.random.default_rng(sd)
    for i in range(N):
        a = i*2.39996+r.uniform(-.2, .2); t = (i+.5)/N; d = A([np.cos(a), np.sin(a), 0]); L = R*(.62+.52*t)*r.uniform(.94, 1.08); H = h*(1.06-.50*t)*r.uniform(.95, 1.04); k = lin(0, 1, 17); P = [A([0, 0, z0])+d*(.02+L*q**1.55)+A([0, 0, H*(1.72*q-.98*q**2.3)]) for q in k]
        frond(m, P, A([-d[1], d[0], 0]), r)
    m.lathe([(soil, 0), (soil*.6, .008), (0, .012)], 'coal', (0, 0, z0-.006), 24)
def palm_stand(wood='mahogany', pot='copper', sd=3):                   # holder: three turned legs, lower ring, upper ring that grips the pot; the plant clears the heads of people seated
    m = Mesh(); H = .58
    for i in range(3):
        a = i*2*PI/3+.5; c, s = np.cos(a), np.sin(a); m.tube([(.235*c, .235*s, .012), (.205*c, .205*s, .10), (.168*c, .168*s, .26), (.158*c, .158*s, .42), (.170*c, .170*s, H)], [.013, .017, .013, .016, .014], wood, 12); m.lathe([(0, 0), (.018, .002), (.021, .012), (.014, .022), (0, .024)], 'brass', (.238*c, .238*s, 0), 14); m.lathe([(0, 0), (.020, .004), (.024, .016), (.012, .030), (0, .034)], wood, (.171*c, .171*s, H-.012), 14)
    for z, R, t in ((.155, .176, .010), (H-.045, .167, .013)): m.tube([(R*np.cos(b), R*np.sin(b), z) for b in lin(0, 2*PI, 41)], t, wood, 10, caps=False)
    m.lathe([(0, .150), (.150, .150), (.155, .157), (.150, .164), (0, .164)], wood, n=32)      # the shelf below
    m.lathe([(0, .30), (.088, .30), (.100, .305), (.122, .40), (.146, .52), (.160, .600), (.172, .612), (.174, .626), (.166, .634), (.155, .628), (.146, .585), (0, .580)], pot, n=40); [m.lathe([(r_, z), (r_+.004, z+.006), (r_, z+.012)], pot, n=40) for r_, z in ((.1225, .395), (.1465, .515))]
    palm(m, .590, 1.02, .58, sd); m.col = [(-.18, -.18, 0, .18, .18, .64), (-.07, -.07, .64, .07, .07, 1.25)]; return m
def kentia(h=1.52, R=.74, sd=5, pot='mahogany', N=14):                 # the same palm in a tub on the floor: staves with two brass hoops
    m = Mesh()
    if pot == 'copper': m.lathe([(0, 0), (.120, 0), (.132, .008), (.160, .20), (.186, .285), (.190, .300), (.178, .306), (.168, .292), (.150, .255), (0, .250)], pot, n=40)
    else:
        for i in range(18):
            a0, a1 = i*2*PI/18+.008, (i+1)*2*PI/18-.008; G = [[(q*np.cos(a), q*np.sin(a), z) for a in lin(a0, a1, 5)] for q, z in ((.136, 0), (.140, .004), (.184, .296), (.181, .302), (.166, .302), (.163, .296), (.155, .24))]; m.grid(G, pot, flip=True)
        m.lathe([(.133, .002), (.178, .295)], 'black', n=36)
        for z, q in ((.055, .1487), (.225, .1740)): m.lathe([(q, z), (q+.0035, z+.002), (q+.0065, z+.020), (q+.004, z+.022)], 'brass', n=40)
    palm(m, .262, h-.26, R, sd, N); m.col = [(-.17, -.17, 0, .17, .17, .31), (-.10, -.10, .31, .10, .10, h*.72)]; return m
def ash_stand():                                                       # smoker's companion: weighted foot, turned stem, tray with match holder
    m = Mesh(); m.lathe([(0, 0), (.118, 0), (.122, .006), (.118, .014), (.070, .026), (.034, .034), (.020, .050), (.016, .080), (.024, .098), (.015, .115), (.011, .20), (.012, .36), (.017, .44), (.024, .462), (.014, .480), (.012, .545), (.022, .565), (.020, .575), (0, .575)], 'mahogany', n=36)
    m.lathe([(0, .575), (.060, .575), (.102, .588), (.110, .603), (.106, .608), (.097, .598), (.055, .585), (0, .584)], 'brass', n=44); m.lathe([(0, .584), (.014, .584), (.012, .592), (.012, .640), (.016, .646), (.014, .650), (.0095, .644), (.0095, .600), (0, .600)], 'brass', n=22)
    for i in range(3): a = i*2*PI/3+.3; m.tube([(.096*np.cos(a), .096*np.sin(a), .603), (.103*np.cos(a), .103*np.sin(a), .598), (.114*np.cos(a), .114*np.sin(a), .606)], .006, 'brass', 8)
    r = np.random.default_rng(4)
    for i in range(6): a, q = r.uniform(0, 6.28), r.uniform(0, .005); m.tube([(q*np.cos(a), q*np.sin(a), .606), (1.6*q*np.cos(a), 1.6*q*np.sin(a), .662)], .0011, 'pine', 5); m.add(Mesh().lathe([(0, 0), (.0018, .0015), (.0016, .004), (0, .005)], 'blanket_red', n=7), None, (1.65*q*np.cos(a), 1.65*q*np.sin(a), .660))
    m.tube([(.045, .030, .592), (.082, .060, .597)], .0052, 'hide_tan', 8); m.col = [(-.11, -.11, 0, .11, .11, .62)]; return m
LAND = (2, 5, 17, 4, 19, 3)                                            # pictures of the half landings: wood, still life, castle, ferry, autumn river, river castle
LIB = dict(sofa_blue=(F(sofa, 1.7, 'velvet_blue'), 0, 0, (.85, 1.75), 1), sofa_blue2=(F(sofa, 1.7, 'brocade_blue', 'mahogany', None, .80, 'gilt', .09), 0, 0, (.85, 1.75), 1), armchair_blue=(F(armchair, 'velvet_blue'), 24, .09, (.80, .76), 1), armchair_blue2=(F(armchair, 'brocade_blue', 'mahogany', 'gilt', None, .07), 24, .09, (.80, .76), 1),
    palm_stand=(palm_stand, 0, 0, (.62, .62), 1), palm_stand2=(F(palm_stand, 'oak', 'bronze', 8), 0, 0, (.62, .62), 1), ash_stand=(ash_stand, 2.6, .003, (.25, .25), 1), rug_hall=(F(rug, 3.3, 2.5, 'axm_rose', 'velvet_blue'), 0, 0, (3.3, 2.5), 0), rug_hall2=(F(rug, 3.3, 2.5, 'axm_green', 'velvet_red'), 0, 0, (3.3, 2.5), 0),
    **{f'canvas{i}': (F(picture, k, 1.55, 1.12), 0, 0, (.06, 1.60), 0) for i, k in enumerate(LAND)})
if __name__ == '__main__': __import__('props').write(LIB)
