"""Side scuttles: brass flange with slotted screws, hinged glass frame held by two swing bolts with wing nuts; shut, or swung open into the room. Origin in the middle of the port on the lining, +x into the room."""
import numpy as np
from details import Mesh, rb, PI
A = np.asarray; W = A([[0, 0, 1.], [1, 0, 0], [0, 1, 0]])              # turned parts: their axis becomes x, angle 0 points to +y, 90 degrees up
def rz(a): c, s = np.cos(a), np.sin(a); return A([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
def light(R):                                                          # the glass in its frame, hinge axis at y = -(R+.014), x = .016
    t = Mesh(); t.lathe([(R-.030, .004), (R-.0035, .004), (R-.002, .008), (R-.002, .017), (R-.006, .021), (R-.016, .0225), (R-.024, .020), (R-.031, .0115), (R-.031, .005)], 'brass', n=56); t.disc((0, 0, .0095), R-.029, 'port_in', 40); t.disc((0, 0, .0055), R-.029, 'port_in', 40, up=-1); m = Mesh(); m.add(t, W)
    for s in (-1, 1): rb(m, (.007, -R-.016, s*.019-.007), (.0215, -R+.012, s*.019+.007), 'brass', .003)
    for a in (-35, 62): c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); o = Mesh(); [rb(o, (.008, R-.008, b-.0045 if b < 0 else b-.0045), (.018, R+.024, b+.0045), 'brass', .002) for b in (-.0115, .0115)]; m.add(o, rx(np.radians(a)))      # forked lugs for the bolts
    return m
def rx(a): c, s = np.cos(a), np.sin(a); return A([[1., 0, 0], [0, c, -s], [0, s, c]])
def scuttle(R, angle=0):
    m = Mesh(); t = Mesh(); t.lathe([(R-.0005, -.030), (R-.0005, -.0005)][::-1], 'brass', n=56); t.lathe([(R+.052, -.006), (R+.052, .0045), (R+.049, .008), (R+.042, .0095), (R+.018, .0105), (R+.010, .0125), (R+.004, .0125), (R, .010), (R, -.002)], 'brass', n=56); m.add(t, W)
    for k in range(10):                                                # countersunk screws, each slot as the screwdriver left it
        a = (k+.5)*2*PI/10; c = A([.0094, (R+.031)*np.cos(a), (R+.031)*np.sin(a)]); s = Mesh(); s.lathe([(.0062, 0), (.0062, .0012), (.0050, .0019), (0, .0022)], 'brass', n=12); m.add(s, W, c); b = Mesh(); b.box((.0015, -.0054, -.0006), (.0024, .0054, .0006), 'black'); m.add(b, rx(k*1.9+R*40), c)
    h = -(R+.014); m.cyl((.016, h, -.040), (.016, h, .040), .0052, 'brass', 12); [m.lathe([(.0066, -.003), (.0066, .002), (.003, .005), (0, .0055)][::1 if s > 0 else 1], 'brass', (.016, h, s*.041), 10) for s in (1,)]
    for s in (-1, 1): rb(m, (.003, h-.010, s*.035-.006), (.022, h+.007, s*.035+.006), 'brass', .003)
    if angle:                                                          # swung about the hinge
        m.add(light(R), rz(np.radians(angle)), A([.016, h, 0])-rz(np.radians(angle))@A([.016, h, 0]))
    else: m.add(light(R))
    for a in (-35, 62):                                                # swing bolts: home in the lugs, or hanging back on the flange
        o = Mesh(); y = R+.016; rb(o, (.006, y+.014, -.006), (.016, y+.030, .006), 'brass', .002)
        b = Mesh(); b.cyl((0, 0, 0), (.040, 0, 0), .0046, 'brass', 10); b.cyl((.019, 0, 0), (.030, 0, 0), .0092, 'brass', 14, r2=.0066); [b.add(M_wing(), rx(p)) for p in (.5, .5+PI)]
        o.add(b, None if not angle else rz(np.radians(82)), (.006, y, 0) if not angle else (.016, y+.020, 0)); m.add(o, rx(np.radians(a)))
    return m
def M_wing():                                                          # one ear of a wing nut
    w = Mesh(); u = np.linspace(0, 2*PI, 15)[:-1]; E = np.stack([.0265+.0078*np.cos(u), .0155+.0102*np.sin(u)], 1); f = [A([[x, y, s*.0019] for x, y in E]) for s in (-1, 1)]; c = [g.mean(0) for g in f]
    for k in range(14): j = (k+1) % 14; w.tris([[c[1], f[1][k], f[1][j]], [c[0], f[0][j], f[0][k]]], 'brass'); w.quads([[f[0][k], f[0][j], f[1][j], f[1][k]]], 'brass')
    return w
LIB = {f'scuttle{round(R*100)}{s}': ((lambda R=R, a=a: scuttle(R, a)), 0, 0, (.06, 2*R+.11), 0) for R in (.17, .20) for s, a in (('', 0), ('_open', -104), ('_ajar', -38))}
if __name__ == '__main__': __import__('props').write(LIB)
