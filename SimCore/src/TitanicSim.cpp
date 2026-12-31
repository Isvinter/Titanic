#include "TitanicSim.h"
#include <algorithm>
#include <cmath>
#include <istream>
#include <sstream>

namespace tsim {
static constexpr double kMunk = 0.6;                          // (k2 - k1) of the hull form, reduced for flow separation at large angles
static double clampd(double v, double a, double b) { return v < a ? a : (v > b ? b : v); }
static double lerpTable(const std::vector<double>& X, const std::vector<double>& Y, double x) {
    if (X.empty()) return 0;
    if (x <= X.front()) return Y.front();
    if (x >= X.back()) return Y.back();
    size_t i = std::upper_bound(X.begin(), X.end(), x) - X.begin();
    double t = (x - X[i-1]) / (X[i] - X[i-1]);
    return Y[i-1] + t * (Y[i] - Y[i-1]);
}
double Hull::half(double x, double z) const {
    if (X.empty() || x < X.front() || x > X.back()) return 0;
    size_t i = clampd(std::upper_bound(X.begin(), X.end(), x) - X.begin(), 1, X.size() - 1);
    double t = (x - X[i-1]) / (X[i] - X[i-1]);
    return (1 - t) * lerpTable(Z, Y[i-1], z) + t * lerpTable(Z, Y[i], z);
}
Vec3 Body::up() const  { double s = std::sin(pose.pitch), c = std::cos(pose.pitch); return {-s, -std::sin(pose.roll)*c, std::cos(pose.roll)*c}; }
Vec3 Body::fwd() const { double s = std::sin(pose.pitch), c = std::cos(pose.pitch); return {c, -std::sin(pose.roll)*s, std::cos(pose.roll)*s}; }
Vec3 Body::stb() const { return {0, std::cos(pose.roll), std::sin(pose.roll)}; }
double Body::worldZ(const Vec3& p) const { Vec3 u = up(); return pose.heave + u.x*(p.x-G.x) + u.y*(p.y-G.y) + u.z*(p.z-G.z); }

static inline double fractionAt(const Element& e, const Vec3& u, double base, double level) {
    double h = base + u.x*e.x + u.y*e.y + u.z*e.z;
    double half = std::fabs(u.x)*e.hx + std::fabs(u.y)*e.hy + std::fabs(u.z)*e.hz;
    return clampd(0.5 + (level - h) / (2*half), 0, 1);
}
static inline double baseOf(const Body& b, const Vec3& u) { return b.pose.heave - u.x*b.G.x - u.y*b.G.y - u.z*b.G.z; }
double submergedFraction(const Element& e, const Body& b, double level) { Vec3 u = b.up(); return fractionAt(e, u, baseOf(b, u), level); }

bool Simulation::loadHull(std::istream& in) {               // "nx nz", X, Z, rows
    size_t nx, nz; if (!(in >> nx >> nz)) return false;
    hull.X.resize(nx); hull.Z.resize(nz); hull.Y.assign(nx, std::vector<double>(nz));
    for (auto& v : hull.X) in >> v;
    for (auto& v : hull.Z) in >> v;
    for (auto& r : hull.Y) for (auto& v : r) in >> v;
    return bool(in);
}
int Simulation::nodeIndex(const std::string& n) const {
    for (size_t i = 0; i < nodes.size(); ++i) if (nodes[i].name == n) return int(i);
    return -1;
}
double Simulation::sheer(double x) const { return lerpTable(shX_, shZ_, x); }

bool Simulation::loadShip(std::istream& in, std::string* err) {
    std::string line; int ln = 0;
    auto fail = [&](const std::string& m) { if (err) *err = "line " + std::to_string(ln) + ": " + m; return false; };
    while (std::getline(in, line)) {
        ++ln; std::istringstream s(line); std::string k;
        if (!(s >> k) || k[0] == '#') continue;
        if (k == "sheer") { double x, z; s >> x >> z; shX_.push_back(x); shZ_.push_back(z); }
        else if (k == "envelope") { Top t; s >> t.x0 >> t.x1 >> t.z; tops_.push_back(t); }   // later lines win
        else if (k == "param") {
            std::string n; double v; s >> n >> v;
            if (n == "break_moment") P.breakMoment = v; else if (n == "breach_scale") P.breachScale = v;
            else if (n == "dt") P.dt = v; else return fail("unknown param " + n);
        }
        else if (k == "node") { Node n; s >> n.name >> n.x0 >> n.x1 >> n.y0 >> n.y1 >> n.z0 >> n.z1 >> n.perm >> n.pumpRate; double fs, yb; if (s >> fs >> yb) { n.fsFactor = fs; n.yBias = yb; } else s.clear(); nodes.push_back(n); }
        else if (k == "link") {
            Link l; std::string a, b, kd; int open;
            s >> l.name >> a >> b >> kd >> l.pos.x >> l.pos.y >> l.pos.z >> l.width >> l.height >> l.cd >> open >> l.openAt >> l.closeAt;
            l.a = a == "SEA" ? -1 : nodeIndex(a); l.b = b == "SEA" ? -1 : nodeIndex(b);
            if ((l.a < 0 && a != "SEA") || (l.b < 0 && b != "SEA")) return fail("unknown node in " + l.name);
            l.kind = kd == "floor" ? LinkKind::Floor : LinkKind::Wall; l.open = open != 0; links.push_back(l);
        }
        else return fail("unknown key " + k);
        if (s.fail()) return fail("bad values");
    }
    for (auto& l : links) l.pos.z += sheer(l.pos.x);
    return true;
}

void Simulation::buildHullElements() {
    const double dx = 3.5, dz = 1.5; const int ny = 7;
    int nst = int(std::ceil((hull.X.back() - hull.X.front()) / dx));
    double sx = (hull.X.back() - hull.X.front()) / nst;
    for (int i = 0; i < nst; ++i) {
        double x = hull.X.front() + (i + .5) * sx; stX_.push_back(x);
        double top = 0; for (auto& t : tops_) if (x >= t.x0 && x <= t.x1) top = t.z;
        top += sheer(x); if (top <= 0) continue;
        int nz = int(std::ceil(top / dz)); double sz = top / nz;
        for (int k = 0; k < nz; ++k) {
            double z = (k + .5) * sz, hb = hull.half(x, z);
            if (hb < .05) continue;
            double hy = hb / ny;
            for (int j = 0; j < ny; ++j) hullEl_.push_back({x, -hb + (2*j + 1)*hy, z, sx/2, hy, sz/2, sx*2*hy*sz, i});
        }
    }
}
void Simulation::buildNode(Node& n) {
    int nx = std::max(1, int(std::ceil((n.x1 - n.x0) / 3.0))), nz = std::max(1, int(std::ceil((n.z1 - n.z0) / 1.5))); const int ny = 8;
    double sx = (n.x1 - n.x0) / nx, sz = (n.z1 - n.z0) / nz;
    for (int i = 0; i < nx; ++i) for (int k = 0; k < nz; ++k) {
        double x = n.x0 + (i + .5)*sx, z = n.z0 + (k + .5)*sz + sheer(x), hb = hull.half(x, z);
        double a = std::max(n.y0, -hb), b = std::min(n.y1, hb);
        if (b - a < .05) continue;
        double hy = (b - a) / (2*ny);
        for (int j = 0; j < ny; ++j) n.el.push_back({x, a + (2*j + 1)*hy, z, sx/2, hy, sz/2, sx*2*hy*sz*n.perm, 0});
    }
    n.capacity = 0; for (auto& e : n.el) n.capacity += e.vol;
}

void Simulation::initialise() {
    buildHullElements(); for (auto& n : nodes) buildNode(n);
    Body b; double tot = 0; Vec3 cb;
    // Displaced volume and its centre at the known draughts give G below the metacentre.
    double lpp = 850 * 0.3048, th = std::atan2(P.trimAft, lpp);
    b.G = {0, 0, P.draftMean}; b.pose = {0, -th, 0};
    std::vector<double> bst(stX_.size(), 0.0);
    for (auto& e : hullEl_) { double v = e.vol * submergedFraction(e, b, 0); tot += v; cb.x += v*e.x; cb.z += v*(e.z - e.hz*(1 - submergedFraction(e, b, 0))); bst[e.station] += v; }
    cb.x /= tot; cb.z /= tot;
    double It = 0, sx = stX_[1] - stX_[0];
    for (double x : stX_) { double h = hull.half(x, P.draftMean - x*std::tan(th)); It += 2.0/3*h*h*h*sx; }
    double kg = cb.z + It/tot - P.gm;
    b.G = {cb.x + (kg - cb.z)*std::tan(th), 0, kg};          // G lies on the vertical through B
    b.mass = tot * kRho;                                       // consistent with the hull model (<0.2 % off 48 300 lt)
    // Weight curve: part follows buoyancy, part is an even hull girder, machinery peak amidships-aft; first moment matched to G.
    stW_.assign(stX_.size(), 0); double sum = 0;
    for (size_t i = 0; i < stX_.size(); ++i) {
        double x = stX_[i], mach = std::exp(-std::pow((x + 38)/22, 2));
        stW_[i] = 0.62*bst[i]/tot + 0.30/stX_.size() + 0.08*mach*sx/(22*std::sqrt(M_PI)); sum += stW_[i];
    }
    double xm = 0, var = 0;
    for (size_t i = 0; i < stX_.size(); ++i) { stW_[i] *= b.mass/sum; xm += stW_[i]*stX_[i]/b.mass; }
    for (size_t i = 0; i < stX_.size(); ++i) var += stW_[i]*std::pow(stX_[i] - xm, 2)/b.mass;
    for (size_t i = 0; i < stX_.size(); ++i) stW_[i] *= 1 + (b.G.x - xm)/var*(stX_[i] - xm);   // keeps the sum, moves the mean to G
    b.Ipitch = 2.0*b.mass*std::pow(0.25*lpp, 2); b.Iroll = 1.25*b.mass*std::pow(0.36*28.19, 2);
    b.pose.heave = kg - P.draftMean + 0; bodies = {b};
    for (int i = 0; i < 4000; ++i) rigid(bodies[0], 0);        // settle
    // GM is a small difference of large numbers: calibrate KG on the discretised hull itself.
    for (int pass = 0; pass < 3; ++pass) {
        Body t = bodies[0]; const double phi = 2/57.29578; double gm = 0;
        for (int sgn = -1; sgn <= 1; sgn += 2) {
            t.pose.roll = sgn*phi; Vec3 u = t.up(), s = t.stb(); double base = baseOf(t, u), M = 0, F = 0;
            for (auto& e : hullEl_) { double fr = fractionAt(e, u, base, 0), B = e.vol*fr; F += B; M += B*((e.y - t.G.y)*s.y + (e.z - e.hz*(1-fr) - t.G.z)*s.z); }
            gm += 0.5*sgn*M/(F*std::sin(phi));
        }
        double d = gm - P.gm; Body& r = bodies[0];
        r.G.z += d; r.G.x += d*std::tan(-r.pose.pitch); r.pose.heave += d*std::cos(r.pose.pitch);
        for (int i = 0; i < 2000; ++i) rigid(r, 0);
    }
    bodies[0].vHeave = bodies[0].vPitch = bodies[0].vRoll = 0; time = 0;
}

void Simulation::solveLevel(Node& n) {
    const Body& b = bodies[n.body]; Vec3 u = b.up(); double base = baseOf(b, u);
    double lo = 1e18, hi = -1e18;
    for (auto& e : n.el) {
        double h = base + u.x*e.x + u.y*e.y + u.z*e.z, d = std::fabs(u.x)*e.hx + std::fabs(u.y)*e.hy + std::fabs(u.z)*e.hz;
        lo = std::min(lo, h - d); hi = std::max(hi, h + d);
    }
    if (n.el.empty() || n.volume <= 1e-6) { n.level = lo; n.centroid = {}; return; }
    if (n.volume >= n.capacity) n.level = hi;
    else {
        double a = lo, c = hi, L = clampd(n.level, lo, hi);
        for (int it = 0; it < 40; ++it) {                      // bracketed Newton
            double v = 0, dv = 0;
            for (auto& e : n.el) {
                double d = std::fabs(u.x)*e.hx + std::fabs(u.y)*e.hy + std::fabs(u.z)*e.hz;
                double f = .5 + (L - (base + u.x*e.x + u.y*e.y + u.z*e.z)) / (2*d);
                if (f >= 1) v += e.vol; else if (f > 0) { v += e.vol*f; dv += e.vol/(2*d); }
            }
            double r = v - n.volume; if (std::fabs(r) < 1e-4*n.capacity*0.01 + 1e-5) break;
            if (r > 0) c = L; else a = L;
            double nl = dv > 0 ? L - r/dv : .5*(a + c);
            L = (nl > a && nl < c) ? nl : .5*(a + c);
        }
        n.level = L;
    }
    Vec3 m; double vt = 0;
    for (auto& e : n.el) { double f = fractionAt(e, u, base, n.level), v = e.vol*f; if (v <= 0) continue; vt += v; m.x += v*e.x; m.y += v*e.y; m.z += v*(e.z - e.hz*(1-f)); }
    if (vt > 0) n.centroid = {m.x/vt, n.fsFactor*m.y/vt + n.yBias*(1 - n.fill()), m.z/vt};
}

/// Flow through an opening from head ha to hb (world heights of the surfaces).
struct Frame { Vec3 u; double base; double z(double x, double y, double zz) const { return base + u.x*x + u.y*y + u.z*zz; } };
static double openingFlow(const Link& l, const Frame& bd, double ha, double hb) {
    double s = ha >= hb ? 1 : -1, H = std::max(ha, hb), L = std::min(ha, hb);
    if (l.kind == LinkKind::Floor) {
        double z = bd.z(l.pos.x, l.pos.y, l.pos.z), head = H - std::max(L, z); if (head <= 0) return 0;
        double area = l.width*l.height, per = 2*(l.width + l.height);
        return s*std::min(l.cd*area*std::sqrt(2*kG*head), 1.7*per*head*std::sqrt(head));   // orifice or weir around the edge
    }
    const int N = 5; double q = 0, dz = bd.u.z*l.height/N, z0 = bd.z(l.pos.x, l.pos.y, l.pos.z) + .5*dz;
    if (H <= std::min(z0, z0 + (N-1)*dz)) return 0;
    for (int i = 0; i < N; ++i) {
        double z = z0 + i*dz, head = H - std::max(L, z);
        if (head > 0) q += l.cd*l.width*l.height/N*std::sqrt(2*kG*head);
    }
    return s*q;
}
void Simulation::flood() {
    std::vector<Frame> fr; for (auto& b : bodies) { Vec3 u = b.up(); fr.push_back({u, baseOf(b, u)}); }
    for (auto& n : nodes) solveLevel(n);
    std::vector<double> area(nodes.size());
    for (size_t i = 0; i < nodes.size(); ++i) area[i] = std::max(4.0, (nodes[i].x1 - nodes[i].x0)*std::min(nodes[i].y1 - nodes[i].y0, 28.0)*nodes[i].perm);
    seaIn_ = 0; std::vector<double> dv(nodes.size(), 0.0);
    for (auto& l : links) {
        if (l.openAt >= 0 && time >= l.openAt) { l.open = true; l.openAt = -1; }
        if (l.closeAt >= 0 && time >= l.closeAt) { l.open = false; l.closeAt = -1; }
    }
    // A full room passes pressure on: its head balances inflow and outflow (Gauss-Seidel over full rooms).
    std::vector<double> head(nodes.size()); std::vector<char> full(nodes.size());
    std::vector<std::vector<int>> at(nodes.size());
    for (size_t i = 0; i < nodes.size(); ++i) { head[i] = nodes[i].level; full[i] = nodes[i].volume >= 0.9995*nodes[i].capacity; if (full[i]) head[i] = std::max(head[i], nodes[i].head); }
    for (size_t k = 0; k < links.size(); ++k) if (links[k].open) { if (links[k].a >= 0) at[links[k].a].push_back(int(k)); if (links[k].b >= 0) at[links[k].b].push_back(int(k)); }
    for (int sweep = 0; sweep < 4; ++sweep) for (size_t i = 0; i < nodes.size(); ++i) if (full[i]) {
        double lo = nodes[i].level, hi = std::max(lo, 0.0);
        for (int k : at[i]) { int o = links[k].a == int(i) ? links[k].b : links[k].a; if (o >= 0) hi = std::max(hi, head[o]); }
        for (int it = 0; it < 14; ++it) {
            double h = .5*(lo + hi), net = 0;
            for (int k : at[i]) { const Link& l = links[k]; int o = l.a == int(i) ? l.b : l.a; net += openingFlow(l, fr[nodes[i].body], o < 0 ? 0 : head[o], h); }
            (net > 0 ? lo : hi) = h;
        }
        head[i] = .5*(lo + hi);
    }
    for (size_t i = 0; i < nodes.size(); ++i) nodes[i].head = head[i];
    for (auto& l : links) {
        l.flow = 0; if (!l.open) continue;
        const Frame& bd = fr[nodes[l.a >= 0 ? l.a : l.b].body];
        double ha = l.a < 0 ? 0 : head[l.a], hb = l.b < 0 ? 0 : head[l.b];
        double q = openingFlow(l, bd, ha, hb); if (q == 0) continue;
        double inv = (l.a < 0 || full[l.a] ? 0 : 1/area[l.a]) + (l.b < 0 || full[l.b] ? 0 : 1/area[l.b]);
        if (inv > 0) { double lim = 0.4*std::fabs(ha - hb)/inv/P.dt; q = clampd(q, -lim, lim); }
        l.flow = q;
    }
    // Never move more water than the source holds or the receiver can take, so that volume is conserved.
    std::vector<double> in(nodes.size()), out(nodes.size());
    for (int pass = 0; pass < 10; ++pass) {
        std::fill(in.begin(), in.end(), 0.0); std::fill(out.begin(), out.end(), 0.0);
        for (auto& l : links) if (l.flow != 0) { int src = l.flow > 0 ? l.a : l.b, dst = l.flow > 0 ? l.b : l.a; double v = std::fabs(l.flow)*P.dt; if (src >= 0) out[src] += v; if (dst >= 0) in[dst] += v; }
        bool ok = true; std::vector<double> kin(nodes.size(), 1.0), kout(nodes.size(), 1.0);
        for (size_t i = 0; i < nodes.size(); ++i) {
            double room = nodes[i].capacity - nodes[i].volume + out[i], have = nodes[i].volume + in[i];
            if (in[i] > room + 1e-9) { kin[i] = std::max(0.0, room)/in[i]; ok = false; }
            if (out[i] > have + 1e-9) { kout[i] = have/out[i]; ok = false; }
        }
        if (ok) break;
        for (auto& l : links) if (l.flow != 0) { int src = l.flow > 0 ? l.a : l.b, dst = l.flow > 0 ? l.b : l.a; l.flow *= std::min(src >= 0 ? kout[src] : 1.0, dst >= 0 ? kin[dst] : 1.0); }
    }
    for (auto& l : links) { double v = l.flow*P.dt; if (l.a >= 0) dv[l.a] -= v; if (l.b >= 0) dv[l.b] += v; if (l.a < 0) seaIn_ += l.flow; if (l.b < 0) seaIn_ -= l.flow; }
    netSea += seaIn_*P.dt;
    for (size_t i = 0; i < nodes.size(); ++i) nodes[i].volume = std::max(0.0, nodes[i].volume + dv[i] - nodes[i].pumpRate*P.dt);   // a residual overfill stays aboard and blocks further inflow
}

void Simulation::rigid(Body& b, int idx) {
    Vec3 u = b.up(), f = b.fwd(), s = b.stb(); double base = baseOf(b, u), F = 0, Mp = 0, Mr = 0, Aw = 0;
    for (auto& e : hullEl_) {
        if (e.x < b.xMin || e.x > b.xMax) continue;
        double fr = fractionAt(e, u, base, 0); if (fr <= 0) continue;
        double B = e.vol*fr*kRho*kG, dx = e.x-b.G.x, dy = e.y-b.G.y, dz = e.z - e.hz*(1-fr) - b.G.z;
        F += B; Mp -= B*(dx*f.x + dy*f.y + dz*f.z); Mr -= B*(dy*s.y + dz*s.z);
        if (fr < 1) Aw += e.hx*e.hy*4;
    }
    if (bodies.size() > 1) {                                   // timber and plating of the houses above the envelope, about 500 m3 a part; afloat they are dry and part of the weight
        const double dx = (idx ? -40.0 : 32.0) - b.G.x, dz = 26.0 - b.G.z, B = 500*kRho*kG*clampd(.5 - (b.pose.heave + u.x*dx + u.z*dz)/6, 0, 1);
        F += B; Mp -= B*(dx*f.x + dz*f.z); Mr -= B*dz*s.z;
    }
    double fm = 0;
    for (auto& n : nodes) if (n.body == idx && n.volume > 0) {
        double W = n.volume*kRho*kG, dx = n.centroid.x-b.G.x, dy = n.centroid.y-b.G.y, dz = n.centroid.z-b.G.z;
        fm += n.volume*kRho; F -= W; Mp += W*(dx*f.x + dy*f.y + dz*f.z); Mr += W*(dy*s.y + dz*s.z);
    }
    F -= b.mass*kG; double m = 2*b.mass + fm, k = std::max(Aw, 200.0)*kRho*kG;
    double Ip = b.Ipitch + fm*3000, kp = k*3500, kr = b.mass*kG*1.0;
    double cz = 2*0.35*std::sqrt(k*m), cp = 2*0.35*std::sqrt(kp*Ip), cr = 2*0.12*std::sqrt(kr*b.Iroll);
    if (bodies.size() > 1) {                                   // the drag of the fall acts at half the height of the hull with its houses, well above G: it holds the sinking parts upright
        const double D = -cz*b.vHeave, dx = .5*(std::min(b.xMax, 130.0) + std::max(b.xMin, -130.0)) - b.G.x, dz = 14.0 - b.G.z;
        Mp -= D*(dx*f.x + dz*f.z); Mr -= D*dz*s.z;
    }
    b.vHeave = (b.vHeave + F/m*P.dt) / (1 + cz/m*P.dt);
    b.vPitch = (b.vPitch + Mp/Ip*P.dt) / (1 + cp/Ip*P.dt);
    double Ir = b.Iroll;
    if (bodies.size() > 1) {                                   // broken off: entrained water turns with the hull, the plating drags broadside (Cd 1.2)
        const double L = std::min(b.xMax, 130.0) - std::max(b.xMin, -130.0), q = 0.5*kRho*1.2;
        double sub = 0; for (auto& e : hullEl_) if (e.x >= b.xMin && e.x <= b.xMax) sub += e.vol*fractionAt(e, u, base, 0);
        const double munk = kMunk*0.5*kRho*sub*b.vHeave*b.vHeave;    // a sinking hull is turned broadside to its path: that is what kept the bow gliding down at a slant instead of standing on its nose
        b.vPitch -= munk*2*f.x*std::sin(b.pose.pitch)/Ip*P.dt;
        Ir += fm*70; cr = 2*0.35*std::sqrt(kr*Ir) + q*L*1.0e5*std::fabs(b.vRoll); b.vPitch /= 1 + q*28*std::pow(L/2, 4)/2*std::fabs(b.vPitch)/Ip*P.dt;
        Mr *= std::max(0.0, f.x);                              // standing on end, righting and heeling levers about the long axis vanish
    }
    b.vRoll  = (b.vRoll + Mr/Ir*P.dt) / (1 + cr/Ir*P.dt);
    b.pose.heave += b.vHeave*P.dt; b.pose.pitch = clampd(b.pose.pitch + b.vPitch*P.dt, -1.55, 1.55); b.pose.roll += b.vRoll*P.dt;
}

double Simulation::bendingMoment(double x) const {
    const Body& b = bodies[0]; Vec3 u = b.up(); double base = baseOf(b, u), M = 0, c = std::cos(b.pose.pitch);
    // Moment of everything abaft x about x; weight abaft the cut hogs the girder.
    for (auto& e : hullEl_) if (e.x < x) M -= e.vol*fractionAt(e, u, base, 0)*kRho*kG*(x - e.x);
    for (size_t i = 0; i < stX_.size(); ++i) if (stX_[i] < x) M += stW_[i]*kG*(x - stX_[i]);
    for (auto& n : nodes) if (n.volume > 0 && n.x0 < x) {
        double len = n.x1 - n.x0, part = clampd((x - n.x0)/len, 0, 1), xc = part < 1 ? n.x0 + part*len/2 : n.centroid.x;
        M += n.volume*part*kRho*kG*(x - xc);
    }
    return M*c;
}
void Simulation::breakHull(double x) {
    if (bodies.size() > 1) return;
    breakTime = time; breakX = x; Body w = bodies[0], part[2];
    for (int k = 0; k < 2; ++k) {                              // 0 = bow, 1 = stern
        Body& p = part[k]; p = w; double m = 0, mx = 0, mxx = 0;
        for (size_t i = 0; i < stX_.size(); ++i) if ((stX_[i] >= x) == (k == 0)) { m += stW_[i]; mx += stW_[i]*stX_[i]; mxx += stW_[i]*stX_[i]*stX_[i]; }
        p.mass = m; p.G.x = mx/m; p.pose.heave = w.worldZ(p.G); p.vHeave = w.vHeave - w.vPitch*(p.G.x - w.G.x);
        p.Ipitch = 2*(mxx - mx*mx/m); p.Iroll = w.Iroll*m/w.mass;
        (k == 0 ? p.xMin : p.xMax) = x;
    }
    bodies = {part[0], part[1]};
    for (size_t i = 0; i < nodes.size(); ++i) {                // rooms cut by the fracture open to the sea
        Node& n = nodes[i]; n.body = 0.5*(n.x0 + n.x1) >= x ? 0 : 1;
        if (n.x0 < x + 3 && n.x1 > x - 3) {
            Link l; l.name = "fracture_" + n.name; l.a = -1; l.b = int(i); l.pos = {clampd(x, n.x0, n.x1), 0, n.z0 + sheer(x)};
            l.width = n.name.rfind("DB_", 0) == 0 ? 3.0 : std::min(20.0, n.y1 - n.y0); l.height = n.z1 - n.z0; links.push_back(l);   // double bottom: only through the lightening holes of the floors
        }
    }
    links.erase(std::remove_if(links.begin(), links.end(), [&](const Link& l) { return l.a >= 0 && l.b >= 0 && nodes[l.a].body != nodes[l.b].body; }), links.end());
}
void Simulation::step() {
    // Afloat in one piece the motion is slow (natural frequencies < 0.8 rad/s), so 1 s steps are stable; P.dt resolves break-up and plunge.
    const double fine = P.dt; const Body& b0 = bodies[0];
    bool calm = bodies.size() == 1 && std::fabs(b0.vPitch) < 3e-4 && std::fabs(b0.vRoll) < 2e-3 && std::fabs(b0.vHeave) < .03;
    if (calm) P.dt = std::max(fine, 1.0);
    flood();
    for (size_t i = 0; i < bodies.size(); ++i) rigid(bodies[i], int(i));
    time += P.dt; P.dt = fine;
    if (bodies.size() == 1 && time >= nextMoment_) {
        nextMoment_ = time + (P.breakMoment > 0 && maxMoment > .85*P.breakMoment ? 2 : 20); maxMoment = -1e18;
        for (double x = P.breakXMin; x <= P.breakXMax; x += 5) { double m = bendingMoment(x); if (m > maxMoment) { maxMoment = m; maxMomentX = x; } }
        if (P.breakMoment > 0 && maxMoment > P.breakMoment) breakHull(maxMomentX);
    }
}
double Simulation::floodMass(int body) const { double m = 0; for (auto& n : nodes) if (body < 0 || n.body == body) m += n.volume*kRho; return m; }
double Simulation::draftAt(double x, double y) const { return -bodies[0].worldZ({x, y, 0}) / bodies[0].up().z; }
bool Simulation::gone() const {                               // every hull element of the last body under water
    const Body& b = bodies.back(); Vec3 u = b.up(); double base = baseOf(b, u);
    for (auto& e : hullEl_) if (e.x >= b.xMin && e.x <= b.xMax && fractionAt(e, u, base, 0) < 1) return false;
    return true;
}
}
