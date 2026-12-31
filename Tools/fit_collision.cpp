// Fits the historical collision scenario to the documented leak areas. Run from the project root:
// g++ -std=c++17 -O3 -ISimCore/include SimCore/src/TitanicSim.cpp SimCore/src/IcebergCollision.cpp Tools/fit_collision.cpp -o build/fitc && build/fitc
#include "IcebergCollision.h"
#include <cstdio>
#include <cmath>
#include <fstream>
#include <random>
using namespace tsim;
int main(){ Simulation s; std::ifstream h("Data/hull.txt"); s.loadHull(h); std::vector<double> b{130.7}; for (double x:{46.,91.,142.,193.,247.,304.,361.,418.}) b.push_back((425-x)*.3048);
 const double T[]={.056,.139,.288,.307,.260,.005,0,0}; std::mt19937 g(1); std::uniform_real_distribution<double> U(0,1); std::normal_distribution<double> G; double best=1e9, x[5]={-26,2e4,3e5,6.5e3,3.55e-6}; const double lo[]={-45,5e2,1e5,3e3,1e-6}, hi[]={-12,4e4,9e5,1.1e4,9e-6};
 for(int i=0;i<9000;++i){ double y[5]; for(int k=0;k<5;++k) y[k]=i<3500?lo[k]+U(g)*(hi[k]-lo[k]):std::min(hi[k],std::max(lo[k],x[k]+G(g)*(hi[k]-lo[k])*.06*(1.05-i/9000.)));
  CollisionSetup c; c.distance=255; c.offset=y[0]; c.stiffness=y[1]; c.spurStrength=y[2]; c.crushForce=y[3]; c.openingPerWork=y[4]; auto r=collide(s.hull,c,b); if(!r.hit||r.headOn) continue; double e=0; for(int k=0;k<8;++k) e+=std::pow((r.area[k]-T[k])/.03,2); e+=std::pow((r.duration-7)/1.5,2)+std::pow((r.impulse/1e3-38.5)/12,2);
  if(e<best){ best=e; std::copy(y,y+5,x);} }
 CollisionSetup c; c.distance=255; c.offset=x[0]; c.stiffness=x[1]; c.spurStrength=x[2]; c.crushForce=x[3]; c.openingPerWork=x[4]; auto r=collide(s.hull,c,b);
 std::printf("err %.2f offset %.2f stiffness %.0f strength %.0f crush %.0f k %.3g\n t %.1f dur %.1f impulse %.1f MNs E %.1f MJ x %.0f..%.0f areas",best,x[0],x[1],x[2],x[3],x[4],r.tFirst,r.duration,r.impulse/1e3,r.energyLost/1e3,r.xFirst,r.xLast); for(double a:r.area) std::printf(" %.3f",a); std::printf("\n"); }
