#include "methods.hpp"
#include <queue>
namespace gridsearch{
int N=160;P S{0,0},G;Problem *scene;
struct Out{int ok=0,legs=0,nodes=0;double len=0;}o;
vector<P> saved;
inline double cross(P a,P b){return det(a,b);}
bool clearseg(P p,P q){
 for(int i=0;i<scene->m;i++)if(scene->hits(p,q,i))return false;
 return true;
}
#include "grid.hpp"
}
const vector<string> name={"Astar","Theta","Weighted","Lazy","Dijkstra","H20-Lazy","H20Tree-Lazy","V6-Lazy","H4V6-Lazy","OpenMix-Lazy","V6Angle-Lazy","V6Length-Lazy"};
const int rule[]={-1,-1,-1,-1,-1,Only,H20tree,V6,H4V,Open,Angle,Length};
struct Result{double len;int legal,early,nodes;};
Result route(const Scene &s,int k,const Probes &cache){
 using namespace gridsearch;
 Problem p(s,bases[0],N);saved.clear();
 if(k>=5){
  auto a=call(p,rule[k],cache);
  if(a.p.x>0){
   saved={S,a.p,p.D};return {a.length,1,1,0};
  }
 }
 o={};G=p.D;scene=&p;grid(k>=5?3:k);
 return {o.len,o.ok,0,o.nodes};
}
int main(){
 using namespace gridsearch;
 auto data=readscenes("input/new.txt");assert(data.size()==720);
 Probes cache(N);mt19937 gen(20270131);
 ofstream out("results/graph.csv"),path("results/paths.txt");
 out<<"id,method,length,legal,early,nodes,us,r0,r1,r2,r3,r4\n"<<setprecision(13);
 vector<int> ids(data.size()),order(name.size());
 iota(ids.begin(),ids.end(),0);iota(order.begin(),order.end(),0);
 shuffle(ids.begin(),ids.end(),gen);
 for(int i:ids){
  Result base[12];double t[12][5];
  for(int j=-1;j<5;j++){
   shuffle(order.begin(),order.end(),gen);
   for(int k:order){
    int rep=(j>=0&&base[k].early)?32:1;
    Result a;auto begin=Clock::now();
    for(int z=0;z<rep;z++){a=route(data[i],k,cache);asm volatile("":::"memory");}
    double dt=micros(begin)/rep;
    if(j<0){
     base[k]=a;path<<i<<' '<<name[k];for(P p:saved)path<<' '<<p.x<<' '<<p.y;path<<'\n';
    }else{
     assert(a.len==base[k].len&&a.legal==base[k].legal&&a.early==base[k].early);
     t[k][j]=dt;
    }
   }
  }
  for(int k:order){
   vector<double> sorttime(t[k],t[k]+5);sort(sorttime.begin(),sorttime.end());
   auto a=base[k];out<<i<<','<<name[k]<<','<<a.len*data[i].w/N<<','<<a.legal<<','<<a.early<<','<<a.nodes<<','<<sorttime[2];
   for(double time:t[k])out<<','<<time;
   out<<'\n';
  }
 }
}
