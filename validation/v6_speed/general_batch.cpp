#define main scene_clock
#include "general.cpp"
#undef main
int main(){
 auto data=readscenes("input/new.txt");assert(data.size()==720);
 Probes cache(160);mt19937 gen(20270201);
 ofstream out("results/graph_batch.csv");out<<"method,rep,us,solved,sum_length\n"<<setprecision(14);
 vector<int> ids(720),order(name.size());iota(ids.begin(),ids.end(),0);iota(order.begin(),order.end(),0);
 for(int j=-1;j<11;j++){
  shuffle(ids.begin(),ids.end(),gen);shuffle(order.begin(),order.end(),gen);
  for(int k:order){
   int count=0;double sum=0;auto t=Clock::now();
   for(int i:ids){auto a=route(data[i],k,cache);count+=a.len>0;sum+=a.len*data[i].w/160;}
   double dt=micros(t)/720;
   if(j>=0)out<<name[k]<<','<<j<<','<<dt<<','<<count<<','<<sum<<'\n';
  }
  out.flush();
 }
}
