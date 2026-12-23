#include "solver.hpp"
#include <iomanip>
int main(int argc,char**argv){
 bool hist=argc>1;
 auto scenes=readscenes(hist?"historical.txt":"scenes.txt");
 assert(scenes.size()==(hist?480:360));cout<<setprecision(11);
 cout<<"id,w,g,grid,n,method,x,y,length,turn,layers,points,tests,forced,tiles,restart,us,t0,t1,t2,t3,t4\n";
 for(int N:hist?vector<int>{1024}:vector<int>{80,320,1280})for(auto b:bases){
  if(hist&&b.name!="square")continue;
  for(int i=0;i<int(scenes.size());i++){
   Problem p(scenes[i],b,N);Answer a[10];double t[10][5];
   for(int r=0;r<5;r++)for(int j=0;j<10;j++){
    int k=(i+r*3+j)%10;
    int batch=5;
    auto tic=chrono::steady_clock::now();
    for(int l=0;l<batch;l++){a[k]=p.solve(k);asm volatile("":::"memory");}
    t[k][r]=chrono::duration<double,micro>(chrono::steady_clock::now()-tic).count()/batch;
   }
   for(int k=0;k<10;k++){
    auto z=a[k];P v=z.p;bool hit=v.x>0;
    double angle=hit?atan2(abs(det(v,p.D)),dot(v,p.D-v))*180/M_PI:-1;
    vector<double> times(t[k],t[k]+5);sort(times.begin(),times.end());
    cout<<i<<','<<p.width<<','<<p.g<<','<<b.name<<','<<N<<','<<methods[k]<<','<<v.x<<','<<v.y<<','<<(hit?z.length/N*p.width:-1)<<','<<angle<<','<<z.layers<<','<<z.points<<','<<z.predicates<<','<<z.forced<<','<<z.tiles<<','<<z.restart<<','<<times[2];for(double x:t[k])cout<<','<<x;cout<<'\n';
   }
  }
  cerr<<b.name<<" "<<N<<endl; cout.flush();
 }
}
