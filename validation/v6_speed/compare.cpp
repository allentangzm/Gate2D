#include "methods.hpp"
int main(){
 mt19937 rng(20270130);
 ofstream detail("results/queries.csv"),bat("results/rounds.csv");
 detail<<setprecision(12)<<"set,n,id,w,g,method,x,y,turn,length,tests,points,layers,us,r0,r1,r2,r3,r4,r5,r6\n";
 bat<<setprecision(12)<<"set,n,rep,method,us,solved,checksum\n";
 for(auto [tag,n]:vector<pair<string,int>>{{"new",1280},{"scenes",1280},{"historical",1024},{"new",160},{"new",320}}){
  auto data=readscenes("input/"+tag+".txt");
  assert(data.size()==(tag=="new"?720:tag=="scenes"?360:480));
  Probes cache(n);vector<int> ids(data.size()),order(Num);
  iota(ids.begin(),ids.end(),0);iota(order.begin(),order.end(),0);
  shuffle(ids.begin(),ids.end(),rng);
  for(int i:ids){
   Problem p(data[i],bases[0],n);double times[Num][7];Answer answers[Num];
   for(int rep=-1;rep<7;rep++){
    shuffle(order.begin(),order.end(),rng);
    for(int k:order){
     int copies=k==TA||k==Rows||k==TL?1:k==Close?4:32;
     auto start=Clock::now();
     for(int z=0;z<copies;z++){answers[k]=call(p,k,cache);asm volatile("":::"memory");}
     double dt=micros(start)/copies;
     if(rep>=0)times[k][rep]=dt;
    }
   }
   for(int k=0;k<Num;k++){
    auto &a=answers[k];P u=a.p;
    bool valid=u.x>0;
    auto t=times[k];vector<double> med(t,t+7);sort(med.begin(),med.end());
    double turn=valid?atan2(abs(det(u,p.D)),dot(u,p.D-u))*180/M_PI:-1;
    detail<<tag<<','<<n<<','<<i<<','<<p.width<<','<<p.g<<','<<labels[k]<<','<<u.x<<','<<u.y<<','<<turn<<','<<(valid?a.length*p.width/n:-1)<<','<<a.predicates<<','<<a.points<<','<<a.layers<<','<<med[3];
    for(int j=0;j<7;j++)detail<<','<<t[j]; detail<<'\n';
   }
  }
  detail.flush();cerr<<tag<<' '<<n<<" ready\n";
  if(tag!="new"||n!=1280)continue;
  vector<int> seq;for(int i:ids)for(int j=0;j<160;j++)seq.push_back(i);
  for(int rep=-1;rep<11;rep++){
   shuffle(seq.begin(),seq.end(),rng);shuffle(order.begin(),order.end(),rng);
   for(int k:order){
    if(k>Only&&k!=Angle&&k!=Length)continue;
    double sum=0;long count=0;auto t=Clock::now();
    for(int i:seq){Problem p(data[i],bases[0],n);auto a=call(p,k,cache);count+=a.p.x>0;sum+=a.p.x+a.p.y;}
    double us=micros(t)/seq.size();
    if(rep>=0)bat<<tag<<','<<n<<','<<rep<<','<<labels[k]<<','<<us<<','<<count<<','<<sum<<'\n';
   }
  }
  bat.flush();
 }
}
