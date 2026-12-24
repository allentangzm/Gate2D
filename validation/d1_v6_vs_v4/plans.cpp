// Offline evaluation only. Square grid, one unit per cm. No device interface.
#include "inputs/solver.hpp"
#include <iomanip>
int main(){
 cout<<"case,radius_cm,feasible,raw_x,raw_y,angle_deg,length_cm,layers\n"<<setprecision(14);
 for(int i:{0,1,2,3,4}){
  bool two=i>=3; int radius=i==0||i==3?55:i==2?65:60;
  Scene s{};s.w=2.4;s.g=40./240;s.m=two?2:1;
  s.obs[0]=two?P{80./240,60./240}:P{.5,20./240};s.obs[1]={160./240,-20./240};
  Problem p(s,bases[0],240);
  p.R=radius; // same solver, controlled clearance parameter in grid units
  Answer a=p.solve(6);bool valid=a.p.x>0;
  cout<<(two?"C":"B")<<','<<radius<<','<<valid<<',';
  if(valid)cout<<a.p.x<<','<<a.p.y<<','<<atan2(abs(det(a.p,p.D)),dot(a.p,p.D-a.p))*180/M_PI<<','<<a.length<<',';
  else cout<<",,,,";
  cout<<a.layers<<'\n';
 }
}
