// Headless run: sim_run <hull.txt> <ship.txt> [csv] [limit minutes]. Prints key figures at the reference times.
#include "TitanicSim.h"
#include <cstdio>
#include <fstream>
#include <cmath>
#include <cstdlib>
using namespace tsim;
int main(int c, char** v) {
    Simulation s; std::ifstream h(v[1]), f(v[2]); std::string e;
    if (!s.loadHull(h) || !s.loadShip(f, &e)) { std::fprintf(stderr, "load: %s\n", e.c_str()); return 2; }
    s.initialise(); FILE* csv = c > 3 ? std::fopen(v[3], "w") : nullptr;
    if (csv) { std::fprintf(csv, "t,trim,heel,flood,draftF,draftA,moment"); for (auto& n : s.nodes) std::fprintf(csv, ",%s", n.name.c_str()); std::fprintf(csv, "\n"); }
    std::printf("%5s %6s %6s %7s %7s %7s %7s | tonnes FP H1 H2 H3 BR6 BR5 BR4\n", "min", "trim", "heel", "flood", "dF_ft", "dA_ft", "M_GNm");
    const double marks[] = {10, 20, 40, 45, 60, 75, 100, 125, 130, 150, 155, 160, 165, 170, 175, 180, 200, 240}; size_t mi = 0; bool said = false; double goneAt = -1;
    const char* cs[] = {"FP_", "H1_", "H2_", "H3_", "BR6_", "BR5_", "BR4_"}; double nextCsv = 0;
    const double limit = (c > 4 ? std::atof(v[4]) : 260)*60;
    while (s.time < limit) {
        s.step(); auto& b = s.bodies[0]; double trim = b.pose.pitch*57.29578, heel = b.pose.roll*57.29578;
        if (csv && s.time >= nextCsv) { nextCsv = s.time + 30; std::fprintf(csv, "%.1f,%.3f,%.3f,%.0f,%.2f,%.2f,%.4g", s.time, trim, heel, s.floodMass(), s.draftAt(129.5), s.draftAt(-129.5), s.maxMoment); for (auto& n : s.nodes) std::fprintf(csv, ",%.3f", n.fill()); std::fprintf(csv, "\n"); }
        if (mi < sizeof marks/sizeof *marks && s.time >= marks[mi]*60) {
            std::printf("%5.0f %6.2f %6.2f %7.0f %7.1f %7.1f %7.2f |", marks[mi++], trim, heel, s.floodMass()/1.016, s.draftAt(129.5)/.3048, s.draftAt(-129.5)/.3048, s.maxMoment/1e6);
            for (auto p : cs) { double m = 0; for (auto& n : s.nodes) if (n.name.rfind(p, 0) == 0) m += n.volume*kRho/1.016; std::printf(" %.0f", m); } std::printf("\n");
        }
        if (s.breakTime >= 0 && !said) { said = true; std::printf("BREAK %.1f min at x=%.1f m, trim %.1f\n", s.breakTime/60, s.breakX, trim); }
        if (s.gone()) { goneAt = s.time; break; }
    }
    if (csv) std::fclose(csv);
    double over = 0; for (auto& n : s.nodes) over = std::max(over, n.volume/n.capacity - 1); std::printf("max overfill %.3f %%\n", over*100);
    std::printf("GONE %.1f min, balance %.4f\n", goneAt/60, s.floodMass()/kRho/s.netSea); return goneAt > 0 ? 0 : 1;
}
