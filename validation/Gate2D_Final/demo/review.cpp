#include "solver.hpp"
#include <random>
#include <iomanip>
// Independent integer enumeration on nominal centimeter field. Open disks, radius 55 cm.
bool hit(int x,int y,int u,int v,int cx,int cy){
 long long a=cx-x,b=cy-y,d=u-x,e=v-y,t=a*d+b*e,l=d*d+e*e;
 if(t<=0)return a*a+b*b<3025;
 if(t>=l)return (a-d)*(a-d)+(b-e)*(b-e)<3025;
 return (a*e-b*d)*(a*e-b*d)<3025*l;
}
void field(bool two){
 int x[]={two?80:120,160},y[]={two?60:20,-20},m=two?2:1;
 Scene s{};s.w=2.4;s.g=40./240;s.m=m;
 for(int j=0;j<m;j++)s.obs[j]={x[j]/240.,y[j]/240.};
 int count=0;double best=1e8,shortest=1e8;
 for(int i=1;i<240;i++)for(int j=-120;j<=120;j++){
  int d=i*(240-i)+j*(40-j); if(d<=0)continue;
  bool valid=true;
  for(int k=0;k<m;k++)if(hit(0,0,i,j,x[k],y[k])||hit(i,j,240,40,x[k],y[k]))valid=false;
  if(!valid)continue;
  count++;best=min(best,atan2(abs(40*i-240*j),d)*180/M_PI);
  shortest=min(shortest,hypot(i,j)+hypot(240-i,40-j));
 }
 cout<<"Nominal V4 layout "<<(two?"C":"B")<<" | "<<count<<" clear acute bends of 57599\n";
 Problem p(s,bases[0],240);
 for(int k:{0,2,6,9}){
  auto a=p.solve(k);assert((a.p.x>=0)==(count>0));
  if(count){
   double angle=atan2(abs(det(a.p,p.D)),dot(a.p,p.D-a.p))*180/M_PI;
   if(k==6)assert(abs(angle-best)<1e-7);
   if(k==9)assert(abs(shortest-a.length)<1e-7);
   cout<<methods[k]<<" bend ("<<a.p.x<<","<<a.p.y<<") cm, "<<angle<<" deg, "<<a.length<<" cm, "<<a.layers<<" layer visits\n";
  }
 }
}
int main(){
 field(false);field(true);
 auto data=readscenes("scenes.txt");assert(data.size()==360);
 vector<Problem> cases;
 for(auto s:data)cases.emplace_back(s,bases[0],1280);
 // Reference table is computed with oracle.cpp. Each optimum is a different objective.
 ifstream file("reference.txt");int feasible=0;
 for(int i=0;i<360;i++){
  int id,count;double best,len;file>>id>>count>>best>>len;assert(file&&id==i);
  feasible+=count>0;
  for(int k:{0,2,6,9}){
   auto &p=cases[i];auto z=p.solve(k);
   assert((z.p.x>0)==(count>0));
   if(!count)continue;
   double x=z.p.x,y=z.p.y;
   assert(x==floor(x)&&y==floor(y)&&x>0&&x<1280&&abs(y)<=640);
   double phi=abs(atan2(y,x)-atan2(p.dy-y,1280-x))*180/M_PI;
   assert(phi<90);
   for(int j=0;j<p.m;j++)for(P u:{P{0,0},p.D}){
    P v=z.p-u,c=p.C[j]-u;double t=clamp(dot(c,v)/dot(v,v),0.,1.);
    assert(hypot(c.x-t*v.x,c.y-t*v.y)>=p.R-1e-9);
   }
   if(k==6)assert(abs(phi-best)<1e-7);
   if(k==9)assert(abs(z.length*p.width/1280-len)<1e-7);
  }
 }
 cout<<"PASS | 360/360 feasibility decisions and optima match, "<<feasible<<" feasible.\n";
 const int repeats=2800;
 mt19937 rng(20270126);vector<int> idx(360*repeats);
 for(int i=0;i<int(idx.size());i++)idx[i]=i%360;
 vector<double> times[10];vector<int> order={0,2,6};
 for(int rep=-1;rep<7;rep++){
  shuffle(idx.begin(),idx.end(),rng);shuffle(order.begin(),order.end(),rng);
  for(int k:order){
   long solved=0;double sum=0;
   auto start=chrono::steady_clock::now();
   for(int i:idx){auto a=cases[i].solve(k);solved+=a.p.x>0;sum+=a.p.x+a.p.y;}
   double secs=chrono::duration<double>(chrono::steady_clock::now()-start).count();
   assert(solved==feasible*repeats);if(rep>=0)times[k].push_back(secs);
   cout<<rep<<" "<<methods[k]<<" "<<secs<<" s checksum "<<sum<<endl;
  }
 }
 cout<<"Median of seven rounds | "<<idx.size()<<" repeated searches each\n";
 for(int k:{0,2,6}){sort(times[k].begin(),times[k].end());cout<<methods[k]<<" "<<times[k][3]<<" s\n";}
}
