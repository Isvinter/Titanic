"""Third set of fittings: stokehold instruments, tools, luggage heaps, laundry and pantry gear, show pieces. Conventions and LIB as in props.py."""
import json, pathlib
import numpy as np
import labels as LB
from meshlib import *
from props import rb, cushion, PI
from details import Mesh, slab, gear
ROOT = pathlib.Path(__file__).resolve().parent.parent; q_ = np.random.default_rng; X_ = roty(PI/2)                       # X_ turns a lathe axis towards +x
def ring(m, c, r, t, mat, n=33, ax='x'): a = np.linspace(0, 2*PI, n)[:-1]; m.tube([(c[0], c[1]+r*np.cos(v), c[2]+r*np.sin(v)) if ax == 'x' else (c[0]+r*np.cos(v), c[1]+r*np.sin(v), c[2]) if ax == 'z' else (c[0]+r*np.cos(v), c[1], c[2]+r*np.sin(v)) for v in a], t, mat, 8, closed=True)
def dial(m, c, r, mat='china', ticks=12, hand=.7, a0=-PI*.75, a1=PI*.75, hands=('black',)):                               # face towards +x
    g = Mesh(); g.lathe([(0, .004), (r*.93, .004), (r*.93, .012), (r, .016), (r*1.09, .010), (r*1.12, 0)], 'brass', n=32); m.add(g, X_, c); m.disc((c[0]+.0055, c[1], c[2]), r*.93, mat, 32, 1, 0)
    for v in np.linspace(a0, a1, ticks): s, k = np.sin(v), np.cos(v); m.tube([(c[0]+.007, c[1]+s*r*.74, c[2]+k*r*.74), (c[0]+.007, c[1]+s*r*.88, c[2]+k*r*.88)], r*.022, 'black', 4)
    for i, h in enumerate(hands): v = a0+(a1-a0)*(hand if i == 0 else .35); s, k = np.sin(v), np.cos(v); m.tube([(c[0]+.012, c[1]-s*r*.18, c[2]-k*r*.18), (c[0]+.012, c[1]+s*r*.72, c[2]+k*r*.72)], [r*.045, r*.012], h, 6)
    m.lathe([(0, 0), (r*.08, 0), (r*.07, .012), (0, .015)], 'brass', (0, 0, 0), 12) if 0 else m.cyl((c[0]+.006, c[1], c[2]), (c[0]+.018, c[1], c[2]), r*.07, 'brass', 12)
def bell(m, c, r): g = Mesh(); g.lathe([(r, 0), (r*.96, r*.15), (r*.75, r*.42), (r*.35, r*.58), (0, r*.62)], 'brass', n=24); m.add(g, X_, c); m.cyl((c[0]+r*.6, c[1], c[2]), (c[0]+r*.72, c[1], c[2]), r*.12, 'steel', 10)
def kilroy():                                                          # Kilroy's stoking indicator: number of the furnace to be fired, gong on top
    m = Mesh(); rb(m, (0, -.19, -.20), (.15, .19, .20), 'iron', .02); dial(m, (.151, 0, .0), .145, ticks=9, hand=.55, hands=('paint_red',)); bell(m, (.05, 0, .30), .085); m.tube([(.05, 0, .20), (.05, 0, .30)], .012, 'brass', 8); m.tube([(.06, .12, .2), (.06, .12, 1.4)], .014, 'steel', 8); [m.cyl((.15, y, z), (.158, y, z), .012, 'brass', 8) for y in (-.165, .165) for z in (-.175, .175)]; rb(m, (.15, -.10, -.19), (.156, .10, -.155), 'brass', .002); return m
def telegraph_wall():                                                  # boiler-room telegraph: order dial with reply pointer and gong
    m = Mesh(); g = Mesh(); g.lathe([(0, 0), (.24, 0), (.25, .02), (.25, .10), (.23, .13), (0, .13)], 'brass', n=36); m.add(g, X_, (0, 0, 0)); m.disc((.1315, 0, 0), .215, 'china', 36, 1, 0)
    for k, v in enumerate(np.linspace(-PI*.8, PI*.8, 9)): s, c = np.sin(v), np.cos(v); m.tube([(.134, s*.05, c*.05), (.134, s*.21, c*.21)], .0022, 'black', 4); u = v+PI*.1; k < 8 and m.box((.133, np.sin(u)*.155-.030, np.cos(u)*.155-.006), (.135, np.sin(u)*.155+.030, np.cos(u)*.155+.006), 'black' if k not in (3, 4) else 'paint_red')
    for v, mt, l in ((-.7, 'black', .17), (-.62, 'paint_red', .12)): m.tube([(.142, -np.sin(v)*.05, -np.cos(v)*.05), (.142, np.sin(v)*l, np.cos(v)*l)], [.010, .003], mt, 6)
    m.cyl((.13, 0, 0), (.155, 0, 0), .018, 'brass', 14); ring(m, (.135, 0, 0), .228, .010, 'brass'); bell(m, (.06, .30, .16), .075); m.tube([(.05, .30, .16), (.05, .2, .1)], .010, 'brass', 8); m.tube([(.05, 0, .25), (.05, 0, 1.6)], .016, 'steel', 8); return m
def ash_ejector(h=4.4):                                                # See's ash ejector: hopper, water jet and the pipe up to the ship's side
    m = Mesh(); slab(m, [(-.05, -.34, .92), (.62, -.34, .92), (.62, .34, .92), (-.05, .34, .92)], [(.12, -.13, .34), (.42, -.13, .34), (.42, .13, .34), (.12, .13, .34)], 'steel_dark'); rb(m, (-.08, -.37, .90), (.65, .37, .95), 'iron', .01); [m.box((x-.012, -.33, .945), (x+.012, .33, .96), 'steel') for x in np.arange(.02, .6, .075)]
    m.cyl((.27, -.30, .24), (.27, .36, .24), .11, 'steel_dark', 20); [m.cyl((.27, y, .24), (.27, y+.025, .24), .155, 'iron', 20) for y in (-.32, .10, .34)]; [m.box((x-.03, y-.03, 0), (x+.03, y+.03, .92), 'steel_dark') for x in (-.02, .58) for y in (-.31, .31)]
    m.tube([(.27, -.30, .24), (.27, -.42, .25), (.20, -.46, .40), (.10, -.46, .60), (.08, -.46, 1.2), (.08, -.46, h)], .085, 'steel_dark', 16); [m.cyl((.08, -.46, z), (.08, -.46, z+.03), .13, 'iron', 18) for z in np.arange(1.3, h, 1.0)]; m.tube([(.27, .36, .24), (.27, .47, .24), (.27, .50, .30), (.27, .50, .95)], .035, 'copper', 12); m.cyl((.27, .50, .95), (.27, .50, 1.02), .05, 'bronze', 12); ring(m, (.27, .50, 1.06), .09, .010, 'paint_red', ax='z'); m.tube([(.18, .5, 1.06), (.36, .5, 1.06)], .007, 'paint_red', 5); return m
def spanner(m, y, z, l, mat='steel'):                                  # hangs head up
    w = l*.12; m.box((.03, y-w*.32, z-l), (.045, y+w*.32, z-w), mat)
    for zz, k in ((z, 1.), (z-l, -.85)): a = np.linspace(.62, 2*PI-.62, 13); r = w*1.05*abs(k); m.quads([q for a0, a1 in zip(a, a[1:]) for q in ([(.05, y+r*np.sin(a0), zz+np.sign(k)*r*np.cos(a0)), (.05, y+r*.55*np.sin(a0), zz+np.sign(k)*r*.55*np.cos(a0)), (.05, y+r*.55*np.sin(a1), zz+np.sign(k)*r*.55*np.cos(a1)), (.05, y+r*np.sin(a1), zz+np.sign(k)*r*np.cos(a1))][::e] for e in (1, -1))], mat); m.tube([(.04, y+r*.8*np.sin(v), zz+np.sign(k)*r*.8*np.cos(v)) for v in a], r*.22, mat, 6)
def tool_board():                                                      # the great spanners of the engine room, hammers and hooks in order of size
    m = Mesh(); rb(m, (0, -.85, 0), (.025, .85, 1.15), 'pine', .006); [rb(m, (.025, -.85, z), (.045, .85, z+.05), 'oak', .004) for z in (.98, .42)]; [spanner(m, y, 1.02-.0*i, l) for i, (y, l) in enumerate(zip((-.72, -.52, -.34, -.18, -.04, .08), (.95, .82, .70, .58, .46, .36)))]
    for y, k in ((.28, 1.), (.46, .8), (.62, .62)): m.cyl((.055, y, .40), (.055, y, 1.0), .016*k+.004, 'oak', 10); m.cyl((.055, y-.085*k, 1.0), (.055, y+.085*k, 1.0), .038*k, 'steel_dark', 12)
    for i in range(6): y = -.75+.17*i; m.tube([(.04, y, .36), (.06, y, .34), (.075, y, .24), (.06, y+.03, .16), (.045, y+.05, .20)], .011, 'steel', 8)
    m.tube([(.05, .78+.0*k, 1.0-.09*k) for k in range(2)], .01, 'iron', 6); ring(m, (.05, .76, .72), .17, .018, 'rope'); ring(m, (.065, .76, .71), .15, .018, 'rope'); return m
def wall_fan():                                                        # electric bulkhead fan
    m = Mesh(); g = Mesh(); g.lathe([(0, 0), (.075, 0), (.08, .02), (.03, .05), (.025, .07), (0, .07)], 'brass', n=20); m.add(g, X_, (0, 0, 0)); m.tube([(.05, 0, 0), (.10, 0, .02), (.12, 0, .08)], .014, 'brass', 8); m.cyl((.05, 0, .12), (.19, 0, .12), .055, 'black', 20); m.cyl((.19, 0, .12), (.23, 0, .12), .025, 'brass', 14)
    for k in range(4):
        a = k*PI/2+.3; G = []
        for r in np.linspace(.03, .155, 6): w = .035+.05*np.sin((r-.03)/.125*2.4); G.append([(.215+t*.028, r*np.cos(a+t*w/r*.9), .12+r*np.sin(a+t*w/r*.9)) for t in np.linspace(-1, 1, 5)])
        m.grid(G, 'brass'); m.grid(G, 'brass', flip=True)
    for r, x in ((.175, .17), (.178, .215), (.14, .255), (.06, .27)): ring(m, (x, 0, .12), r, .004, 'brass', 29)
    for k in range(12): a = k*PI/6; m.tube([(x, r*np.cos(a), .12+r*np.sin(a)) for x, r in ((.10, .055), (.17, .175), (.215, .178), (.255, .14), (.272, .05))], .0028, 'brass', 4, caps=False)
    return m
def bostwick(w=.62, h=2.0, n=7):                                       # collapsible lattice gate, drawn back to the wall
    m = Mesh(); Y = np.linspace(-w/2+.03, w/2-.03, n); [m.box((.03, y-.010, .04), (.055, y+.010, h-.04), 'steel_dark') for y in Y]; [rb(m, (.02, -w/2-.03, z), (.07, w/2+.03, z+.035), 'steel_dark', .004) for z in (0, h-.035)]
    for z in np.arange(.16, h-.42, .30):
        for y0, y1 in zip(Y, Y[1:]): m.tube([(.060, y0, z), (.060, y1, z+.26)], .006, 'steel', 5); m.tube([(.066, y0, z+.26), (.066, y1, z)], .006, 'steel', 5)
    m.box((.055, -w/2+.0, h*.46), (.085, -w/2+.07, h*.46+.16), 'brass'); m.tube([(.085, -w/2+.03, h*.5), (.115, -w/2+.03, h*.5), (.115, -w/2+.03, h*.5+.09), (.085, -w/2+.03, h*.5+.09)], .007, 'brass', 6); return m
def tie(m, lo, hi, mat='rope', t=.006): a, b = A(lo), A(hi); c = (a+b)/2; m.box((a[0]-t, c[1]-t*1.5, a[2]), (b[0]+t, c[1]+t*1.5, b[2]+t), mat); m.box((c[0]-t*1.5, a[1]-t, a[2]), (c[0]+t*1.5, b[1]+t, b[2]+t), mat)
def case(m, c, s, kind, q, yaw=0):                                     # one piece of luggage, c = centre of the underside
    g = Mesh(); x, y, z = A(s)/2*[1, 1, 2]; mt = {'trunk': ('leather_brown', 'hide_tan', 'hide_dark')[int(abs(c[1])*17+c[2]*9) % 3], 'box': 'pine', 'case': ('hide_tan', 'kraft', 'hide_dark')[q.integers(3)], 'hamper': 'wicker', 'bundle': ('blanket', 'blanket_red', 'wool_green', 'canvas')[q.integers(4)]}[kind]
    if kind == 'bundle': cushion(g, (-x, -y, 0), (x, y, z), mt, .05, 10); tie(g, (-x, -y, 0), (x, y, z))
    else:
        rb(g, (-x, -y, 0), (x, y, z), mt, .018)
        if kind == 'trunk': [rb(g, (-x-.008, v-.022, -.0), (x+.008, v+.022, z+.008), 'oak', .004) for v in (-y*.62, y*.62)]; [g.box((-x-.006, -y-.006, zz), (x+.006, y+.006, zz+.03), 'iron') for zz in (.02, z*.7)]; g.box((x, -.04, z*.62), (x+.014, .04, z*.8), 'brass')
        elif kind == 'box': tie(g, (-x, -y, 0), (x, y, z)); g.box((x, -y*.5, z*.3), (x+.002, y*.45, z*.65), 'paper')
        elif kind == 'case': [g.box((x-.03, sg*(y-.03)-.032, -.002), (x+.004, sg*(y-.03)+.032, z+.003), 'leather_brown') for sg in (-1, 1)]; g.tube([(x, -.06, z*.55), (x+.03, -.05, z*.60), (x+.03, .05, z*.60), (x, .06, z*.55)], .008, 'black', 6); [g.box((x, sg*y*.5-.02, z*.45), (x+.008, sg*y*.5+.02, z*.6), 'brass') for sg in (-1, 1)]; q.random() < .7 and g.box((x*.1, y*.1, z), (x*.7, y*.55, z+.0015), ('paper', 'paint_red', 'enamel_blue')[q.integers(3)])
        else: [g.box((-x-.004, v-.018, 0), (x+.004, v+.018, z+.004), 'leather_brown') for v in (-y*.55, y*.55)]
    if kind in ('trunk', 'box', 'case') and y > .2: L = [('wanted', 'notwanted', 'cabin', 'hotel1', 'hotel2', 'hotel3', 'initials1', 'initials2')[k] for k in q.permutation(8)[:3]]; [LB.stick(g, (x+(.001 if kind != 'case' else .0045), v, z*e), (1, 0, 0), min(.17, z*.5), n, t) for n, v, e, t in ((L[0], y*.33, .38, .06), (L[1], -y*.36, .45, -.09))]; LB.stick(g, (x*.1, -y*.1, z+(.009 if kind == 'trunk' else .002)), (0, 0, 1), .16, L[2], .2)
    m.add(g, rotz(yaw), c)
def luggage_pile(sd=1, d=1.12, w=2.1):                                  # heap built up in layers against a wall
    m = Mesh(); q = q_(sd); y = -w/2; H = []
    while y < w/2-.45:
        l = q.uniform(.75, 1.1); l = min(l, w/2-y); k = ('trunk', 'box', 'hamper')[q.integers(3)]; h = q.uniform(.42, .58); case(m, (-d/2+.32, y+l/2, 0), (.58, l-.05, h), k, q, q.uniform(-.03, .03)); H.append((y+l/2, l, h)); y += l
    for yc, l, h in H:
        h2 = q.uniform(.22, .40); case(m, (-d/2+.31, yc, h+.01), (.46, l*.82, h2), ('case', 'trunk', 'hamper', 'case')[q.integers(4)], q, q.uniform(-.12, .12)); q.random() < .75 and case(m, (-d/2+.31, yc+q.uniform(-.1, .1), h+h2+.02), (.40, l*.62, .20), ('case', 'bundle')[q.integers(2)], q, q.uniform(-.3, .3))
    y = -w/2+.05
    while y < w/2-.35: l = min(q.uniform(.45, .75), w/2-y); k = ('bundle', 'case', 'bundle', 'box')[q.integers(4)]; case(m, (d/2-.36, y+l/2, 0), (.42, l-.06, q.uniform(.24, .38)), k, q, q.uniform(-.15, .15)); y += l+q.uniform(0, .15)
    m.col = [(-d/2, -w/2, 0, -d/2+.62, w/2, .85), (-d/2+.6, -w/2, 0, d/2-.1, w/2, .30)]; return m
def bundle(): m = Mesh(); case(m, (0, 0, 0), (.42, .60, .34), 'bundle', q_(4)); return m
def water_cask():                                                      # drinking water: cask on a trestle, tap, tin mugs on hooks
    m = Mesh(); g = Mesh(); z = np.linspace(-.36, .36, 13); g.lathe([(0, -.35), (.20, -.35)]+[(.215+.055*(1-(v/.36)**2), v) for v in z]+[(.20, .35), (0, .35)], 'oak', n=26); [g.lathe([(.217+.055*(1-(v/.36)**2)+e*.004, v+dz) for dz, e in ((-.02, 0), (-.018, 1), (.018, 1), (.02, 0))], 'iron', n=26) for v in (-.31, -.14, .14, .31)]; m.add(g, X_, (0, 0, .98))
    for x in (-.22, .22): [m.box((x-.03, y-.03, 0), (x+.03, y+.03, .78), 'pine') for y in (-.24, .24)]; slab(m, [(x-.035, -.30, .84), (x+.035, -.30, .84), (x+.035, .30, .84), (x-.035, .30, .84)], [(x-.035, -.27, .72), (x+.035, -.27, .72), (x+.035, .27, .72), (x-.035, .27, .72)], 'pine')
    [m.box((-.25, y-.02, .2), (.25, y+.02, .27), 'pine') for y in (-.24, .24)]; m.tube([(.35, 0, .84), (.44, 0, .84), (.46, 0, .80)], .014, 'brass', 10); m.box((.40, -.03, .855), (.415, .03, .87), 'brass')
    for y in (-.17, .17): m.lathe([(0, 0), (.036, 0), (.038, .08), (.035, .08), (.033, .006), (0, .006)], 'steel', (.37, y, .60), 16); m.tube([(.37, y+.037, .665), (.37, y+.065, .65), (.37, y+.037, .615)], .004, 'steel', 5)
    m.lathe([(0, 0), (.12, 0), (.15, .20), (.146, .20), (.116, .01), (0, .01)], 'galvan', (.42, 0, .0), 22); return m
def mop():                                                             # bucket with wringer, mop leaning in it
    m = Mesh(); m.lathe([(0, 0), (.13, 0), (.165, .28), (.172, .285), (.16, .285), (.125, .012), (0, .012)], 'galvan', n=26); m.lathe([(0, .19), (.146, .19)], 'black', n=20); [m.lathe([(.134+.037*z/.28, z), (.139+.037*z/.28, z+.008), (.136+.037*z/.28, z+.016)], 'galvan', n=26) for z in (.06, .2)]; m.tube([(0, -.17, .27), (.02, -.15, .40), (.05, 0, .47), (.02, .15, .40), (0, .17, .27)], .005, 'steel', 6)
    m.tube([(.03, .02, .10), (-.13, -.05, 1.38)], .012, 'pine', 10); r = q_(3); [m.tube([(.03, .02, .26), (.03+.05*np.cos(a), .02+.05*np.sin(a), .22), (.03+(.09+.02*r.random())*np.cos(a), .02+(.09+.02*r.random())*np.sin(a), .19)], .007, 'linen', 5) for a in np.linspace(0, 2*PI, 18)]; return m
def mangle():                                                          # box mangle of the linen room: cast frame, wooden rollers, big wheel
    m = Mesh()
    for y in (-.48, .48): slab(m, [(-.20, y-.02, 1.42), (.20, y-.02, 1.42), (.20, y+.02, 1.42), (-.20, y+.02, 1.42)], [(-.13, y-.02, .55), (.13, y-.02, .55), (.13, y+.02, .55), (-.13, y+.02, .55)], 'enamel_green'); m.tube([(-.34, y, .02), (-.20, y, .30), (-.10, y, .56)], .03, 'enamel_green', 10); m.tube([(.34, y, .02), (.20, y, .30), (.10, y, .56)], .03, 'enamel_green', 10); rb(m, (-.40, y-.04, 0), (.40, y+.04, .03), 'enamel_green', .008)
    [m.cyl((0, -.46, z), (0, .46, z), r, 'oak', 26) for z, r in ((.80, .095), (1.0, .095), (1.185, .08))]; [m.cyl((0, -.60, z), (0, .60, z), .02, 'steel', 12) for z in (.80, 1.0)]; [rb(m, (x0, -.45, .885), (x1, .45, .91), 'pine', .006) for x0, x1 in ((-.52, -.11), (.11, .52))]; cushion(m, (.18, -.30, .91), (.46, .28, .98), 'linen')
    g = Mesh(); gear(g, (0, 0, 0), .16, .03, 30, 'steel'); m.add(g, rotx(PI/2), (0, .56, .80)); g = Mesh(); gear(g, (0, 0, 0), .07, .03, 14, 'steel'); m.add(g, rotx(PI/2), (0, .56, 1.03)); ring(m, (0, .66, .80), .36, .018, 'enamel_green', ax='y'); [m.tube([(0, .66, .80), (.36*np.cos(a), .66, .80+.36*np.sin(a))], .011, 'enamel_green', 6) for a in np.linspace(0, 2*PI, 7)[:-1]]; m.cyl((.33, .66, .80), (.33, .80, .80), .018, 'oak', 10); m.cyl((0, .55, .80), (0, .68, .80), .03, 'steel', 12)
    m.tube([(0, -.4, 1.40), (0, -.2, 1.47), (0, .2, 1.47), (0, .4, 1.40)], .015, 'steel', 8); m.cyl((0, 0, 1.38), (0, 0, 1.62), .02, 'steel', 12); ring(m, (0, 0, 1.62), .11, .011, 'paint_red', ax='z'); m.tube([(-.11, 0, 1.62), (.11, 0, 1.62)], .008, 'paint_red', 6); return m
def flatiron(m, c, yaw=0): g = Mesh(); P = [(-.075, -.045), (.03, -.045), (.095, 0), (.03, .045), (-.075, .045)]; [slab(g, [(*P[i], .045) for i in k], [(*P[i], 0) for i in k], 'steel_dark') for k in ((0, 1, 3, 4), (1, 2, 2, 3))]; g.tube([(-.05, 0, .045), (-.05, 0, .11), (.045, 0, .11), (.045, 0, .045)], .007, 'steel', 6); g.cyl((-.04, 0, .11), (.035, 0, .11), .014, 'oak', 10); m.add(g, rotz(yaw), c)
def iron_table():
    m = Mesh(); rb(m, (-.42, -.95, .82), (.42, .95, .86), 'pine', .01); cushion(m, (-.40, -.92, .855), (.40, .92, .885), 'blanket', .008, 10); slab(m, [(-.38, -.55, .894), (.36, -.55, .894), (.36, .60, .894), (-.38, .60, .894)], [(-.38, -.55, .884), (.36, -.55, .884), (.36, .60, .884), (-.38, .60, .884)], 'linen'); [rb(m, (x-.03, y-.03, 0), (x+.03, y+.03, .82), 'pine', .006) for x in (-.36, .36) for y in (-.85, .85)]; rb(m, (-.38, -.87, .22), (.38, .87, .25), 'pine', .006)
    flatiron(m, (.1, .35, .897), .5); flatiron(m, (-.2, -.72, .89), 2.2); flatiron(m, (.12, -.74, .89), 1.2); [cushion(m, (-.30, y, .25+.06*k), (.28, y+.42, .31+.06*k), 'linen', .012) for y in (-.75, -.2, .32) for k in range(3)]; return m
def dresser():                                                         # crockery cupboard with fiddled shelves
    m = Mesh(); rb(m, (-.24, -.80, 0), (.24, .80, .88), 'panel_white', .01); rb(m, (-.25, -.83, .88), (.28, .83, .925), 'teak', .01); [(rb(m, (.24, y-.24, .10), (.255, y+.24, .60), 'trim_white', .01), m.lathe([(0, 0), (.012, 0), (.014, .012), (0, .022)], 'brass', (0, 0, 0), 10) if 0 else m.cyl((.255, y+.19, .36), (.28, y+.19, .36), .012, 'brass', 10)) for y in (-.53, 0, .53)]; [(rb(m, (.24, y-.24, .65), (.255, y+.24, .83), 'trim_white', .008), m.tube([(.255, y-.05, .74), (.28, y-.04, .735), (.28, y+.04, .735), (.255, y+.05, .74)], .005, 'brass', 6)) for y in (-.53, 0, .53)]
    [rb(m, (-.24, y-.018, .92), (.02, y+.018, 2.0), 'panel_white', .004) for y in (-.79, .79)]; m.box((-.245, -.80, .92), (-.232, .80, 2.0), 'panel_white'); rb(m, (-.25, -.84, 2.0), (.06, .84, 2.06), 'trim_white', .01); r = q_(6)
    for z in (1.18, 1.46, 1.74):
        rb(m, (-.24, -.78, z), (.02, .78, z+.02), 'panel_white', .003); m.box((.012, -.78, z+.055), (.022, .78, z+.07), 'teak')
        if z < 1.7:                                                    # plates on edge
            for y in np.arange(-.70, .20, .045): g = Mesh(); g.lathe([(0, 0), (.055, 0), (.105, .012), (.104, .016), (.055, .005), (0, .005)], 'china', n=16); m.add(g, rotx(PI/2-.10), (-.10, y, z+.125))
            for y in np.arange(.30, .74, .105): [m.lathe([(0, 0), (.022, 0), (.028, .012), (.042, .062), (.039, .062), (.024, .012), (0, .010)], 'china', (x, y, z+.02+.0*r.random()), 16) for x in (-.16, -.05)]
        else: [m.lathe([(0, 0), (.05, 0), (.10, .05), (.13, .10), (.125, .10), (.05, .008), (0, .008)], 'china', (-.10, y, z+.02+.03*k), 22) for y in (-.6, -.28) for k in range(3)]; [m.lathe([(0, 0), (.06, 0), (.075, .08), (.045, .17), (.05, .19), (.043, .19), (.038, .17), (.06, .08), (0, .01)], 'enamel_blue', (-.10, y, z+.02), 20) for y in (.12, .36, .60)]
    return m
def dough_trough():
    m = Mesh(); T, B = [(-.34, -.75, .84), (.34, -.75, .84), (.34, .75, .84), (-.34, .75, .84)], [(-.24, -.66, .50), (.24, -.66, .50), (.24, .66, .50), (-.24, .66, .50)]
    for i in range(4): j = (i+1) % 4; n = A([0, 0, 0.]); o = [A(T[i]), A(T[j]), A(B[j]), A(B[i])]; m.quads([o, o[::-1]], 'pine'); c = [(T[i][0], T[i][1], .84), (T[j][0], T[j][1], .84)]; m.tube(c, .018, 'pine', 6)
    m.quads([B, B[::-1]], 'pine'); cushion(m, (-.26, -.68, .55), (.26, .30, .80), 'linen', .06, 12); cushion(m, (-.2, .34, .52), (.2, .64, .62), 'canvas', .03)
    [m.tube([(sx*.22, sy*.6, .52), (sx*.34, sy*.72, 0)], .028, 'pine', 8) for sx in (-1, 1) for sy in (-1, 1)]; [m.box((-.30, sy*.68-.02, .18), (.30, sy*.68+.02, .24), 'pine') for sy in (-1, 1)]; m.cyl((.05, .35, .865), (.05, .80, .865), .032, 'oak', 14); return m
def half_model(L=2.1):                                                 # builder's half model of the ship on a mahogany board
    H = json.loads((ROOT/'Data/hull.json').read_text()); hx, hz, hy = A(H['x']), A(H['z']), A(H['half_breadth']); k = L/268.; m = Mesh(); D, W = .035, L/2+.12; rb(m, (0, -W, -.17), (.028, W, .30), 'mahogany', .008)
    for a, b in (((0, -W-.03, -.20), (D+.02, W+.03, -.165)), ((0, -W-.03, .295), (D+.02, W+.03, .33)), ((0, -W-.03, -.20), (D+.02, -W+.005, .33)), ((0, W-.005, -.20), (D+.02, W+.03, .33))): rb(m, a, b, 'gilt', .008)
    zi = [j for j, z in enumerate(hz) if z <= 22.5]; pt = lambda i, j: (.028+hy[i, j]*k, hx[i]*k, (hz[j]-10)*k)
    for lo, hi, mt in ((0, 10.7, 'paint_red'), (10.7, 19.6, 'black'), (19.6, 22.6, 'paint_white')):
        Z = [j for j in zi if lo-1e-6 <= hz[j] <= hi+1e-6]; Z = sorted(set(Z+([min(zi, key=lambda j: abs(hz[j]-lo))] if lo > 0 else [])+[min(zi, key=lambda j: abs(hz[j]-hi))]))
        len(Z) > 1 and m.grid([[pt(i, j) for i in range(len(hx))] for j in Z], mt)
    j = max(zi); dk = [(pt(i, j), (.028, hx[i]*k, (hz[j]-10)*k)) for i in range(len(hx))]; m.quads([q for (a, b), (c, d) in zip(dk, dk[1:]) for q in ([a, b, d, c], [a, c, d, b])], 'pine')
    for x0, x1, z0, z1, w in ((-66, 76, 22.5, 25.2, 13.5), (-66, 75, 25.2, 28.1, 12.8), (-52, 65, 28.1, 30.6, 8.0), (-128, -106, 22.5, 22.9, 9.), (-95, -70, 22.5, 25.1, 9.5)): rb(m, (.028, x0*k, (z0-10)*k), (.028+w*k, x1*k, (z1-10)*k), 'paint_white', .002)
    for x in (52, 27, 1.5, -24): m.cyl((.028+2.*k, x*k, 20*k), (.028+2.*k, (x-3.5)*k, 41.5*k), 3.6*k, 'funnel', 18); m.cyl((.028+2.*k, (x-2.9)*k, 38*k), (.028+2.*k, (x-3.55)*k, 41.8*k), 3.75*k, 'black', 18)
    for x, h in ((88, 50), (-88, 48)): m.tube([(.032, x*k, 12*k), (.032, (x-5)*k, h*k)], [.0035, .0015], 'gold', 8)
    rb(m, (.028, -.20, -.155), (.036, .20, -.115), 'brass', .003); return m
def globe():
    m = Mesh(); t = np.linspace(0, PI, 25); m.lathe([(.165*np.sin(a), .93-.165*np.cos(a)) for a in t], 'enamel_blue', n=36); r = q_(12)
    for _ in range(9):                                                 # continents as low relief
        a0, b0, s = r.uniform(0, 2*PI), r.uniform(-.8, 1.0), r.uniform(.25, .6); u = np.linspace(0, 2*PI, 21); R = lambda f: s*f*(1+.25*np.sin(3*u+a0)+.15*np.sin(5*u)); G = [[(.1668*np.cos(b0+v*np.sin(w))*np.cos(a0+v*np.cos(w)), .1668*np.cos(b0+v*np.sin(w))*np.sin(a0+v*np.cos(w)), .93+.1668*np.sin(b0+v*np.sin(w))) for v, w in zip(R(f), u)] for f in (1e-3, .5, 1)]; m.grid(G, ('gold', 'kraft')[r.integers(2)]); m.grid(G, 'kraft', flip=True)
    ring(m, (0, 0, .93), .19, .008, 'brass', ax='x'); ring(m, (0, 0, .93), .215, .016, 'mahogany', ax='z'); [m.tube([(.215*np.cos(a), .215*np.sin(a), .92), (.20*np.cos(a), .20*np.sin(a), .5), (.10*np.cos(a), .10*np.sin(a), .28), (.26*np.cos(a), .26*np.sin(a), .02)], [.014, .017, .016, .013], 'mahogany', 10) for a in (.5, .5+2*PI/3, .5+4*PI/3)]; m.lathe([(0, .26), (.06, .27), (.07, .30), (.03, .36), (0, .40)], 'mahogany', n=18); return m
def suitcase_open(sd=2):                                               # packed in haste
    m = Mesh(); q = q_(sd); mt = 'leather_brown'; s, w, h = .42, .62, .13
    for lo, hi in (((-s/2, -w/2, 0), (s/2, w/2, .012)), ((-s/2, -w/2, 0), (-s/2+.012, w/2, h)), ((s/2-.012, -w/2, 0), (s/2, w/2, h)), ((-s/2, -w/2, 0), (s/2, -w/2+.012, h)), ((-s/2, w/2-.012, 0), (s/2, w/2, h))): m.box(lo, hi, mt)
    g = Mesh(); [g.box(lo, hi, mt) for lo, hi in (((0, -w/2, 0), (s, w/2, .012)), ((0, -w/2, 0), (.012, w/2, .06)), ((s-.012, -w/2, 0), (s, w/2, .06)), ((0, -w/2, 0), (s, -w/2+.012, .06)), ((0, w/2-.012, 0), (s, w/2, .06)))]; g.box((.013, -w/2+.013, .012), (s-.013, w/2-.013, .014), 'linen'); m.add(g, roty(-1.85), (-s/2, 0, h))
    cushion(m, (-.19, -.29, .012), (.02, .02, .15), 'linen', .02); cushion(m, (0, -.28, .012), (.19, -.03, .13), 'wool_navy', .02); cushion(m, (-.18, .03, .012), (.06, .28, .16), 'blanket_red', .03); rb(m, (.06, .04, .02), (.18, .20, .14), 'leather_green', .004); m.box((.062, .045, .03), (.182, .195, .13), 'paper'); m.lathe([(0, 0), (.022, 0), (.022, .10), (.012, .12), (.012, .14), (0, .14)], 'bottle', (.12, .25, .10), 12); cushion(m, (.10, -.36, .10), (.30, -.10, .145), 'linen', .02); return m
def toolbox(): m = Mesh(); [m.box(lo, hi, 'pine') for lo, hi in (((-.13, -.27, 0), (.13, .27, .015)), ((-.13, -.27, 0), (-.115, .27, .16)), ((.115, -.27, 0), (.13, .27, .16)))]; [slab(m, [(-.03, y-.008, .30), (.03, y-.008, .30), (.03, y+.008, .30), (-.03, y+.008, .30)], [(-.13, y-.008, 0), (.13, y-.008, 0), (.13, y+.008, 0), (-.13, y+.008, 0)], 'pine') for y in (-.265, .265)]; m.cyl((0, -.27, .27), (0, .27, .27), .014, 'oak', 10); r = q_(5); [m.tube([(r.uniform(-.09, .09), -.2, .05+.02*i), (r.uniform(-.09, .09), .12+.02*i, .10+.02*i)], .011, ('steel', 'oak', 'steel_dark')[i % 3], 8) for i in range(6)]; m.box((-.07, .10, .10), (.0, .17, .15), 'steel_dark'); return m
def chain_hoist(l=.95):                                                # hangs from the beam, z = 0 at the ceiling
    m = Mesh(); m.tube([(0, 0, 0), (0, 0, -.10)], .016, 'steel', 8); g = Mesh(); gear(g, (0, 0, 0), .13, .10, 18, 'steel_dark'); m.add(g, rotx(PI/2), (0, 0, -.25)); rb(m, (-.05, -.075, -.40), (.05, -.052, -.10), 'paint_red', .01); rb(m, (-.05, .052, -.40), (.05, .075, -.10), 'paint_red', .01); m.cyl((0, -.09, -.25), (0, .09, -.25), .025, 'steel', 12)
    for x, L_ in ((-.125, l+.25), (.125, l)):
        for i in range(int(L_/.062)):
            z = -.27-.062*i; a = np.linspace(0, 2*PI, 11)[:-1]; m.tube([(x+(.018*np.cos(t) if i % 2 else 0), (0 if i % 2 else .018*np.cos(t)), z+.036*np.sin(t)) for t in a], .0065, 'steel_dark', 5, closed=True)
    z = -.27-l; m.cyl((.125, 0, z+.04), (.125, 0, z-.06), .03, 'paint_red', 12); m.tube([(.125, 0, z-.06), (.125, 0, z-.12), (.175, 0, z-.17), (.17, 0, z-.24), (.115, 0, z-.26), (.075, 0, z-.21)], [.016, .016, .02, .022, .018, .008], 'steel', 10); return m
def wheelchair():                                                      # cane-seated invalid chair
    m = Mesh()
    for s in (-1, 1):
        ring(m, (-.05, s*.30, .30), .295, .016, 'black', 41, 'y'); ring(m, (-.05, s*.30, .30), .272, .010, 'oak', 41, 'y'); [m.tube([(-.05, s*.30, .30), (-.05+.27*np.cos(a), s*.30, .30+.27*np.sin(a))], .005, 'steel', 5) for a in np.linspace(0, 2*PI, 15)[:-1]]; m.cyl((-.05, s*.26, .30), (-.05, s*.335, .30), .024, 'steel', 12); ring(m, (.46, s*.16, .09), .085, .010, 'black', 21, 'y'); m.tube([(.46, s*.16, .09), (.42, s*.16, .24), (.36, s*.20, .46)], .012, 'steel', 8)
        m.tube([(-.36, s*.22, 1.12), (-.24, s*.22, .92), (-.20, s*.22, .46), (.36, s*.22, .46)], .016, 'oak', 10); m.tube([(-.23, s*.25, .70), (0, s*.26, .72), (.24, s*.25, .69), (.28, s*.24, .46)], .016, 'oak', 10); m.tube([(-.36, s*.22, 1.12), (-.46, s*.22, 1.14)], .018, 'black', 10); m.tube([(-.20, s*.22, .46), (-.05, s*.26, .30)], .012, 'steel', 8); m.tube([(.36, s*.18, .46), (.50, s*.17, .20), (.60, s*.17, .17)], .012, 'oak', 8)
    rb(m, (-.20, -.21, .445), (.34, .21, .47), 'wicker', .008); cushion(m, (-.18, -.20, .465), (.32, .20, .52), 'velvet_green', .02); slab(m, [(-.265, -.21, 1.02), (-.245, -.21, 1.02), (-.245, .21, 1.02), (-.265, .21, 1.02)], [(-.215, -.21, .50), (-.195, -.21, .50), (-.195, .21, .50), (-.215, .21, .50)], 'wicker'); rb(m, (.50, -.17, .165), (.64, .17, .18), 'oak', .004); m.cyl((-.05, -.30, .30), (-.05, .30, .30), .012, 'steel', 10); m.cyl((.46, -.16, .09), (.46, .16, .09), .010, 'steel', 8); return m
def stretcher(): m = Mesh(); [m.cyl((.05, -1.05, z), (.05, 1.05, z), .018, 'oak', 10) for z in (0, .50)]; slab(m, [(.05, -.85, .49), (.062, -.85, .49), (.062, .85, .49), (.05, .85, .49)], [(.05, -.85, .01), (.062, -.85, .01), (.062, .85, .01), (.05, .85, .01)], 'canvas'); [m.box((0, y-.02, z-.04), (.07, y+.02, z-.018), 'brass') for y in (-.7, .7) for z in (0, .5)]; return m
def clothes_line_rack():                                               # drying rack with cloths, for galleys and laundries
    m = Mesh(); [rb(m, (-.02, y-.02, 0), (.02, y+.02, 1.35), 'pine', .004) for y in (-.6, .6)]; [rb(m, (-.25, y-.025, 0), (.25, y+.025, .04), 'pine', .004) for y in (-.6, .6)]; r = q_(8)
    for z in (.45, .88, 1.33):
        m.cyl((0, -.62, z), (0, .62, z), .013, 'pine', 8); y = -.55
        while y < .35: w = r.uniform(.22, .36); l = r.uniform(.22, .36); mt = ('linen', 'canvas', 'linen')[r.integers(3)]; [m.quads([[(s*.016, y, z), (s*.016, y+w, z), (s*.03, y+w, z-l), (s*.03, y, z-l)][::e] for e in (1, -1)], mt) for s in (-1, 1)]; m.quads([[(-.016, y, z+.014), (.016, y, z+.014), (.016, y+w, z+.014), (-.016, y+w, z+.014)]], mt); y += w+.05
    return m
F = lambda f, *a, **k: (lambda: f(*a, **k))
LIB = dict(kilroy=(kilroy, 0, 0, (.17, .4), 0), telegraph_wall=(telegraph_wall, 0, 0, (.17, .8), 0), ash_ejector=(ash_ejector, 0, 0, (.8, 1.05), 1), tool_board=(tool_board, 0, 0, (.10, 1.75), 0), wall_fan=(wall_fan, 0, 0, (.30, .40), 0), bostwick=(bostwick, 0, 0, (.12, .70), 1), luggage_pile=(luggage_pile, 0, 0, (1.14, 2.2), 1), luggage_pile2=(F(luggage_pile, 7, 1.1, 1.6), 0, 0, (1.12, 1.66), 1), bundle=(bundle, 6, .06, (.46, .64), 1), water_cask=(water_cask, 0, 0, (.8, .62), 1), mop=(mop, 5, .008, (.36, .36), 1), mangle=(mangle, 0, 0, (1.06, 1.45), 1), iron_table=(iron_table, 0, 0, (.86, 1.92), 1), dresser=(dresser, 0, 0, (.54, 1.70), 1),
    dough_trough=(dough_trough, 0, 0, (.74, 1.56), 1), half_model=(half_model, 0, 0, (.10, 2.45), 0), globe=(globe, 9, .02, (.54, .54), 1), suitcase_open=(suitcase_open, 7, .02, (.62, .66), 1), toolbox=(toolbox, 9, .012, (.28, .56), 1), chain_hoist=(chain_hoist, 0, 0, (.3, .3), 0), wheelchair=(wheelchair, 15, .03, (1.1, .72), 1), stretcher=(stretcher, 0, 0, (.08, 2.12), 0), drying_rack=(clothes_line_rack, 6, .01, (.52, 1.28), 1))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    for n, (f, *r) in LIB.items(): P = f().arrays()[0]; V = P.reshape(-1, 3); print(f'{n:15s} {len(P):6d} tris lo {V.min(0).round(2)} hi {V.max(0).round(2)} foot {r[2]}', '' if np.isfinite(V).all() else 'NAN')
