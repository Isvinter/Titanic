#include "IcebergCollision.h"
#include <algorithm>
#include <cmath>
namespace tsim {
CollisionResult collide(const Hull& hull, const CollisionSetup& c, const std::vector<double>& bounds) {
    const double m = 49070, mSway = 1.8*m, Iz = 1.7*m*65.0*65.0, dt = .01, z = 32.25*.3048 - c.spurDepth, stem = 129.0;
    // Trial of the Olympic: two points (22.5 deg) in 37 s at full helm -> first-order yaw response.
    const double T = 15, R = 22.5/57.29578/(37 - T*(1 - std::exp(-37/T)));
    double X = 0, Y = 0, psi = 0, u = c.speed, v = 0, r = 0; double bx = stem + c.distance, by = c.offset;   // spur in the world, y to starboard
    CollisionResult o; o.area.assign(bounds.size() - 1, 0.0); std::vector<double> work(o.area.size(), 0.0);
    const double e0 = .5*m*u*u; const double k = c.openingPerWork > 0 ? c.openingPerWork : 2.04e-6; double last = -1, total = 0; bool spur = true;
    for (double t = 0; t < 90; t += dt) {
        // manoeuvring: yaw rate approaches R, the hull drifts about a pivot 60 m ahead of amidships
        double rGoal = c.turnDir*c.helmScale*R*(u/11.57), vGoal = -60*rGoal*(std::fabs(rGoal) > 0 ? r/rGoal : 0);
        double Fn = 0, N = 0, Fx = 0;
        double dx = bx - X, dy = by - Y, px = dx*std::cos(psi) + dy*std::sin(psi), py = -dx*std::sin(psi) + dy*std::cos(psi);
        double hb = hull.half(px, z), ov = py >= 0 ? hb - py : 0;
        if (spur && px < stem && px > -130 && ov > 0 && hb > .05) {
            double entryAngle = std::atan2(hull.half(px - 2, z) - hull.half(px + 2, z), 4.0);
            if (py < .35 && px > stem - 6) o.headOn = true;                  // stem runs into the ice instead of brushing it
            Fn = c.stiffness*ov; if (Fn > c.crushForce) {                    // ice fails: the spur face retreats with the hull
                double give = ov - c.crushForce/c.stiffness; by += give*std::cos(psi); bx -= give*std::sin(psi); Fn = c.crushForce; ov -= give; }
            double slide = u - r*py; Fx = -Fn*(std::sin(entryAngle) + c.friction*(slide > 0 ? 1 : 0)); N = -Fn*std::cos(entryAngle)*px;
            if (!o.hit) { o.hit = true; o.tFirst = t; o.xFirst = px; } o.xLast = px; last = t; o.maxForce = std::max(o.maxForce, Fn); o.impulse += Fn*dt;
            for (size_t i = 0; i + 1 < bounds.size(); ++i) if (px <= bounds[i] && px > bounds[i+1]) work[i] += Fn*std::fabs(slide)*dt;   // force x sliding distance
            total += Fn*std::fabs(slide)*dt; if (total > c.spurStrength) spur = false;
            if (o.trace.empty() || t - o.trace.back().t > .1) o.trace.push_back({t, px, Fn, ov});
        }
        r += ((rGoal - r)/T + N/Iz)*dt; v += ((vGoal - v)/6 - Fn/mSway)*dt; u += (Fx/m - (c.turnDir != 0 ? .010 : 0)*std::fabs(r)/R*u)*dt;
        psi += r*dt; X += (u*std::cos(psi) - v*std::sin(psi))*dt; Y += (u*std::sin(psi) + v*std::cos(psi))*dt;
        if (o.headOn) break;
        if (px < -130) break;
    }
    if (o.headOn) { o.area[0] = 25; o.area[1] = 8; o.energyLost = e0; o.speedAfter = 0; o.duration = 2*30/c.speed; }   // Wilding: 80-100 ft of bow telescoped, first two compartments open
    else { for (size_t i = 0; i < work.size(); ++i) o.area[i] = k*work[i]; o.duration = o.hit ? last - o.tFirst : 0; o.speedAfter = u; o.energyLost = 0; for (auto w : work) o.energyLost += c.friction*w; }
    o.headingDeg = psi*57.29578; return o;
}
}
