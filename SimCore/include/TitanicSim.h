// Titanic flooding core. Pure C++17, no engine dependency.
// Ship frame: x forward from amidships, y starboard, z up from keel. Metres, tonnes, seconds, kN.
#pragma once
#include <string>
#include <vector>
#include <iosfwd>

namespace tsim {

constexpr double kG = 9.81, kRho = 1.025;            // m/s^2, t/m^3

struct Vec3 { double x = 0, y = 0, z = 0; };

struct Hull {
    std::vector<double> X, Z; std::vector<std::vector<double>> Y;
    double half(double x, double z) const;
};

/// Small prism; `half*` are half extents. Submerged fraction is linear in level, exact when upright.
struct Element { double x, y, z, hx, hy, hz, vol; int station; };

struct Node {
    std::string name; double x0, x1, y0, y1, z0, z1, perm;   // z without sheer
    std::vector<Element> el; double capacity = 0;
    double volume = 0, level = -1e9, head = -1e9;             // world height of surface; head > level in a full, pressurised room
    Vec3 centroid; int body = 0; double pumpRate = 0;         // m^3/s
    double fsFactor = 1, yBias = 0;                           // share of free-surface shift left by partitions; off-centre pooling while part full (m, + starboard)
    double fill() const { double f = capacity > 0 ? volume / capacity : 0; return f > 1 ? 1 : f; }
};

enum class LinkKind { Wall, Floor };                          // vertical opening / horizontal opening
struct Link {
    std::string name; int a = -1, b = -1;                     // -1 = sea
    LinkKind kind = LinkKind::Wall; Vec3 pos;                 // centre of lower edge (Wall) or centre (Floor)
    double width = 1, height = 1, cd = 0.6; bool open = true; // Floor: area = width * height
    double openAt = -1, closeAt = -1;                         // scripted times, s after impact
    double flow = 0;                                          // last flow a->b, m^3/s
};

struct Pose { double heave = 0, pitch = 0, roll = 0; };       // heave: world z of G; pitch + = bow down; roll + = starboard down

struct Body {
    double mass = 0; Vec3 G; Pose pose; double vHeave = 0, vPitch = 0, vRoll = 0;
    double Ipitch = 0, Iroll = 0; double xMin = -1e9, xMax = 1e9; bool sunk = false;
    Vec3 up() const, fwd() const, stb() const;
    double worldZ(const Vec3& p) const;
};

struct SimParams {
    double dt = 0.25, gm = 2.625 * 0.3048, displacement = 48300 * 1.016047;
    double draftMean = 32.25 * 0.3048, trimAft = 3.0 * 0.3048;
    double breakMoment = 0;                                   // kN m; 0 disables
    double breakXMin = -35, breakXMax = 25;
    double breachScale = 1.0;
};

class Simulation {
public:
    SimParams P; Hull hull; std::vector<Node> nodes; std::vector<Link> links; std::vector<Body> bodies;
    double time = 0, breakTime = -1, breakX = 0, maxMoment = 0, maxMomentX = 0;
    double netSea = 0;                                        // m^3 taken from the sea; equals the water aboard when nothing is pumped

    bool loadHull(std::istream&); bool loadShip(std::istream&, std::string* err = nullptr);
    void initialise();                                        // build elements, float the intact ship
    void step();                                              // P.dt, or 1 s while the ship moves slowly
    int  nodeIndex(const std::string&) const;
    double floodMass(int body = -1) const;                    // tonnes
    double draftAt(double x, double y = 0) const;             // water depth over keel line at x, unbroken ship
    double seaInflow() const { return seaIn_; }
    double sheer(double x) const;
    double bendingMoment(double x) const;                     // hogging positive
    void breakHull(double x);
    bool gone() const;
private:
    std::vector<Element> hullEl_; std::vector<double> stX_, stW_; double seaIn_ = 0; double nextMoment_ = 0;
    std::vector<double> shX_, shZ_;
    struct Top { double x0, x1, z; }; std::vector<Top> tops_;     // watertight envelope height
    void buildHullElements(); void buildNode(Node&); void solveLevel(Node&); void flood(); void rigid(Body&, int);
    double stationOf(int i) const { return stX_[i]; }
};

/// Plane level such that the elements hold `volume`; returns level and centroid.
double submergedFraction(const Element& e, const Body& b, double level);
}
