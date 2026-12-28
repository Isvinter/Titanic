// collide_main <hull.txt> [offset distance turnDir depth]
#include "IcebergCollision.h"
#include <cstdio>
#include <cstdlib>
#include <fstream>
using namespace tsim;
int main(int c, char** v) {
    Simulation s; std::ifstream h(v[1]); s.loadHull(h); std::vector<double> b{130.7}; for (double x : {46., 91., 142., 193., 247., 304., 361., 418.}) b.push_back((425 - x)*.3048);
    CollisionSetup q; if (c > 2) q.offset = std::atof(v[2]); if (c > 3) q.distance = std::atof(v[3]); if (c > 4) q.turnDir = std::atof(v[4]); if (c > 5) q.spurDepth = std::atof(v[5]);
    auto r = collide(s.hull, q, b); double sum = 0; for (double a : r.area) sum += a;
    std::printf("off %.1f dist %.0f turn %+.0f depth %.1f | hit %d headon %d t %.1f dur %.1f s x %.0f..%.0f heading %.1f impulse %.1f MNs E %.1f MJ |", q.offset, q.distance, q.turnDir, q.spurDepth, r.hit, r.headOn, r.tFirst, r.duration, r.xFirst, r.xLast, r.headingDeg, r.impulse/1e3, r.energyLost/1e3);
    for (double a : r.area) std::printf(" %.3f", a); std::printf(" sum %.3f\n", sum);
}
