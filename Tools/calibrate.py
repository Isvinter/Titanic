"""Random + local search of the uncertain flooding parameters against witness/H&B data. Time-boxed, niced workers on all but four threads.
usage: calibrate.py [seconds] [seed] [tune.json ...]   -> writes Data/tune.json"""
import csv, json, os, pathlib, subprocess, sys, tempfile, time
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import gen_ship
ROOT = gen_ship.ROOT; BUDGET = float(sys.argv[1]) if len(sys.argv) > 1 else 45; W = max(2, (os.cpu_count() or 8)-4)
# name: (low, high) - each range is a physical uncertainty, not a free fudge
SPACE = dict(breach_scale=(.9, 2.4), up=(.3, 3.5), e_width=(.6, 3), br5_fail=(2700, 4500), bunker=(.2, 1.5), port_list=(.05, 1.2), fs_pass=(.1, .7), fs_low=(.2, .8), port=(-7, -.5), stb=(.3, 5), break_moment=(3.0e6, 6e6), d_width=(.8, 6), hatch=(.2, 3), port_fwd=(.3, 6), e_aft=(.1, 1), br4=(.5, 12), fc=(.3, 2))
TRIM = {15: .8, 30: 1.8, 45: 2.6, 75: 3.2, 100: 4.0, 130: 5.5, 145: 7.0, 155: 10.0}   # minutes: degrees (Halpern, witnesses)
FLOOD = {10: 3975, 20: 7450, 45: 13500}                                               # long tons
HEEL = {10: 4.0, 85: 1.0, 110: -2.5, 130: -6.0, 145: -6.0}                            # degrees, + starboard: list to starboard after the impact, to port in the last hour (Rowe: 6 at 02:00, others up to 10)
def run(p):
    with tempfile.TemporaryDirectory() as d:
        gen_ship.generate(p, d+'/s.txt')
        o = subprocess.run([ROOT/'build/sim_run', ROOT/'Data/hull.txt', d+'/s.txt', d+'/r.csv', '185'], capture_output=True, text=True).stdout
        rows = np.array([[float(v) for v in r[:4]] for r in list(csv.reader(open(d+'/r.csv')))[1:]])
    gone = float(o.split('GONE')[1].split()[0]); brk = float(o.split('BREAK')[1].split()[0]) if 'BREAK' in o else None
    t = rows[:, 0]/60; tr = lambda m: float(np.interp(min(m, brk-.3) if brk else m, t, rows[:, 1]))      # up to the break: afterwards the bow part's angle means something else
    fl = lambda m: float(np.interp(m, t, rows[:, 3]/1.016))
    e = sum(((tr(m)-v)/(.5+.12*v))**2 for m, v in TRIM.items()) + sum(((fl(m)-v)/(.15*v))**2 for m, v in FLOOD.items())
    e += ((gone-160)/4)**2 if gone > 0 else 400
    he = lambda m: float(np.interp(min(m, brk-.3) if brk else m, t, rows[:, 2])); e += sum(((he(m)-v)/3)**2 for m, v in HEEL.items()); end = brk-.3 if brk else min(gone if gone > 0 else 160, 155); w = t < end; heel = float(np.abs(rows[w, 2]).max()); e += (max(0, heel-10)/4)**2
    btrim = tr(brk-.3) if brk else 0; e += ((brk-157)/3)**2 + ((btrim-14)/4)**2 if brk else 25
    return e, p, dict(gone=gone, brk=brk, btrim=round(btrim, 1), heel=round(heel, 1), list={m: round(he(m), 1) for m in HEEL}, trim={m: round(tr(m), 2) for m in TRIM}, flood={m: round(fl(m)) for m in FLOOD})
if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[2]) if len(sys.argv) > 2 else 1); lo, hi = (np.array([v[i] for v in SPACE.values()]) for i in (0, 1)); t0 = time.time(); pop = []; n = 0
    for f in sys.argv[3:]: pop.append(run({**{k: gen_ship.TUNE[k] for k in SPACE}, **json.loads(pathlib.Path(f).read_text())}))   # known good points to start from
    def propose():                                                     # differential evolution, current-to-best with crossover, on the best 60 so far
        if n < 300 or len(pop) < 40: x = lo+rng.random(len(lo))*(hi-lo)
        else:
            v = [np.array([q[1][k] for k in SPACE]) for q in pop]; i, a, b = rng.integers(0, len(v), 3); g = v[rng.integers(0, 8)]; F = rng.uniform(.4, .95)
            x = v[i]+F*(g-v[i])*rng.integers(0, 2)+F*(v[a]-v[b])+rng.normal(0, .015, len(lo))*(hi-lo); keep = rng.random(len(lo)) > .8; x[keep] = v[i][keep]; x = np.where((x < lo) | (x > hi), lo+rng.random(len(lo))*(hi-lo)*.999, x)
        return dict(zip(SPACE, np.clip(x, lo, hi).tolist()))
    with ProcessPoolExecutor(W, initializer=os.nice, initargs=(10,)) as ex:       # steady state: no waiting for the slowest run
        live = {ex.submit(run, propose()) for _ in range(W)}
        while live:
            done, live = wait(live, return_when=FIRST_COMPLETED)
            for d in done:
                pop = sorted(pop+[d.result()], key=lambda r: r[0])[:60]; n += 1
                if time.time()-t0 < BUDGET: live.add(ex.submit(run, propose()))
    e, p, info = pop[0]; print(f'{n} runs in {time.time()-t0:.0f}s, best error {e:.2f}'); print(json.dumps({k: round(v, 3) for k, v in p.items()})); print(json.dumps(info)); print('top5', [round(r[0], 1) for r in pop[:5]])
    (ROOT/'Data/tune.json').write_text(json.dumps(p, indent=1))
