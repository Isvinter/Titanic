"""Clothes on their hooks and hangers, sacks and mail bags. Origin of clothes at the hook, back to the wall at -x."""
import numpy as np
from scipy.interpolate import PchipInterpolator as pch, CubicSpline
from meshlib import *
from props import rb
from smalls import sl, UP, M1
from fittings import ringt
import labels as LB
PI = np.pi; lin = np.linspace; r_ = np.random.default_rng
def both(m, G, mat, t=.0015): G = A(G, float); m.grid(G, mat); m.grid(G, mat, flip=True)               # thin cloth seen from both sides
def button(m, c, r, mat, holes=True): m.add(M1(lambda g: (sl(g, [(r*.9, 0), (r, r*.12), (r*.96, r*.28), (r*.78, r*.34), (r*.66, r*.24), (0, r*.22)], mat, n=20, k=18), [g.cyl((a*r*.22, b*r*.22, r*.2), (a*r*.22, b*r*.22, r*.27), r*.07, 'black', 6) for a in (-1, 1) for b in (-1, 1)] if holes else None)), UP, c)
def seam(m, P, mat, r=.0016): m.tube(P, r, mat, 5)
Z_ = A([-.02, .0, .03, .06, .10, .18, .30, .45, .60, .75, .90, 1.05]); W_ = pch(Z_, [.05, .075, .13, .175, .20, .205, .198, .190, .202, .218, .234, .250]); D_ = pch(Z_, [.05, .062, .075, .085, .10, .115, .122, .122, .130, .138, .146, .152])
def coat(mat='wool_black', but='black', long=1.05, collar=None, belt=False, sd=1, kind='ulster'):
    m = Mesh(); q = r_(sd); ph = q.uniform(0, 6, 5); cm = collar or mat; K = long/1.05; T = lin(-PI/2, PI/2, 121); w1 = .93 if belt else 1.
    zz = lambda z: z if z < .3 else .3+(z-.3)*((long-.3)/.75)
    def S(t, z, o=0.):                                                  # surface of the body: angle round the front, depth below the hook
        k = max(0, z-.35)/.7; c = np.cos(t); w, d = float(W_(z)), float(D_(z)); pinch = 1-.09*np.exp(-((z-.455)/.05)**2) if belt else 1-.03*np.exp(-((z-.45)/.08)**2)
        f = (.022+.085*k)*np.sin(7*t+ph[0]+z*2)+.040*k*np.sin(13*t+ph[1]-z)+.010*np.sin(4*t+9*z+ph[2])*np.exp(-((z-.42)/.2)**2); x = .02+d*(.55+.45*c)*(1+f)*pinch+o
        return (x, w*np.sin(t)*(1+.025*k*np.sin(9*t+ph[3]))*pinch*(1+o*2), -zz(z)-.011*k*np.sin(7*t+ph[0]))
    zs = np.r_[lin(-.02, .12, 16), lin(.13, 1.05, 74)]; G = A([[S(t, z) for t in T] for z in zs]); m.grid(G, mat, flip=True); m.tube(G[-1][::2], .0035, mat, 6); Gi = A([[S(t, z, -.006) for t in T[::4]] for z in (.80, .92, 1.049)]); m.grid(Gi, 'wool_black' if mat != 'oilskin' else mat)
    def front(y, z, o=.0): t = np.arcsin(np.clip(y/max(.03, float(W_(z))), -1, 1)); return A(S(t, z, o))
    for s in (-1, 1):                                                   # sleeves: wrinkled at the elbow, sewn in with a seam, turned cuff
        C = CubicSpline(lin(0, 1, 7), [(.050, s*.150, -.052), (.070, s*.188, -.105), (.090, s*.214, -.205), (.108, s*.224, -.33), (.122, s*.216, -.46), (.132, s*.202, -.575), (.134, s*.198, -.625)]); u = lin(0, 1, 70); P = C(u); R = pch(lin(0, 1, 7), [.040, .054, .056, .052, .048, .046, .047])(u); a = lin(0, 2*PI, 41); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n1 = np.cross(d, [1., 0, 0]); n1 /= np.linalg.norm(n1, axis=1)[:, None]; n2 = np.cross(d, n1)
        wr = lambda uu, b: 1+.055*np.exp(-((uu-.52)/.16)**2)*np.sin(46*uu+2.2*np.sin(b+ph[4]))*(.55+.45*np.cos(b-1.2))+.03*np.sin(3*b+5*uu+ph[1]); G = A([[P[i]+(n1[i]*np.cos(b)+n2[i]*np.sin(b))*R[i]*wr(u[i], b) for b in a] for i in range(70)]); N = G.mean(1); out = np.cross(G[30, 1]-G[30, 0], G[31, 0]-G[30, 0])@(G[30, 0]-N[30]) < 0; m.grid(G, mat, flip=bool(out), closed=True)
        i0 = 58; Q = A([[P[i]+(n1[i]*np.cos(b)+n2[i]*np.sin(b))*(R[i]+e) for b in a] for i, e in ((i0, .0005), (i0, .0045), (64, .0052), (69, .0050), (69, -.004))]); m.grid(Q, cm, flip=bool(out), closed=True); m.disc(tuple(P[68]), float(R[68]), 'black', 28, -1); [button(m, tuple(P[63]+A([R[63]+.005, s*(.012-.018*j), .0])), .006, but, False) for j in range(2)]
        seam(m, [C(.06)+A([.050*np.cos(b)*.9, s*.01, .050*np.sin(b)]) for b in lin(-1.2, 1.6, 15)], mat, .002)
    zl = .30; I = lambda s, t: front(s*(.005+.032*t**1.4), zl*(1-t), .007); O = lambda s, t: front(s*(.010+.085*np.sin(PI*min(1, t*1.05)*.62)*(1 if t < .74 else .86)), zl*(1-t)*.99, .010)      # notched lapels, collar behind the neck
    for s in (-1, 1):
        for a_, b_, lift in ((0, .70, .0), (.74, 1., .002)): Q = A([[I(s, t)*(1-v)+O(s, t)*v+A([.004*np.sin(PI*v)+lift, 0, 0]) for v in lin(0, 1, 9)] for t in lin(a_, b_, 15)]); both(m, Q, cm); m.tube(Q[:, -1], .0024, cm, 6); m.tube(Q[-1 if a_ == 0 else 0], .0022, cm, 6)
        y = s*.118; z = .52; n = 9; F_ = A([[front(y+(-.058+.116*i/(n-1)), z+.045*j+.004*np.sin(PI*i/(n-1)), .005) for i in range(n)] for j in (0, 1)]); both(m, F_, mat); m.tube([*F_[0], *F_[1][::-1]], .0020, mat, 5, closed=True)
    Cc = CubicSpline(lin(0, 1, 5), [(.030, -.072, .008), (.018, -.045, .030), (.016, 0, .036), (.018, .045, .030), (.030, .072, .008)]); both(m, [[Cc(u)+A([.006+.028*v, 0, .004-.030*v*v+.012*np.sin(PI*v)]) for v in lin(0, 1, 8)] for u in lin(0, 1, 25)], cm)
    seam(m, [front(.004, z, .003) for z in lin(.29, 1.045, 40)], mat, .0024); [button(m, tuple(front(.022, z, .003)), .0115, but) for z in (.33, .42, .51, .60)]; [button(m, tuple(front(-.062, z, .003)), .0115, but) for z in (.33, .42, .51)] if kind == 'ulster' and not belt else None
    for s in (-1, 1): seam(m, [front(s*(.10+.02*z), z, .0005) for z in lin(.10, .50, 20)], mat, .0011)
    if belt:
        B_ = [[S(t, z, .006) for t in lin(-PI/2, PI/2, 61)] for z in (.476, .432)]; both(m, B_, mat); [m.tube(b, .0022, mat, 5) for b in B_]; c = front(0, .454, .010); [rb(m, a, b, 'brass', .0016) for a, b in (((c[0], -.022, c[2]-.027), (c[0]+.005, .022, c[2]-.021)), ((c[0], -.022, c[2]+.021), (c[0]+.005, .022, c[2]+.027)), ((c[0], -.022, c[2]-.027), (c[0]+.005, -.016, c[2]+.027)), ((c[0], .016, c[2]-.027), (c[0]+.005, .022, c[2]+.027)))]
    m.tube([(0, 0, .046), (.030, 0, .040), (.050, 0, .030), (.060, 0, .046), (.058, 0, .060)], [.006, .006, .005, .005, .004], 'brass', 10); sl(m, [(0, -.006), (.006, 0), (0, .006)], 'brass', (.058, 0, .062), 12, 8); m.tube([(.022, -.022, .020), (.040, 0, .036), (.022, .022, .020)], .0022, cm, 6); return m
def oilskin(): return coat('oilskin', 'black', .95, None, False, 5, 'plain')
def gown(mat='velvet_green', over='linen', trim='gilt', sd=1, sleeve=.10):        # evening gown of 1912 on a hanger: high waist, overdress drawn up at the side, beaded hem, train
    m = Mesh(); q = r_(sd); ph = q.uniform(0, 6, 4); m.tube([(0, 0, 0), (.022, 0, .020), (.042, 0, .016), (.050, 0, -.006), (.046, 0, -.030), (.045, 0, -.050)], .0026, 'steel', 9); Cc = CubicSpline(lin(-1, 1, 5), [(.045, -.185, -.100), (.045, -.10, -.064), (.045, 0, -.048), (.045, .10, -.064), (.045, .185, -.100)]); m.tube(Cc(lin(-1, 1, 25)), .0085, 'oak', 12); a = lin(0, 2*PI, 145)
    w = pch([.07, .12, .20, .29, .345, .40, .55, .80, 1.10, 1.44], [.165, .172, .158, .128, .112, .118, .160, .190, .215, .275]); d = pch([.07, .12, .20, .29, .345, .40, .55, .80, 1.10, 1.44], [.034, .046, .056, .050, .046, .048, .056, .060, .064, .074])
    def S(b, z, o=0., fold=1.): f = np.clip((z-.36)/.7, 0, 1)*fold; r = 1+.20*f*np.cos(11*b+ph[0]+.5*np.sin(3*z))*(.6+.4*np.sin(2*b+ph[1]))+.06*f*np.cos(23*b+ph[2])+.02*np.sin(17*b+ph[3])*(z < .34)*np.clip((z-.1)/.1, 0, 1); return (max(.004, .068+(float(d(z))+o)*np.sin(b)*r), (float(w(z))+o)*np.cos(b)*(1+.05*f*np.cos(11*b+ph[0])), -z)
    H = lambda b: 1.40+.03*np.sin(b)                                    # hem, with the neck line above
    nk = lambda b: .100+.075*np.sin(max(0, np.sin(b)))**.8*(abs(np.cos(b)) < .62)*(1-(np.cos(b)/.62)**2)
    G = A([[S(b, nk(b)+(H(b)-nk(b))*u) for b in a] for u in np.r_[lin(0, .25, 26), lin(.265, 1, 60)]]); m.grid(G, mat, closed=True, flip=False); m.grid(G[-8:], mat, closed=True, flip=True)
    N = m.arrays()[1][:, 0]; C0 = m.arrays()[0].mean(1); ok = ((C0-[.068, 0, 0])[:, :2]*N[:, :2]).sum(1).mean() > 0
    if not ok: m.P.clear(); m.N.clear(); m.U.clear(); m.M.clear(); m.tube([(0, 0, 0), (.022, 0, .020), (.042, 0, .016), (.050, 0, -.006), (.046, 0, -.030), (.045, 0, -.050)], .0026, 'steel', 9); m.tube(Cc(lin(-1, 1, 25)), .0085, 'oak', 12); m.grid(G, mat, closed=True, flip=True); m.grid(G[-8:], mat, closed=True)
    e = lambda b: .86+.30*(.5+.5*np.sin(b-.9))**1.5; O = A([[S(b, .345+(e(b)-.345)*u, .007+.006*u, .8) for b in a] for u in lin(0, 1, 46)]); m.grid(O, over, closed=True, flip=not ok); m.grid(O[-10:], over, closed=True, flip=ok)      # overdress with slanting edge
    m.tube(O[-1][:-1], .0045, trim, 8, closed=True); [sl(m, [(0, -.0055), (.0042, 0), (0, .0055)], trim, tuple(A(O[-3][i])+A([(O[-3][i][0] > .068)*.003, 0, 0])), 8, 6) for i in range(0, 144, 3)]; m.tube(G[0][:-1], .0036, trim, 7, closed=True)
    bl = [A([S(b, z, .010, 0) for b in a]) for z in (.325, .345, .372)]; m.grid(A([bl[0], bl[1]+A([.002, 0, 0]), bl[2]]), trim if trim != 'gilt' else 'velvet_red' if mat != 'curtain_red' else 'velvet_green', closed=True, flip=not ok)       # sash
    c = A(S(PI/2-.5, .35, .018)); [m.tube([c+A([0, 0, 0]), c+A([.012, k*.020, .018]), c+A([.010, k*.040, .002]), c+A([.004, k*.020, -.010])], [.006, .010, .009, .005], over, 8) for k in (-1, 1)]; [both(m, [[c+A([.004+.006*np.sin(v*9+k), k*.014+(.010+.012*v)*(2*u-1), -.005-.30*v]) for u in lin(0, 1, 5)] for v in lin(0, 1, 16)], over) for k in (-1, 1)]; sl(m, [(0, -.010), (.010, 0), (0, .010)], trim, tuple(c+A([.010, 0, .004])), 14, 10)
    for s in (-1, 1):                                                   # short puffed sleeves with beaded edge
        P = CubicSpline(lin(0, 1, 4), [(.056, s*.150, -.085), (.062, s*.196, -.120), (.066, s*.214, -.120-sleeve*.8), (.068, s*.216, -.120-sleeve)])(lin(0, 1, 20)); m.tube(P, pch([0, .35, .8, 1], [.030, .046, .040, .034])(lin(0, 1, 20))*(1+.03*np.sin(lin(0, 1, 20)*40)), over, 28); ringt(m, tuple(P[-1]), .035, .0035, trim, 29, 2); m.disc(tuple(P[-1]-A([0, 0, .001])), .033, 'black', 24, -1)
    for k in range(26): u = k/25; y = -.085+.17*u; z = .145+.055*np.sin(PI*u)+.035*(k % 2); p = A(S(np.arccos(np.clip(y/float(w(z)), -1, 1)), z, .004, 0)); sl(m, [(0, -.005), (.004, 0), (0, .005)], trim, tuple(p), 8, 6)
    return m
# ---- sacks
PR = A([(0, .014), (.10, .003), (.175, .004), (.232, .022), (.262, .060), (.279, .120), (.286, .210), (.281, .320), (.266, .440), (.238, .550), (.190, .635), (.130, .690), (.078, .720), (.047, .736), (.041, .748), (.052, .766), (.080, .796), (.104, .828), (.099, .838), (.072, .826), (.03, .800), (0, .795)])
def sack(mat='canvas', sd=1, lying=False):                              # full sack tied at the neck: soft bulges, creases running into the tie, flared mouth
    m = Mesh(); r = r_(sd); a = lin(0, 2*PI, 121); f = r.uniform(0, 6.3, 8); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(PR, axis=0), axis=1))]; t = lin(0, L[-1], 110); q, z = pch(L, PR[:, 0])(t), pch(L, PR[:, 1])(t); top = t > L[14]; G = []
    for k in range(110):
        u = z[k]/.84; n = np.clip((u-.60)/.27, 0, 1)**1.3; body = 1-n; w = 1+.050*body*(np.sin(2*a+f[0]+3*u)+.6*np.sin(3*a+f[1]-4*u)+.35*np.sin(5*a+f[2]+7*u))
        cr = np.abs(np.sin(5.5*a+f[3]+.5*np.sin(2*a)))**.6*.6+np.abs(np.sin(9*a+f[4]))**.7*.4; w = w-(.22*n if not top[k] else .20)*cr*(q[k] > .02)+.11*n-.030*np.exp(-((u-.52)/.16)**2)*np.abs(np.sin(6*a+f[5]))**3
        sag = .045*np.sin(PI*min(u, 1))*(1-n*.5); G.append(np.stack([q[k]*w*np.cos(a)+sag+.03*n, q[k]*.86*w*np.sin(a), z[k]*(1-.02*np.cos(a-f[0]))+(.012*np.sin(4*a+f[6]) if top[k] and q[k] > .05 else 0)+.006*body*np.sin(3*a+8*u+f[7])*(z[k] > .05)], 1))
    G = A(G); G[..., 2] = np.maximum(G[..., 2], 0); m.grid(G, mat, closed=True); i = int(np.argmin(np.where((z > .70) & (z < .78), q, 9))); c = G[i][:-1].mean(0); s_ = lin(0, 2*PI, 40)[:-1]
    for j in range(4): P = A([c+(A([np.cos(b), np.sin(b), 0])*(np.linalg.norm(G[i][:-1]-c, axis=1).max()+.0035))+A([0, 0, -.012+.008*j]) for b in s_]); m.tube(P, .0042, 'rope', 7, closed=True)
    e = c+A([.048, 0, .0]); m.tube([e, e+A([.018, .020, .012]), e+A([.022, .038, -.012]), e+A([.030, .046, -.055])], .0040, 'rope', 7); m.tube([e, e+A([.016, -.022, .010]), e+A([.028, -.030, -.020]), e+A([.030, -.026, -.075])], .0040, 'rope', 7)
    seam(m, [G[k][30]+A([0, .002, 0]) for k in range(8, 84, 2)], mat, .0030)
    if lying: o = Mesh(); o.add(m, roty(PI/2*.94), (-.4, 0, .300)); return o
    return m
def mailbag(sd=1, lying=False):                                         # stamped canvas bag with its label at the neck
    m = sack('sackcloth', sd, lying)
    if lying: LB.drape(m, (.02, 0, .45), (0, 0, 1), .34, ('usmail', 'royalmail')[sd % 2], PI/2)
    else: LB.drape(m, (.26, 0, .33), (1, 0, 0), .34, 'royalmail'); LB.drape(m, (-.26, 0, .33), (-1, 0, 0), .32, 'usmail' if sd % 2 else 'registered'); g = Mesh(); rb(g, (-.001, -.045, -.05), (.001, .045, 0), 'kraft', .0005); LB.stick(g, (.001, 0, -.025), (1, 0, 0), .088, 'mailtag'); m.add(g, roty(-.5), (.130, .02, .725))
    return m
def coat_stand():                                                       # bentwood stand: turned post on four curled legs, double hooks, ring for the umbrellas, a coat, a bowler
    m = Mesh(); W = 'mahogany'; sl(m, [(.022, .14), (.030, .16), (.030, .24), (.020, .28), (.0235, .60), (.021, 1.10), (.030, 1.14), (.030, 1.18), (.018, 1.22), (.018, 1.66), (.026, 1.69), (.016, 1.72), (.022, 1.75), (.030, 1.785), (.022, 1.82), (0, 1.832)], W, n=32, k=120)
    for a in np.arange(4)*PI/2+PI/4:
        c, s = np.cos(a), np.sin(a); R = lambda P: CubicSpline(lin(0, 1, len(P)), [(q*c, q*s, z) for q, z in P])(lin(0, 1, 40)); m.tube(R([(.022, .30), (.075, .26), (.150, .13), (.215, .035), (.238, .020), (.245, .045), (.222, .060)]), .0115, W, 12)
        for z0, k in ((1.62, 1.), (1.44, .8)): m.tube(R([(.016, z0), (.060*k, z0-.035), (.130*k, z0-.010), (.170*k, z0+.060), (.165*k, z0+.105), (.140*k, z0+.110)]), .0095, W, 11); m.tube(R([(.050*k, z0-.030), (.085*k, z0-.060), (.120*k, z0-.055), (.128*k, z0-.030)]), .0075, W, 10)
    ringt(m, (0, 0, .60), .150, .009, W, 49); [m.tube([(.020*np.cos(a), .020*np.sin(a), .60), (.150*np.cos(a), .150*np.sin(a), .60)], .006, W, 9) for a in np.arange(4)*PI/2]
    m.add(coat('wool_grey', 'black', 1.0, 'wool_black'), None, (.075, 0, 1.53)); m.add(__import__('details').bowler(), None, (0, 0, 1.80)); m.col = [(-.2, -.2, 0, .2, .2, .12), (-.14, -.2, .12, .25, .2, 1.85)]; return m
F = lambda f, *a, **k: (lambda: f(*a, **k)); H = (.2, .5)
LIB = dict(coat_stand=(coat_stand, 9, .03, (.52, .52), 1), coat=(F(coat, 'wool_grey', 'black', 1.05, 'wool_black', False, 1), 0, 0, H, 0), coat2=(F(coat, 'wool_navy', 'brass', 1.05, None, False, 2), 0, 0, H, 0), coat3=(F(coat, 'wool_brown', 'oak', 1.0, 'velvet_green', True, 3), 0, 0, H, 0), oilskin=(oilskin, 0, 0, H, 0),
    gown=(F(gown, 'velvet_green', 'brocade_gold', 'gilt', 1), 0, 0, (.15, .56), 0), gown2=(F(gown, 'curtain_red', 'wool_black', 'gilt', 2, .05), 0, 0, (.15, .56), 0), gown3=(F(gown, 'linen', 'brocade_blue', 'silver', 3, .20), 0, 0, (.15, .56), 0),
    sack=(sack, 22, .06, (.60, .52), 1), sack2=(F(sack, 'canvas', 4), 22, .06, (.60, .52), 1), sack3=(F(sack, 'canvas', 9, True), 21, .06, (.86, .56), 1), mailbag=(mailbag, 22, .06, (.60, .52), 1), mailbag2=(F(mailbag, 6), 22, .06, (.60, .52), 1), mailbag3=(F(mailbag, 9, True), 21, .06, (.86, .56), 1))
if __name__ == '__main__' and '--check' not in __import__('sys').argv: __import__('props').write(LIB)
elif __name__ == '__main__':
    import time
    for k, v in LIB.items(): t = time.time(); m = v[0](); T = m.arrays()[0]; assert np.isfinite(T).all(), k; print(f'{k:15s}{len(T):7d} tris lo {T.reshape(-1, 3).min(0).round(3)} hi {T.reshape(-1, 3).max(0).round(3)} foot {v[3]} {time.time()-t:.1f} s')
