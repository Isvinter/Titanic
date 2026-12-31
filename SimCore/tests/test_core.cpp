// Usage: test_core <data dir> [case]. Each case is independent, so they can run in parallel.
#include "TitanicSim.h"
#include "IcebergCollision.h"
#include "RoomFlow.h"
#include <cmath>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <functional>
#include <sstream>
using namespace tsim;
static int fails = 0;
static void near(const char* what, double got, double want, double tol) {
    bool ok = std::fabs(got - want) <= tol; if (!ok) ++fails;
    std::printf("  %s %-34s got %12.4f want %12.4f +-%g\n", ok ? "ok  " : "FAIL", what, got, want, tol);
}
static std::string dir;
static Simulation make(const std::string& ship) {
    Simulation s; std::ifstream h(dir + "/hull.txt"); std::istringstream in("sheer 0 0\nenvelope -999 999 19.7\n" + ship); std::string e;
    if (!s.loadHull(h) || !s.loadShip(in, &e)) { std::printf("load failed: %s\n", e.c_str()); std::exit(2); }
    s.initialise(); return s;
}
constexpr double FT = 0.3048;
static void run(Simulation& s, double t) { while (s.time < t) s.step(); }
static void intact() {
    auto s = make(""); run(s, 300);
    near("draught amidships ft", s.draftAt(0)/FT, 32.25, .1);
    near("trim deg (bow down +)", s.bodies[0].pose.pitch*57.2958, -0.202, .02);
    near("mass long tons", s.bodies[0].mass/1.016047, 48300, 300);
    near("roll deg", s.bodies[0].pose.roll*57.2958, 0, .01);
    near("weight/buoyancy moment closes", s.bendingMoment(200)/1e6, 0, .05);
}
static void parallelSinkage() {                                // small amidships flood: sinkage = m / (rho Awp)
    auto s = make("node mid -13 7 -99 99 2 19 1 0\n"); double d0 = s.draftAt(-3.05); s.nodes[0].volume = 1000/kRho; run(s, 400);
    near("sinkage per 1000 t (m)", s.draftAt(-3.05) - d0, 1000/(kRho*5564), .012);
}
static void heelSign() {
    auto s = make("node stb -10 10 5 7 4 19 1 0\n"); s.nodes[0].volume = 100/kRho; run(s, 600);
    double lever = s.nodes[0].centroid.y, want = std::atan(100*lever/((s.bodies[0].mass + 100)*2.625*FT))*57.2958;
    near("100 t starboard heel deg", s.bodies[0].pose.roll*57.2958, want, .05);
}
static void orifice() {                                        // Torricelli inflow into an empty hold
    auto s = make("node h 60 80 -99 99 2 19 1 0\nlink leak SEA h wall 70 0 3 1 0.1 0.6 1 -1 -1\n"); double head = s.draftAt(70) - 3.05; run(s, 10);
    near("inflow m3/s", s.links[0].flow, .6*.1*std::sqrt(2*kG*head), .03); near("volume m3", s.nodes[0].volume, s.links[0].flow*10, .6);
}
static void communicate() {                                    // two rooms level out, water is conserved
    auto s = make("node a -20 0 -99 99 2 10 1 0\nnode b 0 20 -99 99 2 10 1 0\nlink d a b wall 0 0 2 2 2 0.6 1 -1 -1\n");
    s.nodes[0].volume = 2000; run(s, 1500); near("levels equal m", s.nodes[0].level - s.nodes[1].level, 0, .02); near("volume conserved m3", s.nodes[0].volume + s.nodes[1].volume, 2000, .01);
}
static void pressurised() {                                    // leak -> full hold -> stair -> room above, still below the sea
    auto s = make("node lo -10 0 -99 99 2 5 1 0\nnode up -10 0 -99 99 5 12 1 0\nlink leak SEA lo wall -5 0 3 2 0.5 0.6 1 -1 -1\nlink st lo up floor -5 0 5 2 2 0.6 1 -1 -1\n");
    run(s, 3600); near("upper room reaches sea level m", s.nodes[1].level, 0, .05); near("lower room full", s.nodes[0].fill(), 1, .001);
}
static void balance() {                                       // whole ship, 100 minutes: every tonne aboard came from the sea
    Simulation s; std::ifstream h(dir + "/hull.txt"), f(dir + "/ship.txt"); s.loadHull(h); std::string e;
    if (!s.loadShip(f, &e)) { std::printf("%s\n", e.c_str()); ++fails; return; }
    s.initialise(); run(s, 6000); near("aboard / taken from sea", s.floodMass()/kRho/s.netSea, 1, .001);
}
static void sinking() {                                       // historical run: 160 min +-10 %, break shortly before the end
    Simulation s; std::ifstream h(dir + "/hull.txt"), f(dir + "/ship.txt"); s.loadHull(h); s.loadShip(f); s.initialise();
    double trim75 = 0, heel = 0; while (s.time < 200*60 && !s.gone()) { s.step(); if (s.time < 75*60) trim75 = s.bodies[0].pose.pitch*57.2958; if (s.breakTime < 0) heel = std::max(heel, std::fabs(s.bodies[0].pose.roll*57.2958)); }
    near("foundered after min", s.time/60, 160, 16); near("broke after min", s.breakTime/60, 157, 8); near("trim at 75 min deg", trim75, 3.2, .8); near("largest heel before break deg", heel, 0, 10);
}
static void plunge() {                                        // after the break neither part turns turtle: the stern settles back, then stands up with a list to port; the bow ends in an upright glide
    Simulation s; std::ifstream h(dir + "/hull.txt"), f(dir + "/ship.txt"); s.loadHull(h); s.loadShip(f); s.initialise(); while (s.time < 200*60 && s.breakTime < 0) s.step(); if (s.breakTime < 0) { near("broke", 0, 1, 0); return; }
    double low = 99, high = 0, list = 0, turn = 0, gone = -1;
    while (s.time < s.breakTime + 420) { s.step(); const auto& b = s.bodies[1].pose; const double t = s.time - s.breakTime, p = b.pitch*57.2958; if (t < 30) low = std::min(low, p); if (gone < 0) { high = std::max(high, p); list = std::max(list, std::fabs(b.roll*57.2958)); } turn = std::max(turn, std::fabs(s.bodies[0].pose.roll*57.2958)); if (gone < 0 && s.gone()) gone = t; }
    near("stern settles back to deg", low, 6, 4); near("stern stands up to deg", high, 80, 20); near("largest list of the stern deg", list, 45, 40); near("stern under after s", gone, 200, 100);
    near("largest roll of the bow deg", turn, 45, 44); near("bow glides upright, roll deg", s.bodies[0].pose.roll*57.2958, 0, 5); near("bow glides at a slant, pitch deg", s.bodies[0].pose.pitch*57.2958, 35, 20);
}
static void iceberg() {                                       // leak areas after Hackett & Bedford, m2
    Simulation s; std::ifstream h(dir + "/hull.txt"); s.loadHull(h); std::vector<double> b{130.7}; for (double x : {46., 91., 142., 193., 247., 304., 361., 418.}) b.push_back((425 - x)*FT);
    CollisionSetup c; auto r = collide(s.hull, c, b); const double want[] = {.139, .288, .307, .260}; const char* n[] = {"hold 1", "hold 2", "hold 3", "boiler room 6"};
    for (int i = 0; i < 4; ++i) near(n[i], r.area[i+1], want[i], .03);
    near("contact s", r.duration, 7, 2.5); c.offset = -10; near("earlier turn misses", collide(s.hull, c, b).hit, 0, 0); c.offset = 0; c.turnDir = 0; near("no turn: head-on", collide(s.hull, c, b).headOn, 1, 0);
}
static void roomflow() {                                       // one node, two cabins: a shut door holds the water back, an open one does not
    auto s = make("node n 0 10 -5 5 2 5 1 0\nlink leak SEA n wall 2 0 2 1 0.05 0.6 1 -1 -1\n");
    auto lag = [&](bool open) { Simulation t = s; RoomFlow f; f.rooms = {{0, 5, -5, 5, 2, 3, 0}, {5, 10, -5, 5, 2, 3, 0}}; f.doors = {{0, 1, {5, 0, 2}, .8, 2, open}}; f.build(t); double worst = 0;
        while (t.time < 240) { double t0 = t.time; t.step(); f.step(t, t.time - t0); worst = std::max(worst, f.rooms[0].volume - f.rooms[1].volume); }
        near("rooms hold the node total m3", f.rooms[0].volume + f.rooms[1].volume, t.nodes[0].volume, .01); return worst; };
    double o = lag(true), c = lag(false); near("open door: lag below weir head m3", o, 10, 10);   // .36 m3/s over a .8 m sill needs .40 m of head on 50 m2 = 20 m3
    near("shut door: large lag", c > 3*o, 1, 0);
}
static void roomship() {                                       // whole deck plan is checked in the game; here only that the totals survive a full node
    auto s = make("node n 0 10 -5 5 2 5 1 0\nlink leak SEA n wall 2 0 2 2 1 0.6 1 -1 -1\n"); RoomFlow f; f.rooms = {{0, 5, -5, 5, 2, 3, 0}, {5, 10, -5, 5, 2, 3, 0}}; f.build(s);
    while (s.time < 600) { double t0 = s.time; s.step(); f.step(s, s.time - t0); } near("full node, full rooms", f.rooms[1].volume/f.rooms[1].cap, s.nodes[0].fill(), .005);
}
static void breakup() {
    auto s = make(""); double m = s.bodies[0].mass; s.breakHull(-15); near("bodies", s.bodies.size(), 2, 0); near("mass conserved t", s.bodies[0].mass + s.bodies[1].mass, m, 1);
}
int main(int c, char** v) {
    dir = v[1]; struct { const char* n; void (*f)(); } T[] = {{"intact", intact}, {"sinkage", parallelSinkage}, {"heel", heelSign}, {"orifice", orifice}, {"communicate", communicate}, {"pressurised", pressurised}, {"balance", balance}, {"sinking", sinking}, {"plunge", plunge}, {"iceberg", iceberg}, {"breakup", breakup}, {"roomflow", roomflow}, {"roomship", roomship}};
    for (auto& t : T) if (c < 3 || !std::strcmp(v[2], t.n)) { std::printf("[%s]\n", t.n); t.f(); }
    return fails ? 1 : 0;
}
