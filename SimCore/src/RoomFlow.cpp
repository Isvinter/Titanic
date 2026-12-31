#include "RoomFlow.h"
#include <algorithm>
#include <cmath>
namespace tsim {
static double cl(double v, double a, double b) { return v < a ? a : v > b ? b : v; }
double RoomFlow::floorHeight(const Simulation& s, const FlowRoom& r, int k) const {
    const Node& n = s.nodes[r.node]; const Body& b = s.bodies[std::min<size_t>(n.body, s.bodies.size() - 1)];
    double x = r.x0 + (r.x1 - r.x0)*(k % 3*2 + 1)/6, y = r.y0 + (r.y1 - r.y0)*(k/3*2 + 1)/6; return b.worldZ({x, y, r.z0 + s.sheer(x)});
}
double RoomFlow::volumeAt(const Simulation& s, const FlowRoom& r, double L) const {
    double v = 0; for (int k = 0; k < 9; ++k) v += cl(L - floorHeight(s, r, k), 0, r.h); return v*r.area/9;
}
double RoomFlow::solve(const Simulation& s, const FlowRoom& r) const {
    if (r.volume < 1e-3) return -1e9;
    double f[9], lo = 1e9, hi = -1e9; for (int k = 0; k < 9; ++k) { f[k] = floorHeight(s, r, k); lo = std::min(lo, f[k]); hi = std::max(hi, f[k]); } hi += r.h;
    for (int i = 0; i < 24; ++i) { double m = (lo + hi)/2, v = 0; for (double z : f) v += cl(m - z, 0, r.h); (v*r.area/9 < r.volume ? lo : hi) = m; }
    return (lo + hi)/2;
}
void RoomFlow::build(const Simulation& s) {
    byNode_.assign(s.nodes.size(), {}); inlets_.assign(s.nodes.size(), {}); pairs_.clear(); above_.clear();
    for (size_t i = 0; i < rooms.size(); ++i) if (rooms[i].node >= 0) byNode_[rooms[i].node].push_back(int(i));
    for (size_t n = 0; n < byNode_.size(); ++n) {
        double geo = 0; for (int i : byNode_[n]) { auto& r = rooms[i]; r.area = std::max(.5, (r.x1 - r.x0)*(r.y1 - r.y0)); geo += r.area*r.h; }
        for (int i : byNode_[n]) { auto& r = rooms[i]; r.area *= s.nodes[n].capacity/geo; r.cap = r.area*r.h; }   // all rooms full exactly when the node is
        for (size_t u = 0; u < byNode_[n].size(); ++u) for (size_t v = u + 1; v < byNode_[n].size(); ++v) {
            const auto& a = rooms[byNode_[n][u]]; const auto& b = rooms[byNode_[n][v]]; double ox = std::min(a.x1, b.x1) - std::max(a.x0, b.x0), oy = std::min(a.y1, b.y1) - std::max(a.y0, b.y0);
            if (std::fabs(a.z0 - b.z0) > 1) { if (ox > .5 && oy > .5) above_.push_back(a.z0 > b.z0 ? std::make_pair(byNode_[n][u], byNode_[n][v]) : std::make_pair(byNode_[n][v], byNode_[n][u])); continue; }
            double len = std::fabs(ox) < .15 && oy > .3 ? oy : std::fabs(oy) < .15 && ox > .3 ? ox : 0; if (len > 0) pairs_.push_back({byNode_[n][u], byNode_[n][v], len});
        }
    }
    for (size_t l = 0; l < s.links.size(); ++l) for (int n : {s.links[l].a, s.links[l].b}) if (n >= 0 && !byNode_[n].empty()) {
        const Link& k = s.links[l]; bool any = false;
        if (k.kind == LinkKind::Floor) for (int i : byNode_[n]) if (rooms[i].inlet) { inlets_[n].push_back({int(l), i}); any = true; }
        if (any) continue;
        int best = -1; double bd = 1e18; for (int i : byNode_[n]) { auto& r = rooms[i]; double dx = k.pos.x - cl(k.pos.x, r.x0, r.x1), dy = k.pos.y - cl(k.pos.y, r.y0, r.y1), d = dx*dx + dy*dy; if (d < bd) { bd = d; best = i; } }
        inlets_[n].push_back({int(l), best});
    }
    settle(s);
}
void RoomFlow::settle(const Simulation& s) {
    for (size_t n = 0; n < byNode_.size(); ++n) {
        double sum = 0, V = s.nodes[n].volume; for (int i : byNode_[n]) { rooms[i].volume = V > 1e-3 ? volumeAt(s, rooms[i], s.nodes[n].level) : 0; sum += rooms[i].volume; }
        for (int i : byNode_[n]) { auto& r = rooms[i]; r.volume = sum > 1e-6 ? std::min(r.cap, r.volume*V/sum) : V*r.area*r.h/std::max(1e-9, s.nodes[n].capacity); r.level = solve(s, r); }
    }
}
void RoomFlow::exchange(int a, int b, double q, double dt) {              // q > 0 from a to b; never past the common level
    auto &A = rooms[a], &B = rooms[b]; if (q < 0) { exchange(b, a, -q, dt); return; }
    double lb = std::max(B.level, -1e8), eq = lb < -1e7 ? A.volume : .45*(A.level - lb)*A.area*B.area/(A.area + B.area);
    double v = std::min({q*dt, std::max(0., eq), A.volume*.5, B.cap - B.volume}); if (v <= 0) return; q_[a] -= v; q_[b] += v;
}
static double orifice(double La, double Lb, double sill, double w, double h) {   // free and drowned part of a vertical opening
    bool sw = Lb > La; if (sw) std::swap(La, Lb); double hi = cl(La - sill, 0, h), lo = cl(Lb - sill, 0, h); if (hi <= 0) return 0;
    double d = La - std::max(Lb, sill), q = .6*w*(lo*std::sqrt(2*kG*std::max(0., d)) + 2./3*std::sqrt(2*kG)*(std::pow(La - std::max(sill, sill + lo), 1.5) - std::pow(std::max(0., La - sill - hi), 1.5)));
    return sw ? -q : q;
}
void RoomFlow::step(const Simulation& s, double dt) {
    q_.assign(rooms.size(), 0.);
    for (const auto& d : doors) {
        const auto &a = rooms[d.a], &b = rooms[d.b]; if (a.node < 0 || a.node != b.node || (a.volume < 1e-3 && b.volume < 1e-3)) continue;
        const Body& B = s.bodies[std::min<size_t>(s.nodes[a.node].body, s.bodies.size() - 1)]; exchange(d.a, d.b, orifice(a.level, b.level, B.worldZ(d.pos), d.open ? d.w : gap/d.h, d.h), dt);
    }
    for (const auto& p : pairs_) {
        const auto &a = rooms[p.a], &b = rooms[p.b]; if (a.volume < 1e-3 && b.volume < 1e-3) continue; const Node& n = s.nodes[a.node]; const Body& B = s.bodies[std::min<size_t>(n.body, s.bodies.size() - 1)];
        double x = (std::max(a.x0, b.x0) + std::min(a.x1, b.x1))/2, y = (std::max(a.y0, b.y0) + std::min(a.y1, b.y1))/2; exchange(p.a, p.b, orifice(a.level, b.level, B.worldZ({x, y, a.z0 + s.sheer(x)}), p.len*seep, 2.4), dt);
    }
    for (const auto& p : above_) {                                         // through hatches, gratings and stairs down into the hold below
        double v = std::min(rooms[p.first].volume, rooms[p.second].cap - rooms[p.second].volume)*std::min(.5, dt*.1); if (v > 0) { q_[p.first] -= v; q_[p.second] += v; }
    }
    for (size_t i = 0; i < rooms.size(); ++i) rooms[i].volume = cl(rooms[i].volume + q_[i], 0, rooms[i].cap);
    for (size_t n = 0; n < byNode_.size(); ++n) if (!byNode_[n].empty()) {
        double V = s.nodes[n].volume, sum = 0; for (int i : byNode_[n]) sum += rooms[i].volume; double d = V - sum;
        if (V < 1e-3) { for (int i : byNode_[n]) { rooms[i].volume = 0; rooms[i].level = -1e9; } continue; }
        if (d > 0) {                                                       // what entered the node comes in where the running openings are
            double w = 0; auto in = [&](const std::pair<int, int>& p) { const Link& l = s.links[p.first]; double f = l.b == int(n) ? l.flow : -l.flow; return f > 0 ? f : 0.; };
            for (auto& p : inlets_[n]) if (p.first < int(s.links.size())) w += in(p);
            if (w > 0) for (auto& p : inlets_[n]) if (p.first < int(s.links.size())) { auto& r = rooms[p.second]; double v = std::min(d*in(p)/w, r.cap - r.volume); r.volume += v; }
        } else for (int i : byNode_[n]) rooms[i].volume *= V/sum;
        for (int it = 0; it < 3; ++it) {                                   // remainder of full rooms to the others
            double left = V, room = 0; for (int i : byNode_[n]) { left -= rooms[i].volume; room += rooms[i].cap - rooms[i].volume; } if (left < 1e-6 || room < 1e-6) break;
            for (int i : byNode_[n]) rooms[i].volume += std::min(1., left/room)*(rooms[i].cap - rooms[i].volume);
        }
        for (int i : byNode_[n]) rooms[i].level = solve(s, rooms[i]);
    }
}
}
