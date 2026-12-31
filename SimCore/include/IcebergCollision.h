// Planar ship manoeuvre and glancing contact with an underwater ice spur. Yields leak area per compartment.
#pragma once
#include "TitanicSim.h"
namespace tsim {
struct CollisionSetup {
    double speed = 22.5*0.514444;      // m/s at the moment the helm is ordered
    double distance = 255;             // m from the stem to the spur when the helm bites
    double offset = -35.96;            // m from the original track, + starboard; the bow has swung ~1 point by impact
    double turnDir = -1;               // -1 to port (historical), +1 starboard, 0 no turn
    double helmScale = 1;              // 1 = full helm
    double spurDepth = 6.8;            // m below the surface
    double crushForce = 9.316e3;         // kN at which spur ice fails
    double stiffness = 2.135e4;         // kN per m of overlap before crushing
    double friction = 0.12;
    double spurStrength = 4.866e5;       // kN m of sliding work after which the spur breaks off
    double openingPerWork = 0;         // m^2 per kN m; 0 = calibrated default
};
struct Contact { double t, x, force, overlap; };
struct CollisionResult {
    bool hit = false, headOn = false; double tFirst = 0, duration = 0, xFirst = 0, xLast = 0, impulse = 0, energyLost = 0, maxForce = 0, headingDeg = 0, speedAfter = 0;
    std::vector<double> area;          // per compartment, m^2
    std::vector<Contact> trace;
};
/// bounds: compartment limits from bow to stern (n+1 values, metres from amidships).
CollisionResult collide(const Hull&, const CollisionSetup&, const std::vector<double>& bounds);
}
