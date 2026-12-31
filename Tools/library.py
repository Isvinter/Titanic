"""Books and bottles: bound volumes with rounded spines, raised bands and gilt titles, and the kinds of bottles found in bars, cellars and pantries. Helpers only, used by props, details and details6."""
import numpy as np
from meshlib import *
PI = np.pi; BIND = ('book_red', 'book_green', 'book_blue', 'book_tan', 'book_black', 'book_brown'); r_ = np.random.default_rng
def volume(t, h, d, mat, r, gilt=True):                                # standing book: spine to +x (rounded), thickness along y from 0, foot at z = 0
    m = Mesh(); a = np.linspace(-1, 1, 7); b = .14*t+.0015; S = [(b*(1-u*u)**.5 if abs(u) < 1 else 0, t/2+u*t/2) for u in a]; m.grid([[(x, y, z) for x, y in S] for z in (0, h)], mat)
    for z, s in ((h, 1), (0, -1)): T = [[(0, t/2, z), (*S[i+(s < 0)], z), (*S[i+(s > 0)], z)] for i in range(6)]; m.tris(T, mat)
    for y0, y1 in ((0, .0025), (t-.0025, t)): m.box((-d, y0, 0), (.0005, y1, h), mat)
    m.box((-d+.004, .0025, .003), (0, t-.0025, h-.003), 'page')
    band = lambda z, w, e, mt: m.grid([[(x*(1+e/b)+e*.4, t/2+(y-t/2)*(1+e/t), zz) for x, y in S] for zz in (z, z+w)], mt)
    if t > .016:
        n = 4 if h > .19 else 3; Z = [h*(.10+.80*i/n) for i in range(n+1)]; raised = r.random() < .5
        for z in Z:
            if raised: band(z-.0016, .0032, .0016, mat)
            if gilt: band(z+.0024, .0009, .0004, 'gilt'); band(z-.0036, .0009, .0004, 'gilt')
        band(Z[-2]+.004, Z[-1]-Z[-2]-.009, .0003, ('book_red', 'book_black', mat)[r.integers(3)] if gilt else 'paper')
        for k in range(2+int(r.integers(2))): w = r.uniform(.45, .8); zz = Z[-2]+.010+.007*k; zz < Z[-1]-.009 and m.quad((b*.92+.0009, t/2-t*w*.38, zz), (b*.92+.0009, t/2+t*w*.38, zz), (b*.92+.0009, t/2+t*w*.38, zz+.0028), (b*.92+.0009, t/2-t*w*.38, zz+.0028), 'gilt' if gilt else 'black')
    return m
def row(m, y0, y1, z, x=.06, r=None, top=.27):                         # a shelf of books between y0 and y1: sets of equal bindings, odd volumes, gaps with a leaning book, a few lying flat
    y = y0
    while y < y1-.03:
        k = r.random(); mat = BIND[r.integers(6)]
        if k < .45:                                                    # a set
            t, h, d = r.uniform(.022, .042), r.uniform(.17, top-.03), r.uniform(.11, .15); g = volume(t, h, d, mat, r_(int(r.integers(1 << 30))))
            for _ in range(int(r.integers(3, 9))):
                if y+t > y1: break
                m.add(g, None, (x+r.uniform(-.004, .004), y, z)); y += t+.0008
        elif k < .90:                                                  # single volumes
            for _ in range(int(r.integers(2, 6))):
                t, h, d = r.uniform(.014, .050), r.uniform(.15, top-.02), r.uniform(.10, .15)
                if y+t > y1: break
                m.add(volume(t, h, d, BIND[r.integers(6)], r, r.random() < .8), None, (x+r.uniform(-.012, .006), y, z)); y += t+.0008
        elif k < .96 and y1-y > .16:                                   # one leaning against its neighbours
            t, h = r.uniform(.018, .03), r.uniform(.17, .20); a = r.uniform(.12, .24); m.add(volume(t, h, .12, mat, r), rotx(a), (x, y+h*np.sin(a), z)); y += h*np.sin(a)+t*np.cos(a)+.002
        elif y1-y > .30:                                               # a small pile lying down, spines out
            zz = z; w = .20
            for _ in range(int(r.integers(2, 4))): t = r.uniform(.022, .04); m.add(volume(t, w+r.uniform(-.02, .01), .13, BIND[r.integers(6)], r), rotx(-PI/2), (x, y, zz+t)); zz += t+.0006
            y += w+.012
        else: y += .02
    return m
def lying(t, h, d, mat, r): m = Mesh(); m.add(volume(t, h, d, mat, r), rotx(-PI/2)); return m      # foot at y = 0, spine to +x, top at z = 0
KINDS = ('bordeaux', 'champagne', 'whisky', 'gin', 'hock', 'liqueur', 'port', 'beer')
def flask(kind, n=18, label=True):                                     # one bottle, foot at the origin
    m = Mesh(); P, mt, cap, lb = dict(
        bordeaux=([(.0365, .004), (.0375, .012), (.0375, .185), (.034, .205), (.020, .222), (.0142, .236), (.0138, .285), (.0162, .287), (.0162, .297), (.0140, .300)], 'bottle', 'book_red', (.055, .135)),
        champagne=([(.041, .004), (.0435, .014), (.0435, .130), (.040, .165), (.030, .205), (.0200, .245), (.0160, .275), (.0155, .290), (.0185, .292), (.0185, .302), (.0150, .305)], 'bottle', 'gilt', (.045, .110)),
        whisky=([(.037, .004), (.0385, .010), (.0385, .170), (.0365, .188), (.022, .208), (.0145, .220), (.0140, .262), (.0168, .264), (.0168, .280), (.0150, .283)], 'bottle_amber', 'book_black', (.050, .140)),
        gin=([(.034, .004), (.0355, .010), (.0385, .185), (.036, .202), (.020, .214), (.0135, .222), (.0135, .245), (.0170, .247), (.0170, .259), (.0145, .262)], 'bottle_clear', 'book_blue', (.060, .150)),
        hock=([(.034, .004), (.0355, .012), (.0350, .140), (.030, .185), (.022, .235), (.0145, .285), (.0135, .320), (.0158, .322), (.0158, .332), (.0138, .335)], 'bottle_brown', 'book_green', (.045, .115)),
        liqueur=([(.044, .004), (.049, .018), (.050, .070), (.043, .115), (.026, .150), (.0150, .175), (.0140, .225), (.0190, .227), (.0190, .240), (.0150, .243)], 'bottle_yellow', 'book_red', (.030, .085)),
        port=([(.0385, .004), (.0395, .012), (.0400, .165), (.038, .185), (.022, .198), (.0160, .212), (.0175, .240), (.0145, .265), (.0170, .267), (.0170, .279), (.0145, .282)], 'bottle_dark', 'book_black', (.065, .125)),
        beer=([(.031, .004), (.0320, .010), (.0320, .130), (.029, .150), (.018, .175), (.0125, .200), (.0120, .222), (.0150, .224), (.0150, .234), (.0125, .237)], 'bottle_brown', 'cork', (.045, .105)))[kind]
    if kind == 'gin':                                                  # square case bottle, tapering to the foot
        c = lambda R: [(R*np.sign(np.cos(a))*abs(np.cos(a))**.35, R*np.sign(np.sin(a))*abs(np.sin(a))**.35) for a in np.linspace(0, 2*PI, 25)]; o = lambda R: [(R*np.cos(a), R*np.sin(a)) for a in np.linspace(0, 2*PI, 25)]; m.grid([[(x, y, z) for x, y in (c(R*.92) if z < .205 else o(R))] for R, z in P], mt, closed=True); m.box((-.03, -.03, 0), (.03, .03, .004), mt)
    else: m.lathe([(0, .010), (P[0][0]*.8, .001), *P], mt, n=n)
    zt = P[-1][1]; rt = P[-1][0]; k = 4 if kind == 'champagne' else 3; Q = P[-k-(kind == 'champagne'):]; m.lathe([(r+.0006, z) for r, z in Q]+[(rt*.6, zt+.002), (0, zt+.002)], cap, n=n)      # capsule or foil
    if label:
        z0, z1 = lb; R = np.interp([z0, z1], [z for _, z in P], [r for r, _ in P])*(.93 if kind == 'gin' else 1)+.0007; a = np.linspace(-.95, .95, 9); s = 1.0
        if kind == 'gin': x = R[1]*.99; m.quad((x-.003, -.025, z0), (x-.003, .025, z0), (x, .025, z1), (x, -.025, z1), 'paper'); lab = lambda u0, u1, za, zb, mm: m.quad((x+.0004, u0*.024, za), (x+.0004, u1*.024, za), (x+.0004, u1*.024, zb), (x+.0004, u0*.024, zb), mm)
        else: m.grid([[(q*np.cos(t), q*np.sin(t), z) for t in a] for q, z in zip(R, (z0, z1))], 'paper'); lab = lambda u0, u1, za, zb, mm: m.grid([[((np.interp(z, (z0, z1), R)+.0004)*np.cos(t), (np.interp(z, (z0, z1), R)+.0004)*np.sin(t), z) for t in np.linspace(u0*.85, u1*.85, 6)] for z in (za, zb)], mm)
        H = z1-z0; lab(-1, 1, z0+.03*H, z0+.07*H, 'gilt'); lab(-1, 1, z1-.07*H, z1-.03*H, 'gilt'); lab(-.8, .8, z0+.58*H, z0+.74*H, 'book_black'); lab(-.5, .5, z0+.42*H, z0+.47*H, 'book_black'); lab(-.6, .6, z0+.28*H, z0+.32*H, 'book_black'); lab(-.3, .3, z0+.14*H, z0+.19*H, 'book_red')
    return m
def tumbler(kind='tumbler', n=16):
    m = Mesh(); P = dict(tumbler=[(0, .006), (.026, .004), (.030, .008), (.036, .095), (.0345, .095), (.028, .014), (0, .012)], wine=[(0, .001), (.032, .001), (.030, .004), (.006, .010), (.0045, .070), (.016, .080), (.033, .110), (.034, .140), (.030, .158), (.0288, .158), (.032, .138), (.030, .110), (.010, .084), (0, .082)], coupe=[(0, .001), (.034, .001), (.030, .004), (.006, .010), (.0045, .095), (.018, .102), (.046, .120), (.050, .140), (.0488, .140), (.044, .122), (.014, .106), (0, .104)], brandy=[(0, .001), (.030, .001), (.028, .004), (.006, .008), (.005, .035), (.022, .045), (.040, .075), (.040, .100), (.030, .128), (.0288, .128), (.038, .098), (.037, .076), (.018, .050), (0, .046)])[kind]; m.lathe(P, 'crystal', n=n); return m
