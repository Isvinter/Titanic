// Spreads the water of each simulation node over its rooms: Torricelli flow through doors, seepage through joiner bulkheads.
// Node totals always come from tsim::Simulation; this layer only decides where inside a node the water stands.
#pragma once
#include "TitanicSim.h"
#include <vector>
namespace tsim {
struct FlowRoom {
    double x0, x1, y0, y1, z0, h; int node = -1; bool inlet = false;   // z0: floor at mid length without sheer correction inside the room; inlet: stairs, ladders or shafts end here
    double area = 0, cap = 0, volume = 0, level = -1e9;                // m^2 net of fittings, m^3, m^3, world height of the surface
};
struct FlowDoor { int a, b; Vec3 pos; double w, h; bool open; };       // pos: middle of the sill, ship frame, sheer included
class RoomFlow {
public:
    std::vector<FlowRoom> rooms; std::vector<FlowDoor> doors;
    double gap = 0.02, seep = 0.0015;                                  // m^2 round a shut door; m of slit height-equivalent per m of partition and m of depth
    void build(const Simulation&);
    void settle(const Simulation&);                                    // after time jumps: every room at the node's level
    void step(const Simulation&, double dt);
    double floorHeight(const Simulation&, const FlowRoom&, int k) const;  // world height of floor sample k (0..8)
private:
    struct Pair { int a, b; double len; }; std::vector<Pair> pairs_; std::vector<std::pair<int, int>> above_; std::vector<std::vector<int>> byNode_; std::vector<std::vector<std::pair<int, int>>> inlets_;   // node -> (link, room)
    std::vector<double> q_; double solve(const Simulation&, const FlowRoom&) const; double volumeAt(const Simulation&, const FlowRoom&, double) const; void exchange(int a, int b, double q, double dt);
};
}
