"""Generate Data/ship.txt (flooding network) from bulkheads, decks and leak data. Tunables live in TUNE."""
import json, pathlib, sys
FT = .3048
ROOT = pathlib.Path(__file__).parent.parent
TUNE = dict(  # defaults; Data/tune.json (from calibrate.py) overrides them
    breach_cd=.485, breach_scale=1.0, e_width=2.2, stair=1.0, bunker=1.0, port_list=1.0, break_moment=0, br5_fail=65*60, up=1.0, fs_pass=.25, fs_low=.45, stb=1.0, port=-1.5,
    d_width=5.0, hatch=1.0, port_fwd=1.0, e_aft=1.0, br4=1.0, fc=1.0)   # passages through the bulkheads on D deck (m), well-deck hatches, open ports forward and E-deck passages abaft boiler room 5 (factors), leak of boiler room 4, forecastle door
DECK = dict(TT=5.25, O=20.75, G=28.75, F=36.75, E=45.25, D=54.25, C=64.75, B=73.75, A=82.75, BOAT=92.25)
BREACH = {'FP': .056, 'H1': .139, 'H2': .288, 'H3': .307, 'BR6': .260, 'BR5': .005, 'BR4': .0073}      # BR5: witnesses describe a 3-inch hose, not H&B's .121. BR4: Halpern's 0.079 sq ft
NAMES = ['FP', 'H1', 'H2', 'H3', 'BR6', 'BR5', 'BR4', 'BR3', 'BR2', 'BR1', 'RECIP', 'TURB', 'DYN', 'AH1', 'AH2', 'AP']
def sheer(x):                        # m; inquiry report: +13 ft at the bow, +5 ft at the stern on D and E decks
    return 3.96*max(0, (x-10)/119.5)**2 if x > 10 else 1.52*max(0, (-x-30)/99.5)**2
def aft(ft): return (425-ft)*FT      # feet aft of the forward perpendicular -> metres from amidships
def generate(tune=None, path=None):
    f = ROOT/"Data/tune.json"; T = {**TUNE, **(json.loads(f.read_text()) if f.exists() else {}), **(tune or {})}
    bh = json.loads((ROOT/'Data/bulkheads.json').read_text())['ft_from_amidships']
    z = {k: v*FT for k, v in DECK.items()}; xs = [130.7]+[bh[k]*FT for k in 'ABCDEFGHJKLMNOP']+[-138.2]
    out = []; w = lambda *a: out.append(' '.join(str(round(v, 4)) if isinstance(v, float) else str(v) for v in a))
    for x in range(-140, 135, 5): w('sheer', x, sheer(x))
    well_f, well_a = (aft(127), aft(178)), (aft(725), aft(774))          # forward and after well decks (open above C)
    w('envelope', -999, 999, z['C']); w('envelope', well_f[0], 999, z['B']); w('envelope', well_a[0], well_f[1], z['A']); w('envelope', -999, well_a[1], z['B'])
    w('param', 'break_moment', T['break_moment'])
    nodes, links = [], []
    def node(n, x0, x1, z0, z1, perm, y0=-99, y1=99, pump=0.0):
        low = n.endswith('_L'); bias = (T['stb'] if n[:2] in ('FP', 'H1', 'H2', 'H3') or n[:3] == 'BR6' else 0.0) if low else T['port'] if n.endswith('_E') else 0.0
        nodes.append((n, x0, x1, y0, y1, z0, z1, perm, pump, T['fs_low'] if low else T['fs_pass'], bias))
    def link(n, a, b, kind, x, y, zz, wd, h, cd=.6, op=1, oa=-1, ca=-1): links.append((n, a, b, kind, x, y, zz, wd, h, cd, op, oa, ca))
    lv = {}
    for i, c in enumerate(NAMES):
        a, b = xs[i+1], xs[i]; mach = c.startswith('BR') or c in ('RECIP', 'TURB', 'DYN')
        low = [('L', 'TT', 'F' if mach else 'G')] if mach else [('L', 'TT', 'G'), ('G', 'G', 'F')]
        # permeabilities after Wilding: machinery 80 %, holds 75 %, passenger 95 %; boiler rooms lowered for bunkers
        for l, d0, d1 in low+[('F', 'F', 'E'), ('E', 'E', 'D'), ('D', 'D', 'C')]:
            perm = {'L': .72 if c.startswith('BR') else .8 if mach else .75, 'G': .85}.get(l, .95)
            node(f'{c}_{l}', a, b, z[d0], z[d1], perm); lv.setdefault(c, []).append((l, d0))
        xm = (a+b)/2
        for (l0, _), (l1, d1) in zip(lv[c], lv[c][1:]):       # stairs, hatches, casings
            ar = {'G': 5, 'F': 6, 'E': 5, 'D': 5}[l1]*T['up']*(2 if mach and l1 == 'F' else 1); link(f'up_{c}_{l1}', f'{c}_{l0}', f'{c}_{l1}', 'floor', xm, 0.0, z[d1], ar/2, 2.0)
        if c in BREACH: link(f'breach_{c}', 'SEA', f'{c}_L', 'wall', xm, 11.0 if i > 1 else 3.0, 9.0*FT, BREACH[c]*T['breach_scale']*(T['br4'] if c == 'BR4' else 1)/.3, .3, T['breach_cd'])
    for i in range(15):                                      # bulkhead crossings
        a, b, x, k = NAMES[i], NAMES[i+1], xs[i+1], 'ABCDEFGHJKLMNOP'[i]; high = k in 'ABKLMNOP'
        link(f'E_{k}', f'{a}_E', f'{b}_E', 'wall', x, -4.0, z['E'], T['e_width']*(T['e_aft'] if i > 5 else 1), 2.1, .6, 0 if k in 'AB' else 1)
        link(f'D_{k}', f'{a}_D', f'{b}_D', 'wall', x, 0.0, z['D'], T['d_width'], 2.3)
        if high and k not in 'AB': pass
    link('bunker_E', 'BR6_L', 'BR5_L', 'wall', bh['E']*FT, 9.0, z['TT']+.5, 1.0*T['bunker'], 1.5, .6, 0, T['br5_fail'])
    # C deck: forecastle, superstructure sections, poop; B deck likewise
    def cspan(n, x0, x1, d0, d1): node(n, x0, x1, z[d0], z[d1], .95)
    segs = [('S1', aft(178), aft(310)), ('S2', aft(310), aft(425)), ('S3', aft(425), aft(567)), ('S4', aft(567), aft(725))]
    cspan('FC_C', well_f[0], 130.0, 'C', 'B'); cspan('PO_C', -134.0, well_a[1], 'C', 'B')
    for n, x1, x0 in segs: cspan(n+'_C', x0, x1, 'C', 'B'); cspan(n+'_B', x0, x1, 'B', 'A'); link(f'up_{n}', n+'_C', n+'_B', 'floor', (x0+x1)/2, 0.0, z['B'], 5.0, 2.0)
    for (a, _, x), (b, _, _) in zip(segs, segs[1:]):
        for d in 'CB': link(f'{d}_{a}{b}', f'{a}_{d}', f'{b}_{d}', 'wall', x, 0.0, z[d], 4.0, 2.2)
    for i, c in enumerate(NAMES):                            # D to C deck stairs and hatches
        xm = (xs[i]+xs[i+1])/2; up = 'FC_C' if xm > well_f[0] else 'PO_C' if xm < well_a[1] else 'SEA' if xm > well_f[1] or xm < well_a[0] else next(n+'_C' for n, x1, x0 in segs if x0 <= xm <= x1)
        link(f'hatch_{c}', f'{c}_D', up, 'floor', xm, 0.0, z['C']+(.75 if up == 'SEA' else 0), 4.0*T['hatch'] if up == 'SEA' else 2.5, 2.0)
        for d, area in (('E', .25), ('D', .5)):              # open ports and gangway doors per side
            for s, y in (('p', -12.5), ('s', 12.5)): link(f'port_{c}_{d}_{s}', 'SEA', f'{c}_{d}', 'wall', xm, y, z[d]+1.3, area*T['port_list']*(T['port_fwd'] if i < 5 else 1), .3)
    link('fc_door', 'SEA', 'FC_C', 'wall', well_f[0], 0.0, z['C']+.3, 3.0*T['fc'], 1.9); link('po_door', 'SEA', 'PO_C', 'wall', well_a[1], 0.0, z['C']+.3, 3.0, 1.9)
    link('sup_fwd', 'SEA', 'S1_C', 'wall', well_f[1], 0.0, z['C']+.3, 2.0, 1.9)
    for n, x1, x0 in segs:
        for s, y in (('p', -13.0), ('s', 13.0)): link(f'win_{n}_{s}', 'SEA', n+'_B', 'wall', (x0+x1)/2, y, z['B']+1.0, 10.0, 1.0); link(f'pc_{n}_{s}', 'SEA', n+'_C', 'wall', (x0+x1)/2, y, z['C']+1.3, 2.0, .3)
        link(f'top_{n}', 'SEA', n+'_B', 'floor', (x0+x1)/2, 0.0, z['A'], 6.0, 4.0)
    for n, a, b in (('DB_FWD', T['break_x'] if 'break_x' in T else -5.0, 128.0), ('DB_AFT', -128.0, T['break_x'] if 'break_x' in T else -5.0)): nodes.append((n, a, b, -99, 99, 0.0, z['TT'], .55, 0.0, 1.0, 0.0))   # empty part of the double bottom tanks: tight until the fracture tears them open
    for n in nodes: w('node', *n)
    for l in links: w('link', *l)
    p = pathlib.Path(path) if path else ROOT/'Data/ship.txt'; p.write_text('\n'.join(out)+'\n')
if __name__ == '__main__':
    kv = dict(a.split('=') for a in sys.argv[1:] if '=' in a); path = kv.pop('out', None); generate({k: float(v) for k, v in kv.items()}, path)
